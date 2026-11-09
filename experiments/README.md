# 正式实验与复现

截至 2026-10-30，材料已获项目负责人整体认可并冻结；英文六组检索和俄语配对检索已经运行。盲化池共有 548 条待标注片段；这里仍没有人工相关性标签或正式效果指标。

1. 审核记录在 `../references/review/2026-10-30_approval_record.json`，原复核包保留。冻结清单已写入 `protocols/freeze_20261030T100547Z_de7c5f9f/freeze.json`，含代码、语料、本体、问题、配置及向量缓存 SHA-256；之后改动这些文件会使正式命令失败。
2. 英文主运行在 `runs/formal_20261030T100656Z_b37dc5fd/`：同一语料与前十返回数下运行六组，保存 180 条逐题结果、三次预热后耗时和结构审计。排序前独立查找的 30 个证据候选保存在 `../data/evaluation/independent_evidence.jsonl`。
3. 俄语探索在 `runs/ru_explore_20261030T100837Z_98fd6477/`：十组俄语、自动英文和原英文问题在 H 上的结果；单列分析。
4. 六组前十与独立证据已经去重、打乱，得到 `runs/formal_20261030T100656Z_b37dc5fd/blinded_pool.jsonl` 和空 `judgments_template.jsonl`。可直接打开同目录 `annotation.html` 离线逐条标注，页面隐藏系统来源并支持导出草稿、恢复进度和导出完整 JSONL。
5. 学生逐条填写 `grade`（0/1/2）、`rationale`、`annotator` 和带时区的 `reviewed_at`。标签完整后运行 `python -m nurbs_knowledge score --run-dir <目录> --labels <文件>`；输出 `metrics.json`、逐题 CSV 和可由原始结果重算的 SVG。缺标签会报错，不把空项视为 0。

本项目指标中的 Recall@10 以已标注池为分母。仅一位标注者时报告必须说明限制。图表与结论应从 `retrieval.jsonl`、人工标签和 `metrics.json` 生成，不能手工写入未经计算的提升数值。
