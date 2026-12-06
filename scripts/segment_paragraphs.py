#!/usr/bin/env python3
"""segment_paragraphs.py — 将 PDF 正文切分为带段号的逻辑段落（JSON）。

输入：PDF 文件路径（需 pdftotext），或已提取的纯文本文件路径。
输出：JSON 打印到 stdout：
  {"paragraphs": [{"id": "P-001", "pages": [1], "text": "..."}], ...}

规则：
  - 空行切分段落；段内换行合并（行末连字符去 '-' 直接拼接）；
  - 出现在 >=60% 页面上的短块判为页眉/页脚并剔除；
  - 跨页段落（页尾句未完、下页首块为小写/连写起始）合并为一个逻辑段落，
    pages 记录来源页码，不重复、不遗漏。

启发式切分仅供 Agent 参考：pdftotext 对致密双栏排版常把整栏并为一块，
超过 RESPLIT_CHARS 的块会标记 "needs_resplit": true，提示 Agent 按语义
边界（段落、标题、列表、图注归属）再拆分后再定稿段号。

失败时以非零码退出：1=参数错误 2=依赖缺失 3=文本提取失败。
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

END_PUNCT = tuple(".!?:;)”\"")
HEADER_FOOTER_MAXLEN = 200  # 页眉页脚按"跨页重复"识别，长度上限放宽以覆盖长刊名
HEADER_FOOTER_PAGERATIO = 0.4  # 块出现在 >=40% 页面（且>=3页）判为页眉/页脚
RESPLIT_CHARS = 1200  # 超过此长度的块多半被错误合并，需 Agent 语义再拆分
# 孤立的图/表标签行（如 "Fig. 5."、"TABLE I"），应与后随块合并
LONE_LABEL_RE = re.compile(r"^(fig(?:ure)?\.?|table|box)\s*[ivxlcdm\d]+\.?$", re.I)


def extract_text(path: str) -> str:
    if path.lower().endswith(".pdf"):
        exe = shutil.which("pdftotext")
        if not exe:
            sys.stderr.write("pdftotext not found in PATH\n")
            sys.exit(2)
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
            out = tf.name
        try:
            # 默认模式（非 -layout）按阅读顺序输出，双栏文档不混排
            r = subprocess.run([exe, path, out],
                               capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                sys.stderr.write(f"pdftotext failed: {r.stderr.strip()}\n")
                sys.exit(3)
            with open(out, encoding="utf-8", errors="replace") as fh:
                return fh.read()
        finally:
            os.unlink(out)
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def page_blocks(page_text: str):
    blocks = []
    for chunk in re.split(r"\n\s*\n", page_text):
        lines = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
        if not lines:
            continue
        merged = lines[0]
        for ln in lines[1:]:
            if merged.endswith("-") and ln[:1].islower():
                merged = merged[:-1] + ln  # 去断词连字符
            else:
                merged += " " + ln
        blocks.append(merged)
    return blocks


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("usage: segment_paragraphs.py <input.pdf|input.txt>\n")
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.isfile(path):
        sys.stderr.write(f"file not found: {path}\n")
        sys.exit(1)
    text = extract_text(path)
    if len(text.strip()) < 50:
        sys.stderr.write("extracted text too short; PDF may lack a text layer\n")
        sys.exit(3)

    pages = [page_blocks(p) for p in text.split("\f")]
    pages = [p for p in pages if p]  # 丢弃空页（文件末尾 \f 产生的尾页）
    npages = max(len(pages), 1)

    # 页眉/页脚：归一化后作为独立块出现在 >=40% 页面（至少 3 页）的短块。
    # 奇偶页刊名/作者跑题、授权下载行均属此类；按跨页重复识别而非固定长度，
    # 以覆盖长刊名跑题（如 IEEE 刊名 >80 字符）。
    freq = {}
    for pblk in pages:
        for b in set(pblk):
            key = re.sub(r"\s+", " ", b).strip().lower()
            if len(key) <= HEADER_FOOTER_MAXLEN:
                freq[key] = freq.get(key, 0) + 1
    junk = {k for k, c in freq.items()
            if c >= max(3, round(npages * HEADER_FOOTER_PAGERATIO)) or k.isdigit()}

    paras = []  # {"id","pages":[...],"text":...}
    for pno, pblk in enumerate(pages, start=1):
        for b in pblk:
            key = re.sub(r"\s+", " ", b).strip().lower()
            if key in junk:
                continue
            if paras and LONE_LABEL_RE.match(paras[-1]["text"].strip()):
                # 孤立图表标签（"Fig. 5." / "TABLE I"）与后随块（题名）合并
                prev = paras[-1]
                prev["text"] += " " + b
                if pno not in prev["pages"]:
                    prev["pages"].append(pno)
            elif (paras and not paras[-1]["text"].rstrip().endswith(END_PUNCT)
                    and (b[:1].islower() or paras[-1]["text"].endswith("-"))):
                # 续段（跨页或同页跨栏）：合并，不新增段号
                prev = paras[-1]
                if prev["text"].endswith("-") and b[:1].islower():
                    prev["text"] = prev["text"][:-1] + b
                else:
                    prev["text"] += " " + b
                if pno not in prev["pages"]:
                    prev["pages"].append(pno)
            else:
                para = {"id": f"P-{len(paras)+1:03d}",
                        "pages": [pno], "text": b}
                if len(b) > RESPLIT_CHARS:
                    para["needs_resplit"] = True
                paras.append(para)

    json.dump({"input": os.path.basename(path),
               "n_pages": npages, "n_paragraphs": len(paras),
               "paragraphs": paras}, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
