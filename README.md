# 面向 NURBS 曲面建模与恢复的本体增强知识检索

论文题目为 **Разработка средств поддержки онтологически обогащённого поиска знаний для моделирования и восстановления NURBS-поверхностей**。

第一阶段技术工作已收尾，具备汇报和答辩条件，正式考核与签署按实际办理。第二阶段计划为 **2027-01-19—03-09**：深入掌握课题相关 OCCT，研究上下文约束扩展，补充新测试与实际使用验证。[计划](docs/01_research_plan_zh.md) · [任务书、申请和导师汇报](reports/README.md#第二阶段实习2027)

在 OCCT 7.9.0 文档中检索 NURBS 曲面的技术证据，返回原文、文件和行号。30 道英文测试题中，向量检索的 nDCG@10 最高（0.73874）。组合增强与混合基线的平均差为 +0.00018。[结果与局限](thesis/chapters/06_results_ru.md)

| 阅读入口                                                | 内容                                 |
| --------------------------------------------------- | ---------------------------------- |
| [俄文论文](thesis/README.md)                            | 七章阶段初稿、书目和附属材料                       |
| [汇报与学校材料](reports/README.md)                        | 阶段 PDF、PowerPoint、技术测试协议、现场演示、开题材料 |
| [实验与评分](experiments/README.md)                      | 冻结输入、原始排序、唯一标签、指标、图表和复算命令          |
| [复现说明](docs/06_running_zh.md)                       | 本地环境、六组搜索与评分操作                     |
| [项目状态](docs/project_status.md) · [待办](docs/todo.md) | 当前交付和剩余事项                          |

在项目根目录执行以下命令。

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query 'SameParameter edge tolerance validity' --top-k 5
& .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

后续维护遵循 [AI 工作约定](AGENTS.md) 和 [目录说明](docs/05_workspace_guide_zh.md)。
