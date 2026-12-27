# 检索系统的安装、运行与复现

已实测 Windows、Python 3.13.17。K 使用标准库。V、H 和本体增强方法依赖固定版本的本地 ONNX E5。俄英翻译使用固定版本 Marian 和 CPU。

## 环境

当前可直接使用项目内 `.venv\Scripts\python.exe`，无需激活。它基于 `.runtime\nuget-python313\tools\python.exe`，来源为 Python 官方 NuGet 分发包。下载地址、时间和 SHA-256 见 `references/literature/verification/python_runtime.json`。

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
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query "SameParameter edge tolerance validity" --top-k 5
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge demo --method 'H+R'
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge translate --query "Как проверить поверхность?"
```

六组 `--method` 为 `K`、`V`、`H`、`H+T`、`H+R`、`H+T+R`。K 使用 BM25，V 使用 E5 余弦，H 使用等权 RRF。T 最多扩展三项术语，R 沿原问题所关联概念的一跳关系回取证据。增强组最终去重池最多 100 条，未用完的扩展位置由 H 的结果补足。`trace` 记录概念、扩展词、关系路径和最终池大小。

`search` 输出 JSON，包含原始问题、排名、原文、得分、来源标题、链接和行号；`--output` 拒绝覆盖已有文件。`demo` 使用十道英文开发题，每次创建独立目录，保存 manifest、逐问题结果与路径。返回条数不是准确率、召回率或相关性判断。

退出码 0 表示成功，1 表示语料或题库校验失败，2 表示参数、配置或输出错误。六组均拒绝空查询和纯标点。K 遇到没有共同词项的合法查询时返回 `no_match` 和空列表，退出码为 0。

[演示结果](../reports/demos/frozen_live_demo.json)的第一条应指向 BRepCheck_Analyzer.hxx 第 138–146 行。六个开发演示目录按方法保存清单、排序和逐题记录。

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

## 重算已有英文结果

用 `score --run-dir ... --labels ... --output-dir ...` 复算。评分只需保存的排序、盲化池、池清单和标签，不需要本地 OCCT 原件、向量模型或索引。旧检索环境的恢复方法见[实验版本记录](../experiments/README.md)。

## 代码与输入

- 主入口为 src/nurbs_knowledge/retrieve/search.py 中的 Retriever.search。ingest、index、retrieve、evaluate 分别负责校验、建库、检索和评估。translate.py 负责本地翻译。
- [数据选择](../configs/occt_excerpt_selection.json)指定片段的原文范围。[来源](../data/sources/registry.jsonl)、[语料](../data/processed/chunks.jsonl)、[本体](../data/ontology/seed.json)和 [审核记录](../references/review/2026-10-30_approval_record.json)按版本对应。
- data/evaluation 中的 test_questions_draft 和 ru_en_pairs_draft 已冻结。independent_evidence 记录排序前独立查找的候选。脚本 build_ontology_seed、build_test_questions_draft 和 build_independent_evidence 仅用于重建副本。
- [书目](../references/bibliography.bib)的核验资料在 references/literature/verification，取得的全文在 fulltext。书目信息已核验不代表全文已读。领域资料入库另核许可和定位。
- 运行自动测试时保留语料、模型和索引。测试覆盖排序、输入边界、许可、哈希、候选池和评分。测试通过只能说明程序满足相应检查。

## 模型迁移与实验版本

下表记录第一阶段实现中的依赖和第二阶段拟改动的位置。当前命令与缓存仍按 E5 工作。BGE-M3 尚未下载或接入。

| 环节 | 第一阶段现状 | 第二阶段实施时核对 |
| --- | --- | --- |
| 模型与输入 | [向量配置](../configs/vector.json)指定 multilingual-e5-small、ONNX CPU、查询和片段前缀、掩码均值池化、L2 归一化。[向量索引](../src/nurbs_knowledge/index/vector.py)从 `models/e5-small/` 加载并核对 [E5 清单](../references/literature/verification/e5_model_manifest.json) | 独立记录 BGE-M3 版本、许可、文件哈希和推理环境。按其密集向量接口核对分词、输入、池化、维度与归一化，先验证开发题 |
| 索引 | `data/indexes/e5-small/<摘要>.npz` 的键包含片段 ID、内容哈希、模型版本和配置 | 在独立模型目录重建索引，核验片段顺序、维度、有限值与缓存哈希。两模型共享同一批原文，保留旧索引 |
| 冻结与运行 | [评估流程](../src/nurbs_knowledge/evaluate/workflow.py)写定 E5 版本、模型清单、六组方法及问题路径，冻结时还校验十组俄英配对题 | 新协议显式记录实际模型、索引、方法和新题集版本，英文主实验与俄语探索分开。另建冻结目录及运行目录 |
| 评分 | [评分器](../src/nurbs_knowledge/evaluate/metrics.py)按原六组校验覆盖，固定计算 H+T+R 与 H 的差值 | 按新运行清单检查各组覆盖，分别计算换模型与加上下文约束的配对差值。比较口径见[研究计划](01_research_plan_zh.md#实验和实际使用验证) |

## 归档检查

[总结](../thesis/Stage1_RU_ZH.docx)内含七章初稿、技术协议等 28 个历史文本条目。scope 为 edited 的条目是编辑版，原阶段版本见 Git 提交 66d146a。原文提取时，在下方循环内打印 raw.decode("utf-8-sig")。编辑 Word 时保留自定义 XML，保存后重新校验。

```powershell
@'
from base64 import b64decode
from hashlib import sha256
from xml.etree import ElementTree as ET
from zipfile import ZipFile
with ZipFile("thesis/Stage1_RU_ZH.docx") as doc:
    items = [s for name in doc.namelist() if name.startswith("customXml/item") and name.endswith(".xml")
             for s in ET.fromstring(doc.read(name)).findall("source")]
    assert len(items) == 28
    for item in items:
        raw = b64decode(item.text, validate=True)
        assert sha256(raw).hexdigest() == item.get("sha256")
        print(item.get("scope"), item.get("path"))
'@ | & .\.venv\Scripts\python.exe -B -
```
