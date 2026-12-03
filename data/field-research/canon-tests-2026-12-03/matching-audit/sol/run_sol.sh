#!/bin/bash
# Run Sol (Codex CLI with web search) on item batches; at most 3 at once (coordinator rule, 2026-12-03).
# Sol sees only PROMPT.md + the items JSON (title, printed author string, year, catalogue kind, opaque item id).
# It runs read-only in an empty scratch folder; logs stay in the scratch folder, not in the repo.
# Usage: bash run_sol.sh items-pilot.json [items-batch01.json ...]
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
SCR=/tmp/claude-1000/-home-jic823-historiography/d3abee1e-2938-4bf9-afec-f3685cadff31/scratchpad/sol-audit
mkdir -p "$SCR/work"
run_one() {
  f=$1; b=$(basename "$f" .json); out="$HERE/out-${b#items-}.json"
  if [ -s "$out" ]; then echo "skip $b"; return; fi
  echo "start $b $(date +%T)"
  codex --search exec -s read-only --skip-git-repo-check --cd "$SCR/work" -o "$out" \
    "$(cat "$HERE/PROMPT.md"; cat "$HERE/$f")" > "$SCR/$b.log" 2>&1
  echo "done $b $(date +%T) exit $? $( [ -s "$out" ] && echo ok || echo EMPTY )"
}
export -f run_one; export HERE SCR
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'run_one {}'
