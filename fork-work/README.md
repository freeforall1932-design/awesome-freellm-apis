# fork-work/ — everything in this fork that is NOT upstream's

> **Rule of this folder:** the repo root is a pure mirror of upstream
> (`open-free-llm-api/awesome-freellm-apis`). Every fork-specific addition lives
> here, in additive files only, so the daily upstream sync can never conflict
> with — or be blocked by — our work. This file is the ownership map: what
> belongs to whom, and where.

---

## 1. Why upstream sync was blocked (diagnosed 2026-12-29)

GitHub's **“Sync fork”** button refuses to update this fork. Evidence:

| Check | Result |
| :--- | :--- |
| Fork parent | `open-free-llm-api/awesome-freellm-apis` (this repo is a fork of it) |
| Compare `main...open-free-llm-api:main` | ❌ `404 — "No common ancestor between main and open-free-llm-api:main"` |
| Upstream root commit | `547c9f7` “Initial commit”, 2026-05-10T15:03:44Z |
| Fork root commit | `b2d2c53` “Initial commit”, **same timestamp, different SHA** |
| Commits on fork `main` | 274 = 273 × `github-actions[bot]` sync + 1 × upstream maintainer — **zero fork-owner commits** |
| Commits on upstream `main` | 319, same bot, continuing daily |
| Fork snapshot | Stuck at **2026-12-13** (`eb7cfdf`, 23 providers / 296 models) |
| Upstream now | **2026-12-28** status (21 providers / 256 models, +README.de/fr, +AMD) |

**Root cause:** both histories were generated independently by the same daily
sync bot (“chore: sync README from freellm.net data”), producing two unrelated
“Initial commit” roots. With no shared ancestor, GitHub cannot fast-forward or
merge — sync is permanently blocked, no matter who clicks the button. The bot
then kept advancing upstream only, so the fork silently fell behind.

### The fix (safe, loses nothing)

Because fork `main` contains **only bot/upstream content**, it can be realigned
to upstream in one move. Run locally (dry-run prints the plan):

```bash
bash fork-work/scripts/resync-fork-from-upstream.sh            # dry-run
bash fork-work/scripts/resync-fork-from-upstream.sh --apply    # reset fork main → upstream/main
```

The script adds the `upstream` remote, saves a `backup-before-resync-<date>`
branch, resets `main` to `upstream/main` and force-pushes with
`--force-with-lease`. Afterwards “Sync fork” works again — **provided `main`
stays a pure upstream mirror** (no direct bot/hand commits on fork `main`),
which is what the folder rule below guarantees.

> **Update 2026-12-29 (PR #3):** PR #1's branch had already merged
> `upstream/main` (`14533d1`) with `--allow-unrelated-histories`. Merging that
> branch (`1286b9a`) gave `main` shared ancestry with upstream — **Sync fork
> works again with no force-reset**. The resync script/workflow below are kept
> as a safety net. PR #1's vendored `fork-work/free-llm-com/` (apps, skill,
> catalog) came with that merge; its alternate website and snapshot folder
> were dropped as superseded by PR #2's (see merge commit message).

> Alternative: delete the fork and re-fork from upstream, then copy this
> `fork-work/` folder in. The reset above is simpler and keeps the fork URL.

### Click-to-run instead of a terminal (pick one)

**A. GitHub Actions button — fully click-driven, no local clone needed.**
The workflows at repo-root `.github/workflows/` (the §2 exception — GitHub
only runs workflows from that path on the default branch, so they cannot live
in `fork-work/`) give you **Run workflow** buttons:

1. Merge the PR that adds the workflows (so they exist on `main` — GitHub
   only shows `workflow_dispatch` workflows from the default branch).
2. Repo → **Actions** tab → **“Resync fork from upstream”** → **Run workflow**.
3. First run: mode = `dry_run` → read the log/summary. Second run:
   mode = `apply` + type `RESET_MAIN_TO_UPSTREAM` → Run (leave **rebuild**
   on). The job pushes a `backup-before-resync-<timestamp>` branch, resets
   `main` to `upstream/main`, restores `fork-work/` + the workflows from the
   backup, runs `scripts/build-unified-data.py` against upstream's **new**
   root `status.json`, and force-pushes it all as one additive commit.
   `fork-work/` survives and the history is related again, so “Sync fork”
   works from then on.

   Later, after any normal “Sync fork” update, refresh just the catalogue
   with the companion workflow **“Rebuild unified website data”**
   (`.github/workflows/rebuild-unified-data.yml`): Actions → Run workflow →
   it re-runs the builder and commits the regenerated `website/data.js`,
   `website/data/providers.json` and `research/provider-overlap.md` to
   `main` (or reports “no changes”).

   **Publish this website (one-time, ~30 s):** after merging, repo → **Settings →
   Pages → Source: “GitHub Actions”**, then **Actions → “Deploy unified website” →
   Run workflow**. Live URL:
   `https://freeforall1932-design.github.io/awesome-freellm-apis/` (it also
   auto-deploys on later pushes to `main` that touch `fork-work/website/`).

**B. Double-click launchers in `scripts/`** (needs a local **clone** with Git
installed — a downloaded ZIP has no `.git` and cannot push):
`run-resync-Windows.bat` (double-click) · `run-resync-macOS.command`
(right-click → Open the first time). Both just call the script above with
`--apply` and pause so you can read the output.

**C. Browser terminal (Codespaces):** on the repo page, **Code ▾ → Codespaces →
Create codespace on `main`**, then paste
`bash fork-work/scripts/resync-fork-from-upstream.sh --apply` and type
`REPLACE_MAIN` when asked. No local Git setup needed.

---

## 2. Who owns what at the repo root (upstream-synced — do not edit)

The upstream bot regenerates these files daily. Manual edits here are
overwritten or conflict on the next sync — exactly how fork work used to block
updates. Run `scripts/check-sync-blockers.sh` before committing to catch this.

| Root path | Owner | Notes |
| :--- | :--- | :--- |
| `README.md`, `README.de.md`, `README.fr.md`, `README.ja.md`, `README.ko.md`, `README.zh-CN.md`, `README.zh-TW.md` | Upstream bot (freellm.net data) | `de`/`fr` exist upstream already; they'll appear here after resync |
| `STATUS.md`, `status.json` | Upstream bot | Provider health snapshot; spine of the unified dataset |
| `assets/provider-logos-marquee.svg` | Upstream bot | Logo marquee used in READMEs |
| `code-examples/claude-code.md`, `codex.md`, `cursor.md` | Upstream | Tool setup guides |
| `CONTRIBUTING.md`, `LICENSE`, `.github/FUNDING.yml`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md` | Upstream repo | Community files (the bot pushes from outside GitHub Actions — upstream has no workflows) |
| `.github/workflows/resync-fork.yml`, `.github/workflows/rebuild-unified-data.yml`, `.github/workflows/deploy-website.yml` | **Fork exception** (only root additions) | Click-to-run resync (§1A) + click-to-run catalogue rebuild (builder only, no reset). GitHub only discovers workflows at this exact path on `main`, and the bot's file list never includes `.github/workflows/`, so they cannot block a sync; the resync workflow restores them after a reset. |

---

## 3. What's in fork-work/ (fork additions — and what each belongs to)

| Path | Belongs to / origin | Purpose |
| :--- | :--- | :--- |
| `README.md` (this file) | Fork-original | Ownership map + sync-block diagnosis & fix |
| `scripts/build-unified-data.py` | Fork-original | Merges repo-root `status.json` (freellm.net sync) with the free-llm.com catalog snapshot → unified dataset + overlap report |
| `scripts/check-sync-blockers.sh` | Fork-original | Fails if any bot-owned root file was edited; run before committing |
| `scripts/resync-fork-from-upstream.sh` | Fork-original | One-shot fix for the unrelated-history sync block (dry-run by default) |
| `scripts/run-resync-Windows.bat`, `scripts/run-resync-macOS.command` | Fork-original | Double-click launchers for the resync script (local clone + Git required; see §1B) |
| `scripts/refresh-source-snapshots.sh` | Fork-original | Re-downloads both source snapshots + changelog, then rebuilds the dataset (one command) |
| `scripts/record-status-snapshot.sh` | Fork-original | Copies current root `status.json` into `status-history/<date>.json` after each sync |
| `../.github/workflows/resync-fork.yml` (repo root) | Fork-original | Click-to-run Actions resync (§1A) with optional built-in data rebuild — lives at root because GitHub only discovers workflows there; never touched by the bot |
| `../.github/workflows/rebuild-unified-data.yml` (repo root) | Fork-original | Standalone click-to-run builder: regenerates the website dataset from the synced root `status.json` and commits it to `main` |
| `../.github/workflows/deploy-website.yml` (repo root) | Fork-original | Publishes `website/` to GitHub Pages on merge/push to `main` (one-time Settings → Pages step, §1A) |
| `website/index.html`, `style.css`, `app.js` | Fork-original | Unified presentable website (both directories, filters, comparison, sync-fix note) |
| `website/data.js`, `website/data/providers.json` | **Generated** by `build-unified-data.py` | Merged dataset: 110 providers (14 in both · 9 repo-only · 87 free-llm.com-only) |
| `research/free-llm-vs-freellm.md` | Fork-authored research | Is free-llm.com the same site as freellm.net? GitHub sources, overlap verdict |
| `research/free-llm-com-offerings-and-additions.md` | Fork-authored research | Crawl inventory of free-llm.com + prioritized backlog of what can be added to this repo |
| `research/integrations-index.md` | Fork-authored index | Links free-llm.com’s 21 integration guides + this repo’s 3 tool guides |
| `research/code-examples-index.md` | Fork-authored index (generated list) | 131 per-provider example folders vendored at `fork-work/free-llm-com/code-examples/` + upstream links |
| `research/upstream-pr-draft.md` | Fork-authored draft | Ready-to-paste PR text for upstream (root READMEs can only change via upstream) |
| `research/provider-overlap.md` | **Generated** by `build-unified-data.py` | Matched / repo-only / free-llm.com-only provider tables — do not hand-edit |
| `research/_sources/free-llm-com-providers.json` | **External snapshot** — `nejib1/Free-LLM` `data/providers.json` (MIT) | free-llm.com catalog: 101 providers / 578 models |
| `research/_sources/freellm-net-status-upstream.json` | **External snapshot** — upstream `status.json` (MIT) | Upstream's Dec 28 snapshot, kept for comparison with this fork's Dec 13 root copy |
| `research/_sources/free-tier-changelog.md` | **External snapshot** — `nejib1/Free-LLM` `FREE-TIER-CHANGELOG.md` (MIT) | free-llm.com’s dated free→paid change log (reference for what changed & when) |
| `status-history/` | **Generated seed + snapshots** (upstream bot output, MIT) | 30 daily `status.json` snapshots (2026-11-28→12-28) extracted from upstream git history; builder turns them into per-provider sparklines |
| `free-llm-com/` | **Vendored** — `nejib1/Free-LLM` @ `8491f5c` (MIT, see its `PROVENANCE.md`) | 10 starter apps (runnable code), Agent Skill, catalog JSON, changelog, 131 `code-examples/` folders — incorporated from PR #1 + PR #3 |
| `research/_sources/README.md` | Fork-original | Provenance + refresh commands for the snapshots above |

Preview the website (any static server works, e.g.):

```bash
python3 -m http.server 8000 --bind 0.0.0.0 --directory fork-work/website
# or just open fork-work/website/index.html — data.js is loaded inline, no fetch needed
```

Refresh the merged data after resyncing `main` or fetching newer snapshots:

```bash
python3 fork-work/scripts/build-unified-data.py
bash fork-work/scripts/check-sync-blockers.sh
```

---

## 4. Rules going forward

1. **Root = upstream mirror.** Never hand-edit the bot-owned files in §2.
2. **All fork work → `fork-work/`** on feature branches; `main` only ever moves via upstream sync.
3. **Generated files** (`website/data.js`, `website/data/providers.json`, `research/provider-overlap.md`) are rebuilt by the script — never hand-edit.
4. **Want a change in the READMEs?** Open a PR against `open-free-llm-api/awesome-freellm-apis` upstream — the bot regenerates them daily, so fork-side edits would be overwritten anyway.
5. **After resyncing `main`**, re-run the builder: upstream's newer `status.json` (e.g. the new `amd` provider) will merge in automatically.
