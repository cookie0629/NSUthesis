import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nurbs_knowledge.common import sha256_file
from nurbs_knowledge.evaluate.workflow import METHODS, make_blinded_pool


class PoolTests(unittest.TestCase):
    def test_blinded_pool_deduplicates_and_requires_independent_lookup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in ("experiments/runs/run", "experiments/protocols", "data/evaluation",
                             "data/processed", "data/sources"):
                (root / relative).mkdir(parents=True, exist_ok=True)
            freeze = root / "experiments/protocols/freeze.json"
            freeze.write_text("{}", encoding="utf-8")
            run = root / "experiments/runs/run"
            (run / "manifest.json").write_text(json.dumps({"human_labels_status": "not_collected",
                "freeze_file": "experiments/protocols/freeze.json", "freeze_sha256": sha256_file(freeze)}), encoding="utf-8")
            (run / "retrieval.jsonl").write_text("".join(json.dumps({"query_id": "q", "method": method,
                "results": [{"chunk_id": "a"}]}) + "\n" for method in METHODS), encoding="utf-8")
            (root / "data/evaluation/test_questions_draft.jsonl").write_text(json.dumps({
                "query_id": "q", "question": "A question?", "evidence_need": "A source."}) + "\n", encoding="utf-8")
            (root / "data/processed/chunks.jsonl").write_text(json.dumps({
                "chunk_id": "a", "source_id": "s", "text": "Evidence", "locator": "https://example.org/#L1-L1"}) + "\n", encoding="utf-8")
            (root / "data/sources/registry.jsonl").write_text(json.dumps({
                "source_id": "s", "title": "Source"}) + "\n", encoding="utf-8")
            independent = root / "independent.jsonl"
            independent.write_text("", encoding="utf-8")
            with patch("nurbs_knowledge.evaluate.workflow.verify_freeze", return_value={}):
                with self.assertRaisesRegex(ValueError, "every formal question"):
                    make_blinded_pool(root, run, independent, 42)
                independent.write_text(json.dumps({"query_id": "q", "chunk_id": "a",
                    "search_status": "found", "finder": "test_lookup", "found_at": "2026-10-30T00:00:00+00:00"}) + "\n", encoding="utf-8")
                path = make_blinded_pool(root, run, independent, 42)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 1)
            self.assertNotIn("method", rows[0])
            self.assertIsNone(json.loads((run / "judgments_template.jsonl").read_text(encoding="utf-8"))["grade"])


if __name__ == "__main__":
    unittest.main()
