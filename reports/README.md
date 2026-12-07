# 汇报与学校材料

## 阶段结果

| 材料                                                                                | 内容                    |
| --------------------------------------------------------------------------------- | --------------------- |
| [俄文阶段 PDF](stages/stage_report_ru.pdf) · [Markdown 源稿](stages/stage_report_ru.md) | 六组结果、升降案例和局限          |
| [俄文 PowerPoint](slides/stage_results_ru.pptx)                                     | 八页，包含可编辑的指标表          |
| [技术文档与测试协议](stages/technical_acceptance_ru.md)                                    | 程序说明、操作手册、实测结果及人工计时方案 |
| [现场演示稿](demos/live_demo_guide_ru.md) · [开发演示](demos/README.md)                    | 查询操作、来源跳转和扩展路径        |
| [俄语翻译探索](stages/translation_exploration_ru.md)                                    | 译文、排序一致度及标签覆盖         |

## 开题与学校原件

| 材料 | 内容 |
| --- | --- |
| [俄文开题汇报 PDF](slides/VKR_Zhao23216.pdf) | 十页，研究问题、技术路线和预期结果 |
| [俄文演讲稿](stages/VKR_committee_proposal_speech_ru.md) / [中文逐页讲解](stages/VKR_committee_proposal_explainer_zh.md) | 约十分钟，逐页对应 |
| [VKR 俄文批注填写版](stages/Zhaosongtao_09.03.01_PIiKN_VKR_annot_filled.docx) | 历史摘要；专业字段与新实习模板存在差异，原件保留，当前实习使用已确认的新模板专业 |
| [第 7 题技术任务书](stages/Задание_7/ТЗ_Чжао.docx) | 2026-11-24 按 ГОСТ 重写的俄文课程作业，批准页保留必要签署栏 |
| [第 8 题带批注原稿](stages/Задание_8/ТЗ_Анисимов.docx) | Анисимов 的 ТЗ 副本，含 8 条俄文 Word 批注；原稿保留在第 7 题目录 |
| [第 8 题评审书](stages/Задание_8/Рец_Анисимов_Чжао.docx) | Чжао Сунтао 于 2026-12-04 完成，五分制评为 4 分；未分配配对号，按作者姓氏命名 |

## 第二阶段实习（2027）

第一阶段已完成技术收尾，正式答辩、评定与签署按实际办理。第二阶段为 2027-01-19—03-09，材料在 03-08 前完成；以下为待导师审阅和签署的材料，未代发，未填写未来考核结论。

| 材料 | 用途 |
| --- | --- |
| [个人任务书](practice_2027/Индивидуальное_задание_Чжао.docx) | 学校附件 1，含具体要求、阶段成果和七项能力指标 |
| [实习申请](practice_2027/Заявление_на_практику_Чжао.docx) | 学校附件 4，拟赴 ИСИ СО РАН 人工智能实验室 |
| [导师汇报与可发送消息](practice_2027/Сообщение_руководителю_Чжао.docx) | 第一阶段实际成果、第二阶段安排、保留论文题目建议及待确认事项 |

[中文实施计划](../docs/01_research_plan_zh.md) · [学校要求与模板来源](../references/school/requirements.md)。必要签名、实际日期、任命及未知实践负责人栏位保留。原附件 2、3 留待实践结束后据实生成报告与导师评价。

## 修改与重建

生成入口为 [开题 PDF](tools/build_committee_proposal_pdf.py)、[阶段 PDF](tools/build_stage_report_pdf.py) 和 [阶段幻灯片](tools/build_stage_slides.mjs)。阶段 PDF 使用 ReportLab。幻灯片由本地 Artifact Tool 生成，将 `VK_STAGE_ARTIFACT_TOOL` 指向其 `artifact_tool.mjs`，传入新 PPTX 路径。第二个可选参数为逐页预览目录。

三份实习 Word 的生成入口为 [实习文档构建脚本](tools/build_practice_documents.py)，使用附带的文档 Python 运行时（`lxml`、`python-docx`）。默认写入 `reports/practice_2027/`；重建时先用 `--output-dir` 指向临时目录比较，避免覆盖用户后来修改的签字材料。附件 1、4 只替换包内正文，学校原始模板及其他包部件保持不变。

## 历史写作记录

- [2026-10-22 周报](weekly/2026-10-22_weekly_zh.md)与[约五分钟俄文汇报稿](stages/2026-10-22_bm25_brief_ru.md)。
- [2026-10-06 周报](weekly/2026-10-06_weekly_zh.md)与[初始俄文讲稿](stages/2026-10-06_setup_brief_ru.md)。
