#!/bin/bash
# Run Sol (Codex CLI) over prepared batch prompts, at most 3 at once, no web search, read-only sandbox,
# working directory = an empty scratch folder outside the repo (no project files visible to Sol).
# Usage: bash run-sol.sh SCRATCH pass1 [batchNN ...]
set -u
S=$1; P=$2; shift 2
mkdir -p "$S/out/$P" "$S/logs/$P" "$S/empty"
BATCHES=("$@")
[ ${#BATCHES[@]} -eq 0 ] && mapfile -t BATCHES < <(ls "$S/work/$P" | sed 's/\.txt$//')
run_one() {
  b=$1
  [ -s "$S/out/$P/$b.json" ] && { echo "skip $P/$b"; return; }
  t0=$(date +%s)
  codex exec -s read-only --skip-git-repo-check --ephemeral --cd "$S/empty" \
    --output-schema "$S/work/schema.json" -o "$S/out/$P/$b.json" - \
    < "$S/work/$P/$b.txt" > "$S/logs/$P/$b.log" 2>&1
  echo "done $P/$b exit=$? secs=$(( $(date +%s) - t0 ))"
}
export -f run_one; export S P
printf '%s\n' "${BATCHES[@]}" | xargs -P 3 -I{} bash -c 'run_one {}'
