import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from nurbs_knowledge.common import sha256_file
from nurbs_knowledge.evaluate.metrics import _query_metrics, score_run
from nurbs_knowledge.evaluate.workflow import METHODS


class MetricsTests(unittest.TestCase):
    def test_hand_computed_metrics_and_no_known_relevance(self):
        grades = {"a": 2, "b": 1, "c": 0}
        result = _query_metrics(["b", "a", "c"], grades, set(grades))
        ideal = 3 + 1 / 1.584962500721156
        observed = 1 + 3 / 1.584962500721156
        self.assertAlmostEqual(result["ndcg_at_10"], observed / ideal)
        self.assertEqual(result["mrr_at_10"], .5)
        self.assertEqual(result["success_at_5"], 1)
        self.assertEqual(result["pool_recall_at_10"], 1)
        self.assertEqual(_query_metrics(["c"], {"c": 0}, {"c"})["status"], "no_known_relevant_evidence")

    def test_no_metrics_without_complete_human_labels(self):
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            pool = run / "blinded_pool.jsonl"
            retrieval = run / "retrieval.jsonl"
            labels = run / "labels.jsonl"
            pool.write_text(json.dumps({"query_id": "q", "chunk_id": "a"}) + "\n", encoding="utf-8")
            retrieval.write_text("".join(json.dumps({"query_id": "q", "method": method,
                "family_id": "f", "category": "definition_api", "results": [{"chunk_id": "a"}],
                "search_seconds_median": .1}) + "\n" for method in METHODS), encoding="utf-8")
            (run / "pool_manifest.json").write_text(json.dumps({
                "pool_sha256": sha256_file(pool), "run_retrieval_sha256": sha256_file(retrieval)}), encoding="utf-8")
            labels.write_text(json.dumps({"query_id": "q", "chunk_id": "a", "grade": None,
                                          "rationale": "", "annotator": "", "reviewed_at": ""}) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unreviewed"):
                score_run(run, labels)
            self.assertFalse((run / "scoring").exists())

    def test_complete_synthetic_pool_recomputes_metrics_and_figures(self):
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            pool = run / "blinded_pool.jsonl"
            retrieval = run / "retrieval.jsonl"
            labels = run / "human_labels.jsonl"
            pool.write_text("".join(json.dumps({"query_id": "q", "chunk_id": cid}) + "\n"
                                    for cid in ("a", "b")), encoding="utf-8")
            retrieval.write_text("".join(json.dumps({"query_id": "q", "method": method,
                "family_id": "f", "category": "definition_api", "results": [
                    {"chunk_id": cid} for cid in (("a", "b") if method == "H+T+R" else ("b", "a"))],
                "search_seconds_median": .1}) + "\n" for method in METHODS), encoding="utf-8")
            (run / "pool_manifest.json").write_text(json.dumps({
                "pool_sha256": sha256_file(pool), "run_retrieval_sha256": sha256_file(retrieval)}), encoding="utf-8")
            rows = [{"query_id": "q", "chunk_id": cid, "grade": grade,
                     "rationale": "Synthetic unit-test judgment", "annotator": annotator,
                     "reviewed_at": "2026-10-30T00:00:00+00:00"}
                    for cid, grade, annotator in (("a", 2, "test_source_a"), ("b", 1, "test_source_b"))]

            def write_labels(records):
                labels.write_text("".join(json.dumps(row) + "\n" for row in records), encoding="utf-8")

            invalid_inputs = ((rows[:1], "exactly once"), ([rows[0], *rows], "exactly once"),
                              ([{**rows[0], "grade": True}, rows[1]], "invalid grade"),
                              ([{**rows[0], "annotator": ""}, rows[1]], "provenance"),
                              ([{**rows[0], "reviewed_at": "2026-10-30"}, rows[1]], "timezone"))
            for records, error in invalid_inputs:
                with self.subTest(error=error):
                    write_labels(records)
                    with self.assertRaisesRegex(ValueError, error):
                        score_run(run, labels)
                    self.assertFalse((run / "scoring").exists())
            write_labels(rows)
            target = score_run(run, labels)
            result = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "label_coverage_complete")
            self.assertEqual(result["annotator_counts"], {"test_source_a": 1, "test_source_b": 1})
            self.assertEqual(result["by_category"]["definition_api"], result["macro"])
            self.assertGreater(result["macro"]["H+T+R"]["ndcg_at_10"], result["macro"]["H"]["ndcg_at_10"])
            self.assertEqual(len(result["paired_htr_minus_h"]), 1)
            cli = subprocess.run([sys.executable, "-B", "-m", "nurbs_knowledge", "--root", str(run / "no-corpus"),
                                  "score", "--run-dir", str(run), "--labels", str(labels),
                                  "--output-dir", str(run / "repeat")],
                                 capture_output=True, text=True, encoding="utf-8", cwd=run, check=True)
            another = Path(cli.stdout.strip())
            with self.assertRaises(FileExistsError):
                score_run(run, labels)
            self.assertTrue((target.parent / "figures/ndcg_at_10.svg").read_text(encoding="utf-8").startswith("<svg"))
            for name in ("metrics.json", "per_query_metrics.csv", "figures/ndcg_at_10.svg",
                         "figures/paired_ndcg_by_category.svg", "figures/manifest.json"):
                self.assertEqual((target.parent / name).read_bytes(), (another.parent / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
