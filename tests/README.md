# 检查与测试

当前基线为 28 项 unittest。使用项目环境从根目录运行：

```powershell
& .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
```

覆盖 BM25 手算分数、归一化、稳定排序与 Unicode；来源许可、哈希和原文一致性；CLI 错误与输出不覆盖；RRF、候选预算、本体证据和一跳关系；向量确定性与模型输入长度；盲化池去重以及指标手算和不完整标签拒绝。

流程测试使用临时目录中的合成夹具，指标测试不会给正式运行生成效果数字。本地模型测试使用当前模型和语料；保留 `.venv`、`models/` 和原始数据以便继续运行。

功能测试和语料校验通过不表示检索质量已经达到论文结论要求。当前演示入口见 [开发与现场演示](../reports/demos/README.md)；已删除的旧验证输出不再作为当前测试入口。
