#!/usr/bin/env python3
"""Ingest a video for clipping: download (yt-dlp) + transcribe (faster-whisper).

Usage: python ingest.py <url-or-id> [--model medium]
Writes downloads/<id>.mp4 and transcripts/<id>.json (skips work already done),
then prints the video id on the last line so a caller can chain on it.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

FMT = "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/bv*+ba/b"


def to_url(s):
    return s if s.startswith("http") else f"https://www.youtube.com/watch?v={s}"


def download(url):
    Path("downloads").mkdir(exist_ok=True)
    vid = subprocess.run(
        ["yt-dlp", "--no-playlist", "--skip-download", "--print", "%(id)s", url],
        capture_output=True, text=True, check=True,
    ).stdout.strip().splitlines()[-1]
    out = Path("downloads") / f"{vid}.mp4"
    if not out.exists():
        subprocess.run(
            ["yt-dlp", "-f", FMT, "--merge-output-format", "mp4", "--no-playlist",
             "-o", f"downloads/{vid}.%(ext)s", url],
            check=True,
        )
    return vid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--model", default="medium")
    args = ap.parse_args()

    vid = download(to_url(args.url))
    if not (Path("transcripts") / f"{vid}.json").exists():
        subprocess.run([sys.executable, "transcribe.py", f"downloads/{vid}.mp4",
                        "--model", args.model], check=True)
    print(vid)


if __name__ == "__main__":
    main()
