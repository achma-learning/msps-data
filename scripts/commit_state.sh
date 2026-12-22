#!/usr/bin/env bash
# Commit one or more workflow state files to main.
# Usage: scripts/commit_state.sh <file> [more files...] <commit message>.
# Prints changed=1 to $GITHUB_OUTPUT when it pushed.
# Only these workflows write these files, so taking the latest main and putting our copy on top is safe.
set -euo pipefail
[ "$#" -ge 2 ] || { echo "Usage: $0 <file> [more files...] <commit message>" >&2; exit 2; }
MSG="${@: -1}"
FILES=("${@:1:$#-1}")
TMP="${RUNNER_TEMP:-/tmp}/state-$$"
mkdir -p "$TMP"
trap 'rm -rf "$TMP"' EXIT
ANY=0
for F in "${FILES[@]}"; do
  [ -f "$F" ] || continue
  mkdir -p "$TMP/$(dirname "$F")"
  cp "$F" "$TMP/$F"
  ANY=1
done
[ "$ANY" -eq 1 ] || exit 0
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for i in 1 2 3 4 5; do
  git fetch -q --depth=1 origin main
  git checkout -q -f -B main FETCH_HEAD
  STAGED=()
  for F in "${FILES[@]}"; do
    [ -f "$TMP/$F" ] || continue
    mkdir -p "$(dirname "$F")"
    cp "$TMP/$F" "$F"
    STAGED+=("$F")
  done
  [ "${#STAGED[@]}" -gt 0 ] || exit 0
  git add "${STAGED[@]}"
  if git diff --cached --quiet; then echo "no change"; exit 0; fi
  if git commit -q -m "$MSG" && git push -q origin HEAD:main; then
    echo "changed=1" >> "$GITHUB_OUTPUT"; exit 0
  fi
  sleep $((i * 15))
done
echo "::error::could not push state files"; exit 1
