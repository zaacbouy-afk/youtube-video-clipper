#!/usr/bin/env python3
"""Cut one vertical (9:16) clip with burned-in bold-sans karaoke captions.

Usage:
  python clip.py downloads/<id>.mp4 --start 474.94 --end 500.16 --out output/<id>/clip_01.mp4

Reads word timestamps from transcripts/<stem>.json, snaps the cut to the words
inside [start,end] (+ small pads), reframes the landscape source to 1080x1920 by
zoom+crop-to-fill, and burns captions: up to N words on screen, active word in yellow.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

# --- caption style knobs (the look the user reacts to) -----------------------
FONT = "Arial"          # guaranteed on Windows; swap to Montserrat/Anton later
FONTSIZE = 90
MAXCHARS = 14          # pack words up to this width so a line never overflows 1080
FILLERS = {"uh", "um", "umm", "uhh", "mm", "mmm", "hmm", "ah"}
CAP_Y = 1380           # vertical caption position (of 1920); below a centered face
UPPER = True
WHITE = r"&H00FFFFFF"
YELLOW = r"&H0000FFFF"  # ASS colour is &HAABBGGRR
LEAD, TAIL = 0.12, 0.30  # seconds of breathing room around speech


def fmt(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(words, t0):
    """words: list of {word,start,end} for the clip; t0: cut start (rebase origin)."""
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT},{FONTSIZE},{WHITE},&H00000000,&H64000000,-1,0,1,6,2,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    words = [w for w in words if w["word"].strip().lower().strip(",.?!") not in FILLERS]
    chunks, cur, curlen = [], [], 0
    for w in words:
        tok = w["word"].strip()
        add = len(tok) + (1 if cur else 0)
        if cur and curlen + add > MAXCHARS:
            chunks.append(cur)
            cur, curlen, add = [], 0, len(tok)
        cur.append(w)
        curlen += add
    if cur:
        chunks.append(cur)
    for chunk in chunks:
        chunk_end = chunk[-1]["end"]
        for wi, w in enumerate(chunk):
            ev_s = w["start"] - t0
            ev_e = (chunk[wi + 1]["start"] if wi + 1 < len(chunk) else chunk_end) - t0
            parts = []
            for k, cw in enumerate(chunk):
                tok = cw["word"].strip()
                if UPPER:
                    tok = tok.upper()
                if k == wi:
                    parts.append(f"{{\\c{YELLOW}}}{tok}{{\\c{WHITE}}}")
                else:
                    parts.append(tok)
            text = f"{{\\pos(540,{CAP_Y})}}" + " ".join(parts)
            lines.append(f"Dialogue: 0,{fmt(ev_s)},{fmt(ev_e)},Cap,,0,0,0,,{text}")
    assert lines, "no caption events built"
    return header + "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--start", type=float, required=True)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--transcript", default=None)
    ap.add_argument("--fit", choices=["crop", "blur", "box"], default="crop",
                    help="crop=zoom+fill (raw sources); blur=blurred-fill (keeps a pre-captioned landscape frame intact); "
                         "box=crop to a boxy 4:3 (zoomed in a bit vs raw 16:9) then letterbox with plain black bars top/bottom")
    ap.add_argument("--captions", choices=["on", "off"], default="on",
                    help="off for sources that already have burned-in captions")
    args = ap.parse_args()

    video = Path(args.video)
    tpath = Path(args.transcript) if args.transcript else Path("transcripts") / (video.stem + ".json")
    words_all = json.loads(tpath.read_text(encoding="utf-8"))["words"]

    words = [w for w in words_all if w["start"] >= args.start - 0.05 and w["end"] <= args.end + 0.05]
    assert words, f"no words in [{args.start},{args.end}]"
    cut_s = max(0.0, words[0]["start"] - LEAD)
    cut_e = words[-1]["end"] + TAIL
    assert cut_e > cut_s

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.fit == "blur":
        vf = ("[0:v]split=2[bg][fg];"
              "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bgb];"
              "[fg]scale=1080:-1[fgs];"
              "[bgb][fgs]overlay=(W-w)/2:(H-h)/2")
    elif args.fit == "box":
        vf = "crop=ih*4/3:ih,scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black"
    else:
        vf = "scale=-2:1920,crop=1080:1920"

    if args.captions == "on":
        ass = out.with_suffix(".ass")
        ass.write_text(build_ass(words, cut_s), encoding="utf-8")
        ass_filter = str(ass.resolve()).replace("\\", "/").replace(":", "\\:")
        vf += f",subtitles='{ass_filter}'"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{cut_s:.3f}", "-to", f"{cut_e:.3f}", "-i", str(video),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        str(out),
    ]
    print(f"[clip] {out.name}  {cut_s:.2f}-{cut_e:.2f} ({cut_e-cut_s:.1f}s) {len(words)} words", file=sys.stderr)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
