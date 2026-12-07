# 实验与评分

本页归档第一阶段结果。2027 年第二阶段将对新的开发题与测试题另行冻结和运行，每个运行维护对应的一份权威标签；原有 30 题已用于误差分析，仅作历史对照和回归。新增上下文约束、Analysis Situs 或论文资料不得混写到本页旧快照中。[第二阶段规则](../docs/01_research_plan_zh.md)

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

省略 `--output-dir` 时使用 `$run/scoring`。复算无需本地语料或模型。评分按池清单校验排序和盲化池的哈希，检查盲化池与标签一一对应，并汇总标注来源。[标注方法](../docs/03_evaluation_protocol_zh.md)

## 版本记录

- 2026-10-30 冻结后执行检索与池化。归档排序中有 19 条非关系组的查询记录带有残留的 `R_rank`（K 4 条，V、H、H+T 各 5 条）。这是共享片段被写入关系辅助字段造成的。评分按片段 ID、位置和标签计算，该字段不参与评分。原运行共记录每组每题三次查询编码与排序的合计耗时。
- 2026-11-23 合并为唯一标签文件，保留原来源字段，记录于提交 `a485600febefa51b42427015c2734199cc68d7ea`。
- 2026-11-24 作者确认审核了整套标签。评分来源和审核范围见实验规范。复现原代码及数据可从上述 Git 提交取得 55 个输入文件。十个 JSON/JSONL 文件须按原 Windows CRLF 检出并与冻结哈希核对，其余 45 个可直接按 Git 对象字节核对。向量缓存哈希也与旧清单一致。
- 2026-11-26 收拢六组检索入口，修复关系字段串入并统一空查询和纯标点校验。对照全部 180 条归档查询，结果 ID、名次和得分一致。评分入口可从无语料目录复算，五个评分文件均与发布版逐字节一致。新代码的正式运行需使用新冻结快照。
- 2026-12-07 技术收尾时再次在临时目录复算，五个评分产物与归档字节一致。清除误放的 CapCut 安装程序，不改写冻结清单、排序、标签或指标；实际查找用时试验转入第二阶段。
