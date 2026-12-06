# literature-translation 使用与方法说明

英文学术文献 PDF → 中文的可核验翻译 Skill。核心机制：术语表锁定（术语稳）、段号双语对照（段落全）、五类关系自检（关系准）、逐段指回原文（可核验）。

## 依赖与安装

| 依赖 | 版本 | 安装 | 用途 |
|-|-|-|-|
| Python | ≥3.8（仅标准库） | 系统自带 | 运行 scripts/ 下三个脚本 |
| pdftotext | poppler-utils 任意近期版本 | `apt install poppler-utils` / `conda install -c conda-forge poppler` | PDF 文本层提取 |

无第三方 Python 包依赖；无网络依赖；全部脚本 UTF-8、确定性输出，失败时非零退出。

## 输入要求

- 有文字层的英文学术 PDF（期刊论文、预印本、会议论文）。扫描件需先做 OCR 生成文字层（本 Skill 不做 OCR）。
- 翻译目标语言：中文。全文或明确段落区间均可，区间需在结果 `scope` 中声明。

## 调用步骤

1. **提取文本层**：`pdftotext <input.pdf> work.txt`，确认文本量充足。
2. **候选术语**：`python3 scripts/extract_terms.py <input.pdf> > candidates.json`，结合全文阅读筛选术语。
3. **锁定译名**：为每个术语定唯一中文译名，写入运行时 `glossary.json`（格式见 `references/glossary-format.md`）。
4. **草稿分段**：`python3 scripts/segment_paragraphs.py <input.pdf> > draft_segments.json`；按 SKILL.md「定稿还原清单」复核，定稿段号 `P-NNN`。
5. **逐段对照翻译**：长文按「区块化推进与断点续译」执行；每区块产出双语段落 JSON 并立即落盘。
6. **自检**：`python3 scripts/check_fidelity.py <bilingual_records.json> > fidelity_report.json`，被标记段落在对照文本末尾加 `[需人工确认: 具体差异]`。
7. **汇总输出**：写 `result.json`（`case_id`/`status`/`scope`/`outputs`/`sources`/`uncertainty`，schema 见 `references/alignment-format.md`）。

## 输出解释

| 文件 | 内容 |
|-|-|
| `glossary.json` | 锁定术语表（`terms`）+ 待确认冲突（`pending`） |
| 对照文本 | 逐段 `[段号] 原文 | 译文`，标记段末尾带 `[需人工确认: …]` |
| `bilingual_records.json` | 机读记录：`paragraphs`（含 `self_check`）+ `omitted_blocks` |
| `fidelity_report.json` | 五类检查逐段结果与汇总 |
| `result.json` | 运行状态、范围、证据定位、不确定性清单 |

## 关键方法

术语一致性靠"运行时术语表 + 强制查表 + 冲突入 pending"执行，而非提示词约束；段落完整性靠"草稿切分 + 语义定稿 + `omitted_blocks` 登记"双向核验；关系保真靠五类确定性比对（数字/单位/否定/限定/引用编号），只标记不修正。

## 适用场景与限制

- 适用：期刊论文等结构化学术文献的英译中，尤其需要术语一致与结果可复核的场景。
- 限制：不做 OCR；否定/限定为启发式比对，有误报（如 glabrous→"无毛"类隐性否定），由人工裁决；单字母单位（m/g/L）不比；版式表格可能只提取到表题（此时按异常表声明，不补写表体）。

## 失败处理与自查

- 异常固定话术与状态规则见 SKILL.md「异常处理与降级路径」；任何异常下状态为 `无法判断` 或 `部分完成` 并附原因。
- 自查清单：① `fidelity_report.json` 的 `flagged_ids` 是否都已人工裁决；② 译文中是否出现禁用变体（对照 `glossary.json` 检索）；③ 段落覆盖率 = 定稿段数 + `omitted_blocks` 条数 与原文页/节结构相符；④ `result.json` 的 `uncertainty` 非空声明完整。

## 维护

`glossary.json` 为运行时产物，不在 Skill 内预置任何文献术语；脚本变更需保持确定性输出与非零退出约定；格式约定见 `references/`。
