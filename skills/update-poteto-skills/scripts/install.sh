#!/usr/bin/env bash
# Install the poteto set for Claude Code, Codex, and Antigravity (agy) by symlinking it into the
# user's skill and agent directories. Safe to rerun, and converges after an interrupted run.
# Replaces only what it owns: symlinks into this repository and the marked Codex role block it wrote.
# Usage: install.sh [--check]   (--check reports what would change and exits 1 if anything would)
set -euo pipefail
# macOS ships a realpath without -m; use Homebrew's GNU one when it is installed.
for g in /opt/homebrew/opt/coreutils/libexec/gnubin /usr/local/opt/coreutils/libexec/gnubin; do
  [ -d "$g" ] && PATH="$g:$PATH"
done

here="$(cd "$(dirname "$0")/.." && pwd -P)"
tools="$(git -C "$here" rev-parse --show-toplevel)"
check=false
[ "${1:-}" = --check ] && check=true
case "$tools" in "$HOME"/*) ;; *) echo "agent-tools must live under \$HOME: $tools" >&2; exit 2 ;; esac

pending=0 conflicts=0
change() {
  pending=$((pending + 1))
  if $check; then echo "would $1"; return 1; fi
}
conflict() { echo "conflict: $1"; conflicts=$((conflicts + 1)); }

# Links are relative to the link's own directory so they resolve both on the host and in containers
# that mount $HOME elsewhere, regardless of nesting depth.
link() {
  local src="$1" at="$2" target current
  target="$(realpath -m --relative-to="$(dirname "$at")" "$src")"
  if [ -L "$at" ]; then
    current="$(readlink "$at")"
    [ "$current" = "$target" ] && return
    # Ours means it points into this repository, under any spelling of the path.
    case "$(cd "$(dirname "$at")" && realpath -m "$current")" in
      "$tools"/*) ;;
      *) conflict "$at links to $current, not to agent-tools; remove it and rerun"; return ;;
    esac
  elif [ -e "$at" ]; then
    conflict "$at exists and is not a symlink; move it aside and rerun"; return
  fi
  change "link $at -> $target" || return 0
  ln -sfn "$target" "$at"
  echo "linked: $at -> $target"
}

# Antigravity (agy) reads personal customizations from $GEMINI_HOME/config (default ~/.gemini/config).
# T3 Code runs `agy acp --gemini-dir ~/.t3/userdata/providers/antigravity/<hash>`, which isolates
# each provider instance from ~/.gemini/config, so link into every existing T3 instance too.
gemini_homes="$( {
  printf '%s\n' "$HOME/.gemini"
  [ -n "${GEMINI_HOME:-}" ] && printf '%s\n' "$GEMINI_HOME"
  for d in "$HOME/.t3/userdata/providers/antigravity"/*; do
    if [ -d "$d" ]; then printf '%s\n' "$d"; fi
  done
} | while IFS= read -r d; do
  [ -n "$d" ] && realpath -m "$d"
done | sort -u )"

$check || mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills" "$HOME/.claude/agents"
while IFS= read -r ghome; do
  [ -n "$ghome" ] || continue
  $check || mkdir -p "$ghome/config/skills" "$ghome/config/agents"
done <<< "$gemini_homes"

while read -r name; do
  [ -n "$name" ] || continue
  link "$tools/skills/$name" "$HOME/.agents/skills/$name"
  # Claude Code gets these skills from the `gabe` plugin (.claude-plugin/ at the repo root),
  # switched on in the Team's managed settings, so a ~/.claude/skills link would load each twice.
  # Remove an old link of ours; leave anything else alone.
  if [ -L "$HOME/.claude/skills/$name" ] && case "$(readlink "$HOME/.claude/skills/$name")" in *agent-tools/skills/*) true;; *) false;; esac; then
    change "unlink $HOME/.claude/skills/$name (now served by the gabe plugin)" && rm "$HOME/.claude/skills/$name" && echo "unlinked: $HOME/.claude/skills/$name"
  fi
  while IFS= read -r ghome; do
    [ -n "$ghome" ] || continue
    link "$tools/skills/$name" "$ghome/config/skills/$name"
  done <<< "$gemini_homes"
done < "$here/poteto-set.txt"
link "$tools/agents/poteto-agent.md" "$HOME/.claude/agents/poteto-agent.md"
while IFS= read -r ghome; do
  [ -n "$ghome" ] || continue
  link "$tools/agents/poteto-agent.agy.md" "$ghome/config/agents/poteto-agent.md"
done <<< "$gemini_homes"

# Codex agent roles live in each Codex home's config.toml: CODEX_HOME and ~/.codex.
# config_file is relative to the config's own directory.
marker="# Added by agent-tools/skills/update-poteto-skills/scripts/install.sh."
role_block() {
  printf '\n%s\n[agents.poteto-agent]\ndescription = "%s"\nconfig_file = "%s"\n' "$marker" \
    "Delegate for code-writing and helper tasks spawned during a /poteto-mode run. Not the runner for /poteto-mode itself. Spawn a fresh one per task. Reads ~/.agents/skills/poteto-mode/SKILL.md in full before any work." \
    "$(realpath --relative-to="$(dirname "$1")" "$tools/agents/poteto-agent.toml")"
}
# Our block runs from the marker to the next table header or the end of the file.
strip_block() { awk -v m="$marker" '$0==m{skip=1; next} skip && /^\[/ && !/^\[agents\.poteto-agent\]/{skip=0} !skip' "$1"; }
configs="$( {
  for home in "${CODEX_HOME:-}" "$HOME/.codex"; do
    if [ -n "$home" ] && [ -e "$home/config.toml" ]; then readlink -f "$home/config.toml"; fi
  done
} | sort -u)"
while IFS= read -r config; do
  [ -n "$config" ] || continue
  if ! grep -qx "$marker" "$config"; then
    if grep -q '^\[agents\.poteto-agent\]' "$config"; then
      conflict "$config defines [agents.poteto-agent] without the installer's marker; remove that table and rerun"
      continue
    fi
    change "add the poteto-agent role to $config" || continue
    role_block "$config" >> "$config"
    echo "added the poteto-agent role to $config"
    continue
  fi
  want="$(role_block "$config")"
  have="$(awk -v m="$marker" '$0==m{on=1} on && /^\[/ && !/^\[agents\.poteto-agent\]/{on=0} on' "$config")"
  [ "$(printf '%s' "$want" | sed '/^$/d')" = "$(printf '%s' "$have" | sed '/^$/d')" ] && continue
  change "rewrite the incomplete or stale poteto-agent role in $config" || continue
  { strip_block "$config" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'; role_block "$config"; } > "$config.poteto-tmp"
  cat "$config.poteto-tmp" > "$config" && rm "$config.poteto-tmp"
  echo "rewrote the poteto-agent role in $config"
done <<< "$configs"

echo "# $pending to change, $conflicts conflicts"
[ "$conflicts" -eq 0 ] && { ! $check || [ "$pending" -eq 0 ]; }
