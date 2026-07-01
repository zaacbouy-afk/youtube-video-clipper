#!/usr/bin/env python3
"""Transcribe a video to word-level JSON using local faster-whisper.

Usage: python transcribe.py downloads/<id>.mp4 [--model medium] [--device auto]
Writes transcripts/<stem>.json with full text, segments, and per-word timestamps.

Tries CUDA first (RTX GPU), falls back to CPU if the CUDA libs won't load.
"""
import argparse
import json
import os
import sys
from pathlib import Path


def _add_cuda_dll_dirs():
    """Windows: let ctranslate2 find cuBLAS/cuDNN shipped as pip wheels."""
    try:
        import nvidia
    except ImportError:
        return
    seen = set()
    for base in list(getattr(nvidia, "__path__", [])):  # namespace pkg: __file__ is None
        for dll in Path(base).rglob("*.dll"):
            d = str(dll.parent)
            if d not in seen:
                seen.add(d)
                os.add_dll_directory(d)
                os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")


def transcribe(video, model_size, device):
    _add_cuda_dll_dirs()
    from faster_whisper import WhisperModel
    order = [device] if device in ("cuda", "cpu") else ["cuda", "cpu"]
    last = None
    for dev in order:
        compute = "float16" if dev == "cuda" else "int8"
        try:
            model = WhisperModel(model_size, device=dev, compute_type=compute)
            segments, info = model.transcribe(str(video), word_timestamps=True, vad_filter=True)
            segments = list(segments)  # force lazy CUDA load errors to surface here
            return segments, info, dev
        except Exception as e:  # noqa: BLE001 - any GPU failure -> try CPU
            last = e
            print(f"[transcribe] {dev} failed: {e}", file=sys.stderr)
    raise last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--model", default="medium")
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    video = Path(args.video)
    out = Path(args.out) if args.out else Path("transcripts") / (video.stem + ".json")
    out.parent.mkdir(parents=True, exist_ok=True)

    segments, info, device = transcribe(video, args.model, args.device)
    print(f"[transcribe] model={args.model} device={device} -> {video.name}", file=sys.stderr)

    words, segs, parts = [], [], []
    for seg in segments:
        segs.append({"start": round(seg.start, 3), "end": round(seg.end, 3), "text": seg.text.strip()})
        parts.append(seg.text)
        for w in (seg.words or []):
            words.append({"word": w.word, "start": round(w.start, 3), "end": round(w.end, 3)})
        print(f"  [{seg.start:6.2f}-{seg.end:6.2f}] {seg.text.strip()}", file=sys.stderr)

    data = {
        "video": str(video),
        "model": args.model,
        "device": device,
        "language": info.language,
        "duration": round(info.duration, 3),
        "text": "".join(parts).strip(),
        "segments": segs,
        "words": words,
    }
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # sanity check: words exist and timestamps are sane
    assert words, "no words transcribed"
    assert all(w["end"] >= w["start"] for w in words), "word end before start"
    print(f"[transcribe] {len(words)} words, {len(segs)} segments -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
