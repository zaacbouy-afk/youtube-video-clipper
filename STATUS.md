# Status log

The running log of the pipeline. The AI agent appends one line here at the end
of every cycle, and reads back over it as accumulated precedent for the
judgment calls it makes (see `FACTORY.md` for the rules those calls follow).

Each line records one processed video:

```
- <video-id> "<title>" - N clips, <fit>/<captions> - <note>
```

- **fit**: `crop` (raw/uncaptioned source) or `box` (already-captioned source)
- **captions**: `on` (burn our captions) or `off`
- **note**: why clips were kept/dropped/skipped — the reasoning, so future
  cycles stay consistent

Skipped sources (music, no speech, etc.) are logged here with the reason but
are **not** added to `done.txt`.

## Log
- (empty - the pipeline appends here as it runs)
