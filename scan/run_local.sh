#!/usr/bin/env bash
# Hourly scanner. Install with cron (see AGENTS.md, Step 5); logs to scan.log
# Self-healing: the cloud packet runs also edit queue/, so a rebase can conflict. Instead of
# stopping (and staying stuck mid-rebase forever), the script resets to origin and rescans.
set -uo pipefail
cd "$(dirname "$0")/.."
# Uses your normal git credentials.
GITBOT=(-c user.name="job-pipeline-bot" -c user.email="job-pipeline-bot@users.noreply.github.com")

sync_clean() {
  git rebase --abort >/dev/null 2>&1 || true
  git merge --abort >/dev/null 2>&1 || true
  git fetch -q origin main && git reset -q --hard origin/main
}

for attempt in 1 2 3; do
  sync_clean || { echo "$(date -u +%FT%TZ) fetch failed"; exit 1; }
  python3 scan/scan.py "${1:-3}" || { echo "$(date -u +%FT%TZ) scan failed"; exit 1; }
  git add data queue
  git diff --cached --quiet && exit 0
  git "${GITBOT[@]}" commit -qm "scan: $(date -u +%Y-%m-%dT%H:%MZ)"
  if git pull -q --rebase origin main && git push -q origin main; then
    exit 0
  fi
  echo "$(date -u +%FT%TZ) push/rebase conflict on attempt $attempt; resetting and rescanning"
done
exit 1
