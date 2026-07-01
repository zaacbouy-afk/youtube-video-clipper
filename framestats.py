#!/usr/bin/env python3
"""Visual QA for a clip window: detect frames with no clear subject -
the creator's full-screen text cards, or the speaker walked out of frame.

Samples the 9:16 center-crop region (what the clip actually uses) at low res and
measures the fraction of 'midtone' pixels. Talking-head shots are midtone-rich
(skin, clothing, hair); text cards (white bg + black text) and blown-out empty
walls are not.

For talking-head / real-footage sources. Animated or all-text sources are
uniformly low-midtone, so this check is gated per-video (skip it for those).
"""
import argparse
import subprocess
import numpy as np

W, H, FPS = 64, 114, 2  # tiny 9:16 sample grid, 2 frames/sec


def window_midtone(video, start, end):
    vf = f"crop=ih*9/16:ih,scale={W}:{H},format=gray,fps={FPS}"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
           "-i", video, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (W * H)
    assert n > 0, "no frames sampled"
    arr = np.frombuffer(raw[:n * W * H], dtype=np.uint8).reshape(n, H, W) / 255.0
    return ((arr > 0.20) & (arr < 0.80)).mean(axis=(1, 2))  # midtone frac per frame


def judge(video, start, end, thresh=0.35, bad_limit=0.15):
    mt = window_midtone(video, start, end)
    avg = float(mt.mean())
    bad_frac = float((mt < thresh).mean())
    clean = avg >= thresh and bad_frac < bad_limit
    return clean, avg, float(mt.min()), bad_frac


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--start", type=float, required=True)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--thresh", type=float, default=0.35)
    args = ap.parse_args()
    clean, avg, worst, bad = judge(args.video, args.start, args.end, args.thresh)
    print(f"avg_midtone={avg:.3f} worst={worst:.3f} bad_frac={bad:.2f} -> {'CLEAN' if clean else 'FLAG'}")


if __name__ == "__main__":
    main()
