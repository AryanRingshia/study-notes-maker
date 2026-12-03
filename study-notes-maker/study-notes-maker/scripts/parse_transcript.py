#!/usr/bin/env python3
"""Parse a transcript into timestamped segments.

Accepts:
  - YouTube "Show transcript" copy: a timestamp line (0:00, 12:34, 1:02:03) followed by text lines
  - Lines that start with a timestamp: "12:34 text" or "[12:34] text"
  - SRT / WebVTT caption files

Usage: python3 parse_transcript.py <transcript file> --out <dir> [--chunk 45]
Writes <dir>/segments.json and <dir>/transcript_merged.txt
"""
import argparse
import json
import os
import re

TS_ONLY = re.compile(r"^\s*\[?(\d{1,3}(?::\d{2}){1,2})\]?\s*$")
TS_LEAD = re.compile(r"^\s*\[?(\d{1,3}(?::\d{2}){1,2})\]?\s+(.+)$")
CUE = re.compile(r"^\s*(\d{1,2}:)?(\d{2}):(\d{2})[.,](\d{3})\s*-->\s*")
SPOKEN_DUR = re.compile(r"^\s*\d+\s+(hours?|minutes?|seconds?)(,?\s+\d+\s+(hours?|minutes?|seconds?))*\s*$", re.I)
TAG = re.compile(r"<[^>]+>")


def to_sec(ts):
    parts = [int(p) for p in ts.split(":")]
    s = 0
    for p in parts:
        s = s * 60 + p
    return s


def fmt(sec):
    h, rem = divmod(int(sec), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def parse(text):
    lines = text.splitlines()
    segs = []
    is_caption = any(CUE.match(l) for l in lines[:200])
    if is_caption:
        cur = None
        for l in lines:
            m = CUE.match(l)
            if m:
                h = int(m.group(1)[:-1]) if m.group(1) else 0
                start = h * 3600 + int(m.group(2)) * 60 + int(m.group(3))
                cur = {"start": start, "text": ""}
                segs.append(cur)
                continue
            l = TAG.sub("", l).strip()
            if not l or l.isdigit() or l.startswith("WEBVTT") or l.startswith("Kind:") or l.startswith("Language:"):
                continue
            if cur is not None:
                cur["text"] = (cur["text"] + " " + l).strip()
        # VTT auto-captions repeat rolling lines; drop exact repeats of the previous text
        dedup = []
        for s in segs:
            if s["text"] and (not dedup or s["text"] != dedup[-1]["text"]):
                if dedup and s["text"].startswith(dedup[-1]["text"]):
                    s = {"start": s["start"], "text": s["text"][len(dedup[-1]["text"]):].strip()}
                    if not s["text"]:
                        continue
                dedup.append(s)
        segs = dedup
    else:
        cur = None
        for l in lines:
            if not l.strip() or SPOKEN_DUR.match(l):
                continue
            m = TS_ONLY.match(l)
            if m:
                cur = {"start": to_sec(m.group(1)), "text": ""}
                segs.append(cur)
                continue
            m = TS_LEAD.match(l)
            if m:
                cur = {"start": to_sec(m.group(1)), "text": m.group(2).strip()}
                segs.append(cur)
                continue
            if cur is None:
                cur = {"start": 0, "text": ""}
                segs.append(cur)
            cur["text"] = (cur["text"] + " " + l.strip()).strip()
    segs = [s for s in segs if s["text"]]
    for s in segs:
        s["ts"] = fmt(s["start"])
    return segs


def merge(segs, chunk):
    out, cur, start = [], [], None
    for s in segs:
        if start is None:
            start = s["start"]
        cur.append(s["text"])
        if s["start"] - start >= chunk:
            out.append(f"[{fmt(start)}] " + " ".join(cur))
            cur, start = [], None
    if cur:
        out.append(f"[{fmt(start)}] " + " ".join(cur))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--chunk", type=int, default=45, help="seconds per merged paragraph")
    a = ap.parse_args()
    with open(a.file, encoding="utf-8", errors="replace") as f:
        text = f.read()
    segs = parse(text)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "segments.json"), "w", encoding="utf-8") as f:
        json.dump(segs, f, ensure_ascii=False, indent=1)
    merged = merge(segs, a.chunk)
    with open(os.path.join(a.out, "transcript_merged.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(merged) + "\n")
    words = sum(len(s["text"].split()) for s in segs)
    last = segs[-1]["ts"] if segs else "0:00"
    print(f"segments: {len(segs)} | last timestamp: {last} | words: {words} | merged paragraphs: {len(merged)}")
    if not segs:
        print("WARNING: no segments parsed - check the transcript format")


if __name__ == "__main__":
    main()
