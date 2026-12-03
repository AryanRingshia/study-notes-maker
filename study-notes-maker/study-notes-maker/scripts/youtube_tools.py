#!/usr/bin/env python3
"""Captions and frames for study notes.

  check                         exit 0 if YouTube is reachable and yt-dlp is importable
  subs   --url URL --out DIR    download English captions (manual first, then auto) as .vtt
  frames --url URL  --at 12:34 [--at ...] --out DIR    capture frames from a YouTube video
  frames --file VIDEO --at 12:34 [--at ...] --out DIR  capture frames from a local video file

Frames need ffmpeg. URL modes need yt-dlp and network access to YouTube, which cloud
workspaces usually lack. On failure the script says so and exits 2, so the caller can
fall back to placeholders.
"""
import argparse
import os
import shutil
import subprocess
import sys
import urllib.request


def to_sec(ts):
    s = 0
    for p in ts.split(":"):
        s = s * 60 + int(p)
    return s


def safe(ts):
    return ts.replace(":", "-")


def have_ytdlp():
    try:
        import yt_dlp  # noqa: F401
        return True
    except ImportError:
        return shutil.which("yt-dlp") is not None


def ytdlp_cmd():
    return [sys.executable, "-m", "yt_dlp"] if _module_ok() else ["yt-dlp"]


def _module_ok():
    try:
        import yt_dlp  # noqa: F401
        return True
    except ImportError:
        return False


def reachable():
    try:
        urllib.request.urlopen("https://www.youtube.com/", timeout=8)
        return True
    except Exception:
        return False


def cmd_check(_):
    ok_net, ok_dl, ok_ff = reachable(), have_ytdlp(), shutil.which("ffmpeg") is not None
    print(f"youtube reachable: {ok_net} | yt-dlp: {ok_dl} | ffmpeg: {ok_ff}")
    sys.exit(0 if (ok_net and ok_dl) else 2)


def cmd_subs(a):
    if not (have_ytdlp() and reachable()):
        print("cannot fetch captions here (no yt-dlp or no access to YouTube) - ask user to paste transcript")
        sys.exit(2)
    os.makedirs(a.out, exist_ok=True)
    cmd = ytdlp_cmd() + ["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "en.*,en",
                         "--sub-format", "vtt", "-o", os.path.join(a.out, "%(id)s.%(ext)s"), a.url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(r.stdout[-1500:])
    if r.returncode != 0:
        print(r.stderr[-1500:])
        sys.exit(2)


def grab(video, ts, out_png):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(to_sec(ts)), "-i", video, "-frames:v", "1", "-q:v", "2", out_png]
    return subprocess.run(cmd).returncode == 0 and os.path.exists(out_png)


def cmd_frames(a):
    if shutil.which("ffmpeg") is None:
        print("ffmpeg not found - cannot capture frames")
        sys.exit(2)
    os.makedirs(a.out, exist_ok=True)
    done, failed = [], []
    if a.file:
        for ts in a.at:
            png = os.path.join(a.out, f"frame_{safe(ts)}.png")
            (done if grab(a.file, ts, png) else failed).append(ts)
    else:
        if not (have_ytdlp() and reachable()):
            print("cannot download from YouTube here - use placeholders or ask for screenshots / the video file")
            sys.exit(2)
        for ts in a.at:
            s = to_sec(ts)
            clip = os.path.join(a.out, f"clip_{safe(ts)}.mp4")
            cmd = ytdlp_cmd() + ["-f", "bv*[height<=720][ext=mp4]/b[height<=720]/b", "--download-sections",
                                 f"*{max(s - 1, 0)}-{s + 3}", "--force-keyframes-at-cuts", "-o", clip, a.url]
            r = subprocess.run(cmd, capture_output=True, text=True)
            png = os.path.join(a.out, f"frame_{safe(ts)}.png")
            if r.returncode == 0 and os.path.exists(clip):
                ok = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", clip, "-frames:v", "1", png]).returncode == 0
                os.remove(clip)
                (done if ok else failed).append(ts)
            else:
                failed.append(ts)
    print(f"frames saved: {', '.join(done) or 'none'}")
    if failed:
        print(f"frames failed: {', '.join(failed)} - use placeholders for these")
        sys.exit(2 if not done else 0)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p = sub.add_parser("subs")
    p.add_argument("--url", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("frames")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--url")
    g.add_argument("--file")
    p.add_argument("--at", action="append", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args()
    {"check": cmd_check, "subs": cmd_subs, "frames": cmd_frames}[a.cmd](a)


if __name__ == "__main__":
    main()
