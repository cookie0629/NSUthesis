"""Recompute retrieval metrics from complete pools with recorded provenance."""
from __future__ import annotations

import csv
import json
import math
import shutil
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path

from nurbs_knowledge.common import read_jsonl, sha256_file, write_json
from nurbs_knowledge.evaluate.workflow import METHODS
from nurbs_knowledge.evaluate import figures as figure_module
from nurbs_knowledge.evaluate.figures import render_figures

QUALITY_METRICS = ("ndcg_at_10", "mrr_at_10", "success_at_5", "pool_recall_at_10")
NAMES = (*QUALITY_METRICS, "search_seconds_median")


def _rows(path: Path) -> list[dict]:
    rows, errors = read_jsonl(path)
    if errors:
        raise ValueError("\n".join(errors))
    return [row for _, row in rows]


def _dcg(grades: list[int]) -> float:
    return sum((2 ** grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(grades[:10], 1))


def _query_metrics(retrieved: list[str], grades: dict[str, int], pool_ids: set[str]) -> dict:
    relevant = {cid for cid in pool_ids if grades[cid] >= 1}
    if not relevant:
        return {"status": "no_known_relevant_evidence"}
    ranked_grades = [grades[cid] for cid in retrieved[:10]]
    ideal = _dcg(sorted((grades[cid] for cid in pool_ids), reverse=True))
    first_direct = next((rank for rank, grade in enumerate(ranked_grades, 1) if grade == 2), None)
    return {"status": "included", "ndcg_at_10": _dcg(ranked_grades) / ideal if ideal else 0.0,
            "mrr_at_10": 1 / first_direct if first_direct else 0.0,
            "success_at_5": int(any(grade == 2 for grade in ranked_grades[:5])),
            "pool_recall_at_10": len(set(retrieved[:10]) & relevant) / len(relevant)}


def _summarize(rows: list[dict]) -> dict:
    included = [row for row in rows if row["status"] == "included"]
    return {"included_query_count": len(included), "no_known_relevant_count": len(rows) - len(included),
            **{name: statistics.mean(row[name] for row in included) if included else None
               for name in QUALITY_METRICS},
            "search_seconds_median": statistics.median(row["search_seconds_median"] for row in rows) if rows else None}


def score_run(run_dir: Path, label_path: Path, output_dir: Path | None = None) -> Path:
    directory = output_dir if output_dir is not None else run_dir / "scoring"
    if directory.exists():
        raise FileExistsError(f"Scoring output already exists: {directory}")
    pool_manifest = json.loads((run_dir / "pool_manifest.json").read_text(encoding="utf-8"))
    if sha256_file(run_dir / "blinded_pool.jsonl") != pool_manifest["pool_sha256"] or sha256_file(run_dir / "retrieval.jsonl") != pool_manifest["run_retrieval_sha256"]:
        raise ValueError("Pool or retrieval changed after pooling")
    pool = _rows(run_dir / "blinded_pool.jsonl")
    labels = _rows(label_path)
    pool_keys = {(row["query_id"], row["chunk_id"]) for row in pool}
    if len(pool_keys) != len(pool):
        raise ValueError("Duplicate blinded pool item")
    label_keys = [(row.get("query_id"), row.get("chunk_id")) for row in labels]
    if any(not isinstance(qid, str) or not isinstance(cid, str) for qid, cid in label_keys):
        raise ValueError("Label query_id and chunk_id must be strings")
    if len(set(label_keys)) != len(label_keys) or set(label_keys) != pool_keys:
        raise ValueError("Labels must cover every blinded pool item exactly once")
    grades = {}
    for row in labels:
        if type(row.get("grade")) is not int or row["grade"] not in {0, 1, 2}:
            raise ValueError(f"Unreviewed or invalid grade: {row.get('query_id')} {row.get('chunk_id')}")
        if not all(isinstance(row.get(key), str) and row[key].strip() for key in ("rationale", "annotator", "reviewed_at")):
            raise ValueError(f"Missing label provenance: {row['query_id']} {row['chunk_id']}")
        if "author" in row and (not isinstance(row["author"], str) or not row["author"].strip()):
            raise ValueError(f"Invalid author: {row['query_id']} {row['chunk_id']}")
        if datetime.fromisoformat(row["reviewed_at"]).utcoffset() is None:
            raise ValueError("reviewed_at requires timezone")
        grades[(row["query_id"], row["chunk_id"])] = row["grade"]
    pool_by_query: dict[str, set[str]] = {}
    for qid, cid in pool_keys:
        pool_by_query.setdefault(qid, set()).add(cid)
    retrieval = _rows(run_dir / "retrieval.jsonl")
    expected = {(qid, method) for qid in pool_by_query for method in METHODS}
    observed = [(row.get("query_id"), row.get("method")) for row in retrieval]
    if len(set(observed)) != len(observed) or set(observed) != expected:
        raise ValueError("Incomplete six-method retrieval run")
    per_query = []
    for row in retrieval:
        qid = row["query_id"]
        ids = [item["chunk_id"] for item in row["results"][:10]]
        if len(set(ids)) != len(ids) or any(cid not in pool_by_query[qid] for cid in ids):
            raise ValueError(f"Unlabeled or repeated result: {qid} {row['method']}")
        qgrades = {cid: grades[(qid, cid)] for cid in pool_by_query[qid]}
        per_query.append({"query_id": qid, "family_id": row["family_id"], "category": row["category"],
                          "method": row["method"], "search_seconds_median": row["search_seconds_median"],
                          **_query_metrics(ids, qgrades, pool_by_query[qid])})
    per_query.sort(key=lambda row: (row["query_id"], METHODS.index(row["method"])))
    macro = {method: _summarize([row for row in per_query if row["method"] == method]) for method in METHODS}
    categories = sorted({row["category"] for row in per_query})
    by_category = {category: {method: _summarize([row for row in per_query
                    if row["category"] == category and row["method"] == method]) for method in METHODS}
                   for category in categories}
    by_key = {(row["query_id"], row["method"]): row for row in per_query}
    paired = []
    for qid in sorted(pool_by_query):
        base = by_key[(qid, "H")]
        enhanced = by_key[(qid, "H+T+R")]
        if base["status"] == "included":
            paired.append({"query_id": qid, "family_id": base["family_id"], "category": base["category"],
                           **{name + "_difference": enhanced[name] - base[name] for name in NAMES}})
    changes = [row["ndcg_at_10_difference"] for row in paired]
    tolerance = 1e-12
    manifest_path = run_dir / "manifest.json"
    output = {"status": "label_coverage_complete", "label_sha256": sha256_file(label_path),
              "pool_sha256": pool_manifest["pool_sha256"], "retrieval_sha256": pool_manifest["run_retrieval_sha256"],
              "run_manifest_sha256": sha256_file(manifest_path) if manifest_path.is_file() else None,
              "scoring_code_sha256": {"metrics.py": sha256_file(Path(__file__)),
                                      "figures.py": sha256_file(Path(figure_module.__file__))},
              "label_count": len(labels), "question_count": len(pool_by_query),
              "annotator_counts": dict(sorted(Counter(row["annotator"] for row in labels).items())),
              "grade_counts": {str(grade): sum(value == grade for value in grades.values()) for grade in range(3)},
              "no_known_relevant_queries": [qid for qid in sorted(pool_by_query)
                                            if by_key[(qid, "H")]["status"] != "included"],
              "metrics_definition": {"ndcg_at_10": "gain=2^grade-1; ideal from labeled pool",
                                     "mrr_at_10": "first grade=2", "success_at_5": "any grade=2 in first five",
                                     "pool_recall_at_10": "grade>=1 within labeled pool",
                                     "search_seconds_median": "median across all questions of the saved per-query medians"},
              "macro": macro, "by_category": by_category, "paired_htr_minus_h": paired,
              "paired_ndcg_summary": {"improved": sum(d > tolerance for d in changes),
                                      "declined": sum(d < -tolerance for d in changes),
                                      "tied": sum(abs(d) <= tolerance for d in changes),
                                      "mean_difference": statistics.mean(changes) if changes else None},
              "per_query": per_query}
    directory.mkdir(parents=True, exist_ok=False)
    target = directory / "metrics.json"
    try:
        write_json(target, output)
        with (directory / "per_query_metrics.csv").open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["query_id", "family_id", "category", "method", "status", *NAMES])
            writer.writeheader()
            for row in per_query:
                writer.writerow({key: row.get(key) for key in writer.fieldnames})
        figures = render_figures(output, directory / "figures")
        write_json(directory / "figures/manifest.json", {"metrics_sha256": sha256_file(target),
                   "label_sha256": output["label_sha256"],
                   "figure_sha256": {path.name: sha256_file(path) for path in figures},
                   "generator": "nurbs_knowledge.evaluate.figures.render_figures"})
    except (OSError, ValueError):
        shutil.rmtree(directory)
        raise
    return target
