#!/usr/bin/env bash
# Commit workflow state files (data/ia_items.tsv, data/ia_errors.tsv, data/wayback_saved.tsv) to main.
# Usage: scripts/commit_state.sh <file> [<file> …] <commit message>
# Prints changed=1 to $GITHUB_OUTPUT when it pushed. Only these workflows write these files, so taking
# the latest main and putting our copies on top is safe. No `set -e`: a failed fetch or push is retried.
set -u -o pipefail
[ "$#" -ge 2 ] || { echo "usage: $0 <file> [<file> …] <commit message>" >&2; exit 2; }
MSG="${!#}"
FILES=("${@:1:$#-1}")
KEEP="${RUNNER_TEMP:-/tmp}/state-$$"
mkdir -p "$KEEP"
trap 'rm -rf "$KEEP"' EXIT
HAVE=()
for F in "${FILES[@]}"; do
  [ -f "$F" ] || continue
  mkdir -p "$KEEP/$(dirname "$F")" && cp "$F" "$KEEP/$F" && HAVE+=("$F")
done
[ "${#HAVE[@]}" -gt 0 ] || exit 0
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for i in 1 2 3 4 5; do
  if git fetch -q --depth=1 origin main && git checkout -q -f -B main FETCH_HEAD; then
    for F in "${HAVE[@]}"; do cp "$KEEP/$F" "$F"; done
    git add "${HAVE[@]}"
    if git diff --cached --quiet; then echo "no change"; exit 0; fi
    if git commit -q -m "$MSG" && git push -q origin HEAD:main; then
      echo "changed=1" >> "${GITHUB_OUTPUT:-/dev/null}"; exit 0
    fi
  fi
  sleep $((i * 15))
done
echo "::error::could not push ${HAVE[*]}"; exit 1
