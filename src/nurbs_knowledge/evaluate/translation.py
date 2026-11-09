"""Separate, frozen Russian-query translation exploration on the H baseline."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from nurbs_knowledge.common import read_jsonl, sha256_file, write_json
from nurbs_knowledge.evaluate.workflow import approved_test_questions, human_approved, verify_freeze


def run_translation_exploration(root: Path, freeze_path: Path, translator, retrieve_fn,
                                index, vector, sources: dict, hybrid_config: dict) -> Path:
    verify_freeze(root, freeze_path)
    tests = {row["query_id"]: row for row in approved_test_questions(root, sources)}
    pair_path = root / "data/evaluation/ru_en_pairs_draft.jsonl"
    numbered, errors = read_jsonl(pair_path)
    if errors:
        raise ValueError("\n".join(errors))
    pairs = [row for _, row in numbered]
    ids = [row.get("test_query_id") for row in pairs]
    if len(pairs) != 10 or len(set(ids)) != 10 or any(qid not in tests for qid in ids):
        raise ValueError("Translation pairs must contain ten distinct frozen test questions")
    if any(not human_approved(row) or not row.get("russian_question") for row in pairs):
        raise ValueError("Russian pairs require human review before exploration")
    category_counts = {category: sum(tests[qid]["category"] == category for qid in ids)
                       for category in {test["category"] for test in tests.values()}}
    if set(category_counts.values()) != {2}:
        raise ValueError(f"Expected two Russian pairs per category: {category_counts}")
    translations, records = [], []
    for pair in pairs:
        qid = pair["test_query_id"]
        translation = translator.translate(pair["russian_question"])
        translations.append({"pair_id": pair["pair_id"], "test_query_id": qid, **translation})
        for mode, query in (("direct_ru", pair["russian_question"]),
                            ("translated_en", translation["translated_query"]),
                            ("paired_original_en", tests[qid]["question"])):
            result = retrieve_fn(index, sources, query, 10, "H", vector, hybrid_config)
            records.append({"pair_id": pair["pair_id"], "test_query_id": qid,
                            "category": tests[qid]["category"], "mode": mode,
                            "russian_question": pair["russian_question"],
                            "translated_question": translation["translated_query"],
                            "paired_english_question": tests[qid]["question"], **result})
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    directory = root / "experiments/runs" / f"ru_explore_{stamp}_{uuid.uuid4().hex[:8]}"
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "manifest.json", {"created_at": datetime.now(timezone.utc).isoformat(),
              "status": "translation_exploration_no_formal_metrics", "method": "H", "pair_count": len(pairs),
              "modes": ["direct_ru", "translated_en", "paired_original_en"],
              "freeze_file": freeze_path.relative_to(root).as_posix(), "freeze_sha256": sha256_file(freeze_path),
              "pair_file_sha256": sha256_file(pair_path),
              "translation_model_revision": translator.config["revision"],
              "translation_model_manifest_sha256": sha256_file(translator.manifest_path),
              "translation_config_sha256": sha256_file(root / "configs/translation.json"),
              "note": "Exploratory language comparison only; excluded from English ontology-gain comparison."})
    for filename, rows in (("translations.jsonl", translations), ("retrieval.jsonl", records)):
        with (directory / filename).open("x", encoding="utf-8") as output:
            for row in rows:
                output.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    return directory
