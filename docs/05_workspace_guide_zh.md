# 目录与工作流程

更新：2026-11-23。所有工作保存在 `F:\thesis`。当前进度以 [项目状态](project_status.md) 和 [待办](todo.md) 为准；AI 助手先读根目录 [AGENTS.md](../AGENTS.md)。

## 文件放在哪里

| 目录                                  | 内容                                 |
| ----------------------------------- | ---------------------------------- |
| `src/nurbs_knowledge/`、`tests/`     | 正式 Python 实现与实质性测试                 |
| `scripts/`、`configs/`               | 环境、下载、建库入口与固定配置                    |
| `data/`                             | 原始 OCCT、来源、片段、本体、问题与索引             |
| `experiments/protocols/`            | 冻结协议与输入哈希                          |
| `experiments/runs/`                 | 英文正式运行、唯一标签文件和独立俄语探索               |
| `references/`                       | 学校要求、许可、文献原文、书目及阅读笔记               |
| `thesis/chapters/`                  | 俄文论文正文和中文绪论笔记                      |
| `reports/stages/`、`reports/slides/` | 阶段报告、讲稿、学校 Word 原件及交付 PDF          |
| `reports/demos/`                    | 最后六组开发演示、现场演示结果和俄文指南               |
| `reports/tools/`                    | 重建开题 PDF、阶段报告 PDF 和 PowerPoint 的脚本 |

`.runtime`、`.venv`、`models/` 和 `data/indexes/` 支持当前本地运行，保留原位。

## 代码与数据边界

六组检索共用 `retrieve/search.py` 的 `Retriever.search(query, top_k, method)` 接口。命令行、英文评估和俄语探索通过该接口取得排序、来源信息、检索轨迹与计时。

业务逻辑放 `src/`，脚本只负责工作入口。`ingest` 校验来源和原文；`index` 提供 BM25、E5；`retrieve` 实现混合与本体增强；`evaluate` 负责冻结、池化和指标；`translate.py` 处理本地俄英翻译。`answer` 和 `chunk` 当前仍为扩展位置，不表示完整生成回答或通用切分系统已经实现。

唯一现用标注文件是 [human_judgments.jsonl](../experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl)。548 条保留中文依据和实际标注来源，作者统一为 `zhao`；不再维护草稿、子集、复核副本或标注页面。方法和限制见 [实验规范](03_evaluation_protocol_zh.md)。

现有 `scripts/` Python 脚本、源码、测试、配置及部分数据受旧冻结清单约束；删除或修改会改变旧冻结校验结果。需要新功能时按新版本开发，不改写旧清单使其冒充未变化的系统。

## 工作结束前

1. 运行与修改相关的校验；命令和环境见 [运行说明](06_running_zh.md)。
2. 更新项目状态和待办。改变数据或评分协议时，更新实验入口的版本记录。
3. 移动或删除文件后检查文档链接；不额外生成只重复当前状态的清单。
4. 报告数字必须来自真实计算，文献说明区分元数据核验与全文精读。俄文写作使用现有源稿；学校模板缺失时不编造格式。

历史周报、讲稿及学习笔记按文首日期查阅。日常阅读从[根目录](../README.md)进入。
