# 方法与领域文献补充核验笔记

记录日期：2026-10-30。下表六项书目信息已用 Crossref 原始响应核实，保存在 `references/literature/verification/*_crossref.json` 和 `additional_method_verification.json`。此处是元数据和开放摘要级阅读，不声称完成全文精读；正式报告引用具体方法结论前仍需核查全文页码。

| 条目 | DOI | 与本项目的关系 | 当前阅读边界 |
| --- | --- | --- | --- |
| Cormack、Clarke、Buettcher（2009），Reciprocal Rank Fusion | `10.1145/1571941.1572114` | H 的排名融合起点；本项目固定等权与常数 60。 | Crossref 核实标题、作者、会议、页码；尚未核对全文中不同参数的实验。 |
| Järvelin、Kekäläinen（2002），Cumulated Gain | `10.1145/582415.582418` | 分级相关性及 nDCG 主指标的来源。 | 已核对元数据与开放摘要；本项目 `gain=2^grade−1` 是明确记录的实现选择。 |
| Carpineto、Romano（2012），Automatic Query Expansion 综述 | `10.1145/2071389.2071390` | T 的术语扩展及查询漂移风险的文献入口。 | 已核对元数据与开放摘要；尚未提取各扩展算法的全文比较表。 |
| Karpukhin 等（2020），Dense Passage Retrieval | `10.18653/v1/2020.emnlp-main.550` | V 的相关背景；不等于本项目所用 E5 模型。 | 已核对 ACL/Crossref 元数据；全文比较尚未做。 |
| Piegl、Tiller（1997），The NURBS Book | `10.1007/978-3-642-59223-2` | NURBS 基本术语的领域参考。 | 已核对 Springer/Crossref 书目信息；具体 OCCT API 行为仍以固定源码为依据。 |
| Khattab、Zaharia（2020），ColBERT | `10.1145/3397271.3401075` | 后续对照晚期交互式密集检索的设计取舍。 | 已核对元数据；本项目没有实现 ColBERT。 |

先前三项 BM25、Sentence-BERT、RAG 的元数据和摘要核验仍见各自笔记。上述六项与先前三项共九篇有出版元数据核验来源。`Multilingual E5 Text Embeddings: A Technical Report` 的作者、题名和 arXiv 编号已由 arXiv PDF 原文核对，现以 `arXiv:2402.05672` 入书目；Crossref 所试 DOI 返回 404，因此不填写未核实 DOI。六篇开放论文的页码级笔记另见 `fulltext_reading_2026-10-30_zh.md`。

后续精读优先顺序：查询扩展综述的漂移与评价章节；nDCG 的分级相关性处理；NURBS Book 的曲面参数与节点定义；关系检索的原始研究。精读记录应补到可核查的页码或章节，不用摘要替代全文结论。
