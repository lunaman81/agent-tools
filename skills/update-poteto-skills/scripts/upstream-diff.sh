#!/usr/bin/env bash
# Print upstream pstack changes between two cursor/plugins commits for every file in upstream.tsv.
# Usage: upstream-diff.sh [new-ref] [--base <sha>]   (base defaults to SKILL.md's "Base:" line)
set -euo pipefail

here="$(cd "$(dirname "$0")/.." && pwd -P)"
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
# A ref the clone already has (including an abbreviated SHA) resolves locally; anything else is fetched.
if ! target="$(git -C "$work/plugins" rev-parse -q --verify "$new^{commit}")"; then
  git -C "$work/plugins" fetch -q origin "$new"
  target="$(git -C "$work/plugins" rev-parse FETCH_HEAD)"
fi

paths="$(tail -n +2 "$here/upstream.tsv" | awk -F'\t' '$3 != "excluded" {print $1}' | sort -u)"
echo "# upstream $base..$(git -C "$work/plugins" rev-parse --short "$target")"
git -C "$work/plugins" log --oneline "$base..$target" -- pstack
echo "# every pstack file, tracked or not"
git -C "$work/plugins" diff --stat=200 "$base" "$target" -- pstack ':!pstack/harness'
echo "# tracked files"
# shellcheck disable=SC2086
git -C "$work/plugins" diff --stat "$base" "$target" -- $paths
# shellcheck disable=SC2086
git -C "$work/plugins" diff "$base" "$target" -- $paths
