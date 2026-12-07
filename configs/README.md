# 配置

`bm25.json` 记录英文主实验所用的 k1=1.5、b=0.75、正值 IDF、Unicode 分词和查询词去重。日常检索默认返回 5 条，正式测试返回 10 条。

`occt_excerpt_selection.json` 固定 OCCT 提交及人工辅助选择的原文行范围，构建脚本据此生成 159 个片段。修改行范围必须核对完整段落和限定条件；修改后重新构建、校验和保存新运行。

`vector.json` 记录 E5 修订号、前缀、512 token 上限、池化和余弦。`hybrid.json` 记录等权 RRF 和 100 条去重候选上限。`ontology.json` 记录扩展上限、一跳关系和审核条件。`translation.json` 记录本地俄英翻译模型及生成参数。[实验版本与哈希](../experiments/README.md)
