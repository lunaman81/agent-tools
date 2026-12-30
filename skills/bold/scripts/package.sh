#!/bin/sh
# Builds the ChatGPT copies of this skill from SKILL.md, the only source.
# Usage: package.sh [output-dir]   (default: ~/Downloads/bold-chatgpt)
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-$HOME/Downloads/bold-chatgpt}
mkdir -p "$out/bold"
# Uploaded skills reject the two Claude Code-only frontmatter fields.
grep -v -e '^argument-hint:' -e '^disable-model-invocation:' "$here/SKILL.md" > "$out/bold/SKILL.md"
(cd "$out" && zip -qr -FS bold-skill.zip bold)
{
  echo 'When I start a message with "/bold" or "bold:", follow the instructions below for that message. Never apply them otherwise.'
  echo
  awk 'f>=2; /^---$/{f++}' "$here/SKILL.md" | grep -v '^Status: '
} > "$out/bold-instructions.txt"
echo "$out/bold-skill.zip"; echo "$out/bold-instructions.txt ($(wc -c < "$out/bold-instructions.txt") characters)"
