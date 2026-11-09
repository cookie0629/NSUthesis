"""Create an unfilled log for independent evidence discovery after freeze."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    questions = [json.loads(line) for line in (ROOT / "data/evaluation/test_questions_draft.jsonl").read_text(encoding="utf-8").splitlines()]
    target = ROOT / "data/evaluation/independent_search_template.jsonl"
    with target.open("w", encoding="utf-8") as output:
        for row in questions:
            output.write(json.dumps({"query_id": row["query_id"], "search_status": "pending",
                                     "chunk_id": None, "finder": "", "found_at": "", "reason": ""},
                                    ensure_ascii=False) + "\n")
    print(target)


if __name__ == "__main__":
    main()
