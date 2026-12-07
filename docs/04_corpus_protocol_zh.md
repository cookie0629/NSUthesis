# 来源登记与语料规范

## 当前语料

正式语料包含 17 个 OCCT 7.9.0 头文件中的 159 个注释片段。来源登记记录固定提交、文件哈希、许可和使用范围。新增来源须核对许可与版本后才能纳入索引。[来源登记](../data/sources/registry.jsonl) · [首批核查记录](07_first_corpus_review_zh.md)

## 来源记录字段

`source_id`、`title`、`publisher`、`canonical_url`、`retrieved_at`、`language`、`product_version`、`license_name`、`license_url`、`permission_status`、`permitted_use`、`local_path`、`content_sha256`、`notes`。

`permission_status` 取 `pending`、`approved`、`excluded`；`approved` 需记录许可或授权依据以及允许的使用范围。待核实来源先登记，暂不进入正式索引。对只允许本地研究使用的内容，不打包公开发布。访问日期必须使用实际取得资料的日期。

## 片段字段与切分

每个片段包含 `chunk_id`、`source_id`、`section_title`、`locator`、`text`、`language`、`product_version` 和 `content_sha256`。当前校验器通过固定提交的 GitHub URL 和行号定位原文。片段继承来源的许可状态。

按完整的 API 注释和段落选取原文行。构建时去除注释标记，保留大小写、公式和限定条件。E5 输入连同前缀用模型 tokenizer 校验，最多 512 token。[选段配置](../configs/occt_excerpt_selection.json)

## 质量关卡

1. 来源、许可处理、版本和定位字段齐全。
2. 随机检查至少 10% 的片段，且每个来源至少检查一个；确认无断句导致的条件丢失、代码破坏或定位错误。
3. 记录五类问题的覆盖情况，不为凑数量复制相似页面。
4. 诊断关系必须有证据片段和适用条件，不能把论坛猜测或模型生成内容直接当成技术事实。
5. 冻结前保存来源列表、失败列表、片段总数、去重数量和文件哈希。

## 术语和关系的审核

当前本体记录 34 个概念和 22 条关系。概念包含 ID、名称、别名和证据。关系记录类型、方向和原文证据。检索只沿一跳向外关系查找。

词表中的同义词必须指向同一概念；相关但不等价的词不能当作同义词。诊断边表达可能性，不表达充分必要因果。

新增记录的证据可先标为 `pending`，核对片段与原文引句后转为 `evidence_verified`。检索只使用通过证据校验的关系，正式冻结还要求这些记录为 `human_approved`。[本体](../data/ontology/seed.json)
