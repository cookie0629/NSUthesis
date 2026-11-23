# 实验与标签

更新：2026-11-23。六组英文检索和独立俄语探索已运行，548 条标签已合并；尚未计算正式检索指标。

## 当前文件

| 入口 | 内容 |
| --- | --- |
| [冻结清单](protocols/freeze_20261030T100547Z_de7c5f9f/freeze.json) | 55 个代码、配置、数据等文件及向量缓存哈希 |
| [英文运行清单](runs/formal_20261030T100656Z_b37dc5fd/manifest.json) | 30 题 × 6 方法、每条三次预热后计时 |
| [原始英文结果](runs/formal_20261030T100656Z_b37dc5fd/retrieval.jsonl) | 180 条题目与方法记录，排序和片段定位 |
| [盲化池](runs/formal_20261030T100656Z_b37dc5fd/blinded_pool.jsonl) | 去重并打乱后的 548 个题目—片段组合 |
| [唯一标签文件](runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl) | 548 条当前标签，七字段，作者 zhao，实际来源保留 |
| [俄语探索清单](runs/ru_explore_20261030T100837Z_98fd6477/manifest.json) | 十组直接俄语、机器译文和对应英文题的独立比较 |

英文正式运行目录仅保留盲化池、检索结果、`manifest.json`、`pool_manifest.json`、`audit.json` 和唯一标签文件。旧标注草稿、子集、复核副本、清单、页面、空模板及一次性打包脚本已删除；原 94 条修订前记录也按用户要求移除，未另建归档。

## 标签与后续评分

字段为 `query_id, chunk_id, grade, rationale, annotator, reviewed_at, author`。0/1/2 标准、实际来源及局限见 [实验规范](../docs/03_evaluation_protocol_zh.md)，文件哈希和整理决定见 [决策记录](../docs/decisions.md)。文件名 human 和 `author="zhao"` 均不代表全人工核验。

现有评分器会固定输出 `human_labels_complete`。后续先适配来源和输出说明，再以本文件计算 nDCG@10、MRR@10、Success@5 与已标注池 Recall@10；本次不运行评分器。池化 Recall 的分母不是全语料真实相关集合。

原冻结清单、英文与俄语检索结果均不改写。材料认可记录保留在 [原审核记录](../references/review/2026-10-30_approval_record.json)。修改冻结代码或数据属于新版本，不改旧清单来掩盖变更。
