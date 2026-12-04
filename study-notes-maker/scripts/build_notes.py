#!/usr/bin/env python3
"""Build <topic>_Full.docx and <topic>_KW.docx from notes.json.

Usage: python3 build_notes.py <notes.json> <outdir>
Needs python-docx (pip install python-docx). Same input format as build_notes.js.
"""
import json
import os
import re
import sys
from urllib.parse import quote

try:
    from docx import Document
    from docx.enum.text import WD_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor
except ImportError:
    print("python-docx is missing: run  pip install python-docx  (or use build_notes.js with Node)")
    sys.exit(2)

INK, GREY, LINK = "191919", "6B6B6B", "0563C1"
FONT, MONO, MATH = "Calibri", "Consolas", "Cambria Math"
PAGES = {"A4": (8.27, 11.69), "LETTER": (8.5, 11.0)}
MARGIN_LR, MARGIN_TB = 0.86, 0.76
HYPERLINK_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
# Cue marks (==...==) show as yellow only in KW, unless notes.json sets style.full_highlights
SHOW_HL = True

# pPr children that must come after w:shd, in schema order
SHD_SUCCESSORS = ["w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                  "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                  "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                  "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
                  "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange"]


# ---------- low-level helpers ----------
def rgb(hexstr):
    return RGBColor.from_string(hexstr)


def set_run_font(run, name):
    run.font.name = name
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)


def shade_paragraph(par, fill):
    ppr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    for tag in SHD_SUCCESSORS:
        el = ppr.find(qn(tag))
        if el is not None:
            el.addprevious(shd)
            return
    ppr.append(shd)


def add_text(par, text, bold=False, hl=False, mono=False, color=INK, size=None, font=FONT):
    if not text:
        return
    r = par.add_run(text)
    set_run_font(r, MONO if mono else font)
    r.font.color.rgb = rgb(color)
    if size:
        r.font.size = Pt(size)
    elif mono:
        r.font.size = Pt(10)
    if bold:
        r.bold = True
    if hl and SHOW_HL:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW


def add_link(par, url, text, size=None, color=LINK, bold=False):
    r_id = par.part.relate_to(url, HYPERLINK_REL, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(a), FONT)
    rpr.append(rfonts)
    if bold:
        rpr.append(OxmlElement("w:b"))
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color)
    rpr.append(c)
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rpr.append(sz)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(u)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    h.append(run)
    par._p.append(h)


LINK_RE = re.compile(r"^\[([^\]]+)\]\((https?://[^)\s]+)\)")


def inline(par, text, color=INK, size=None, font=FONT, bold_all=False):
    """**bold**  ==highlight==  `mono`  [text](url)"""
    bold = hl = mono = False
    buf = []
    i = 0

    def flush():
        if buf:
            add_text(par, "".join(buf), bold or bold_all, hl, mono, color, size, font)
            buf.clear()

    while i < len(text):
        two = text[i:i + 2]
        if two == "**":
            flush(); bold = not bold; i += 2; continue
        if two == "==":
            flush(); hl = not hl; i += 2; continue
        if text[i] == "`":
            flush(); mono = not mono; i += 1; continue
        if text[i] == "[":
            m = LINK_RE.match(text[i:])
            if m:
                flush()
                add_link(par, m.group(2), m.group(1), size=size)
                i += len(m.group(0))
                continue
        buf.append(text[i])
        i += 1
    flush()


def ts_seconds(ts):
    try:
        s = 0
        for p in str(ts).strip().split(":"):
            s = s * 60 + int(p)
        return s
    except ValueError:
        return None


def youtube_id(url):
    for p in (r"youtu\.be/([\w-]{11})", r"[?&]v=([\w-]{11})", r"/embed/([\w-]{11})", r"/shorts/([\w-]{11})", r"/live/([\w-]{11})"):
        m = re.search(p, url or "")
        if m:
            return m.group(1)
    return None


def add_timestamp(par, ts, source, size=9):
    secs = ts_seconds(ts)
    if secs is None:
        return
    vid = youtube_id((source or {}).get("url", ""))
    if vid:
        add_link(par, f"https://www.youtube.com/watch?v={vid}&t={secs}s", f"[{ts}]", size=size)
    else:
        add_text(par, f"[{ts}]", color=GREY, size=size)


def spacing(par, before=0, after=3, keep_next=False):
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if keep_next:
        pf.keep_with_next = True


# ---------- blocks ----------
class Ctx:
    def __init__(self, doc, base_dir, source, content_w):
        self.doc, self.base_dir, self.source, self.content_w = doc, base_dir, source, content_w


def numbered(doc, n, text, level=0):
    par = doc.add_paragraph()
    indent = 0.35 + 0.35 * level
    pf = par.paragraph_format
    pf.left_indent = Inches(indent)
    pf.first_line_indent = Inches(-0.25)
    pf.tab_stops.add_tab_stop(Inches(indent))
    spacing(par, after=2)
    add_text(par, f"{n}.\t")
    inline(par, text)
    return par


def bullet(doc, text, level=0):
    style = "List Bullet" if level == 0 else "List Bullet 2"
    par = doc.add_paragraph(style=style)
    spacing(par, after=2)
    inline(par, text)
    return par


def caption(ctx, block):
    if not (block.get("caption") or block.get("timestamp") or block.get("link")):
        return
    par = ctx.doc.add_paragraph()
    spacing(par, before=1, after=6)
    parts = 0
    if block.get("caption"):
        inline(par, block["caption"], color=GREY, size=9)
        parts += 1
    if block.get("timestamp"):
        if parts:
            add_text(par, " – ", color=GREY, size=9)
        add_timestamp(par, block["timestamp"], ctx.source)
        parts += 1
    if block.get("link"):
        if parts:
            add_text(par, " – ", color=GREY, size=9)
        add_link(par, block["link"], "source", size=9)


def picture(ctx, par, img):
    path = os.path.join(ctx.base_dir, img["path"])
    if not os.path.exists(path):
        raise FileNotFoundError(f"image not found: {img['path']}")
    width = min(float(img.get("width_in", 3.3)), ctx.content_w)
    run = par.add_run()
    run.add_picture(path, width=Inches(width))
    for docpr in run._r.iter(qn("wp:docPr")):
        docpr.set("descr", img.get("alt", ""))
        docpr.set("title", img.get("alt", ""))


def table(ctx, block):
    rows = block.get("rows", [])
    if not rows:
        return
    cols = max(len(r) for r in rows)
    widths = block.get("widths")
    if not widths or len(widths) != cols:
        widths = [ctx.content_w / cols] * cols
    header = block.get("header", True)
    t = ctx.doc.add_table(rows=len(rows), cols=cols)
    t.style = "Table Grid"
    t.autofit = False
    for ri, row in enumerate(rows):
        tr = t.rows[ri]._tr
        trpr = tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if header and ri == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for ci in range(cols):
            cell = t.cell(ri, ci)
            cell.width = Inches(widths[ci])
            text = str(row[ci]) if ci < len(row) else ""
            if header and ri == 0:
                tcpr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "F2F2F2")
                tcpr.append(shd)
            lines = text.split("\n")
            for li, ln in enumerate(lines):
                par = cell.paragraphs[0] if li == 0 else cell.add_paragraph()
                spacing(par, after=0)
                inline(par, f"**{ln}**" if header and ri == 0 and ln else ln)
    gap = ctx.doc.add_paragraph()
    spacing(gap, after=3)


def render(ctx, blocks):
    doc = ctx.doc
    n = 0
    prev_n = False
    for b in blocks:
        t = b.get("t")
        if t != "n":
            prev_n = False
        if t == "p":
            par = doc.add_paragraph()
            spacing(par)
            inline(par, b.get("x", ""))
        elif t == "b":
            bullet(doc, b.get("x", ""), b.get("l", 0))
        elif t == "n":
            if not prev_n or b.get("restart"):
                n = 0
            n += 1
            prev_n = True
            numbered(doc, n, b.get("x", ""))
        elif t == "list":
            intro = (b.get("intro") or "").strip()
            mn = b.get("mnemonic")
            head = (f"{intro} – **{mn}**" if intro else f"**{mn}**") if mn else intro
            if head:
                par = doc.add_paragraph()
                spacing(par, after=2, keep_next=True)
                inline(par, head)
            for k, it in enumerate(b.get("items", []), 1):
                x = it if isinstance(it, str) else it.get("x", "")
                if b.get("style") == "b":
                    bullet(doc, x)
                else:
                    numbered(doc, k, x)
                if isinstance(it, dict):
                    for s in it.get("sub", []):
                        bullet(doc, s, 1)
        elif t == "table":
            table(ctx, b)
        elif t == "code":
            lines = str(b.get("x", "")).split("\n")
            for i, ln in enumerate(lines):
                par = doc.add_paragraph()
                shade_paragraph(par, "F4F4F4")
                par.paragraph_format.left_indent = Inches(0.12)
                spacing(par, before=3 if i == 0 else 0, after=5 if i == len(lines) - 1 else 0)
                add_text(par, ln if ln else " ", mono=True, size=9.5)
        elif t == "formula":
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.25)
            spacing(par, before=3, after=2)
            inline(par, b.get("x", ""), font=MATH)
            for leg in b.get("legend", []):
                bullet(doc, leg, 1)
        elif t == "img":
            par = doc.add_paragraph()
            spacing(par, before=3, after=0, keep_next=True)
            picture(ctx, par, b)
            caption(ctx, b)
        elif t == "imgs":
            par = doc.add_paragraph()
            spacing(par, before=3, after=0, keep_next=True)
            for i, im in enumerate(b.get("images", [])):
                if i:
                    par.add_run("  ")
                picture(ctx, par, im)
            caption(ctx, b)
        elif t == "placeholder":
            par = doc.add_paragraph()
            shade_paragraph(par, "FBE5D6")
            spacing(par, before=3, after=5)
            add_text(par, "[Visual – ", bold=True, size=10)
            inline(par, b.get("what", "image"), size=10)
            if b.get("timestamp") and ts_seconds(b["timestamp"]) is not None:
                add_text(par, " – frame ", size=10)
                add_timestamp(par, b["timestamp"], ctx.source, size=10)
            if b.get("search"):
                add_text(par, " – search ", size=10)
                add_link(par, "https://www.google.com/search?tbm=isch&q=" + quote(b["search"]), b["search"], size=10)
            add_text(par, "]", bold=True, size=10)
        elif t == "note":
            par = doc.add_paragraph()
            spacing(par)
            inline(par, b.get("x", ""), color=GREY, size=9)
        else:
            raise ValueError(f"unknown block type: {t}")


# ---------- document ----------
def strip_theme(style):
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is not None:
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rfonts.get(qn(a)) is not None:
                del rfonts.attrib[qn(a)]
    color = rpr.find(qn("w:color"))
    if color is not None:
        for a in ("w:themeColor", "w:themeShade", "w:themeTint"):
            if color.get(qn(a)) is not None:
                del color.attrib[qn(a)]


def new_doc(page):
    doc = Document()
    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None and zoom.get(qn("w:percent")) is None:
        zoom.set(qn("w:percent"), "100")
    w, h = PAGES.get(str(page or "A4").upper(), PAGES["A4"])
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(w), Inches(h)
    sec.left_margin = sec.right_margin = Inches(MARGIN_LR)
    sec.top_margin = sec.bottom_margin = Inches(MARGIN_TB)
    for name, size, bold in (("Normal", 11, False), ("Heading 1", 11, True), ("List Bullet", 11, False), ("List Bullet 2", 11, False)):
        st = doc.styles[name]
        strip_theme(st)
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.color.rgb = rgb(INK)
        st.font.bold = bold
        rfonts = st.element.get_or_add_rPr().find(qn("w:rFonts"))
        if rfonts is not None:
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rfonts.set(qn(a), FONT)
    h1 = doc.styles["Heading 1"].paragraph_format
    h1.space_before, h1.space_after, h1.keep_with_next = Pt(13), Pt(4), True
    doc.styles["Normal"].paragraph_format.space_after = Pt(3)
    return doc, w - 2 * MARGIN_LR


def source_line(doc, src):
    if not src:
        return
    par = doc.add_paragraph()
    spacing(par, after=10)
    add_text(par, "Source – ", color=GREY, size=9)
    parts = []
    if src.get("title"):
        parts.append(f"**{src['title']}**")
    parts += [src[k] for k in ("author", "date", "length") if src.get(k)]
    inline(par, " – ".join(parts), color=GREY, size=9)
    if src.get("url"):
        add_text(par, " – ", color=GREY, size=9)
        add_link(par, src["url"], "link", size=9)


def load_sections(notes, base_dir):
    secs = list(notes.get("sections", []))
    for f in notes.get("section_files", []):
        with open(os.path.join(base_dir, f), encoding="utf-8") as fh:
            data = json.load(fh)
        secs += data if isinstance(data, list) else data.get("sections", [])
    return secs


def build(notes, sections, which, base_dir):
    global SHOW_HL
    SHOW_HL = which == "kw" or bool((notes.get("style") or {}).get("full_highlights"))
    doc, content_w = new_doc(notes.get("page"))
    doc.core_properties.title = f"{(notes.get('source') or {}).get('title') or notes.get('topic')} – {'Full Notes' if which == 'full' else 'KW'}"
    doc.core_properties.author = "study-notes-maker"
    ctx = Ctx(doc, base_dir, notes.get("source"), content_w)
    source_line(doc, notes.get("source"))
    for s in sections:
        blocks = s.get(which) or []
        if not blocks:
            continue
        head = s.get("header", "") if which == "full" else (s.get("kw_header") or s.get("header", ""))
        par = doc.add_paragraph(style="Heading 1")
        inline(par, head)
        if s.get("timestamp"):
            par.add_run("  ")
            add_timestamp(par, s["timestamp"], notes.get("source"))
        render(ctx, blocks)
    return doc


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    notes_path, out_dir = sys.argv[1], sys.argv[2]
    with open(notes_path, encoding="utf-8") as f:
        notes = json.load(f)
    base_dir = os.path.dirname(os.path.abspath(notes_path))
    sections = load_sections(notes, base_dir)
    topic = re.sub(r"[^A-Za-z0-9_]+", "_", notes.get("topic") or "Notes")
    os.makedirs(out_dir, exist_ok=True)
    for which, suffix in (("full", "Full"), ("kw", "KW")):
        path = os.path.join(out_dir, f"{topic}_{suffix}.docx")
        build(notes, sections, which, base_dir).save(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
