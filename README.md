# Clip Pipeline

Turns long YouTube videos into short vertical clips with captions, automatically.
You tell it what kind of videos to look for; an AI does the editing decisions
(which moments to cut, how to caption them) and saves finished clips to a folder.

**It does NOT post anything anywhere.** Clips are only saved to the `output`
folder on your computer. Uploading them is up to you and happens outside this tool.

---

## What you need first

1. **Windows** (this uses `.bat` setup files).
2. **An AI coding assistant** — this tool uses one to make the editing decisions.
   It's built for Claude Code (the `claude` command).
   <!-- link: put the Claude Code (or your chosen AI CLI) install/subscription page here -->

Everything else (Python, ffmpeg, yt-dlp) is installed for you by the setup file.

---

## Setup (do this once)

1. Download this folder to your computer.
2. Double-click **`setup.bat`**. It installs everything and may take a few
   minutes. If it says to close the window and re-run, do that.
3. Open **`topics.txt`** (created for you) and type in what you want clipped —
   one search phrase per line. Example:
   ```
   cooking tips for beginners
   home workout no equipment
   ```

That's it.

---

## Using it

Double-click **`run.bat`**. It processes **one video** from start to finish:
finds a video matching your topics, downloads it, picks the best moments, adds
captions, and saves the clips.

- Finished clips appear in the **`output`** folder.
- A summary of what it did is written to **`STATUS.md`**.

Run it again for the next video. To run it automatically on a schedule, see
"Automation" below.

---

## The one file that controls the AI's editing

**`FACTORY.md`** is the brain. It's a plain-English instruction sheet the AI
reads every time it runs — it decides how many clips to make, what counts as a
good moment, when to skip a video, and how captions are placed. **Edit
`FACTORY.md` to change how the AI clips.** No programming needed; it's just
written instructions.

(The `factory_cycle_prompt.txt` file is the short "go do one cycle" command
that points the AI at `FACTORY.md` — you normally don't need to touch it.)

---

## The files, briefly

| File | What it's for |
|------|---------------|
| `setup.bat` | Installs everything (run once) |
| `run.bat` | Runs one clipping cycle |
| `topics.txt` | Your list of what to search for (you edit this) |
| `FACTORY.md` | The AI's editing instructions (edit to change behavior) |
| `STATUS.md` | Log of everything the AI has done |
| `output/` | Where your finished clips are saved |

The `.py` files are the machinery (download, transcribe, cut) — you don't need
to open them.

---

## Automation (optional, advanced)

`run_cycle.ps1` is a script you can point Windows Task Scheduler at to run a
cycle on a repeating timer. To stop an automated loop, put an empty file named
`STOP` in this folder — it finishes the current clip and stops.

---

## Note on rights

This downloads and re-edits other people's videos. You are responsible for
whether you have the right to use and share whatever you run it on. This tool
just does the editing.

---

## Contributing

See `CONTRIBUTING.md`.
