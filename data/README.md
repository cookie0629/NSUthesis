# 研究数据与审核状态

更新：2026-11-23。来源、本体和问题已于 2026-10-30 获项目负责人整体认可，具体回复与复核包哈希见 `../references/review/2026-10-30_approval_record.json`；正式检索已冻结并运行，548 条标签已合并为 [唯一标签文件](../experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl)。

| 路径 | 内容与状态 |
| --- | --- |
| `sources/registry.jsonl` | 17 个 OCCT 7.9.0 官方头文件来源；固定提交、许可、原文路径、哈希。助手核对本地使用依据，项目负责人已整体认可。 |
| `raw/occt-7.9.0/` | 固定提交的完整原文件；默认不纳入 Git。 |
| `processed/chunks.jsonl` | 159 个保留原文行号和 SHA-256 的片段；E5 输入均不超过 512 token。选段已随来源在复核包中获整体认可。 |
| `ontology/seed.json` | 34 个概念、22 条一跳类型化关系；每项有逐字引文和片段 ID，程序检查过证据，项目负责人已整体认可。 |
| `evaluation/dev_questions.jsonl` | 十道英文合成开发题，五类各两题。 |
| `evaluation/test_questions_draft.jsonl` | 30 道英文独立测试题，五类各六题；在查看测试排序前获认可并冻结。文件名保留 `draft` 以追踪原稿。 |
| `evaluation/ru_en_pairs_draft.jsonl` | 十道与测试题配对的俄语探索题；获认可后运行三个模式。文件名保留 `draft` 以追踪原稿。 |
| `evaluation/independent_evidence.jsonl` | 排序前依据题目证据需求和原始来源独立查找的 30 个候选，不是相关性标签。 |
| `indexes/e5-small/` | 本地片段向量缓存，按模型和语料哈希命名；默认不纳入 Git。 |

“来源获准本地处理”“项目负责人认可材料”和“逐片段相关性判断”是不同状态。`validate` 检查来源许可、原文位置和哈希；`freeze` 要求材料审核记录。本次标签实际来源包含 94 条人工原始记录的 AI 复核及 454 条 AI 补标，作者 zhao 不等于全人工核验。缺失标签不会被程序当作 0 分；后续评分的来源适配与限制见 [实验规范](../docs/03_evaluation_protocol_zh.md)。
