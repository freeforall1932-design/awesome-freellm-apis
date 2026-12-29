#!/usr/bin/env bash
# record-status-snapshot.sh — seed today's status into fork-work/status-history/.
# Copies repo-root status.json to status-history/<generated_at>.json (skips if
# that date already exists), then reminds you to rebuild. Run after each
# upstream sync so the website sparklines keep growing.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 2

DATE=$(python3 -c "import json; print(json.load(open('status.json')).get('generated_at','')[:10])")
if [ -z "$DATE" ]; then
  echo "ERROR: status.json has no generated_at date." >&2
  exit 1
fi

DEST="fork-work/status-history/$DATE.json"
if [ -f "$DEST" ]; then
  echo "Already recorded: $DEST (nothing to do)"
  exit 0
fi

cp status.json "$DEST"
echo "Recorded $DEST"
echo "Next: python3 fork-work/scripts/build-unified-data.py   (or the Rebuild Actions workflow)"
