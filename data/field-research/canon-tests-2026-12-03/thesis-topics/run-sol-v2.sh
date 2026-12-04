#!/bin/bash
# Codebook-v2 Sol runner. At most 3 codex processes at once; no web search; read-only sandbox in an empty scratch
# folder. Resumable: skips a batch whose raw output (scratch) or validated checkpoint (repo) already exists.
# Usage: bash run-sol-v2.sh SCRATCH NAME            (NAME = retest | probe | full)
# After it finishes, run solv2.py collect NAME SCRATCH (validates, checkpoints, requeues dropped items) and rerun.
set -u
S=$1; N=$2
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$S/out/$N" "$S/logs/$N" "$S/empty"
run_one() {
  b=$1
  { [ -s "$S/out/$N/$b.json" ] || [ -s "$HERE/runs/$N/checkpoints/$b.json" ]; } && return
  t0=$(date +%s)
  codex exec -s read-only --skip-git-repo-check --ephemeral --cd "$S/empty" \
    --output-schema "$HERE/output-schema-v2.json" -o "$S/out/$N/$b.tmp" - \
    < "$S/work/$N/$b.txt" > "$S/logs/$N/$b.log" 2>&1
  rc=$?
  [ $rc -eq 0 ] && [ -s "$S/out/$N/$b.tmp" ] && mv "$S/out/$N/$b.tmp" "$S/out/$N/$b.json"
  echo "$(date +%T) $N/$b exit=$rc secs=$(( $(date +%s) - t0 ))"
}
export -f run_one; export S N HERE
ls "$S/work/$N" | sed 's/\.txt$//' | xargs -P 3 -I{} bash -c 'run_one {}'
echo "runner finished $(date +%T)"
