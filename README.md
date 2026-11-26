# 面向 NURBS 曲面建模与恢复的本体增强知识检索

论文题目为 **Разработка средств поддержки онтологически обогащённого поиска знаний для моделирования и восстановления NURBS-поверхностей**。

项目用固定版本的 OCCT 文档检索可追溯的技术证据。30 道英文测试题中，V 的 nDCG@10 最高（0.73874）。组合增强比混合基线高 0.00018，4 题改善、4 题下降、22 题持平。评分使用经作者确认审核的 548 条 AI 协助标签，具体来源见实验规范。

| 阅读入口 | 内容 |
| --- | --- |
| [俄文论文](thesis/README.md) | 七章正文、书目和附属材料 |
| [汇报与学校材料](reports/README.md) | 阶段 PDF、PowerPoint、技术测试协议、现场演示、开题材料 |
| [实验与评分](experiments/README.md) | 冻结输入、原始排序、唯一标签、指标、图表和复算命令 |
| [复现说明](docs/06_running_zh.md) | 本地环境、六组搜索与评分操作 |
| [项目状态](docs/project_status.md) · [待办](docs/todo.md) | 当前交付和剩余事项 |

在项目根目录执行以下命令，使用现有的 Python 环境。

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query 'SameParameter edge tolerance validity' --top-k 5
& .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

后续维护遵循 [AI 工作约定](AGENTS.md) 和 [目录说明](docs/05_workspace_guide_zh.md)。
