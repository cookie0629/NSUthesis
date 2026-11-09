"""Render source, ontology and test-question decisions for student review."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def jsonl(relative: str) -> list[dict]:
    return [json.loads(line) for line in (ROOT / relative).read_text(encoding="utf-8").splitlines() if line.strip()]


def cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def main() -> None:
    sources = jsonl("data/sources/registry.jsonl")
    chunks = {row["chunk_id"]: row for row in jsonl("data/processed/chunks.jsonl")}
    ontology = json.loads((ROOT / "data/ontology/seed.json").read_text(encoding="utf-8"))
    questions = jsonl("data/evaluation/test_questions_draft.jsonl")
    pairs = jsonl("data/evaluation/ru_en_pairs_draft.jsonl")
    lines = ["# OCCT 来源、本体与测试题人工复核包", "",
             "生成日期：2026-10-30。以下定位和引文由程序比对固定版本 OCCT 原文；内容判断尚待学生复核。",
             "核查时请记录认可、修改或驳回的编号及理由；不要把待复核状态直接改为已通过。",
             "正式冻结前，来源、概念、关系及测试题的 `human_review_status` 或 `review_status` 需要按实际判断更新；通过时还须记录 `human_reviewer` 与带时区的 `human_reviewed_at`。", "",
             "## 1. 来源与许可（17 项）", "",
             "核对官方固定提交、文件头许可声明、原文用途和每来源至少一个片段。许可正文在 `references/literature/verification/`。", "",
             "| 来源 ID | 官方原文 | 本地文件 | 片段数 | 人工状态 |", "| --- | --- | --- | ---: | --- |"]
    counts = {sid: sum(row["source_id"] == sid for row in chunks.values()) for sid in {row["source_id"] for row in sources}}
    for row in sources:
        lines.append(f"| {cell(row['source_id'])} | [OCCT]({row['canonical_url']}) | `{cell(row['local_path'])}` | {counts.get(row['source_id'], 0)} | {row.get('human_review_status', 'missing')} |")
    lines += ["", f"## 2. 概念（{len(ontology['concepts'])} 项）", "", "核对概念含义、别名是否等价；别名若过宽，请删除或缩窄。", "",
              "| 概念 ID | 名称与别名 | 原文证据 | 人工状态 |", "| --- | --- | --- | --- |"]
    for row in ontology["concepts"]:
        ev = row["evidence"]
        lines.append(f"| {row['concept_id']} | {cell(row['label'])}; {cell(', '.join(row['aliases']))} | [片段]({chunks[ev['chunk_id']]['locator']})：{cell(ev['quote'])} | {row['review_status']} |")
    lines += ["", f"## 3. 类型化关系（{len(ontology['relations'])} 条）", "", "核对方向、关系类型和引文是否支持该主张；仅允许一跳，诊断关系不得被当成必然因果。", "",
              "| 关系 ID | 主张 | 原文证据 | 人工状态 |", "| --- | --- | --- | --- |"]
    for row in ontology["relations"]:
        ev = row["evidence"]
        claim = f"{row['source_concept_id']} → {row['type']} → {row['target_concept_id']}"
        lines.append(f"| {row['relation_id']} | {cell(claim)} | [片段]({chunks[ev['chunk_id']]['locator']})：{cell(ev['quote'])} | {row['review_status']} |")
    lines += ["", "## 4. 独立英文测试题草稿（30 题）", "", "五类各六题，均为合成场景；请检查题意、证据需求、答案是否在语料中，以及与十道开发题是否同一家族。测试排序尚未查看。", "",
              "| 题号 / 家族 | 类别 | 题目 | 预定证据需求 / 独立查找来源 | 人工状态 |", "| --- | --- | --- | --- | --- |"]
    for row in questions:
        lines.append(f"| {row['query_id']} / {row['family_id']} | {row['category']} | {cell(row['question'])} | {cell(row['evidence_need'])}；{row['independent_evidence_source_id']} | {row['review_status']} |")
    lines += ["", "## 5. 俄英配对题草稿（10 题）", "", "核对俄文是否表达对应英文题的同一任务，并保留专业术语。自动译文将另行记录。", "",
              "| 配对 ID | 英文题 ID | 俄文题目 | 人工状态 |", "| --- | --- | --- | --- |"]
    for row in pairs:
        lines.append(f"| {row['pair_id']} | {row['test_query_id']} | {cell(row['russian_question'])} | {row['review_status']} |")
    lines += ["", "## 复核记录", "", "- 复核人：", "- 复核日期：", "- 认可的编号：", "- 需要修改或驳回的编号及理由：", "- 独立发现的证据片段 ID（可留至标注池阶段）：", ""]
    output = ROOT / "references/review/2026-10-30_review_packet_zh.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
