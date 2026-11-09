"""Evidence-gated, one-hop terminology and relation retrieval."""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path


def normalized(value: str) -> str:
    return unicodedata.normalize("NFKC", value).casefold()


def contains_term(query: str, term: str) -> bool:
    return re.search(r"(?<!\w)" + re.escape(normalized(term)) + r"(?!\w)", normalized(query)) is not None


class Ontology:
    def __init__(self, path: Path, chunks: list[dict], sources: dict[str, dict]):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("schema_version") != "1.0":
            raise ValueError(f"{path}: unsupported ontology schema")
        self.chunks = {row["chunk_id"]: row for row in chunks}
        self.concepts = {}
        self.relations = []
        self.errors = []
        for kind, rows, id_key in (("concept", data.get("concepts"), "concept_id"),
                                   ("relation", data.get("relations"), "relation_id")):
            if not isinstance(rows, list):
                self.errors.append(f"{path}: {kind}s must be a list")
                continue
            ids = set()
            for number, row in enumerate(rows, 1):
                prefix = f"{path}:{kind}:{number}"
                if not isinstance(row, dict) or not isinstance(row.get(id_key), str) or not row[id_key]:
                    self.errors.append(f"{prefix}: missing {id_key}")
                    continue
                if row[id_key] in ids:
                    self.errors.append(f"{prefix}: duplicate {id_key}")
                ids.add(row[id_key])
                if kind == "concept":
                    if not isinstance(row.get("label"), str) or not row["label"].strip() or not isinstance(row.get("aliases"), list) or any(not isinstance(x, str) or not x.strip() for x in row["aliases"]):
                        self.errors.append(f"{prefix}: invalid label/aliases")
                    self.concepts[row[id_key]] = row
                else:
                    self.relations.append(row)
                self._check_evidence(row, prefix, sources)
        for row in self.relations:
            if row.get("source_concept_id") not in self.concepts or row.get("target_concept_id") not in self.concepts:
                self.errors.append(f"{path}:relation:{row.get('relation_id')}: unknown concept")
            if not isinstance(row.get("type"), str) or not row["type"].strip():
                self.errors.append(f"{path}:relation:{row.get('relation_id')}: missing type")
        if self.errors:
            raise ValueError("\n".join(self.errors))
        # Pending relations never enter the executable index. This gate is
        # independent of whether the user has reviewed modelling decisions.
        self.usable_relations = sorted((r for r in self.relations if r["evidence_status"] == "evidence_verified"),
                                       key=lambda r: r["relation_id"])

    def _check_evidence(self, row: dict, prefix: str, sources: dict[str, dict]) -> None:
        if row.get("evidence_status") not in {"evidence_verified", "pending", "excluded"}:
            self.errors.append(f"{prefix}: invalid evidence_status")
        if row.get("review_status") not in {"pending_human_review", "human_approved", "human_rejected"}:
            self.errors.append(f"{prefix}: invalid review_status")
        evidence = row.get("evidence")
        if not isinstance(evidence, dict):
            self.errors.append(f"{prefix}: missing evidence")
            return
        chunk = self.chunks.get(evidence.get("chunk_id"))
        quote = evidence.get("quote")
        if chunk is None or not isinstance(quote, str) or not quote.strip() or quote not in chunk["text"]:
            self.errors.append(f"{prefix}: evidence quote does not match a corpus chunk")
        elif sources[chunk["source_id"]]["permission_status"] != "approved":
            self.errors.append(f"{prefix}: evidence source is not approved")

    def linked(self, query: str, limit: int = 3) -> list[dict]:
        candidates = []
        for concept in self.concepts.values():
            if concept["evidence_status"] != "evidence_verified":
                continue
            terms = [concept["label"], *concept["aliases"]]
            matches = [term for term in terms if contains_term(query, term)]
            if matches:
                match = sorted(matches, key=lambda term: (-len(term), term))[0]
                candidates.append((len(match), concept["concept_id"], match, concept))
        candidates.sort(key=lambda item: (-item[0], item[1]))
        return [{"concept_id": cid, "matched_term": match, "label": row["label"]}
                for _, cid, match, row in candidates[:limit]]

    def expansions(self, query: str, limit: int = 3) -> tuple[list[dict], list[dict]]:
        linked = self.linked(query)
        terms = []
        seen = set()
        for item in linked:
            concept = self.concepts[item["concept_id"]]
            for term in [concept["label"], *concept["aliases"]]:
                key = normalized(term)
                if key in seen or contains_term(query, term):
                    continue
                evidence_rows = sorted((row for row in self.chunks.values() if contains_term(row["text"], term)),
                                       key=lambda row: (row["chunk_id"] != concept["evidence"]["chunk_id"], row["chunk_id"]))
                if not evidence_rows:
                    continue
                seen.add(key)
                terms.append({"term": term, "concept_id": item["concept_id"],
                              "evidence_chunk_id": evidence_rows[0]["chunk_id"]})
                if len(terms) >= limit:
                    return linked, terms
        return linked, terms

    def relation_hits(self, query: str) -> tuple[list[dict], list[dict]]:
        linked = self.linked(query)
        linked_ids = {item["concept_id"] for item in linked}
        hits = []
        for relation in self.usable_relations:
            if relation["source_concept_id"] in linked_ids:
                hits.append({"relation_id": relation["relation_id"], "type": relation["type"],
                             "source_concept_id": relation["source_concept_id"],
                             "target_concept_id": relation["target_concept_id"],
                             "evidence_chunk_id": relation["evidence"]["chunk_id"],
                             "evidence_quote": relation["evidence"]["quote"]})
        return linked, hits

    def require_human_review(self) -> None:
        def reviewed(row: dict) -> bool:
            if row.get("review_status") != "human_approved" or not row.get("human_reviewer"):
                return False
            try:
                return datetime.fromisoformat(row["human_reviewed_at"]).tzinfo is not None
            except (KeyError, TypeError, ValueError):
                return False

        pending = [c["concept_id"] for c in self.concepts.values() if c["evidence_status"] == "evidence_verified" and not reviewed(c)]
        pending.extend(r["relation_id"] for r in self.usable_relations if not reviewed(r))
        if pending:
            raise ValueError(f"Formal freeze requires human-approved concepts and relations: {', '.join(pending)}")
