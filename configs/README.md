# 配置

`bm25.json` 固定本轮开发默认值：k1=1.5、b=0.75、正值 IDF、统一 Unicode 分词、查询词去重和 top_k=5。参数尚未调优或用于正式测试。

`occt_excerpt_selection.json` 固定 OCCT 提交及人工辅助选择的原文行范围，构建脚本据此生成 159 个片段。修改行范围必须核对完整段落和限定条件；修改后重新构建、校验和保存新运行。

`vector.json` 固定 E5 模型提交、前缀、512 token 上限、池化和余弦；`hybrid.json` 固定等权 RRF 与 100 候选预算；`ontology.json` 固定扩展上限、一跳关系及审核门禁；`translation.json` 固定俄英本地翻译模型和生成参数。六组方法都已实现开发命令，参数尚未通过人工标签调优。正式冻结清单及哈希放入 `experiments/protocols/`。
