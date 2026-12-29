# status-history/ — daily provider-status snapshots

One JSON per day (`YYYY-MM-DD.json`), each a copy of upstream's root
`status.json` for that date (schema: `generated_at`, `summary`,
`providers[]` with `slug`/`status`).

- **Seeded 2026-12-29 with 30 snapshots (2026-11-28 → 2026-12-28)** extracted
  from upstream's git history — every daily bot commit touched `status.json`,
  and that history became ours when PR #1 was incorporated (PR #3 merge
  `1286b9a`). So the "30-day history" starts real, not empty.
- **Consumed by** `scripts/build-unified-data.py`, which emits
  `status_history` (per unified provider: `[{date, status}, …]`) into
  `website/data/providers.json` + `data.js`. The website draws a sparkline
  and `operational/total` count on each repo-tracked provider card.
- **Adding a day:** after each upstream sync, run
  `bash fork-work/scripts/record-status-snapshot.sh` — it copies the current
  root `status.json` here under its `generated_at` date (no-op if present),
  then rebuild (`python3 fork-work/scripts/build-unified-data.py`, or the
  *Rebuild unified website data* Actions workflow).

Snapshots are upstream bot output (MIT, see repo `LICENSE`) — kept verbatim.
