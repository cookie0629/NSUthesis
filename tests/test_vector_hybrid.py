import json
import math
import os
import subprocess
import sys
import unittest
from pathlib import Path

from nurbs_knowledge.retrieve.hybrid import rrf_fuse


class HybridTests(unittest.TestCase):
    def test_rrf_uses_ranks_and_stable_ties(self):
        lexical = [{"chunk_id": "a", "rank": 1, "score": 200.0},
                   {"chunk_id": "b", "rank": 2, "score": 1.0}]
        vector = [{"chunk_id": "b", "rank": 1, "score": .9},
                  {"chunk_id": "a", "rank": 2, "score": .1}]
        rows = rrf_fuse(lexical, vector, k=60, top_k=2)
        self.assertEqual([r["chunk_id"] for r in rows], ["a", "b"])
        self.assertAlmostEqual(rows[0]["score"], 1 / 61 + 1 / 62)
        self.assertEqual(rows[0]["K_rank"], 1)
        self.assertEqual(rows[0]["V_rank"], 2)

    def test_unmatched_methods_keep_candidate(self):
        rows = rrf_fuse([], [{"chunk_id": "x", "rank": 1, "score": .2}], top_k=5)
        self.assertEqual(rows[0]["score"], 1 / 61)
        self.assertNotIn("K_rank", rows[0])


class LocalModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        if not (cls.root / "models/e5-small/onnx/model.onnx").exists():
            raise unittest.SkipTest("Local model not downloaded")

    def test_all_corpus_passages_fit_model_limit(self):
        from tokenizers import Tokenizer
        tokenizer = Tokenizer.from_file(str(self.root / "models/e5-small/onnx/tokenizer.json"))
        config = json.loads((self.root / "configs/vector.json").read_text(encoding="utf-8"))
        chunks = [json.loads(line) for line in (self.root / "data/processed/chunks.jsonl").read_text(encoding="utf-8").splitlines()]
        lengths = [len(tokenizer.encode(config["passage_prefix"] + row["text"]).ids) for row in chunks]
        self.assertTrue(lengths)
        self.assertLessEqual(max(lengths), config["max_tokens"])
        self.assertEqual(lengths, [row["model_token_count"] for row in chunks])

    def test_cached_vector_ranking_is_deterministic(self):
        from nurbs_knowledge.index.vector import VectorIndex
        config = json.loads((self.root / "configs/vector.json").read_text(encoding="utf-8"))
        chunks = [json.loads(line) for line in (self.root / "data/processed/chunks.jsonl").read_text(encoding="utf-8").splitlines()]
        index = VectorIndex(self.root, chunks, config)
        self.assertIsNotNone(index.matrix)
        self.assertTrue((abs((index.matrix ** 2).sum(axis=1) - 1) < 1e-4).all())
        first = index.search("knot multiplicity continuity", 3)
        second = index.search("knot multiplicity continuity", 3)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 3)
        self.assertTrue(all(math.isfinite(row["score"]) for row in first))

    def test_entrypoint_works_outside_project_root(self):
        completed = subprocess.run(
            [sys.executable, "-B", "-m", "nurbs_knowledge", "search", "--method", "H",
             "--query", "knot multiplicity continuity", "--top-k", "2"],
            cwd=os.environ.get("TEMP", str(self.root.parent)), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        result = json.loads(completed.stdout)
        self.assertEqual(result["method"], "H")
        self.assertEqual(len(result["results"]), 2)


if __name__ == "__main__":
    unittest.main()
