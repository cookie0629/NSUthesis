# 阶段项目待办

更新：2026-11-23。目标交付日期：2026-12-15. 

## 后续

- [ ] 先适配评分器、输出状态和图表／报告说明以识别混合来源标签：现有 `score` 会固定输出 `human_labels_complete`，不能直接将本次文件描述为全人工标签。保留原冻结运行及修改前后的版本依据。
- [ ] 来源记录适配后，用 `python -m nurbs_knowledge score --run-dir experiments/runs/formal_20261030T100656Z_b37dc5fd --labels experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl` 计算 nDCG@10、MRR@10、Success@5、已标注池 Recall@10、逐题差值和 SVG 图；披露 AI 标注、同一助手复核及缺少独立人工复核的限制，检查无已知相关片段的问题。本轮未执行。
- [ ] 据真实结果完成失败案例分析、俄文阶段报告 PDF、俄文幻灯片和最终演示。
- [ ] 取得学校模板后调整页式、引用格式与篇幅；目前没有模板原件。

