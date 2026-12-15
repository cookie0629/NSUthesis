# 第一阶段论文与研究记录

[打开中俄总文档](Stage1_RU_ZH.docx) · [答辩 PPT](../reports/slides/Defense_Stage1_RU.pptx) · [逐页讲稿](../reports/stages/Defense_RU_ZH.docx)

总文档第 2 页有可跳转目录，也可使用 Word 导航窗格。页码按本机 Word 的 A4 预览列出。

| 位置 | 内容 |
| --- | --- |
| 第 3–10 页 | 第一、二章，问题、目标与方法综述 |
| 第 11–16 页 | 第三至五章，语料、本体、系统实现、实验与标注方法 |
| 第 17–20 页 | 第六、七章，六组对照、案例、局限与结论 |
| 第 21–25 页 | 附录 A、B，初始计划、两次周报、选材规则、书目与阅读笔记 |
| 第 26–27 页 | 附录 C，十组俄语问题、实际译文与重合情况 |
| 第 28–31 页 | 附录 D，运行说明、演示、任务书第 8 节实测及第 6.2 项计时方案 |
| 第 32–36 页 | 附录 E，开题时的十页讲稿、示意图和答问 |
| 第 37–39 页 | 附录 F，11 月 24 日阶段报告中俄对照 |

[实验原始记录](../experiments/README.md)与[统一书目](../references/bibliography.bib)保留原位。正式毕业论文的版式以学校最终模板为准。

## 保存与核对

正文按段翻译，附录合并同题内容。DOCX 内的自定义 XML 另存 27 份 Markdown 原稿和初始计划的历史段，含路径、原始字节和各自的 SHA-256。可通过下列只读命令在项目根目录列出并验证。将最后一行换成 `print(raw.decode("utf-8-sig"))` 即可查看原文。工作记录也包含在文件内，对外提交时按学校要求另存所需章节。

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

归档反映合并时的原稿，修改正文不会改变旧版本。使用会丢弃自定义 XML 的编辑器时请另存副本。阶段 PDF 的生成器读取归档中的原始俄文报告。
