# Clip factory - one cycle

Plain-text operating spec for an AI coding agent to run one cycle of the pipeline
unattended. Works with any AI coding CLI capable of headless/non-interactive
prompt execution (Claude Code, OpenAI Codex CLI, etc.) - this file has no
tool-specific instructions in it.
<!-- link: your AI CLI's docs on headless/non-interactive execution -->

Work in this repository's root. Always use `.venv\Scripts\python.exe`.

## Setup (fresh clone)
- Python venv: `uv venv .venv && uv pip install -r requirements.txt` (or plain `pip install -r requirements.txt` in a venv you create yourself - `uv` isn't required, just what this one was built with).
- External CLI tools, not in requirements.txt, must be on PATH: `yt-dlp` and `ffmpeg`/`ffprobe`.
- No API keys needed - transcription is local (faster-whisper), GPU is auto-detected with a CPU fallback.
- `downloads/`, `transcripts/`, `output/` are gitignored (large generated binaries) - they rebuild/refill as the loop runs; only `queue.txt`/`done.txt`/`STATUS.md` carry state across a fresh clone.
- Copy `topics.example.txt` to `topics.txt` and edit it to your own content niche - `scout.py` reads search queries from `topics.txt` (gitignored, personal) and refuses to run without it if no `--query` is given.

## Stop conditions (check FIRST, before any work)
- If a file named `STOP` exists in this folder -> append `STOPPED (kill switch)` to STATUS.md and end the loop (do not reschedule).
- If near your AI CLI/subscription's usage or rate limit -> append `PAUSED (usage cap, will resume when window resets)` to STATUS.md and stop scheduling.

## One cycle = one video
1. **Refill:** if `queue.txt` has fewer than 4 links, run `python scout.py` to auto-queue more.
2. **Ingest:** take the FIRST url in `queue.txt`; run `python ingest.py <url>` (downloads + transcribes, prints the id).
3. **Vet + pick (this is the judgment step):**
   - Read `transcripts/<id>.json`. If it's music / has no real speech, or it's a low-value already-captioned repost with nothing original to add -> skip (log why), remove from queue.
   - Otherwise pick the **3-6 best** standalone clips. A clip must: be self-contained (no prior context needed), open on a hook in the first 1-2s, and land a real punch (reframe / hard truth / payoff) - never pad to a number.
   - Run `python framestats.py <video> --start S --end E` on each window; for talking-head sources drop any window it FLAGs (text card / subject out of frame). Eyeball a frame if unsure.
   - Mode per source: **raw/uncaptioned -> `fit=crop captions=on`** (our bold-sans captions). **Already-captioned landscape -> `fit=box captions=on`** - keep theirs (it's inside the boxed 4:3 video band) AND render ours too: our caption line (CAP_Y=1380 in clip.py) sits in the black letterbox band *below* the video for any normal landscape source, so it doesn't overlap theirs - note it. (`fit=blur` still exists as an older blurred-fill alternative but `box`'s plain black letterbox is now the default for this case.)
4. **Render:** write the picks to `picks.json` (list of `{start,end,slug,fit,captions}`) and run `python make_clips.py <id> picks.json`.
5. **Log + advance:** remove that url from `queue.txt`, append `<id>` to `done.txt`, and append one line to STATUS.md:
   `- <id> "<title>" - N clips, <fit>/<captions> - <note>`
6. Continue to the next video.

## Quality reminder
Output quality is capped by source quality. Prefer raw, uncaptioned talking/speech videos.

Watermarked reposts (someone else's captions/logo baked into the frame, often over stock/anime b-roll): treat like any other already-captioned source -> `fit=box captions=on`. The watermark rides along either way (crop, blur, and box all preserve center-frame content, so there's no reframe that dodges a centered mark) - ship it anyway if the quote is good, but note "repost, watermarked" in the STATUS.md log line so it's visible later, don't silently blend it in with original creator content.
