# 汇报与学校材料

## 阶段结果

| 材料 | 内容 |
| --- | --- |
| [俄文阶段 PDF](stages/stage_report_ru.pdf) · [Markdown 源稿](stages/stage_report_ru.md) | 六组结果、升降案例和局限 |
| [俄文 PowerPoint](slides/stage_results_ru.pptx) | 八页，包含可编辑的指标表 |
| [技术文档与测试协议](stages/technical_acceptance_ru.md) | 程序说明、操作手册、实测结果及人工计时方案 |
| [现场演示稿](demos/live_demo_guide_ru.md) · [开发演示](demos/README.md) | 查询操作、来源跳转和扩展路径 |
| [俄语翻译探索](stages/translation_exploration_ru.md) | 译文、排序一致度及标签覆盖 |

## 开题与学校原件

| 材料 | 内容 |
| --- | --- |
| [俄文开题汇报 PDF](slides/VKR_committee_proposal_ru.pdf) | 十页，意义、目标、任务、阶段和预期结果 |
| [俄文演讲稿](stages/VKR_committee_proposal_speech_ru.md) / [中文逐页讲解](stages/VKR_committee_proposal_explainer_zh.md) | 约十分钟，逐页对应 |
| [VKR 俄文批注填写版](stages/Zhaosongtao_09.03.01_PIiKN_VKR_annot_filled.docx) | 现有 Word 成品，最终论文统计及签名日期留空 |
| [第 7 题技术任务书](stages/Задание_7/ТЗ_Чжао.docx) | 2026-11-24 按 ГОСТ 重写的俄文课程作业，批准页保留必要签署栏 |

## 修改与重建

生成入口为 [开题 PDF](tools/build_committee_proposal_pdf.py)、[阶段 PDF](tools/build_stage_report_pdf.py) 和 [阶段幻灯片](tools/build_stage_slides.mjs)。阶段 PDF 使用 ReportLab。幻灯片由本地 Artifact Tool 生成，将 `VK_STAGE_ARTIFACT_TOOL` 指向其 `artifact_tool.mjs`，传入新 PPTX 路径。第二个可选参数为逐页预览目录。

## 历史写作记录

- [2026-10-22 周报](weekly/2026-10-22_weekly_zh.md)与[约五分钟俄文汇报稿](stages/2026-10-22_bm25_brief_ru.md)。
- [2026-10-06 周报](weekly/2026-10-06_weekly_zh.md)与[初始俄文讲稿](stages/2026-10-06_setup_brief_ru.md)。

这些文稿保留其当时状态；不能把其中的计划、旧运行位置或完成数目作为当前状态。没有实际提交记录，不写成已经向导师或学校提交。
