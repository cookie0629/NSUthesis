# 汇报与学校材料

## 第一阶段答辩

[俄文投影 PPT](slides/Defense_Stage1_RU.pptx) · [逐页中俄讲稿](stages/Defense_RU_ZH.docx) · [中俄总文档](../thesis/Stage1_RU_ZH.docx)

11 页，按约十分钟排练。第 2–3 页解释面板恢复与接缝，第 4 页用 [SameParameter 实际记录](demos/frozen_live_demo.json) 演示，第 7–9 页讲正式结果和正反案例。第 10 页单列俄语探索。讲稿一页对应一张幻灯片。

| 其他材料 | 用途 |
| --- | --- |
| [俄文阶段 PDF](stages/stage_report_ru.pdf) · [原八页汇报](slides/stage_results_ru.pptx) | 保留 11 月 24 日的阶段版本 |
| [总文档导航](../thesis/README.md) | 附录 A 为阶段记录，C 为翻译实验，D 为现场演示与测试协议，E 为开题讲稿与答问，F 为学期报告 |
| [演示与运行记录](demos/README.md) | 开发演示、原文定位和扩展路径 |

## 开题与学校原件

| 材料 | 内容 |
| --- | --- |
| [俄文开题汇报 PDF](slides/VKR_Zhao23216.pdf) | 十页，研究问题、技术路线和预期结果 |
| [VKR 俄文批注填写版](stages/Zhaosongtao_09.03.01_PIiKN_VKR_annot_filled.docx) | 历史摘要；专业字段与新实习模板存在差异，原件保留，当前实习使用已确认的新模板专业 |
| [第 7 题技术任务书](stages/Задание_7/ТЗ_Чжао.docx) | 2026-11-24 按 ГОСТ 重写的俄文课程作业，批准页保留必要签署栏 |
| [第 8 题带批注原稿](stages/Задание_8/ТЗ_Анисимов.docx) | Анисимов 的 ТЗ 副本，含 8 条俄文 Word 批注；原稿保留在第 7 题目录 |
| [第 8 题评审书](stages/Задание_8/Рец_Анисимов_Чжао.docx) | Чжао Сунтао 于 2026-12-04 完成，五分制评为 4 分；未分配配对号，按作者姓氏命名 |

## 第二阶段实习（2027）

**供导师审阅的材料为[附件 1 工作进度表](practice_2027/План-график_Чжао.docx)**。仅填写 «Совместный рабочий план-график» 的五列表格，其余栏位保留学校原样。八项安排覆盖 2027-01-19 至 03-09，材料在 03-08 前完成。阶段 2.3 比较向量模型，阶段 2.4–2.5 实现并检验上下文约束。尚待导师确认和实际签署。

[中文实施计划](../docs/01_research_plan_zh.md) · [学校要求与模板来源](../references/school/requirements.md)。必要签名、实际日期、任命及未知实践负责人栏位保留。原附件 2、3 留待实践结束后据实生成报告与导师评价。

## 重建历史材料

[开题 PDF](tools/build_committee_proposal_pdf.py)与[阶段 PDF](tools/build_stage_report_pdf.py)使用 ReportLab。后者从总文档内核对并读取原始报告，正文的后续修改不会改写历史报告。[旧八页幻灯片脚本](tools/build_stage_slides.mjs) 使用本地 Artifact Tool，环境变量 `VK_STAGE_ARTIFACT_TOOL` 指向 `artifact_tool.mjs`，参数为新 PPTX 路径与可选预览目录。新版答辩稿直接在 PowerPoint 中编辑。

[实习脚本](tools/build_practice_documents.py)只用于在新目录重建早期任务书、申请与导师消息草稿。当前进度表单独基于[学校附件 1](<../实习模板/Прил 1_ИЗ на практику_Бакалавриат_КНиС_ПТ_8 семестр.docx>)编辑。
