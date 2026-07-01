# Contributing

## Style

This codebase is deliberately small: each script is one file, does one job,
and has no dependencies beyond what's in `requirements.txt`. Keep it that way.

- No new abstractions (classes, config layers, plugin systems) for a single
  use case. A few similar lines beat a premature helper.
- No new dependency if the standard library or an existing one already covers
  it.
- Comments explain *why*, not *what* — skip comments a reader wouldn't need.
- Prefer editing an existing script over adding a new one.

If a change needs more structure than this implies, open an issue first and
make the case for it.

## Testing changes

There's no test suite — verify by running the affected script directly against
a real video and checking the output (`framestats.py` on a known window,
`clip.py` on a real transcript, etc.). If you add non-trivial branching logic,
leave one small runnable check behind (an `assert`-based sanity check or a
`test_*.py` script) rather than nothing at all.

## Pipeline changes

If you change the editorial rules (what counts as a good clip, when to skip a
source, caption/fit policy), update `FACTORY.md` — it's the source of truth an
AI agent reads to run the pipeline, not just documentation.

## Pull requests

Keep PRs scoped to one change. Explain the *why* in the description; the diff
already shows the *what*.
