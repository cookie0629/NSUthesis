"""Recompute retrieval metrics only from complete, human-reviewed pools."""
from __future__ import annotations

import csv
import json
import math
import statistics
from datetime import datetime
from pathlib import Path

from nurbs_knowledge.common import read_jsonl, sha256_file, write_json
from nurbs_knowledge.evaluate.workflow import METHODS
from nurbs_knowledge.evaluate.figures import render_figures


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


def score_run(run_dir: Path, label_path: Path) -> Path:
    pool_manifest = json.loads((run_dir / "pool_manifest.json").read_text(encoding="utf-8"))
    if sha256_file(run_dir / "blinded_pool.jsonl") != pool_manifest["pool_sha256"] or sha256_file(run_dir / "retrieval.jsonl") != pool_manifest["run_retrieval_sha256"]:
        raise ValueError("Pool or retrieval changed after pooling")
    pool = _rows(run_dir / "blinded_pool.jsonl")
    labels = _rows(label_path)
    pool_keys = {(row["query_id"], row["chunk_id"]) for row in pool}
    if len(pool_keys) != len(pool):
        raise ValueError("Duplicate blinded pool item")
    label_keys = [(row.get("query_id"), row.get("chunk_id")) for row in labels]
    if len(set(label_keys)) != len(label_keys) or set(label_keys) != pool_keys:
        raise ValueError("Labels must cover every blinded pool item exactly once")
    grades = {}
    for row in labels:
        if type(row.get("grade")) is not int or row["grade"] not in {0, 1, 2}:
            raise ValueError(f"Unreviewed or invalid grade: {row.get('query_id')} {row.get('chunk_id')}")
        if not all(isinstance(row.get(key), str) and row[key].strip() for key in ("rationale", "annotator", "reviewed_at")):
            raise ValueError(f"Missing human label provenance: {row['query_id']} {row['chunk_id']}")
        if datetime.fromisoformat(row["reviewed_at"]).tzinfo is None:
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
    names = ("ndcg_at_10", "mrr_at_10", "success_at_5", "pool_recall_at_10", "search_seconds_median")
    macro = {}
    for method in METHODS:
        included = [row for row in per_query if row["method"] == method and row["status"] == "included"]
        macro[method] = {"included_query_count": len(included),
                         "no_known_relevant_count": len(pool_by_query) - len(included),
                         **{name: statistics.mean(row[name] for row in included) if included else None for name in names}}
    by_key = {(row["query_id"], row["method"]): row for row in per_query}
    paired = []
    for qid in sorted(pool_by_query):
        base = by_key[(qid, "H")]
        enhanced = by_key[(qid, "H+T+R")]
        if base["status"] == "included":
            paired.append({"query_id": qid, "family_id": base["family_id"], "category": base["category"],
                           **{name + "_difference": enhanced[name] - base[name] for name in names}})
    output = {"status": "human_labels_complete", "label_sha256": sha256_file(label_path),
              "pool_sha256": pool_manifest["pool_sha256"], "retrieval_sha256": pool_manifest["run_retrieval_sha256"],
              "annotators": sorted({row["annotator"] for row in labels}),
              "metrics_definition": {"ndcg_at_10": "gain=2^grade-1; ideal from labeled pool",
                                     "mrr_at_10": "first grade=2", "success_at_5": "any grade=2 in first five",
                                     "pool_recall_at_10": "grade>=1 within labeled pool"},
              "macro": macro, "paired_htr_minus_h": paired, "per_query": per_query}
    target = run_dir / "metrics.json"
    write_json(target, output)
    with (run_dir / "per_query_metrics.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["query_id", "family_id", "category", "method", "status", *names])
        writer.writeheader()
        for row in per_query:
            writer.writerow({key: row.get(key) for key in writer.fieldnames})
    figures = render_figures(output, run_dir / "figures")
    write_json(run_dir / "figures/manifest.json", {"metrics_sha256": sha256_file(target),
               "label_sha256": sha256_file(label_path),
               "figure_sha256": {path.name: sha256_file(path) for path in figures},
               "generator": "nurbs_knowledge.evaluate.figures.render_figures"})
    return target
