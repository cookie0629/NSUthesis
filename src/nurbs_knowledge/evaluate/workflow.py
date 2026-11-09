"""Frozen, human-gated retrieval evaluation and blinded pooling."""
from __future__ import annotations

import csv
import json
import math
import platform
import random
import statistics
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from nurbs_knowledge.common import read_jsonl, sha256_file, write_json
from nurbs_knowledge.ingest.validation import validate_questions

METHODS = ("K", "V", "H", "H+T", "H+R", "H+T+R")
CATEGORIES = {"definition_api", "representation", "fitting", "boundary_continuity", "tolerance_validity"}


def human_approved(row: dict, status_field: str = "review_status") -> bool:
    if row.get(status_field) != "human_approved" or not isinstance(row.get("human_reviewer"), str) or not row["human_reviewer"].strip():
        return False
    try:
        return datetime.fromisoformat(row["human_reviewed_at"]).tzinfo is not None
    except (KeyError, TypeError, ValueError):
        return False


def snapshot_paths(root: Path) -> list[Path]:
    paths = list((root / "src/nurbs_knowledge").rglob("*.py"))
    paths += list((root / "scripts").glob("*.py"))
    paths += list((root / "tests").glob("*.py"))
    paths += list((root / "configs").glob("*.json"))
    paths += [root / value for value in (
        "data/sources/registry.jsonl", "data/processed/chunks.jsonl", "data/ontology/seed.json",
        "data/evaluation/dev_questions.jsonl", "data/evaluation/test_questions_draft.jsonl",
        "data/evaluation/ru_en_pairs_draft.jsonl", "data/evaluation/independent_evidence.jsonl",
        "references/literature/verification/e5_model_manifest.json", "requirements-vector.txt",
        "references/literature/verification/translation_model_manifest.json",
        "references/review/2026-10-30_approval_record.json", "requirements-translation.txt")]
    return sorted(set(paths))


def approved_test_questions(root: Path, sources: dict) -> list[dict]:
    path = root / "data/evaluation/test_questions_draft.jsonl"
    rows, errors = validate_questions(path)
    dev, dev_errors = validate_questions(root / "data/evaluation/dev_questions.jsonl")
    errors.extend(dev_errors)
    if len(rows) != 30:
        errors.append(f"{path}: expected 30 test questions, found {len(rows)}")
    for category in CATEGORIES:
        if sum(row["category"] == category for row in rows) != 6:
            errors.append(f"{path}: category {category} must contain six questions")
    families = [row["family_id"] for row in rows]
    if len(set(families)) != len(families) or set(families) & {row["family_id"] for row in dev}:
        errors.append(f"{path}: duplicate or development-overlapping family")
    for row in rows:
        if row["language"] != "en" or not human_approved(row):
            errors.append(f"{path}:{row['query_id']}: English question requires human approval")
        if row.get("independent_evidence_source_id") not in sources:
            errors.append(f"{path}:{row['query_id']}: unknown independent evidence source")
    if errors:
        raise ValueError("\n".join(errors))
    return rows


def create_freeze(root: Path, sources: dict, ontology, vector) -> Path:
    for source_id, row in sources.items():
        if not human_approved(row, "human_review_status"):
            raise ValueError(f"Formal freeze requires human-reviewed source: {source_id}")
    ontology.require_human_review()
    questions = approved_test_questions(root, sources)
    pair_path = root / "data/evaluation/ru_en_pairs_draft.jsonl"
    pair_rows, pair_errors = read_jsonl(pair_path)
    pairs = [row for _, row in pair_rows]
    if pair_errors or len(pairs) != 10 or len({row.get("test_query_id") for row in pairs}) != 10 or any(
            not human_approved(row) for row in pairs):
        raise ValueError("Formal freeze requires ten approved Russian-English paired questions")
    test_ids = {row["query_id"] for row in questions}
    if any(row.get("test_query_id") not in test_ids for row in pairs):
        raise ValueError("Russian pair references an unknown test question")
    if vector.matrix is None or not vector.cache_path.is_file():
        raise ValueError("Vector cache must be prepared before formal freeze")
    paths = snapshot_paths(root)
    if any(not path.is_file() for path in paths):
        raise ValueError("Snapshot contains missing files")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    directory = root / "experiments/protocols" / f"freeze_{stamp}_{uuid.uuid4().hex[:8]}"
    directory.mkdir(parents=True, exist_ok=False)
    data = {"created_at": datetime.now(timezone.utc).isoformat(), "status": "frozen_for_formal_evaluation",
            "question_count": len(questions), "methods": METHODS, "python": sys.version,
            "platform": platform.platform(), "model_revision": "614241f622f53c4eeff9890bdc4f31cfecc418b3",
            "vector_cache_path": vector.cache_path.relative_to(root).as_posix(),
            "vector_cache_sha256": sha256_file(vector.cache_path),
            "file_sha256": {path.relative_to(root).as_posix(): sha256_file(path) for path in paths}}
    write_json(directory / "freeze.json", data)
    return directory / "freeze.json"


def verify_freeze(root: Path, freeze_path: Path) -> dict:
    freeze_path = freeze_path.resolve()
    if not freeze_path.is_relative_to((root / "experiments/protocols").resolve()):
        raise ValueError("Freeze file must be in project experiments/protocols")
    data = json.loads(freeze_path.read_text(encoding="utf-8"))
    expected = data.get("file_sha256")
    current = {path.relative_to(root).as_posix(): sha256_file(path) for path in snapshot_paths(root)}
    if data.get("status") != "frozen_for_formal_evaluation" or expected != current:
        raise ValueError("Code, corpus, ontology, questions or configuration changed since freeze")
    cache = root / data["vector_cache_path"]
    if not cache.is_file() or sha256_file(cache) != data["vector_cache_sha256"]:
        raise ValueError("Vector cache changed since freeze")
    return data


def run_evaluation(root: Path, freeze_path: Path, questions: list[dict], retrieve_fn,
                   index, vector, ontology, sources: dict, hybrid_config: dict,
                   top_k: int = 10, repetitions: int = 3) -> Path:
    freeze = verify_freeze(root, freeze_path)
    if top_k != 10 or repetitions != 3:
        raise ValueError("Formal protocol requires top_k=10 and three timed repetitions")
    if len(questions) != 30 or any(not human_approved(q) for q in questions):
        raise ValueError("Formal questions are not fully approved")
    # Query encoding and corpus cache are warmed under the same policy for all
    # methods. Ranking and score stability are checked on every repetition.
    for method in METHODS:
        retrieve_fn(index, sources, questions[0]["question"], top_k, method, vector, hybrid_config, ontology)
    records = []
    for q in questions:
        for method in METHODS:
            repeats = [retrieve_fn(index, sources, q["question"], top_k, method, vector, hybrid_config, ontology)
                       for _ in range(repetitions)]
            signature = [(row["chunk_id"], row["score"]) for row in repeats[0]["results"]]
            if any([(row["chunk_id"], row["score"]) for row in repeat["results"]] != signature for repeat in repeats[1:]):
                raise RuntimeError(f"Nondeterministic ranking: {q['query_id']} {method}")
            record = {"query_id": q["query_id"], "family_id": q["family_id"], "category": q["category"],
                      "evidence_need": q["evidence_need"], **repeats[0],
                      "search_seconds_repetitions": [r["search_seconds"] for r in repeats],
                      "search_seconds_median": statistics.median(r["search_seconds"] for r in repeats)}
            records.append(record)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    directory = root / "experiments/runs" / f"formal_{stamp}_{uuid.uuid4().hex[:8]}"
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "manifest.json", {"created_at": datetime.now(timezone.utc).isoformat(),
              "freeze_file": freeze_path.relative_to(root).as_posix(), "freeze_sha256": sha256_file(freeze_path),
              "freeze": freeze, "methods": METHODS, "query_count": len(questions), "top_k": top_k,
              "timing_repetitions": repetitions, "timing_note": "Median warm-cache retrieval time including query encoding; excludes index construction",
              "human_labels_status": "not_collected", "formal_metrics_status": "not_computed"})
    with (directory / "retrieval.jsonl").open("x", encoding="utf-8") as output:
        for row in records:
            output.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    return directory


def _read_rows(path: Path) -> list[dict]:
    rows, errors = read_jsonl(path)
    if errors:
        raise ValueError("\n".join(errors))
    return [row for _, row in rows]


def make_blinded_pool(root: Path, run_dir: Path, independent_path: Path, seed: int) -> Path:
    run_dir = run_dir.resolve()
    if not run_dir.is_relative_to((root / "experiments/runs").resolve()):
        raise ValueError("Formal run must be inside project experiments/runs")
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("human_labels_status") != "not_collected":
        raise ValueError("Unexpected run manifest")
    freeze_file = root / manifest["freeze_file"]
    if sha256_file(freeze_file) != manifest["freeze_sha256"]:
        raise ValueError("Freeze manifest changed")
    verify_freeze(root, freeze_file)
    records = _read_rows(run_dir / "retrieval.jsonl")
    questions = {row["query_id"]: row for row in _read_rows(root / "data/evaluation/test_questions_draft.jsonl")}
    observed = [(row.get("query_id"), row.get("method")) for row in records]
    expected = {(qid, method) for qid in questions for method in METHODS}
    if len(observed) != len(set(observed)) or set(observed) != expected:
        raise ValueError("Incomplete six-method retrieval run")
    chunks = {row["chunk_id"]: row for row in _read_rows(root / "data/processed/chunks.jsonl")}
    sources = {row["source_id"]: row for row in _read_rows(root / "data/sources/registry.jsonl")}
    independent = _read_rows(independent_path)
    by_query: dict[str, set[str]] = {qid: set() for qid in questions}
    for row in records:
        if row.get("method") not in METHODS or row.get("query_id") not in by_query:
            raise ValueError("Unexpected run record")
        by_query[row["query_id"]].update(item["chunk_id"] for item in row["results"][:10])
    searched = set()
    found_count = 0
    for row in independent:
        qid, cid = row.get("query_id"), row.get("chunk_id")
        if qid not in by_query or not row.get("finder"):
            raise ValueError(f"Invalid independent evidence record: {row}")
        try:
            if datetime.fromisoformat(row["found_at"]).tzinfo is None:
                raise ValueError("found_at requires timezone")
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid independent search date: {row}") from exc
        if row.get("search_status") == "found" and cid in chunks:
            by_query[qid].add(cid)
            found_count += 1
        elif row.get("search_status") == "none_found" and cid is None and row.get("reason"):
            pass
        else:
            raise ValueError(f"Invalid independent evidence status or chunk: {row}")
        searched.add(qid)
    if searched != set(questions):
        raise ValueError("Independent search must be recorded for every formal question")
    rng = random.Random(seed)
    pool = []
    for qid in sorted(by_query):
        ids = sorted(by_query[qid])
        rng.shuffle(ids)
        for order, cid in enumerate(ids, 1):
            chunk = chunks[cid]
            pool.append({"query_id": qid, "blind_order": order,
                         "question": questions[qid]["question"], "evidence_need": questions[qid]["evidence_need"],
                         "chunk_id": cid, "text": chunk["text"], "locator": chunk["locator"],
                         "source_title": sources[chunk["source_id"]]["title"]})
    with (run_dir / "blinded_pool.jsonl").open("x", encoding="utf-8") as output:
        for row in pool:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (run_dir / "judgments_template.jsonl").open("x", encoding="utf-8") as output:
        for row in pool:
            output.write(json.dumps({"query_id": row["query_id"], "chunk_id": row["chunk_id"],
                                     "grade": None, "rationale": "", "annotator": "", "reviewed_at": ""},
                                    ensure_ascii=False) + "\n")
    write_json(run_dir / "pool_manifest.json", {"created_at": datetime.now(timezone.utc).isoformat(),
               "run_retrieval_sha256": sha256_file(run_dir / "retrieval.jsonl"),
               "independent_evidence_sha256": sha256_file(independent_path),
               "pool_sha256": sha256_file(run_dir / "blinded_pool.jsonl"),
               "seed": seed, "pool_items": len(pool), "independent_evidence_items": found_count,
               "note": "System sources hidden in blinded_pool; no labels inferred from retrieval."})
    return run_dir / "blinded_pool.jsonl"
