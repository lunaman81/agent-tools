#!/usr/bin/env bash
# Prove SKILL.md's "Base:" is the upstream our copies came from: every verbatim row equals upstream
# at the base apart from our "Status:" line, and every row's upstream path exists at the base.
# Usage: upstream-check.sh [--base <sha>]. Exits 1 on any mismatch. Changes nothing.
set -euo pipefail
# upstream.tsv's our_path is relative to the root of the git checkout holding this skill
# (~/agent-tools or a scratch worktree of it). pwd -P resolves an installed symlink to that checkout.

here="$(cd "$(dirname "$0")/.." && pwd -P)"
root="$(git -C "$here" rev-parse --show-toplevel)"
base="$(sed -n 's/^Base: `cursor\/plugins@\([0-9a-f]*\)`.*/\1/p' "$here/SKILL.md")"
[ "${1:-}" = --base ] && base="$2"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git clone -q --filter=blob:none --sparse https://github.com/cursor/plugins "$work/plugins"
up() { git -C "$work/plugins" "$@"; }
up cat-file -e "$base^{commit}" 2>/dev/null || up fetch -q origin "$base"
# Our copies add "Status: <state>" and one blank line under the title; nothing else is ours.
strip() { awk 'd==0 && /^Status: /{d=1; s=1; next} s==1{s=0; if ($0=="") next} {print}' "$1"; }

ok=0 bad=0
while IFS=$'\t' read -r upstream ours mode; do
  [ "$upstream" = upstream_path ] || [ "$mode" = excluded ] && continue
  if ! up show "$base:$upstream" > "$work/base" 2>/dev/null; then
    echo "missing at base: $upstream"; bad=$((bad + 1)); continue
  fi
  if [ ! -f "$root/$ours" ]; then
    echo "missing here: $ours"; bad=$((bad + 1)); continue
  fi
  if [ "$mode" = verbatim ] && ! cmp -s <(strip "$root/$ours") "$work/base"; then
    echo "verbatim differs from base: $ours"; bad=$((bad + 1)); continue
  fi
  ok=$((ok + 1))
done < "$here/upstream.tsv"

echo "# base $(up rev-parse --short "$base"): $ok rows ok, $bad mismatched"
[ "$bad" -eq 0 ]
