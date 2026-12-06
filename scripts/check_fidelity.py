#!/usr/bin/env python3
"""check_fidelity.py — 双语段落的关系保真自检（只标记，不修正）。

输入：JSON 文件，为段落数组或含 "paragraphs" 键的对象；每段至少含
      {"id": "P-001", "source": "英文原文", "translation": "中文译文"}。
输出：自检报告 JSON 打印到 stdout。

检查项（原文 vs 译文）：
  numbers    数字与范围（含 3–5、(2–)3–5(–7)、小数、百分数），多重集合精确比对；
  units      单位与符号（mm/cm/µm/nm/km/kg/mg/mL/µL/°C/%/×/±/bp/kb 等），计数比对；
  negation   否定提示（not/no/never/without/neither/none/lack/absent…）
             对译文中英否定标记（不/无/未/没有/缺乏…）：有→无或无→有判为不匹配；
  qualifiers 限定词（only/exclusively/at most/at least/approximately…）
             对中文限定标记（仅/只/最多/至少/约…）：同上规则。
  references 引用与编号标记：文献引用 [1]、[2, 3] 按多重集合精确比对；
             图/表引用（Fig. 1 ↔ 图 1；TABLE I ↔ 表 I）与公式编号 (12)
             按计数比对，不一致即标记。

任一不匹配 → 该段 needs_human_review=true 并给出 differences 描述；
否定/限定的数量差异（两侧都有但次数不同）只记入 notes，不触发标记。
本工具不做任何自动修正。

失败时以非零码退出：1=输入错误。
"""
import json
import re
import sys
from collections import Counter

NUM_RE = re.compile(r"\d+(?:\.\d+)?(?:\s*[–—\-]\s*\d+(?:\.\d+)?)?%?")
UNIT_RE = re.compile(
    r"(?<![A-Za-zµμ°])(mm|cm|µm|μm|nm|km|kg|mg|mL|µL|μL|°C|%|×|±|bp|kb|Mb|min"
    r"|Hz|kHz|MHz|dB|ms|µs|μs|fps)"
    r"(?![A-Za-z])")
NEG_SRC_RE = re.compile(
    r"\b(not|no|never|without|neither|nor|none|cannot|can't|lack|lacks|lacked"
    r"|lacking|absent|absence|devoid)\b", re.I)
NEG_ZH_RE = re.compile(r"不|无|没有|未|毫无|缺乏|缺失|缺少|不含|并无|绝不|非")
QUAL_SRC_RE = re.compile(
    r"\b(only|exclusively|solely|merely|just|at most|at least|no more than"
    r"|up to|approximately|about|around|nearly|almost)\b", re.I)
QUAL_ZH_RE = re.compile(r"仅|只|最多|至少|不超过|至多|约|大约|近")
CITE_RE = re.compile(r"\[\d+(?:\s*[,\-–]\s*\d+)*\]")
FIG_SRC_RE = re.compile(r"\bFig(?:ure)?\.?\s*\d+", re.I)
FIG_ZH_RE = re.compile(r"(?:图|Fig(?:ure)?\.?)\s*\d+", re.I)
TAB_SRC_RE = re.compile(r"\bTable\s*[IVXLCDM\d]+", re.I)
TAB_ZH_RE = re.compile(r"(?:表|Table)\s*[IVXLCDM\d]+", re.I)
EQ_RE = re.compile(r"\(\d{1,2}\)")


def norm_nums(text):
    toks = NUM_RE.findall(text)
    return Counter(re.sub(r"\s+", "", t).replace("–", "-").replace("—", "-")
                   for t in toks)


def check_counts(src_text, zh_text, src_re, zh_re, label):
    ns = len(src_re.findall(src_text))
    nz = len(zh_re.findall(zh_text))
    mismatch = (ns > 0) != (nz > 0)
    res = {"source_count": ns, "translation_count": nz, "match": not mismatch}
    if ns > 0 and nz > 0 and ns != nz:
        res["note"] = f"{label}数量不同（原文 {ns} 处 / 译文 {nz} 处），请人工复核"
    return res


def check_para(p):
    src, zh = p.get("source", ""), p.get("translation", "")
    diffs = []

    n_src, n_zh = norm_nums(src), norm_nums(zh)
    num_ok = n_src == n_zh
    if not num_ok:
        diffs.append(
            f"数字/范围不一致: 原文 {sorted(n_src)} vs 译文 {sorted(n_zh)}")

    u_src = Counter(UNIT_RE.findall(src))
    u_zh = Counter(UNIT_RE.findall(zh))
    unit_ok = u_src == u_zh
    if not unit_ok:
        diffs.append(
            f"单位/符号不一致: 原文 {sorted(u_src)} vs 译文 {sorted(u_zh)}")

    neg = check_counts(src, zh, NEG_SRC_RE, NEG_ZH_RE, "否定标记")
    if not neg["match"]:
        if neg["source_count"] > 0:
            diffs.append(f"否定关系丢失: 原文含 {neg['source_count']} 处否定提示，译文未检出")
        else:
            diffs.append(f"译文多出原文没有的否定: 译文含 {neg['translation_count']} 处否定标记")
    qual = check_counts(src, zh, QUAL_SRC_RE, QUAL_ZH_RE, "限定词")
    if not qual["match"]:
        if qual["source_count"] > 0:
            diffs.append(f"限定条件丢失: 原文含 {qual['source_count']} 处限定词，译文未检出")
        else:
            diffs.append(f"译文多出原文没有的限定: 译文含 {qual['translation_count']} 处限定标记")

    # 引用与编号标记：文献引用、公式编号按多重集合精确比对；图/表引用按计数比对
    c_src, c_zh = Counter(CITE_RE.findall(src)), Counter(CITE_RE.findall(zh))
    cite_ok = c_src == c_zh
    if not cite_ok:
        diffs.append(f"文献引用编号不一致: 原文 {sorted(c_src)} vs 译文 {sorted(c_zh)}")
    e_src, e_zh = Counter(EQ_RE.findall(src)), Counter(EQ_RE.findall(zh))
    eq_ok = e_src == e_zh
    if not eq_ok:
        diffs.append(f"公式编号不一致: 原文 {sorted(e_src)} vs 译文 {sorted(e_zh)}")
    nf_src, nf_zh = len(FIG_SRC_RE.findall(src)), len(FIG_ZH_RE.findall(zh))
    fig_ok = nf_src == nf_zh
    if not fig_ok:
        diffs.append(f"图引用数量不一致: 原文 {nf_src} 处 vs 译文 {nf_zh} 处")
    nt_src, nt_zh = len(TAB_SRC_RE.findall(src)), len(TAB_ZH_RE.findall(zh))
    tab_ok = nt_src == nt_zh
    if not tab_ok:
        diffs.append(f"表引用数量不一致: 原文 {nt_src} 处 vs 译文 {nt_zh} 处")
    ref = {"citations": {"source": sorted(c_src), "translation": sorted(c_zh),
                         "match": cite_ok},
           "equation_numbers": {"source": sorted(e_src), "translation": sorted(e_zh),
                                "match": eq_ok},
           "figure_refs": {"source_count": nf_src, "translation_count": nf_zh,
                           "match": fig_ok},
           "table_refs": {"source_count": nt_src, "translation_count": nt_zh,
                          "match": tab_ok}}

    notes = [c["note"] for c in (neg, qual) if "note" in c]
    return {
        "id": p.get("id"),
        "checks": {
            "numbers": {"source": sorted(n_src), "translation": sorted(n_zh),
                        "match": num_ok},
            "units": {"source": sorted(u_src), "translation": sorted(u_zh),
                      "match": unit_ok},
            "negation": neg,
            "qualifiers": qual,
            "references": ref,
        },
        "needs_human_review": bool(diffs),
        "differences": diffs,
        "notes": notes,
    }


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: check_fidelity.py <bilingual.json>\n")
        sys.exit(1)
    try:
        with open(sys.argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        sys.stderr.write(f"cannot read input JSON: {e}\n")
        sys.exit(1)
    paras = data.get("paragraphs") if isinstance(data, dict) else data
    if not isinstance(paras, list):
        sys.stderr.write("input must be a list or an object with 'paragraphs'\n")
        sys.exit(1)
    results = [check_para(p) for p in paras]
    flagged = [r["id"] for r in results if r["needs_human_review"]]
    json.dump({
        "summary": {"n_paragraphs": len(results),
                    "n_flagged": len(flagged), "flagged_ids": flagged},
        "results": results,
    }, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
