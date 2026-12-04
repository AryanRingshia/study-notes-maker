#!/usr/bin/env python3
"""Check notes.json against the study-note rules before building or delivering.

Usage: python3 qa_check.py <notes.json>
Exit code 1 when any ERROR is found, 0 otherwise.
"""
import json
import os
import re
import sys

ARTICLES = re.compile(r"\b(a|an|the)\b", re.IGNORECASE)
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-]*")
STOP = set("""
and or but not nor for with from into onto over under about above below than then this that these those
are was were been being have has had having does did doing done can could will would shall should may might must
its it's their them they you your our out off per via each every any all both few more most other some such only own
same just also very too here there when where which while who whom whose what why how
use used uses using make makes made get gets got let lets
""".split())

TEXT_BLOCKS = {"p", "b", "n", "note"}


def strip_markup(s):
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1", s)
    return s.replace("**", "").replace("==", "").replace("`", "")


def highlighted_words(s):
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1", s).replace("**", "").replace("`", "")
    parts = s.split("==")
    return sum(len(WORD.findall(p)) for i, p in enumerate(parts) if i % 2 == 1)


def block_lines(block):
    """Prose-like lines of a block (used for word counts, articles, highlight share)."""
    t = block.get("t")
    if t in TEXT_BLOCKS:
        return [block.get("x", "")]
    if t == "list":
        out = [block.get("intro", "")]
        for it in block.get("items", []):
            if isinstance(it, str):
                out.append(it)
            else:
                out.append(it.get("x", ""))
                out.extend(it.get("sub", []))
        return out
    if t == "table":
        return [c for row in block.get("rows", []) for c in row if isinstance(c, str)]
    if t == "formula":
        return list(block.get("legend", []))
    return []


def trace_lines(block):
    """Everything in a Full block that KW may quote: prose plus code, formulas, captions."""
    out = block_lines(block)
    t = block.get("t")
    if t in ("code", "formula"):
        out.append(block.get("x", ""))
    if t in ("img", "imgs", "placeholder"):
        out.extend([block.get("caption", ""), block.get("what", "")])
    return out


def all_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from all_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from all_strings(v)


def item_term_letter(item):
    x = item if isinstance(item, str) else item.get("x", "")
    m = re.match(r"\s*(?:\*\*|==)+([^*=]+)", x)
    term = m.group(1) if m else strip_markup(x).split(" – ")[0]
    term = strip_markup(term).strip()
    for ch in term:
        if ch.isalnum():
            return ch.upper()
    return "?"


def load(notes_path):
    with open(notes_path, encoding="utf-8") as f:
        notes = json.load(f)
    base = os.path.dirname(os.path.abspath(notes_path))
    sections = list(notes.get("sections", []))
    for sf in notes.get("section_files", []):
        with open(os.path.join(base, sf), encoding="utf-8") as f:
            data = json.load(f)
        sections.extend(data if isinstance(data, list) else data.get("sections", []))
    return notes, sections, base


def stem_set(text):
    toks = [w.lower() for w in WORD.findall(strip_markup(text))]
    return set(toks), {t[:5] for t in toks if len(t) >= 5}


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    notes, sections, base = load(sys.argv[1])
    errors, warns, info = [], [], []

    allow_em = bool((notes.get("style") or {}).get("allow_em_dash"))
    no_ts = bool((notes.get("source") or {}).get("no_timestamps"))
    # em dashes anywhere
    for s in ([] if allow_em else all_strings(notes)):
        if "\u2014" in s:
            errors.append(f"em dash found: '{s[:70]}'")
    for sec in ([] if allow_em else sections):
        for s in all_strings(sec):
            if "\u2014" in s:
                errors.append(f"[{sec.get('id')}] em dash found: '{s[:70]}'")

    src_type = (notes.get("source") or {}).get("type", "")
    stats = {"full": {"words": 0, "hl": 0, "articles": 0}, "kw": {"words": 0, "hl": 0, "articles": 0}}
    ids = []
    full_text_all = []
    images = placeholders = unclear = 0

    for sec in sections:
        sid = sec.get("id", "?")
        ids.append(sid)
        full = sec.get("full") or []
        kw = sec.get("kw") or []
        if not full:
            errors.append(f"[{sid}] section has no Full blocks")
        if not kw:
            warns.append(f"[{sid}] section has no KW blocks")
        if src_type in ("youtube", "course") and not no_ts and not sec.get("timestamp") and not sec.get("summary"):
            warns.append(f"[{sid}] no timestamp on video section")

        for which, blocks in (("full", full), ("kw", kw)):
            for b in blocks:
                for line in block_lines(b):
                    plain = strip_markup(line)
                    n = len(WORD.findall(plain))
                    stats[which]["words"] += n
                    stats[which]["hl"] += highlighted_words(line)
                    stats[which]["articles"] += len(ARTICLES.findall(plain))
                    unclear += plain.count("[unclear in source]") if which == "full" else 0
                t = b.get("t")
                if t in ("img", "imgs"):
                    images += 1 if which == "full" else 0
                    for im in ([b] if t == "img" else b.get("images", [])):
                        p = os.path.join(base, im.get("path", ""))
                        if not os.path.exists(p):
                            errors.append(f"[{sid}] {which} image missing: {im.get('path')}")
                        if not im.get("alt"):
                            warns.append(f"[{sid}] {which} image without alt text: {im.get('path')}")
                    cap = strip_markup(b.get("caption", ""))
                    if not cap:
                        warns.append(f"[{sid}] {which} image without caption")
                    elif len(WORD.findall(cap)) > 12:
                        warns.append(f"[{sid}] {which} caption over 12 words: '{cap[:60]}'")
                if t == "placeholder" and which == "full":
                    placeholders += 1
                if t == "placeholder" and not (b.get("timestamp") or b.get("search")):
                    warns.append(f"[{sid}] placeholder without timestamp or search term: '{b.get('what', '')[:50]}'")

        # mnemonics
        full_mn = []
        for b in full:
            if b.get("t") == "list" and b.get("mnemonic"):
                mn = b["mnemonic"]
                letters = re.sub(r"[^A-Za-z0-9]", "", mn).upper()
                firsts = "".join(item_term_letter(it) for it in b.get("items", []))
                full_mn.append(letters)
                if letters != firsts:
                    errors.append(f"[{sid}] mnemonic {mn} does not match item first letters {firsts}")
        for b in kw:
            if b.get("t") == "list" and b.get("mnemonic"):
                letters = re.sub(r"[^A-Za-z0-9]", "", b["mnemonic"]).upper()
                firsts = "".join(item_term_letter(it) for it in b.get("items", []))
                if letters not in full_mn:
                    errors.append(f"[{sid}] KW mnemonic {b['mnemonic']} not found in Full section")
                if letters != firsts:
                    errors.append(f"[{sid}] KW mnemonic {b['mnemonic']} does not match KW item letters {firsts}")

        # KW words traceable to Full section
        full_text = " ".join(l for b in full for l in trace_lines(b)) + " " + sec.get("header", "")
        full_text_all.append(full_text)
        words, stems = stem_set(full_text)
        kw_text = " ".join(l for b in kw for l in block_lines(b)) + " " + sec.get("kw_header", "")
        missing = []
        for w in sorted({w.lower() for w in WORD.findall(strip_markup(kw_text))}):
            if len(w) < 3 or w in STOP or w.isdigit():
                continue
            if w in words or (len(w) >= 5 and w[:5] in stems):
                continue
            missing.append(w)
        if missing:
            warns.append(f"[{sid}] KW words not in Full section (check for new facts): {', '.join(missing[:12])}")

    if len(ids) != len(set(ids)):
        errors.append("duplicate section ids")

    # abbreviations defined at first use
    full_all = strip_markup(" ".join(full_text_all))
    for ab in notes.get("abbreviations", []):
        short = ab.get("short", "")
        if not short:
            continue
        m = re.search(r"(?<![A-Za-z0-9])" + re.escape(short) + r"(?![A-Za-z0-9])", full_all)
        if not m:
            info.append(f"abbreviation {short} listed but not used in Full")
            continue
        before = full_all[max(0, m.start() - 1):m.start()]
        if before != "(":
            warns.append(f"abbreviation {short} first used without definition 'Long form ({short})'")

    # rates
    for which in ("full", "kw"):
        st = stats[which]
        w = max(st["words"], 1)
        st["articles_per_100"] = round(100 * st["articles"] / w, 2)
    if stats["full"]["articles_per_100"] > 1.0:
        warns.append(f"Full articles {stats['full']['articles_per_100']} per 100 words (target under 1)")
    if stats["kw"]["articles_per_100"] > 1.0:
        warns.append(f"KW articles {stats['kw']['articles_per_100']} per 100 words (target under 1)")

    print(f"Sections: {len(sections)}")
    print(f"Articles: Full {stats['full']['articles']} | KW {stats['kw']['articles']}")
    print(f"Visuals in Full: {images} images | {placeholders} placeholders | [unclear in source]: {unclear}")
    for label, items in (("ERROR", errors), ("WARN", warns), ("INFO", info)):
        for i in items:
            print(f"{label}: {i}")
    if not errors:
        print("No errors.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
