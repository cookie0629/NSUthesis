"""One retrieval interface for the six experimental methods."""
from __future__ import annotations

import time

from nurbs_knowledge.common import tokenize
from nurbs_knowledge.retrieve.advanced import enhanced_search
from nurbs_knowledge.retrieve.hybrid import rrf_fuse


class Retriever:
    """Run a configured method and return a source-attributed search record."""

    def __init__(self, index, sources: dict, vector=None, hybrid_config: dict | None = None,
                 ontology=None):
        self.index = index
        self.sources = sources
        self.vector = vector
        self.hybrid_config = hybrid_config
        self.ontology = ontology

    def search(self, query: str, top_k: int, method: str = "K") -> dict:
        start = time.perf_counter()
        if not any(term.strip("_") for term in tokenize(query)):
            raise ValueError("query must contain at least one word or API identifier")
        trace = {}
        if method == "K":
            results = self.index.search(query, top_k)
        elif method == "V":
            if self.vector is None:
                raise ValueError("Vector index not loaded")
            results = self.vector.search(query, top_k)
        elif method == "H":
            if self.vector is None or self.hybrid_config is None:
                raise ValueError("Hybrid components not loaded")
            lexical = self.index.search(query, self.hybrid_config["lexical_candidates"])
            semantic = self.vector.search(query, self.hybrid_config["vector_candidates"])
            results = rrf_fuse(lexical, semantic, self.hybrid_config["rrf_k"], top_k)
        elif method in {"H+T", "H+R", "H+T+R"}:
            if self.vector is None or self.hybrid_config is None or self.ontology is None:
                raise ValueError("Enhanced retrieval components not loaded")
            results, trace = enhanced_search(self.index, self.vector, self.ontology, query,
                                             top_k, method, self.hybrid_config)
        else:
            raise ValueError(f"Unsupported method: {method}")
        elapsed = time.perf_counter() - start
        for item in results:
            source = self.sources[item["source_id"]]
            item.update(source_title=source["title"], source_url=source["canonical_url"])
        return {"query": query, "method": method, "top_k": top_k, "trace": trace, "results": results,
                "status": "matched" if results else "no_match", "search_seconds": elapsed,
                "timing_scope": "query encoding and ranking; excludes corpus validation and index build"}
