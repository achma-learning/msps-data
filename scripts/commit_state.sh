#!/usr/bin/env bash
# Commit one state file (data/ia_items.tsv or data/wayback_saved.tsv) to main from a workflow.
# Usage: scripts/commit_state.sh <file> <commit message>. Prints changed=1 to $GITHUB_OUTPUT when it pushed.
# Only these workflows write these files, so taking the latest main and putting our copy on top is safe.
set -u
F="$1"; MSG="$2"
[ -f "$F" ] || exit 0
cp "$F" "$RUNNER_TEMP/state.tsv"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for i in 1 2 3 4 5; do
  git fetch -q --depth=1 origin main && git checkout -q -f -B main FETCH_HEAD
  cp "$RUNNER_TEMP/state.tsv" "$F"
  git add "$F"
  if git diff --cached --quiet; then echo "no change"; exit 0; fi
  if git commit -q -m "$MSG" && git push -q origin HEAD:main; then
    echo "changed=1" >> "$GITHUB_OUTPUT"; exit 0
  fi
  sleep $((i * 15))
done
echo "::error::could not push $F"; exit 1
