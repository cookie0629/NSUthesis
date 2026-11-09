"""Rank fusion for the common K/V hybrid baseline."""
from __future__ import annotations


def rrf_fuse(lexical: list[dict], vector: list[dict], k: int = 60, top_k: int = 5) -> list[dict]:
    if k <= 0 or top_k <= 0:
        raise ValueError("k and top_k must be positive")
    combined: dict[str, dict] = {}
    for method, rows in (("K", lexical), ("V", vector)):
        for row in rows:
            chunk_id = row["chunk_id"]
            item = combined.setdefault(chunk_id, {key: value for key, value in row.items() if key not in ("score", "rank")})
            item[f"{method}_rank"] = row["rank"]
            item[f"{method}_score"] = row["score"]
    for item in combined.values():
        item["score"] = sum(1 / (k + item[f"{method}_rank"]) for method in ("K", "V") if f"{method}_rank" in item)
    ranked = sorted(combined.values(), key=lambda item: (-item["score"], item["chunk_id"]))[:top_k]
    return [{**item, "rank": rank} for rank, item in enumerate(ranked, 1)]
