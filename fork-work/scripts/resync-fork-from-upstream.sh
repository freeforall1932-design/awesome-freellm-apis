#!/usr/bin/env bash
# resync-fork-from-upstream.sh -- fix the blocked "Sync fork" update.
#
# WHY THIS IS NEEDED (diagnosed 2026-12-29):
#   This fork (freeforall1932-design/awesome-freellm-apis) and its parent
#   (open-free-llm-api/awesome-freellm-apis) share NO common ancestor:
#     parent root: 547c9f7 "Initial commit" 2026-05-10T15:03:44Z
#     fork   root: b2d2c53 "Initial commit" 2026-05-10T15:03:44Z  (same time, different SHA!)
#   GitHub's compare API returns: "No common ancestor between main and
#   open-free-llm-api:main" -- so the "Sync fork" button can never fast-forward
#   or merge. Both histories were generated independently by the same daily
#   sync bot, and the two repos have now drifted apart (fork stopped at
#   2026-12-13 while upstream continued to 2026-12-29).
#
#   No fork-unique work is lost by resetting: every commit on fork `main` is
#   either the bot's (273) or the upstream maintainer's (1). All fork-specific
#   work belongs in fork-work/ on feature branches (see fork-work/README.md).
#
# USAGE:
#   bash fork-work/scripts/resync-fork-from-upstream.sh            # dry-run: print the plan
#   bash fork-work/scripts/resync-fork-from-upstream.sh --apply    # actually reset fork main
#
# Run this LOCALLY (not in Arena) from a clean working tree. --apply asks you
# to type REPLACE_MAIN, saves a backup branch of the old main, then resets
# local main to upstream/main and force-pushes with --force-with-lease.
# Afterwards `main` = pure upstream mirror again and "Sync fork" works --
# as long as nobody commits bot/hand edits directly to fork main again.
set -euo pipefail

UPSTREAM_URL="https://github.com/open-free-llm-api/awesome-freellm-apis.git"
cd "$(git rev-parse --show-toplevel)" || exit 2

if [ "${1:-}" = "--apply" ]; then
  APPLY=1
else
  APPLY=0
  echo "DRY RUN (pass --apply to execute). Nothing will be changed."
  echo ""
fi

echo "Plan:"
echo "  1. git remote add upstream $UPSTREAM_URL   (skipped if already present)"
echo "  2. git fetch upstream main"
echo "  3. git checkout main"
echo "  4. git branch backup-before-resync-<date>   (safety copy of old fork main)"
echo "  5. git reset --hard upstream/main"
echo "  6. git push --force-with-lease origin main"
echo ""

if [ "$APPLY" -eq 0 ]; then
  echo "Current remotes:"; git remote -v || true
  echo ""
  echo "Fork main contains ONLY upstream content (bot + upstream maintainer),"
  echo "so step 5 loses nothing. Your fork-work/ additions are untouched."
  echo "Re-run with --apply when ready."
  exit 0
fi

# --- safety checks -----------------------------------------------------------
if [ -n "$(git status --porcelain)" ]; then
  echo "ERROR: working tree is not clean. Commit or stash your work first." >&2
  exit 1
fi
echo "This will REPLACE this fork's main branch history with upstream's."
echo "A backup branch will be created first. Type REPLACE_MAIN to continue:"
read -r CONFIRM
if [ "$CONFIRM" != "REPLACE_MAIN" ]; then
  echo "Aborted."
  exit 1
fi

# --- execute -----------------------------------------------------------------
if ! git remote get-url upstream >/dev/null 2>&1; then
  git remote add upstream "$UPSTREAM_URL"
fi
git fetch upstream main
git checkout main
BACKUP="backup-before-resync-$(date +%Y%m%d)"
git branch -f "$BACKUP" HEAD 2>/dev/null || true
echo "Backup branch: $BACKUP"
git reset --hard upstream/main
git push --force-with-lease origin main

echo ""
echo "Done. Fork main now mirrors upstream. Next steps:"
echo "  - Delete the backup branch later once satisfied: git branch -D $BACKUP && git push origin --delete $BACKUP"
echo "  - Rebase/merge your feature branch (with fork-work/) onto the new main."
echo "  - Keep main a pure upstream mirror from now on; fork work only in fork-work/."
