#!/usr/bin/env bash
# refresh-source-snapshots.sh — re-download the external snapshots, then rebuild.
#
# One command does what fork-work/research/_sources/README.md lists manually:
#   1. free-llm.com catalog   (nejib1/Free-LLM data/providers.json, MIT)
#   2. upstream status.json   (open-free-llm-api/awesome-freellm-apis, MIT)
#   3. free-llm.com free-tier changelog snapshot (MIT)
#   4. Rebuild the unified dataset (build-unified-data.py)
# Requires: git, gh (authenticated), python3. Run from anywhere in the clone.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 2
SRC="fork-work/research/_sources"
mkdir -p "$SRC"

echo "Fetching free-llm.com catalog..."
gh api repos/nejib1/Free-LLM/contents/data/providers.json --jq .content \
  | base64 -d > "$SRC/free-llm-com-providers.json"

echo "Fetching upstream freellm.net status snapshot..."
gh api repos/open-free-llm-api/awesome-freellm-apis/contents/status.json --jq .content \
  | base64 -d > "$SRC/freellm-net-status-upstream.json"

echo "Fetching free-tier changelog snapshot..."
gh api repos/nejib1/Free-LLM/contents/FREE-TIER-CHANGELOG.md --jq .content \
  | base64 -d > "$SRC/free-tier-changelog.md"

echo "Rebuilding unified dataset + overlap report..."
python3 fork-work/scripts/build-unified-data.py

echo "Done. Review with: git diff --stat"
