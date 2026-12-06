# 双语对照输出格式约定

逐段翻译的产物分两层：人读的对照文本与机读的结构化记录，二者段号一一对应。

## 段号规则

- 段号格式 `P-NNN`（三位数字，从 `P-001` 顺序编号），覆盖标题、摘要、正文、图注、表注全部文本单元。
- `scripts/segment_paragraphs.py` 的输出是**草稿切分**：Agent 必须复核语义边界，拆分被误并的块（脚本会对超长块标 `needs_resplit`）、合并被误断的段，**定稿后**再按阅读顺序分配段号。段号写入输出后不得复用；若修订时发现切分错误，被撤销的段号留空，新段落取新号。
- 跨页、跨栏的段落合并为**一个逻辑段落**，共用一个段号；`pages` 字段记录全部来源页码。不得因分页而重复输出，也不得漏掉任何一页的内容。
- 页眉、页脚、版权行、DOI/URL 行、"Peer review under the responsibility of …" 等版式 boilerplate **不计入正文段落**，但必须在结构化输出的 `omitted_blocks` 数组中逐条登记（原文 + 页码 + 剔除理由），保证"不漏段"可以被核验。
- 每个段号在结构化记录中保留原文全文，使任何一段译文都能指回原文。

## 对照文本（人读）

每段一行（或一节），格式：

```
[P-007] The appropriate goal is therefore not a single final translated flora.… | 因此，恰当的目标不是一部单一的最终版译志。…
```

即 `[段号] 原文首句… | 译文首句…`。段落较长时可全文排印，但段号与竖线分隔符必须保留。

## 结构化记录（机读）

输出为 JSON 对象：`paragraphs` 数组每段一条，另有 `omitted_blocks` 数组登记被剔除的 boilerplate：

```json
{
  "paragraphs": [ … ],
  "omitted_blocks": [
    {"text": "Plant Diversity 48 (2026) 855–859", "pages": [1, 2, 3, 4, 5], "reason": "页眉，非正文内容"}
  ]
}
```

`paragraphs` 中每段一条：

```json
{
  "id": "P-007",
  "pages": [2],
  "source": "原文全文",
  "translation": "译文全文",
  "glossary_terms_used": ["flora"],
  "self_check": {
    "needs_human_review": false,
    "differences": []
  }
}
```

| 字段 | 说明 |
|-|-|
| `id` | 段号，与对照文本一致 |
| `pages` | 来源页码（跨页段多个页码） |
| `source` / `translation` | 原文与译文全文 |
| `glossary_terms_used` | 本段命中的 `glossary.json` 锁定术语，用于核验术语一致性 |
| `self_check.needs_human_review` | 自检标记；任一检查项不匹配为 `true` |
| `self_check.differences` | 差异描述数组，对应人读文本末尾的 `[需人工确认: …]` 标记 |

`self_check` 字段由自检规则填充；未运行自检时置 `null` 并在结果中说明，不得伪造"已通过"。

## 运行结果（result.json）

每次运行写一份 `result.json`，字段如下：

| 字段 | 说明 |
|-|-|
| `case_id` | 输入标识（文件名或评测案例 ID） |
| `status` | `成功` / `部分完成` / `无法判断`，判定规则见 SKILL.md 异常处理章节 |
| `scope` | 实际翻译的段落区间（如"标题、摘要、第 I 节、全部图注"）；全文翻译则写"全文" |
| `outputs` | 产物文件路径：`glossary`、对照文本、结构化记录、自检报告 |
| `sources` | 定位说明：段号规则、页码来源（如"P-001–P-004 对应第 1–2 页"） |
| `uncertainty` | 不确定性清单：术语 pending 条数、被标 `[需人工确认]` 的段号、未译项及原因；无则为空数组，不得省略该字段 |
