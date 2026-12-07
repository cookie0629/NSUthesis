import json
import tempfile
import unittest
from pathlib import Path

from nurbs_knowledge.retrieve.advanced import enhanced_search
from nurbs_knowledge.retrieve.ontology import Ontology
from nurbs_knowledge.retrieve.search import Retriever


class FakeIndex:
    def __init__(self, chunks):
        self.chunks = chunks

    def search(self, query, top_k):
        rows = self.chunks if "alias" not in query else self.chunks[::-1]
        return [{**row, "rank": rank, "score": 1.0 / rank}
                for rank, row in enumerate(rows[:top_k], 1)]


class OntologyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "ontology.json"
        self.chunks = [{"chunk_id": "a", "source_id": "s", "text": "Concept alpha has an alias."},
                       {"chunk_id": "b", "source_id": "s", "text": "Alpha needs beta repair."},
                       {"chunk_id": "c", "source_id": "s", "text": "Unrelated third source."}]
        self.sources = {"s": {"permission_status": "approved"}}
        self.data = {"schema_version": "1.0", "concepts": [
            {"concept_id": "alpha", "label": "alpha", "aliases": ["alias"],
             "evidence": {"chunk_id": "a", "quote": "Concept alpha"},
             "evidence_status": "evidence_verified", "review_status": "pending_human_review"},
            {"concept_id": "beta", "label": "beta", "aliases": [],
             "evidence": {"chunk_id": "b", "quote": "beta repair"},
             "evidence_status": "evidence_verified", "review_status": "pending_human_review"}],
            "relations": [{"relation_id": "r1", "source_concept_id": "alpha", "target_concept_id": "beta",
                           "type": "remedied_by", "evidence": {"chunk_id": "b", "quote": "Alpha needs beta repair."},
                           "evidence_status": "evidence_verified", "review_status": "pending_human_review"}]}
        self.write()

    def tearDown(self):
        self.temp.cleanup()

    def write(self):
        self.path.write_text(json.dumps(self.data), encoding="utf-8")

    def ontology(self):
        return Ontology(self.path, self.chunks, self.sources)

    def test_evidence_gate_one_hop_and_review_gate(self):
        ontology = self.ontology()
        self.assertEqual(ontology.linked("ALPHA?"), [{"concept_id": "alpha", "matched_term": "alpha", "label": "alpha"}])
        self.assertEqual(ontology.relation_hits("alpha")[1][0]["evidence_chunk_id"], "b")
        self.assertEqual(ontology.relation_hits("beta")[1], [])
        self.assertEqual(ontology.expansions("alpha")[1][0]["term"], "alias")
        with self.assertRaisesRegex(ValueError, "human-approved"):
            ontology.require_human_review()
        self.data["relations"][0]["evidence_status"] = "pending"
        self.write()
        self.assertEqual(self.ontology().relation_hits("alpha")[1], [])

    def test_invalid_evidence_or_source_blocks_index(self):
        self.data["relations"][0]["evidence"]["quote"] = "invented"
        self.write()
        with self.assertRaisesRegex(ValueError, "evidence quote"):
            self.ontology()
        self.data["relations"][0]["evidence"]["quote"] = "Alpha needs beta repair."
        self.write()
        self.sources["s"]["permission_status"] = "pending"
        with self.assertRaisesRegex(ValueError, "not approved"):
            self.ontology()

    def test_enhanced_budget_and_determinism(self):
        ontology = self.ontology()
        index = FakeIndex(self.chunks)
        config = {"candidate_budget": 3, "lexical_candidates": 3, "vector_candidates": 3,
                  "rrf_k": 60, "max_expansion_terms": 3, "expansion_search_depth": 3,
                  "term_candidate_slots": 1, "relation_candidate_slots": 1}
        first, trace = enhanced_search(index, index, ontology, "alpha", 3, "H+T+R", config)
        second, _ = enhanced_search(index, index, ontology, "alpha", 3, "H+T+R", config)
        self.assertEqual(first, second)
        self.assertLessEqual(trace["candidate_count"], 3)
        self.assertEqual(trace["relation_paths"][0]["relation_id"], "r1")
        self.assertTrue(any(row.get("relation_paths") for row in first))

    def test_retriever_exposes_all_six_methods_with_source_attribution(self):
        index = FakeIndex(self.chunks)
        sources = {"s": {"title": "Fixture", "canonical_url": "https://example.org/source"}}
        config = {"candidate_budget": 3, "lexical_candidates": 3, "vector_candidates": 3,
                  "rrf_k": 60, "max_expansion_terms": 3, "expansion_search_depth": 3,
                  "term_candidate_slots": 1, "relation_candidate_slots": 1}
        retriever = Retriever(index, sources, index, config, self.ontology())
        for method in ("K", "V", "H", "H+T", "H+R", "H+T+R"):
            with self.subTest(method=method):
                record = retriever.search("alpha", 3, method)
                self.assertEqual(record["method"], method)
                self.assertEqual(record["status"], "matched")
                self.assertEqual(record["results"][0]["source_title"], "Fixture")
                self.assertEqual(record["results"][0]["source_url"], "https://example.org/source")
                self.assertLessEqual(len(record["results"]), 3)
                self.assertEqual([row["rank"] for row in record["results"]],
                                 list(range(1, len(record["results"]) + 1)))
                self.assertEqual(bool(record["trace"]), "+" in method)

    def test_retriever_reports_missing_dependencies(self):
        retriever = Retriever(FakeIndex(self.chunks), {})
        for method, message in (("V", "Vector index"), ("H", "Hybrid components"),
                                ("H+T", "Enhanced retrieval components")):
            with self.subTest(method=method), self.assertRaisesRegex(ValueError, message):
                retriever.search("alpha", 3, method)

    def test_relation_ranks_do_not_leak_into_other_methods(self):
        index = FakeIndex(self.chunks)
        sources = {"s": {"title": "Fixture", "canonical_url": "https://example.org/source"}}
        config = {"candidate_budget": 3, "lexical_candidates": 1, "vector_candidates": 3,
                  "rrf_k": 60, "max_expansion_terms": 3, "expansion_search_depth": 3,
                  "term_candidate_slots": 1, "relation_candidate_slots": 1}
        retriever = Retriever(index, sources, index, config, self.ontology())
        methods = ("K", "V", "H", "H+T")
        baseline = {method: retriever.search("alpha", 3, method)["results"] for method in methods}
        for relation_method in ("H+R", "H+T+R"):
            with self.subTest(relation_method=relation_method):
                results = retriever.search("alpha", 3, relation_method)["results"]
                self.assertEqual(next(row for row in results if row["chunk_id"] == "b")["R_rank"], 1)
                for method in methods:
                    self.assertEqual(retriever.search("alpha", 3, method)["results"], baseline[method])

    def test_retriever_rejects_queries_without_words_for_all_methods(self):
        retriever = Retriever(FakeIndex(self.chunks), {})
        for method in ("K", "V", "H", "H+T", "H+R", "H+T+R"):
            for query in ("", "  ", "!!!", "___"):
                with self.subTest(method=method, query=query), self.assertRaisesRegex(ValueError, "word or API identifier"):
                    retriever.search(query, 3, method)


if __name__ == "__main__":
    unittest.main()
