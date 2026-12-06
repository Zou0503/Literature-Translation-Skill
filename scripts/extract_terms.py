#!/usr/bin/env python3
"""extract_terms.py — 从 PDF 文字层提取候选术语清单（JSON）。

输入：PDF 文件路径（需系统中有 pdftotext），或已提取的纯文本文件路径。
输出：候选术语 JSON 打印到 stdout，含 term / count / sources。
用途：为术语表（glossary.json）的人工/模型定名提供候选清单；
     本脚本只做确定性统计，不决定最终译名。

失败时以非零码退出：1=参数错误 2=依赖缺失 3=文本提取失败。
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import os

STOP = {
    "the", "a", "an", "of", "in", "on", "for", "to", "and", "or", "is", "are",
    "was", "were", "be", "been", "by", "with", "from", "as", "at", "that",
    "this", "these", "those", "it", "its", "we", "our", "they", "their",
    "not", "no", "can", "may", "should", "would", "could", "will", "than",
    "then", "when", "where", "which", "who", "how", "what", "such", "into",
    "between", "among", "across", "within", "without", "also", "but", "if",
    "each", "per", "et", "al", "fig", "table", "box", "et al",
}

CAPTION_RE = re.compile(r"^\s*(fig(?:ure)?\.?|table|box)\s*\d+", re.I)


def extract_text(path: str) -> str:
    if path.lower().endswith(".pdf"):
        exe = shutil.which("pdftotext")
        if not exe:
            sys.stderr.write("pdftotext not found in PATH\n")
            sys.exit(2)
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
            out = tf.name
        try:
            r = subprocess.run([exe, "-layout", path, out],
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


def candidates(text: str, min_count: int = 2):
    # 标题/摘要/图注切分（粗略）：图注行单独标记
    caption_lines = [ln for ln in text.splitlines() if CAPTION_RE.match(ln)]
    n = len(caption_lines)

    # 去除 URL/DOI/邮箱，避免网址碎片混入候选术语
    text = re.sub(r"https?://\S+|doi\.org/\S+|\S+@\S+", " ", text)
    tokens = re.findall(r"[A-Za-z][A-Za-z\-]*[A-Za-z]", text)
    # 连字符复合词
    hyph = {}
    for tk in tokens:
        if "-" in tk and len(tk) > 4:
            hyph[tk.lower()] = hyph.get(tk.lower(), 0) + 1
    # 2-4 词 n-gram，首尾不能是停用词
    words = [w.lower() for w in tokens]
    grams = {}
    for k in (2, 3, 4):
        for i in range(len(words) - k + 1):
            g = words[i:i + k]
            if g[0] in STOP or g[-1] in STOP:
                continue
            if all(w in STOP for w in g):
                continue
            key = " ".join(g)
            grams[key] = grams.get(key, 0) + 1
    out = []
    for term, c in grams.items():
        if c >= min_count:
            out.append({"term": term, "count": c})
    for term, c in hyph.items():
        if c >= min_count:
            out.append({"term": term, "count": c})
    out.sort(key=lambda x: -x["count"])
    return out[:200], n


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("usage: extract_terms.py <input.pdf|input.txt> [min_count]\n")
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.isfile(path):
        sys.stderr.write(f"file not found: {path}\n")
        sys.exit(1)
    min_count = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    text = extract_text(path)
    if len(text.strip()) < 50:
        sys.stderr.write("extracted text too short; PDF may lack a text layer\n")
        sys.exit(3)
    cands, ncap = candidates(text, min_count)
    json.dump({"input": os.path.basename(path),
               "caption_lines_detected": ncap,
               "candidates": cands}, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
