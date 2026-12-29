#!/bin/bash
# Double-click launcher (macOS): opens in Terminal and runs the resync script
# against a LOCAL CLONE of this repo (the folder must contain .git — a
# downloaded ZIP will not work). First run may need right-click -> Open
# (Gatekeeper blocks unsigned double-click scripts).
cd "$(dirname "$0")/../.." || exit 1

echo "============================================================"
echo " Resync fork main to upstream (open-free-llm-api)"
echo " You will be asked to type REPLACE_MAIN to confirm."
echo " A backup branch is created before anything is reset."
echo "============================================================"
echo

if ! command -v git >/dev/null 2>&1; then
  echo "ERROR: Git was not found. Install it from https://git-scm.com/download/mac"
  echo "Then clone this repo (e.g. with GitHub Desktop) and double-click this file inside the clone."
  read -r -n1 -p "Press any key to close..."
  exit 1
fi

bash fork-work/scripts/resync-fork-from-upstream.sh --apply
echo
read -r -n1 -p "Press any key to close..."
