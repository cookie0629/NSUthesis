# 开发与现场演示

更新：2026-11-23。保留同一批 17 个 OCCT 来源、159 个片段和十道英文开发题上的最后六组运行。每个目录包含 `manifest.json`、`retrieval.jsonl` 和 `summary.json`。

| 方法 | 保留的运行 |
| --- | --- |
| K | [20261030T100348Z_k_4f870cd3](20261030T100348Z_k_4f870cd3/manifest.json) |
| V | [20261030T100351Z_v_d23c1522](20261030T100351Z_v_d23c1522/manifest.json) |
| H | [20261030T100356Z_h_0c001ece](20261030T100356Z_h_0c001ece/manifest.json) |
| H+T | [20261030T100400Z_h+t_bdac2912](20261030T100400Z_h+t_bdac2912/manifest.json) |
| H+R | [20261030T100404Z_h+r_0a178e62](20261030T100404Z_h+r_0a178e62/manifest.json) |
| H+T+R | [20261030T100408Z_h+t+r_af8b74f4](20261030T100408Z_h+t+r_af8b74f4/manifest.json) |

术语扩展和关系增强的原始 trace 均在逐题结果中。返回结果数、共同词项或案例排序不能替代相关性指标。旧版和重复的 14 个演示目录及三份 smoke 输出已删除，不再作为当前证据入口。

## 现场演示

- [总文档附录 D.2](../../thesis/Stage1_RU_ZH.docx)：约 3–4 分钟，使用 SameParameter、边容差和有效性案例。
- [保存的现场查询结果](frozen_live_demo.json)：包含原问题、扩展项、关系路径、片段和来源定位。

命令：

```powershell
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge validate
& .\.venv\Scripts\python.exe -B -m nurbs_knowledge search --method 'H+T+R' --query 'SameParameter edge tolerance validity' --top-k 5
```

## 正式实验

英文正式检索、统一标签和计算结果见 [实验入口](../../experiments/README.md)。本目录保留十道开发题的运行记录。俄语翻译案例见 [总文档附录 C](../../thesis/Stage1_RU_ZH.docx)。
