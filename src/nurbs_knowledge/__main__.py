"""Validate, search, and record development demos from the project root."""
from __future__ import annotations

import argparse
import json
import math
import platform
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from nurbs_knowledge.common import sha256_file, write_json
from nurbs_knowledge.evaluate.workflow import (approved_test_questions, create_freeze,
                                               make_blinded_pool, run_evaluation, verify_freeze)
from nurbs_knowledge.evaluate.metrics import score_run
from nurbs_knowledge.evaluate.translation import run_translation_exploration
from nurbs_knowledge.index.bm25 import BM25
from nurbs_knowledge.index.vector import VectorIndex
from nurbs_knowledge.ingest.validation import validate_corpus, validate_questions
from nurbs_knowledge.retrieve.advanced import enhanced_search
from nurbs_knowledge.retrieve.hybrid import rrf_fuse
from nurbs_knowledge.retrieve.ontology import Ontology
from nurbs_knowledge.translate import RussianEnglishTranslator

ROOT = Path(__file__).resolve().parents[2]


def load_config(root: Path) -> dict:
    config = json.loads((root / "configs/bm25.json").read_text(encoding="utf-8"))
    for key in ("k1", "b"):
        if type(config.get(key)) not in (int, float) or not math.isfinite(config[key]):
            raise ValueError(f"config {key} must be a finite number")
    if config["k1"] <= 0 or not 0 <= config["b"] <= 1:
        raise ValueError("config requires k1 > 0 and 0 <= b <= 1")
    expected = {"method": "bm25", "tokenizer": "unicode_nfkc_casefold_word_v1",
                "idf": "log(1 + (N - df + 0.5) / (df + 0.5))", "query_terms": "unique"}
    if any(config.get(key) != value for key, value in expected.items()):
        raise ValueError("unsupported method, tokenizer, IDF or query term policy")
    if type(config.get("default_top_k")) is not int or config["default_top_k"] <= 0:
        raise ValueError("config default_top_k must be a positive integer")
    return config


def load_vector_config(root: Path) -> dict:
    config = json.loads((root / "configs/vector.json").read_text(encoding="utf-8"))
    if config.get("model_id") != "intfloat/multilingual-e5-small" or config.get("revision") != "614241f622f53c4eeff9890bdc4f31cfecc418b3":
        raise ValueError("Unsupported vector model/revision")
    if config.get("max_tokens") != 512 or config.get("query_prefix") != "query: " or config.get("passage_prefix") != "passage: ":
        raise ValueError("Unsupported E5 token limit or prefixes")
    return config


def load_hybrid_config(root: Path) -> dict:
    config = json.loads((root / "configs/hybrid.json").read_text(encoding="utf-8"))
    if config.get("method") != "rrf" or any(type(config.get(key)) is not int or config[key] <= 0 for key in ("rrf_k", "lexical_candidates", "vector_candidates", "candidate_budget")):
        raise ValueError("Invalid hybrid configuration")
    if config["lexical_candidates"] + config["vector_candidates"] > config["candidate_budget"]:
        raise ValueError("Hybrid candidate budget exceeded")
    return config


def load_ontology_config(root: Path) -> dict:
    config = json.loads((root / "configs/ontology.json").read_text(encoding="utf-8"))
    keys = ("max_expansion_terms", "expansion_search_depth", "term_candidate_slots", "relation_candidate_slots")
    if any(type(config.get(key)) is not int or config[key] <= 0 for key in keys):
        raise ValueError("Invalid ontology candidate configuration")
    if config["max_expansion_terms"] > 3 or config.get("max_relation_hops") != 1 or config.get("relation_direction") != "outgoing":
        raise ValueError("Ontology expansion or path limit exceeded")
    if config.get("relation_evidence_gate") != "evidence_verified" or config.get("formal_review_gate") != "human_approved":
        raise ValueError("Unsupported ontology evidence gates")
    return config


def manifest(root: Path, config: dict, sources: dict, chunks: list[dict], method: str, vector: VectorIndex | None = None) -> dict:
    paths = [root / name for name in ("configs/bm25.json", "data/sources/registry.jsonl", "data/processed/chunks.jsonl")]
    paths += sorted((root / "src/nurbs_knowledge").rglob("*.py"))
    paths += sorted((root / "scripts").glob("*.py"))
    selection = root / "configs/occt_excerpt_selection.json"
    if selection.exists():
        paths.append(selection)
    question_path = root / "data/evaluation/dev_questions.jsonl"
    if question_path.exists():
        paths.append(question_path)
    if method != "K":
        paths.extend((root / "configs/vector.json", root / "references/literature/verification/e5_model_manifest.json"))
        if method.startswith("H"):
            paths.append(root / "configs/hybrid.json")
    if "+" in method:
        paths.extend((root / "configs/ontology.json", root / "data/ontology/seed.json"))
    dependencies = "Python standard library only" if method == "K" else "onnxruntime==1.23.2; tokenizers==0.22.1; huggingface_hub==0.35.3; see requirements-vector.txt"
    return {"created_at": datetime.now(timezone.utc).isoformat(), "stage": "development_demo",
            "python": sys.version, "executable": sys.executable, "platform": platform.platform(),
            "processor": platform.processor(), "dependencies": dependencies,
            "method": method, "config": config, "source_count": len(sources), "chunk_count": len(chunks),
            "file_sha256": {path.relative_to(root).as_posix(): sha256_file(path) for path in paths},
            "source_content_sha256": {key: value.get("content_sha256") for key, value in sources.items()},
            "vector_cache_sha256": sha256_file(vector.cache_path) if vector is not None and vector.cache_path.exists() else None,
            "random_seed": None, "randomness": "none; deterministic ranking",
            "api_cost_cny": 0, "limitation": "Development queries, no human relevance labels or test metrics"}


def retrieve(index: BM25, sources: dict, query: str, top_k: int, method: str = "K",
             vector: VectorIndex | None = None, hybrid_config: dict | None = None,
             ontology: Ontology | None = None) -> dict:
    start = time.perf_counter()
    trace = {}
    if method == "K":
        results = index.search(query, top_k)
    elif method == "V":
        if vector is None:
            raise ValueError("Vector index not loaded")
        results = vector.search(query, top_k)
    elif method == "H":
        if vector is None or hybrid_config is None:
            raise ValueError("Hybrid components not loaded")
        lexical = index.search(query, hybrid_config["lexical_candidates"])
        semantic = vector.search(query, hybrid_config["vector_candidates"])
        results = rrf_fuse(lexical, semantic, hybrid_config["rrf_k"], top_k)
    elif method in {"H+T", "H+R", "H+T+R"}:
        if vector is None or hybrid_config is None or ontology is None:
            raise ValueError("Enhanced retrieval components not loaded")
        results, trace = enhanced_search(index, vector, ontology, query, top_k, method, hybrid_config)
    else:
        raise ValueError(f"Unsupported method: {method}")
    elapsed = time.perf_counter() - start
    for item in results:
        source = sources[item["source_id"]]
        item.update(source_title=source["title"], source_url=source["canonical_url"])
    return {"query": query, "method": method, "top_k": top_k, "trace": trace, "results": results,
            "status": "matched" if results else "no_match", "search_seconds": elapsed,
            "timing_scope": "query encoding and ranking; excludes corpus validation and index build"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Traceable NURBS BM25 development prototype")
    parser.add_argument("--root", type=Path, default=ROOT, help="project root, default: source checkout")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("prepare-index")
    search = commands.add_parser("search")
    search.add_argument("--query", required=True)
    search.add_argument("--top-k", type=int)
    methods = ("K", "V", "H", "H+T", "H+R", "H+T+R")
    search.add_argument("--method", choices=methods, default="K")
    search.add_argument("--output", type=Path, help="save JSON without overwriting an existing file")
    demo = commands.add_parser("demo")
    demo.add_argument("--top-k", type=int)
    demo.add_argument("--method", choices=methods, default="K")
    commands.add_parser("freeze", help="freeze only after human source, ontology and test-question reviews")
    formal = commands.add_parser("eval-run", help="run six methods on approved, frozen English questions")
    formal.add_argument("--freeze", type=Path, required=True)
    pool = commands.add_parser("make-pool", help="blind and shuffle the six-method top-10 pool")
    pool.add_argument("--run-dir", type=Path, required=True)
    pool.add_argument("--independent-evidence", type=Path, required=True)
    pool.add_argument("--seed", type=int, default=20261203)
    score = commands.add_parser("score", help="compute formal metrics from complete human labels")
    score.add_argument("--run-dir", type=Path, required=True)
    score.add_argument("--labels", type=Path, required=True)
    translate = commands.add_parser("translate", help="translate one Russian query with the pinned local model")
    translate.add_argument("--query", required=True)
    translate.add_argument("--output", type=Path)
    explore = commands.add_parser("translate-pairs", help="compare direct, translated and paired English H retrieval")
    explore.add_argument("--freeze", type=Path, required=True)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        started = time.perf_counter()
        sources, chunks, errors = validate_corpus(root)
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        if args.command == "validate":
            ontology_path = root / "data/ontology/seed.json"
            ontology = None
            if ontology_path.exists() and json.loads(ontology_path.read_text(encoding="utf-8")).get("schema_version") == "1.0":
                ontology = Ontology(ontology_path, chunks, sources)
            print(json.dumps({"status": "valid", "sources": len(sources), "chunks": len(chunks)}, indent=2))
            return 0
        if args.command == "make-pool":
            print(make_blinded_pool(root, args.run_dir.resolve(), args.independent_evidence.resolve(), args.seed))
            return 0
        if args.command == "score":
            print(score_run(args.run_dir.resolve(), args.labels.resolve()))
            return 0
        if args.command == "translate":
            result = RussianEnglishTranslator(root).translate(args.query)
            if args.output:
                write_json(args.output, result)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "translate-pairs":
            verify_freeze(root, args.freeze.resolve())
            translator = RussianEnglishTranslator(root)
            vector = VectorIndex(root, chunks, load_vector_config(root))
            config = load_config(root)
            hybrid_config = load_hybrid_config(root)
            index = BM25(chunks, config["k1"], config["b"])
            print(run_translation_exploration(root, args.freeze.resolve(), translator, retrieve,
                                              index, vector, sources, hybrid_config))
            return 0
        if args.command in {"freeze", "eval-run"}:
            ontology = Ontology(root / "data/ontology/seed.json", chunks, sources)
            vector = VectorIndex(root, chunks, load_vector_config(root))
            if args.command == "freeze":
                print(create_freeze(root, sources, ontology, vector))
                return 0
            verify_freeze(root, args.freeze.resolve())
            questions = approved_test_questions(root, sources)
            config = load_config(root)
            hybrid_config = load_hybrid_config(root)
            hybrid_config.update(load_ontology_config(root))
            index = BM25(chunks, config["k1"], config["b"])
            print(run_evaluation(root, args.freeze.resolve(), questions, retrieve, index, vector,
                                 ontology, sources, hybrid_config))
            return 0
        config = load_config(root)
        method = "V" if args.command == "prepare-index" else args.method
        vector = None
        hybrid_config = None
        ontology = None
        if method != "K":
            vector = VectorIndex(root, chunks, load_vector_config(root))
        if method.startswith("H"):
            hybrid_config = load_hybrid_config(root)
        if "+" in method:
            ontology = Ontology(root / "data/ontology/seed.json", chunks, sources)
            hybrid_config.update(load_ontology_config(root))
            if hybrid_config["term_candidate_slots"] + hybrid_config["relation_candidate_slots"] >= hybrid_config["candidate_budget"]:
                raise ValueError("No budget left for original hybrid candidates")
        if args.command == "prepare-index":
            print(vector.prepare())
            return 0
        top_k = args.top_k if args.top_k is not None else config["default_top_k"]
        if top_k <= 0:
            raise ValueError("top_k must be positive")
        index = BM25(chunks, config["k1"], config["b"])
        setup_seconds = time.perf_counter() - started
        metadata = manifest(root, config, sources, chunks, method, vector)
        if method != "K":
            metadata["vector_config"] = vector.config
        if hybrid_config is not None:
            metadata["hybrid_config"] = hybrid_config
        metadata.update(setup_seconds=setup_seconds, effective_top_k=top_k)
        if args.command == "search":
            result = retrieve(index, sources, args.query, top_k, method, vector, hybrid_config, ontology)
            result["manifest"] = metadata
            if args.output:
                write_json(args.output, result)
            print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
            return 0
        questions, errors = validate_questions(root / "data/evaluation/dev_questions.jsonl")
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        records = [{"query_id": q["query_id"], "family_id": q["family_id"], "category": q["category"],
                    "language": q["language"], **retrieve(index, sources, q["question"], top_k, method, vector, hybrid_config, ontology)} for q in questions]
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"_{method.lower()}_" + uuid.uuid4().hex[:8]
        directory = root / "reports/demos" / run_id
        directory.mkdir(parents=True, exist_ok=False)
        metadata.update(run_id=run_id, query_count=len(records),
                        question_languages=sorted({q["language"] for q in questions}))
        write_json(directory / "manifest.json", metadata)
        with (directory / "retrieval.jsonl").open("x", encoding="utf-8") as output:
            for record in records:
                output.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
        write_json(directory / "summary.json", {
            "query_count": len(records), "queries_with_results": sum(bool(r["results"]) for r in records),
            "note": "Results are NOT relevance judgments or evaluation metrics."})
        print(directory)
        return 0
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
