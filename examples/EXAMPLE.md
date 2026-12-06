# 最小调用示例（示意输出，非正式案例结果）

## 输入

`1_Stefanie Dencks_2025_Super-Resolution_Ultrasound_….pdf`（IEEE Trans. UFFC, 2025, 19 页双栏综述；评测时由平台提供实际案例 PDF）。

## 调用方式

```bash
pdftotext input.pdf work.txt
python3 scripts/extract_terms.py input.pdf > candidates.json
python3 scripts/segment_paragraphs.py input.pdf > draft_segments.json
# Agent 阅读全文 → 定名写 glossary.json → 复核定稿段号 → 逐段对照翻译（本示例为明确段落区间）
python3 scripts/check_fidelity.py bilingual_records.json > fidelity_report.json
# 汇总写 result.json
```

## 示意输出（本目录文件，均为示例）

- `glossary.json`：34 条锁定术语 + 2 条待确认冲突（tracking：跟踪/追踪；resolution：分辨率/分辨力）；
- `bilingual_alignment.md`：8 段对照（标题、摘要、索引词、引言前两段、图 1–3 图注），P-005、P-007 带 `[需人工确认: …]` 标记；
- `bilingual_records.json`：机读记录，含 6 条 `omitted_blocks` 登记；
- `fidelity_report.json`：8 段自检，2 段标记及具体差异；
- `result.json`：状态 `部分完成`（定义为段落区间的示例运行），含范围与不确定性声明。

以上输出仅说明接口与完整使用流程，不代表平台固定案例的正式结果。
