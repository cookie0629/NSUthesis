# 检索系统：安装、运行与复现

更新：2026-11-23。已实测 Windows、Python 3.13.17。K 使用标准库；V、H 和本体增强方法依赖固定版本的本地 ONNX E5。俄英翻译使用独立固定版本的 Marian 模型和本地 CPU。548 条标签已统一到 `human_judgments.jsonl`，实际来源包含 AI 补标／复核；尚未计算正式指标。

## 环境

当前可直接使用项目内 `.venv\Scripts\python.exe`，无需激活。它基于 `.runtime\nuget-python313\tools\python.exe`，来源为 Python 官方 NuGet 分发包。下载地址、时间和 SHA-256 见 `references/literature/verification/python_runtime.json`。

Python Launcher 中原有 3.13 注册路径无法启动。曾尝试官方签名安装器并显式指定项目目录，但安装器日志显示沿用了旧安装记录，返回 0 后项目目标仍没有解释器，因此该尝试不作为成功安装。没有继续修复系统注册项；改用直接解包的运行时。不要使用 `py -3.13` 作为本次复现命令。

如需重建 `.venv`，先确保项目中的 NuGet 运行时存在，再从项目根目录运行：

```powershell
& .\scripts\setup_environment.ps1
```

脚本用 Python 3.13 创建本地虚拟环境，并在其 site-packages 中添加指向本项目 `src` 的 `.pth` 文件。此注册方式不需要下载打包依赖；移动整个项目后需重新运行脚本。项目不依赖全局 `PYTHONPATH`。如果本地运行时不存在，脚本尝试已安装的 `py -3.13`，无法运行时明确失败。

重新获取运行时可从 [Python 官方 Windows 说明](https://docs.python.org/3.13/using/windows.html#the-nuget-org-packages)确认 NuGet 分发方式，下载 `python` 包 3.13.17 并解包到上述目录。运行时及安装包被 `.gitignore` 排除，不能只复制项目源码就假定环境已经存在。

## 日常命令

以下命令均在 `F:\thesis` 执行：

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --query "knot multiplicity continuity" --top-k 5
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --query "surface tolerance" --output reports/demos/my_search.json
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge demo
& .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

首次使用向量和翻译功能，还需在 `.venv` 安装 `requirements-vector.txt` 和 `requirements-translation.txt`，运行 `scripts/download_model.py` 与 `scripts/download_translation_model.py`，然后执行：

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge prepare-index
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method V --query "surface singularity"
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query "SameParameter edge tolerance" --top-k 5
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge demo --method 'H+R'
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge translate --query "Как проверить поверхность?"
```

六组 `--method` 为 `K`、`V`、`H`、`H+T`、`H+R`、`H+T+R`。K 是 BM25，V 是 E5 余弦，H 是等权 RRF；T 最多三项术语，R 只从原问题链接概念并沿有原文证据的一跳关系回取片段。增强组每题最多融合 100 个候选，预留的扩展位置未用完时由原始 H 结果补足。`trace` 记录概念、扩展词、关系路径和实际候选数。

`search` 输出 JSON，包含原始问题、排名、原文、得分、来源标题、链接和行号；`--output` 拒绝覆盖已有文件。`demo` 使用十道英文开发题，每次创建独立目录，保存 manifest、逐问题结果与路径。返回条数不是准确率、召回率或相关性判断。

退出码：0 表示命令正常完成（包括无匹配）；1 表示语料或问题校验失败；2 表示参数、配置、输出文件等错误。空问题或纯标点问题报错；无共同词项的有效问题返回 `no_match` 和空列表。

## 数据重建

原始下载默认不进入 Git，完整原文目前保存在 `data/raw/occt-7.9.0/`。若缺失，可联网重新获取：

```powershell
& .\.venv\Scripts\python.exe -B scripts/fetch_research_sources.py
& .\.venv\Scripts\python.exe -B scripts/build_occt_corpus.py
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
```

下载脚本保留成功和失败状态，不绕过 HTTPS 证书校验。构建脚本要求下载提交与片段选择中的固定提交一致；核对原始文件及许可哈希后才写出来源登记和片段。已有运行目录不会被重建命令修改。重新下载会更新工作区的获取时间和书目核验清单，应保留需要比较的旧清单副本。

当前校验器支持固定 GitHub URL 加 `#Lstart-Lend` 的源码注释定位，并逐字比对原文。网页锚点、PDF 页码等不能直接混入现有格式。语料重建会覆盖人工复核状态；正式复核后应保留冻结快照，不再重建。

## 排序与限制

每个片段的正文单独参与 BM25；标题是定位元数据，不参与打分。文档与查询均执行 NFKC、casefold 和 Unicode `\w+` 分词，保留下划线；不做停用词过滤或词干化。原文仅移除 `//!` 标记并统一换行和 NFC，以保留引用内容。

采用 `idf = log(1 + (N - df + 0.5)/(df + 0.5))`，`k1=1.5`，`b=0.75`。查询词去重，文档长度以本程序词项数计算，不能等同于嵌入模型 token 数。按得分降序、片段 ID 升序排序，仅保留正分结果。参数是初始默认值，未调优。

开发演示计时包含查询编码与排序，不含启动和索引构建。正式运行预热后重复三次，保存每次耗时与中位数。项目负责人整体认可来源、本体、30 道测试题和十组俄英配对题后，`freeze` 已生成 `experiments/protocols/freeze_20261030T100547Z_de7c5f9f/freeze.json`。`eval-run` 的 180 条英文结果保留在原正式运行目录，548 条盲化片段及池清单保持原样。`translate-pairs --freeze ...` 已单列运行，不并入英文主比较。

唯一现用标签为 [human_judgments.jsonl](../experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl)，保留原六字段并增加 `author="zhao"`；`annotator` 记录实际来源。旧页面、空模板和过程副本已删除，无需继续在页面中手工填写。后续评分先适配现有程序固定的 `human_labels_complete` 状态和来源说明，再以 `--labels experiments/runs/formal_20261030T100656Z_b37dc5fd/human_judgments.jsonl` 计算指标；本轮未执行。方法和局限见 [实验规范](03_evaluation_protocol_zh.md)。
