#!/usr/bin/env bash
# Replay upstream pstack changes since SKILL.md's "Base:" onto this checkout, file by file.
# Usage: upstream-replay.sh [new-ref] [--base <sha>]
# verbatim rows take upstream's file when ours still equals the base; adapted rows get a three-way
# `git merge-file`, leaving conflict markers. Nothing is committed.
set -euo pipefail
# upstream.tsv's our_path is relative to the root of the git checkout holding this skill
# (~/agent-tools or a scratch worktree of it). pwd -P resolves an installed symlink to that checkout.

here="$(cd "$(dirname "$0")/.." && pwd -P)"
root="$(git -C "$here" rev-parse --show-toplevel)"
base="$(sed -n 's/^Base: `cursor\/plugins@\([0-9a-f]*\)`.*/\1/p' "$here/SKILL.md")"
new=main
while [ $# -gt 0 ]; do
  case "$1" in
    --base) base="$2"; shift 2 ;;
    *) new="$1"; shift ;;
  esac
done
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git clone -q --filter=blob:none --sparse https://github.com/cursor/plugins "$work/plugins"
git -C "$work/plugins" sparse-checkout set pstack
up() { git -C "$work/plugins" "$@"; }
# Our copies add "Status: <state>" and one blank line under the title. Compare without it, and put
# it back on the same line when taking upstream's version.
strip() { awk 'd==0 && /^Status: /{d=1; s=1; next} s==1{s=0; if ($0=="") next} {print}' "$1"; }
restatus() {
  local n line
  n="$(grep -n -m1 '^Status: ' "$2" | cut -d: -f1)" || { cp "$1" "$2"; return; }
  line="$(sed -n "${n}p" "$2")"
  awk -v n="$n" -v line="$line" 'NR==n{print line; print ""} {print}' "$1" > "$2"
}
if ! target="$(up rev-parse -q --verify "$new^{commit}")"; then
  up fetch -q origin "$new"
  target="$(up rev-parse FETCH_HEAD)"
fi
echo "# replay $base..$(up rev-parse --short "$target")"

while IFS=$'\t' read -r upstream ours mode; do
  [ "$upstream" = upstream_path ] || [ "$mode" = excluded ] && continue
  up show "$base:$upstream" > "$work/base" 2>/dev/null || : > "$work/base"
  if ! up show "$target:$upstream" > "$work/target" 2>/dev/null; then
    echo "deleted upstream: $upstream (ours: $ours)"
    continue
  fi
  cmp -s "$work/base" "$work/target" && continue
  if cmp -s <(strip "$root/$ours") "$work/target"; then
    echo "already current: $ours"
  elif [ "$mode" = verbatim ] && cmp -s <(strip "$root/$ours") "$work/base"; then
    restatus "$work/target" "$root/$ours"
    echo "applied: $ours"
  elif [ "$mode" = verbatim ]; then
    echo "drift: $ours is verbatim but differs from the base; record the deviation or restore it"
  else
    conflicts=0
    git merge-file -L ours -L base -L upstream "$root/$ours" "$work/base" "$work/target" || conflicts=$?
    if [ "$conflicts" -eq 0 ]; then echo "merged: $ours"; else echo "CONFLICT ($conflicts): $ours"; fi
  fi
done < "$here/upstream.tsv"

# An excluded row's upstream path is a folder prefix we chose not to copy.
tracked="$(tail -n +2 "$here/upstream.tsv" | awk -F'\t' '$3 != "excluded" {print $1}' | sort -u)"
excluded="$(awk -F'\t' '$3 == "excluded" {print $1}' "$here/upstream.tsv")"
up diff --name-only --diff-filter=A "$base" "$target" -- pstack/skills | sort -u | comm -23 - <(echo "$tracked") |
  grep -vF -f <(echo "${excluded:-//none//}") |
  sed 's/^/new upstream, adopt or list as not adopted: /' || true

# Only lines upstream added need translating; our older lines were translated already.
echo "# upstream-only vocabulary in lines upstream added (rewrite per the rules applied everywhere)"
tail -n +2 "$here/upstream.tsv" | awk -F'\t' '$3 != "excluded" {print $1}' | sort -u | while read -r p; do
  up diff -U0 "$base" "$target" -- "$p" | grep '^+[^+]' |
    grep -E 'pull request|\bPRs?\b|Bugbot|cloud agent|AskQuestion\b|grok-|setup-pstack|skills-cursor|worktree|\bTask\b|pstack-models' |
    sed "s#^+#$p: #" || true
done
