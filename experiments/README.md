# 实验与评分

| 材料 | 内容 |
| --- | --- |
| [冻结清单](protocols/freeze_20261030T100547Z_de7c5f9f/freeze.json) | 2026-10-30 固定的 55 个文件和向量缓存 |
| [英文运行清单](runs/formal_20261030T100656Z_b37dc5fd/manifest.json) · [原始排序](runs/formal_20261030T100656Z_b37dc5fd/retrieval.jsonl) | 30 题×六组，每题每组保留三次计时 |
| [盲化池](runs/formal_20261030T100656Z_b37dc5fd/blinded_pool.jsonl) · [唯一标签](runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl) | 548 个题目与片段组合，覆盖和来源以评分结果为准 |
| [指标 JSON](runs/formal_20261030T100656Z_b37dc5fd/scoring/metrics.json) · [逐题 CSV](runs/formal_20261030T100656Z_b37dc5fd/scoring/per_query_metrics.csv) | 六组宏平均、类别汇总和组合组对 H 的配对差值 |
| [nDCG 图](runs/formal_20261030T100656Z_b37dc5fd/scoring/figures/ndcg_at_10.svg) · [类别差值图](runs/formal_20261030T100656Z_b37dc5fd/scoring/figures/paired_ndcg_by_category.svg) | SVG 与 [哈希清单](runs/formal_20261030T100656Z_b37dc5fd/scoring/figures/manifest.json) |
| [俄语探索清单](runs/ru_explore_20261030T100837Z_98fd6477/manifest.json) · [分析](../reports/stages/translation_exploration_ru.md) | 十组直接俄语、机器译文及配对英语的独立比较 |

## 复算

从项目根目录执行，目标目录须为新目录。

```powershell
$run = 'experiments/runs/formal_20261030T100656Z_b37dc5fd'
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge score --run-dir $run --labels "$run/human_judgments.jsonl" --output-dir 'build/recomputed-scoring'
```

省略 `--output-dir` 时使用 `$run/scoring`。状态 `label_coverage_complete` 表示盲化池与标签一一对应。评分记录标签、池、排序、运行清单和评分模块的 SHA-256，以及各 `annotator` 的数量。标注方法见 [实验规范](../docs/03_evaluation_protocol_zh.md)。

## 版本记录

- 2026-11-26 将六组检索的分派、来源信息和计时集中到 `retrieve/search.py`，评估与俄语探索通过同一检索接口调用。算法和配置未改；本次源码变更不属于 2026-10-30 冻结版本，后续正式运行须另行冻结。

- 2026-10-30 冻结后执行检索与池化。运行清单里的标签和评分状态是生成该清单时的历史状态。
- 2026-11-23 合并为唯一标签文件，保留原来源字段，记录于提交 `a485600febefa51b42427015c2734199cc68d7ea`。
- 2026-11-24 作者确认全套标签经过人工审核并使用 AI 协助。从既有排序计算派生指标。评分器及其测试进入新版本，旧冻结的输入和排序文件按原快照解释。复现旧代码时可从上述 Git 提交取得 55 个输入文件。该提交中的十个 JSON/JSONL 文件须按原 Windows CRLF 检出并以冻结哈希核实，其他 45 个可按 Git 对象的原始字节核对。原始向量缓存继续通过旧清单校验。
