# 目录与工作流程

更新于 2026-12-14。项目根目录为 `F:\thesis`。当前进度以 [项目状态](project_status.md) 和 [待办](todo.md) 为准。AI 助手先读根目录 [AGENTS.md](../AGENTS.md)。

## 文件放在哪里

| 目录                                  | 内容                                 |
| ----------------------------------- | ---------------------------------- |
| `src/nurbs_knowledge/`、`tests/`     | 正式 Python 实现与实质性测试                 |
| `scripts/`、`configs/`               | 环境、下载、建库入口与固定配置                    |
| `data/`                             | 原始 OCCT、来源、片段、本体、问题与索引             |
| `experiments/protocols/`            | 冻结协议与输入哈希                          |
| `experiments/runs/`                 | 英文正式运行、唯一标签文件和独立俄语探索               |
| `references/`                       | 学校要求、许可、文献原文、书目和核查材料               |
| [第一阶段总文档](../thesis/Stage1_RU_ZH.docx)                  | 中俄论文、周报、阅读笔记与测试协议                      |
| `reports/stages/`、`reports/slides/` | 阶段报告、讲稿、学校 Word 原件及交付 PDF          |
| `reports/demos/`                    | 六组开发演示、现场演示结果               |
| `实习模板/` | 学校附件 1–4 原件。[学校要求](../references/school/requirements.md)记录各表用途 |
| `reports/practice_2027/` | [当前进度表](../reports/practice_2027/План-график_Чжао.docx)，版本见[汇报目录](../reports/README.md) |
| `reports/tools/` | 重建开题和阶段材料的脚本。实习构建脚本只对应早期三份文稿 |
| `build/` | 可重建的预览和临时检查输出。正式成果归入 `reports/` 或相应实验目录 |

`.runtime`、`.venv`、`models/` 和 `data/indexes/` 支持当前本地运行，保留原位。

## 代码与数据边界

六组检索共用 `retrieve/search.py` 的 `Retriever.search(query, top_k, method)` 接口。命令行、英文评估和俄语探索通过该接口取得排序、来源信息、检索轨迹与计时。

业务逻辑放 `src/`，脚本只负责工作入口。`ingest` 校验来源和原文；`index` 提供 BM25、E5；`retrieve` 实现混合与本体增强；`evaluate` 负责冻结、池化和指标；`translate.py` 处理本地俄英翻译。`answer` 和 `chunk` 当前仍为扩展位置，不表示完整生成回答或通用切分系统已经实现。

第一阶段的唯一正式标签为 [human_judgments.jsonl](../experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl)。548 条保留中文依据和实际标注来源，作者统一为 `zhao`。新实验另建运行目录和对应标签。方法和限制见 [总文档第五章与附录 A](../thesis/Stage1_RU_ZH.docx)。

现有 `scripts/` Python 脚本、源码、测试、配置及部分数据受旧冻结清单约束；删除或修改会改变旧冻结校验结果。需要新功能时按新版本开发，不改写旧清单使其冒充未变化的系统。

## 模型迁移与实验版本

下表记录第一阶段实现中的依赖和第二阶段拟改动的位置。当前命令与缓存仍按 E5 工作。BGE-M3 尚未下载或接入。

| 环节 | 第一阶段现状 | 第二阶段实施时核对 |
| --- | --- | --- |
| 模型与输入 | [向量配置](../configs/vector.json)指定 multilingual-e5-small、ONNX CPU、查询和片段前缀、掩码均值池化、L2 归一化。[向量索引](../src/nurbs_knowledge/index/vector.py)从 `models/e5-small/` 加载并核对 [E5 清单](../references/literature/verification/e5_model_manifest.json) | 独立记录 BGE-M3 版本、许可、文件哈希和推理环境。按其密集向量接口核对分词、输入、池化、维度与归一化，先验证开发题 |
| 索引 | `data/indexes/e5-small/<摘要>.npz` 的键包含片段 ID、内容哈希、模型版本和配置 | 在独立模型目录重建索引，核验片段顺序、维度、有限值与缓存哈希。两模型共享同一批原文，保留旧索引 |
| 冻结与运行 | [评估流程](../src/nurbs_knowledge/evaluate/workflow.py)写定 E5 版本、模型清单、六组方法及问题路径，冻结时还校验十组俄英配对题 | 新协议显式记录实际模型、索引、方法和新题集版本，英文主实验与俄语探索分开。另建冻结目录及运行目录 |
| 评分 | [评分器](../src/nurbs_knowledge/evaluate/metrics.py)按原六组校验覆盖，固定计算 H+T+R 与 H 的差值 | 按新运行清单检查各组覆盖，分别计算换模型与加上下文约束的配对差值。比较口径见[研究计划](01_research_plan_zh.md#实验和实际使用验证) |

## 工作结束前

1. 运行与修改相关的校验；命令和环境见 [运行说明](06_running_zh.md)。
2. 更新项目状态和待办。改变数据或评分协议时，更新实验入口的版本记录。
3. 移动或删除文件后检查文档链接；不额外生成只重复当前状态的清单。
4. 报告数字必须来自真实计算，文献说明区分元数据核验与全文精读。俄文写作使用现有源稿；学校模板缺失时不编造格式。

历史周报、讲稿和笔记见[总文档导航](../thesis/README.md)。日常阅读从[根目录](../README.md)进入。
