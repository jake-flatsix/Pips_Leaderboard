#!/bin/bash
# Best-effort daily refresh: re-extract results through yesterday, commit and push.
# Safe to run repeatedly. It does nothing once a refresh has been pushed today, and each
# run rebuilds the full history, so missed days are filled in by the next successful run.
# Usage: ./refresh.sh [--force]
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

today=$(date +%F)
marker=.last_refresh
log() { echo "$(date '+%F %T') $*"; }

if [[ "${1:-}" != "--force" && -f $marker && "$(cat $marker)" == "$today" ]]; then
  exit 0
fi
if [[ "$(git rev-parse --abbrev-ref HEAD)" != "main" ]]; then
  log "skipped: not on main"; exit 0
fi

# GH_TOKEN for the push (same personal credentials direnv loads interactively)
[[ -f .envrc.local ]] && source .envrc.local

/usr/bin/python3 extract.py --through-yesterday
git add data/results.json
if git diff --cached --quiet -- data/results.json; then
  log "no change"
else
  git commit -q -m "Refresh results ($today)" -- data/results.json
fi
git push -q origin main
echo "$today" > $marker
log "refreshed and pushed"
