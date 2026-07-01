#!/usr/bin/env python3
"""Render all picks for one video. Picks is a JSON list of objects:
  {"start": 474.94, "end": 500.16, "slug": "cover_charge",
   "fit": "crop"|"blur" (default crop), "captions": "on"|"off" (default on)}

Usage: python make_clips.py <id> picks.json
Renders output/<id>/clip_01_<slug>.mp4 ... by calling clip.py per pick.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("picks")
    args = ap.parse_args()

    picks = json.loads(Path(args.picks).read_text(encoding="utf-8"))
    video = f"downloads/{args.vid}.mp4"
    outdir = Path("output") / args.vid
    for i, p in enumerate(picks, 1):
        out = outdir / f"clip_{i:02d}_{p.get('slug', 'clip')}.mp4"
        subprocess.run(
            [sys.executable, "clip.py", video,
             "--start", str(p["start"]), "--end", str(p["end"]), "--out", str(out),
             "--fit", p.get("fit", "crop"), "--captions", p.get("captions", "on")],
            check=True,
        )
    print(f"{len(picks)} clips -> {outdir}")


if __name__ == "__main__":
    main()
