#!/usr/bin/env python3
"""Scout: auto-find candidate long-form source videos and queue them.

Searches YouTube via yt-dlp (no API key), filters by duration, dedups against
queue.txt + done.txt, and appends new watch URLs to queue.txt. This is the
"link selector" half of the factory; the producer (the AI agent) drains the queue.

Search topics come from topics.txt (one query per line, '#' comments/blank
lines ignored) - edit that file to point scout.py at your own content niche.

Usage: python scout.py [--n 25] [--min 240] [--max 2400] [--query "..."]
"""
import argparse
import random
import re
import subprocess
from pathlib import Path


def load_topics():
    p = Path("topics.txt")
    if not p.exists():
        return []
    return [ln.strip() for ln in p.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")]


def vid_of(s):
    m = re.search(r"(?:v=|youtu\.be/|/watch\?v=)([A-Za-z0-9_-]{11})", s)
    if m:
        return m.group(1)
    s = s.strip()
    return s[-11:] if len(s) >= 11 else s


def known_ids():
    ids = set()
    for f in ("queue.txt", "done.txt"):
        p = Path(f)
        if p.exists():
            ids.update(vid_of(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip())
    return ids


def search(query, n):
    out = subprocess.run(
        ["yt-dlp", f"ytsearch{n}:{query}", "--flat-playlist",
         "--print", "%(id)s\t%(duration)s\t%(title)s"],
        capture_output=True, text=True,
    ).stdout.strip().splitlines()
    rows = []
    for line in out:
        p = line.split("\t")
        if len(p) >= 2:
            try:
                rows.append((p[0], float(p[1]), p[2] if len(p) > 2 else ""))
            except ValueError:
                continue  # duration missing/NA
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default=None)
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--min", type=int, default=240)   # >=4 min  (skip shorts)
    ap.add_argument("--max", type=int, default=2400)  # <=40 min (skip 2hr music/streams)
    args = ap.parse_args()

    if args.query:
        query = args.query
    else:
        topics = load_topics()
        assert topics, "no --query given and topics.txt is empty/missing - add search queries, one per line"
        query = random.choice(topics)
    have = known_ids()
    new = [(v, t) for v, d, t in search(query, args.n) if v not in have and args.min <= d <= args.max]

    if new:
        with open("queue.txt", "a", encoding="utf-8") as f:
            for v, _ in new:
                f.write(f"https://www.youtube.com/watch?v={v}\n")
    print(f"queued {len(new)} new (query={query!r}, searched {args.n})")
    for v, t in new:
        print(f"  {v}  {t[:70]}")


if __name__ == "__main__":
    main()
