#!/usr/bin/env python3
"""Measure the habits in a user's example notes so a style profile can be written from them.

Usage: python3 analyze_notes.py <notes file> [<notes file> ...]
Accepts .docx (full detail) and .pdf (text only, via pdftotext).
Prints 1 block per file. The numbers describe habits; they are not targets.
"""
import os
import re
import subprocess
import sys
from collections import Counter

ARTICLES = re.compile(r"\b(a|an|the)\b", re.IGNORECASE)
WORD = re.compile(r"[A-Za-z0-9']+")


def text_habits(lines):
    words = sum(len(WORD.findall(l)) for l in lines)
    joined = "\n".join(lines)
    w = max(words, 1)
    return {
        "words": words,
        "articles per 100 words": round(100 * len(ARTICLES.findall(joined)) / w, 2),
        "spaced en dash ( – )": joined.count(" \u2013 "),
        "spaced hyphen ( - )": len(re.findall(r"\s-\s", joined)),
        "em dash": joined.count("\u2014"),
        "colon after term (Term: …)": len(re.findall(r"^[A-Z][\w /()-]{1,40}:\s", joined, re.M)),
        "+ as and": len(re.findall(r"\s\+\s", joined)),
        "/ as or": len(re.findall(r"[A-Za-z]/[A-Za-z]", joined)),
        "= as is": joined.count(" = "),
        "arrows": joined.count("\u2192") + joined.count("->"),
        "question-style lines": len(re.findall(r"\?\s*$", joined, re.M)),
        "all-caps tokens (mnemonics / acronyms)": Counter(re.findall(r"\b[A-Z]{3,6}\b", joined)).most_common(12),
        "median line words": sorted(len(WORD.findall(l)) for l in lines if l.strip())[len([l for l in lines if l.strip()]) // 2] if any(l.strip() for l in lines) else 0,
    }


def analyze_docx(path):
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(path)
    lines, styles, hl, colors = [], Counter(), Counter(), Counter()
    bold_starts = images = 0
    paras = list(doc.paragraphs)
    for p in paras:
        lines.append(p.text)
        styles[p.style.name if p.style is not None else "None"] += 1
        images += len(p._p.findall(".//" + qn("w:drawing")))
        if p.runs and p.runs[0].bold and p.text.strip():
            bold_starts += 1
        for r in p.runs:
            rpr = r._r.find(qn("w:rPr"))
            if rpr is None:
                continue
            h = rpr.find(qn("w:highlight"))
            if h is not None:
                hl[h.get(qn("w:val"))] += len(WORD.findall(r.text))
            c = rpr.find(qn("w:color"))
            if c is not None and c.get(qn("w:val")) not in ("000000", "auto"):
                colors[c.get(qn("w:val"))] += 1
    for t in doc.tables:
        images += len(t._tbl.findall(".//" + qn("w:drawing")))
    out = text_habits(lines)
    try:
        normal = doc.styles["Normal"].font
        out["body font"] = f"{normal.name or 'theme default'} {normal.size.pt if normal.size else ''}".strip()
    except Exception:
        pass
    sec = doc.sections[0]
    out["page"] = f"{round(sec.page_width.inches, 2)} x {round(sec.page_height.inches, 2)} in"
    out["paragraph styles"] = dict(styles.most_common(6))
    out["lines starting bold"] = bold_starts
    out["highlight colours (words)"] = dict(hl)
    out["font colours"] = dict(colors.most_common(5))
    out["tables"] = len(doc.tables)
    out["images"] = images
    return out


def analyze_pdf(path):
    try:
        txt = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout
    except Exception as e:
        return {"error": f"could not read PDF text ({e})"}
    out = text_habits(txt.splitlines())
    out["note"] = "PDF – text habits only; open pages as images to see highlights and layout"
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    for path in sys.argv[1:]:
        ext = os.path.splitext(path)[1].lower()
        res = analyze_docx(path) if ext == ".docx" else analyze_pdf(path) if ext == ".pdf" else {"error": "use .docx or .pdf"}
        print(f"=== {os.path.basename(path)} ===")
        for k, v in res.items():
            print(f"{k}: {v}")
        print()


if __name__ == "__main__":
    main()
