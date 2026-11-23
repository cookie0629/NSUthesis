# 面向 NURBS 曲面建模与恢复的本体增强知识检索

论文题目：**Разработка средств поддержки онтологически обогащенного поиска знаний для моделирования и восстановления NURBS-поверхностей**

为 OCCT 开发者检索可核查的原文证据，比较关键词、向量、混合、术语扩展和关系增强六种方法。当前工作服务于 2026 年 9—12 月阶段项目及后续毕业论文；不额外实现曲面重建算法。

## 当前状态

更新：2026-11-23。17 个 OCCT 7.9.0 来源、159 个片段，已完成六组英文正式检索及独立俄语翻译探索。548 条标签已统一为一个 [human_judgments.jsonl](experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl)，`author` 均为 `zhao`，`annotator` 记录实际标注／复核来源。等级 0/1/2 分别有 440/66/42 条。

现有 28 项测试通过。尚未计算正式检索指标或得出方法增益结论；详细进度和后续工作见 [项目状态](docs/project_status.md) 与 [待办](docs/todo.md)。

## 运行命令

在项目根目录使用已有 Python 环境：

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query 'SameParameter edge tolerance validity' --top-k 5
& .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

K、V、H、H+T、H+R、H+T+R 共用固定语料。首次安装、模型准备和复现步骤见 [运行说明](docs/06_running_zh.md)。已有本地模型和索引无需重新下载。

## 阅读入口

| 入口 | 内容 |
| --- | --- |
| [目录与工作流程](docs/05_workspace_guide_zh.md) | 当前目录职责、保存位置和工作习惯 |
| [实验规范](docs/03_evaluation_protocol_zh.md) | 六组对照、标签字段、指标及来源限制 |
| [保留的演示](reports/demos/README.md) | 最后六组开发演示和现场演示 |
| [论文](thesis/README.md) / [汇报](reports/README.md) | 俄文草稿、开题材料和学校文件 |
| [参考资料](references/README.md) | 文献、阅读笔记、许可与学校要求 |
| [AI 工作约定](AGENTS.md) | 后续助手应先阅读的项目说明 |

