# 复现脚本

从项目根目录运行，日常命令见 [运行说明](../docs/06_running_zh.md)。业务逻辑在 `src/nurbs_knowledge/`，本目录只保留环境、数据和研究复现入口。

| 用途 | 脚本 |
| --- | --- |
| 创建本地 Python 环境 | `setup_environment.ps1` |
| 获取固定 OCCT 来源并离线重建片段 | `fetch_research_sources.py`、`build_occt_corpus.py` |
| 构建本体、英文测试题和排序前独立证据 | `build_ontology_seed.py`、`build_test_questions_draft.py`、`build_independent_evidence.py` |
| 下载固定版本本地模型 | `download_model.py`、`download_translation_model.py` |
| 获取论文全文与核验书目 | `fetch_open_papers.py`、`fetch_method_metadata.py` |
| 重建材料审核包和独立查找模板 | `make_review_packet.py`、`make_independent_search_template.py` |

现有 11 个 Python 脚本均在原冻结清单中，清理时保留原位；不能仅凭暂时没有调用就删除。建库与草稿构建会更新工作区数据及审核状态，不在已冻结正式材料上随意重跑。模型、运行时和索引已经存在时无需再次下载或构建。

日常校验、检索、开发演示和后续评分使用 `python -m nurbs_knowledge` 命令。已完成的标签不再依赖一次性打包脚本或标注页面，唯一文件位置见 [实验入口](../experiments/README.md)。
