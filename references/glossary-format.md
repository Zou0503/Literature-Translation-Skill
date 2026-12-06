# glossary.json 格式约定

`glossary.json` 是**运行时为当前输入文献生成**的术语表文件，写在当前工作目录下（建议 `/app/output/glossary.json` 或任务指定的工作目录）。Skill 自身不预置任何具体文献的术语条目；每次运行针对输入 PDF 重新抽取、重新锁定。

## 顶层结构

```json
{
  "source_file": "输入 PDF 文件名",
  "created_at": "ISO-8601 时间戳",
  "extraction_scope": ["title", "abstract", "body", "captions"],
  "terms": [],
  "pending": []
}
```

## terms 数组：已锁定术语

每个元素一个术语，字段如下：

| 字段 | 类型 | 说明 |
|-|-|-|
| `term` | string | 英文术语原文，以正文实际拼写为准（保留连字符、大小写） |
| `zh` | string | 锁定的中文译名，全篇唯一 |
| `source_locations` | string[] | 该术语出现的位置类别，取值：`title` / `abstract` / `body` / `caption` |
| `status` | string | 固定为 `locked`；锁定后不得在本轮运行中改写 |
| `note` | string | 可选，记录定名依据（如"沿用领域通行译名"） |

示例（仅为格式示意，非任何文献的实际术语表）：

```json
{
  "term": "dichotomous key",
  "zh": "二歧检索表",
  "source_locations": ["body", "caption"],
  "status": "locked",
  "note": "植物分类学通行译名"
}
```

## pending 数组：待确认清单

翻译过程中发现某术语出现了与锁定译名不同的候选译法时，**不得直接替换**，追加一条 pending 记录：

| 字段 | 类型 | 说明 |
|-|-|-|
| `term` | string | 对应已锁定术语的原文 |
| `locked_zh` | string | 当前锁定译名 |
| `variant_zh` | string | 观察到的新译法 |
| `location` | string | 新译法出现的位置（页码或段号） |
| `note` | string | 冲突背景，如"上下文指向另一含义" |

运行结束时，pending 数组原样写入结果文件，供人工裁决。
