# 面向 NURBS 曲面建模与恢复的本体增强知识检索

论文题目为 **Разработка средств поддержки онтологически обогащённого поиска знаний для моделирования и восстановления NURBS-поверхностей**。

**第一阶段答辩**　[俄文 PPT](reports/slides/Defense_Stage1_RU.pptx) · [逐页中俄讲稿](reports/stages/Defense_RU_ZH.docx) · [第一阶段中俄总文档](thesis/Stage1_RU_ZH.docx)

排练时按讲稿第 1–11 页翻页。总文档第六章有六组结果和具体案例，附录 D 有演示命令及测试协议，附录 F 是学期报告。

**第二阶段实习（2027-01-19 至 03-09）**　[导师审阅用进度表](reports/practice_2027/План-график_Чжао.docx) · [研究计划](docs/01_research_plan_zh.md) · [学校材料](reports/README.md#第二阶段实习2027)

按导师建议，第二阶段计划采用 BGE-M3，分别检验更换向量模型和按几何对象、操作约束本体扩展的效果。研究继续围绕 OCCT，计划用新英文问题和本地原型验证。待导师审阅并确认任务后再启动模型迁移与新实验。

**第一阶段成果**　现有程序在 OCCT 7.9.0 文档中检索技术证据，返回原文、文件和行号。30 道英文测试题中，向量检索（multilingual-e5-small）的 nDCG@10 最高（0.73874）。组合增强与混合基线的平均差为 +0.00018。技术工作已收尾，正式考核和签署按实际办理。[结果与局限见第六章](thesis/Stage1_RU_ZH.docx)

| 阅读入口                                                | 内容                                 |
| --------------------------------------------------- | ---------------------------------- |
| [总文档导航](thesis/README.md)                            | 七章论文中俄对照、六份附录和原稿说明                       |
| [汇报与学校材料](reports/README.md)                        | 阶段 PDF、PowerPoint、技术测试协议、现场演示、开题材料 |
| [实验与评分](experiments/README.md)                      | 冻结输入、原始排序、唯一标签、指标、图表和复算命令          |
| [复现说明](docs/06_running_zh.md)                       | 本地环境、六组搜索与评分操作                     |
| [项目状态](docs/project_status.md) · [待办](docs/todo.md) | 当前交付和剩余事项                          |

以下命令在项目根目录运行，使用第一阶段的本地环境与索引。

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query 'SameParameter edge tolerance validity' --top-k 5
& .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

后续维护遵循 [项目工作约定](AGENTS.md) 和 [目录说明](docs/05_workspace_guide_zh.md)。
