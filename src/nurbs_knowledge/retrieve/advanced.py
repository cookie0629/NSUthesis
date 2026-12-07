"""Candidate-budgeted terminology and one-hop relation additions to H."""
from __future__ import annotations

from nurbs_knowledge.retrieve.hybrid import rrf_fuse


def enhanced_search(index, vector, ontology, query: str, top_k: int, method: str, config: dict):
    if method not in {"H+T", "H+R", "H+T+R"}:
        raise ValueError(f"Unsupported enhanced method: {method}")
    budget = config["candidate_budget"]
    if top_k > budget:
        raise ValueError(f"top_k cannot exceed candidate budget {budget}")
    k = config["rrf_k"]
    base = rrf_fuse(index.search(query, config["lexical_candidates"]),
                    vector.search(query, config["vector_candidates"]), k, budget)
    base_by_id = {row["chunk_id"]: row for row in base}
    linked, expansions, relation_paths = [], [], []
    term_scores: dict[str, float] = {}
    term_rows: dict[str, dict] = {}
    if "T" in method:
        linked, expansions = ontology.expansions(query, config["max_expansion_terms"])
        for expansion in expansions:
            expanded_query = query + " " + expansion["term"]
            rows = rrf_fuse(index.search(expanded_query, config["expansion_search_depth"]),
                            vector.search(expanded_query, config["expansion_search_depth"]),
                            k, config["expansion_search_depth"])
            for row in rows:
                cid = row["chunk_id"]
                term_scores[cid] = term_scores.get(cid, 0.0) + 1 / (k + row["rank"])
                term_rows[cid] = {key: value for key, value in row.items()
                                  if key not in {"score", "rank", "K_rank", "K_score", "V_rank", "V_score"}}
    ranked_t = sorted(term_scores, key=lambda cid: (-term_scores[cid], cid))[:config["term_candidate_slots"]]
    relation_rows: dict[str, dict] = {}
    relation_scores: dict[str, float] = {}
    paths_by_chunk: dict[str, list[dict]] = {}
    if "R" in method:
        r_linked, relation_paths = ontology.relation_hits(query)
        if not linked:
            linked = r_linked
        for rank, path in enumerate(relation_paths, 1):
            cid = path["evidence_chunk_id"]
            relation_rows[cid] = ontology.chunks[cid].copy()
            relation_scores[cid] = relation_scores.get(cid, 0.0) + 1 / (k + rank)
            paths_by_chunk.setdefault(cid, []).append(path)
    ranked_r = sorted(relation_scores, key=lambda cid: (-relation_scores[cid], cid))[:config["relation_candidate_slots"]]
    reserved = (config["term_candidate_slots"] if "T" in method else 0) + (config["relation_candidate_slots"] if "R" in method else 0)
    selected: dict[str, dict] = {row["chunk_id"]: row for row in base[:budget - reserved]}
    for rank, cid in enumerate(ranked_t, 1):
        selected.setdefault(cid, term_rows[cid])
        selected[cid]["T_rank"] = rank
    for rank, cid in enumerate(ranked_r, 1):
        selected.setdefault(cid, relation_rows[cid])
        selected[cid]["R_rank"] = rank
    for row in base:
        if len(selected) >= budget:
            break
        selected.setdefault(row["chunk_id"], row)
    ranked = []
    for cid, row in selected.items():
        score = base_by_id.get(cid, {}).get("score", 0.0)
        score += term_scores.get(cid, 0.0)
        score += relation_scores.get(cid, 0.0)
        item = {**row, "score": score, "base_h_score": base_by_id.get(cid, {}).get("score", 0.0),
                "term_score": term_scores.get(cid, 0.0), "relation_score": relation_scores.get(cid, 0.0)}
        if cid in paths_by_chunk:
            item["relation_paths"] = paths_by_chunk[cid]
        ranked.append(item)
    ranked.sort(key=lambda row: (-row["score"], row["chunk_id"]))
    result = [{**row, "rank": rank} for rank, row in enumerate(ranked[:top_k], 1)]
    trace = {"linked_concepts": linked, "expansions": expansions, "relation_paths": relation_paths,
             "candidate_count": len(selected), "candidate_budget": budget,
             "term_candidate_count": len(ranked_t), "relation_candidate_count": len(ranked_r),
             "expansion_query_count": len(expansions)}
    return result, trace
