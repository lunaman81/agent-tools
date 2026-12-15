#!/usr/bin/env bash
# gstack in every session, every project, Mac and cloud (Gabriel, 2026-12-15).
# gstack (github.com/garrytan/gstack) is not a Claude plugin: it installs itself into
# ~/.claude/skills with its own ./setup, which needs git and bun. This hook installs it
# when missing, then hides every gstack skill except the five Gabriel kept (DEC-576).
# Ported from openly-monorepo/.claude/hooks/session-start.sh, which carried it for Openly only.
# Best-effort: every failure degrades to "no gstack", never to a failed session.
# All output goes to stderr so nothing lands in the session's context.
set -u
exec 1>&2

GSTACK_DIR="$HOME/.claude/skills/gstack"
GSTACK_KEEP=" office-hours retro plan-ceo-review design-shotgun diagram gstack-upgrade "

hide_gstack_extras() {
  local root d name tag dest hidden=0
  for root in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
    [ -d "$root" ] || continue
    tag="${root#"$HOME"/}"; tag="${tag//\//-}"
    for d in "$root"/*/; do
      d="${d%/}"; name="${d##*/}"
      [ -L "$d/SKILL.md" ] || continue
      case "$(readlink "$d/SKILL.md")" in */skills/gstack/*|*/.gstack/render/*) ;; *) continue ;; esac
      case "$GSTACK_KEEP" in *" $name "*) continue ;; esac
      dest="$HOME/.gstack/hidden-skills/$tag/$name"
      [ -e "$dest" ] && dest="$dest.$(date +%s)"
      mkdir -p "${dest%/*}" && mv "$d" "$dest" && hidden=$((hidden + 1))
    done
  done
  [ "$hidden" -gt 0 ] && echo "[gabe] hid $hidden gstack skills; kept:$GSTACK_KEEP"
  return 0
}
trap hide_gstack_extras EXIT

# Cloud only: poteto-agent reads ~/.agents/skills/poteto-mode/SKILL.md and its principle leaves.
# On the Mac, update-poteto-skills/scripts/install.sh links those; in a cloud session nothing does,
# so point ~/.agents/skills at this plugin's own copies. Never overwrite an existing entry.
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ] && [ -n "${CLAUDE_PLUGIN_ROOT:-}" ]; then
  mkdir -p "$HOME/.agents/skills"
  for d in "$CLAUDE_PLUGIN_ROOT"/skills/*/; do
    d="${d%/}"; [ -e "$HOME/.agents/skills/${d##*/}" ] || ln -s "$d" "$HOME/.agents/skills/${d##*/}"
  done
fi

# gstack 1.100+ links only its "core" pack by default; retro, diagram, design-shotgun and
# gstack-upgrade sit in other packs. --include asks for them and is saved for later upgrades.
GSTACK_INCLUDE="retro,diagram,design-shotgun,gstack-upgrade"
kept_missing() {
  local n
  for n in $GSTACK_KEEP; do [ -e "$HOME/.claude/skills/$n/SKILL.md" ] || return 0; done
  return 1
}

# Normal case: gstack is already there. Re-link only if one of the kept five went missing
# (a gstack upgrade can drop them).
if [ -d "$GSTACK_DIR/bin" ]; then
  kept_missing || exit 0
  echo "[gabe] a kept gstack skill is missing; re-running gstack setup with --include $GSTACK_INCLUDE"
  ( cd "$GSTACK_DIR" && ./setup --team --include "$GSTACK_INCLUDE" ) || echo "[gabe] gstack setup failed."
  exit 0
fi

command -v git >/dev/null 2>&1 || { echo "[gabe] gstack skipped: no git"; exit 0; }
if ! command -v bun >/dev/null 2>&1; then
  echo "[gabe] bun missing — installing it for gstack…"
  curl -fsSL https://bun.sh/install | bash >/dev/null 2>&1 || true
  export PATH="$HOME/.bun/bin:$PATH"
  command -v bun >/dev/null 2>&1 || { echo "[gabe] gstack skipped: bun could not be installed"; exit 0; }
fi

echo "[gabe] gstack missing at $GSTACK_DIR — installing…"
TMP="${GSTACK_DIR}.installing.$$"
rm -rf "$TMP" 2>/dev/null || true
# Download first; nothing existing is touched until it succeeds.
if ! GIT_TERMINAL_PROMPT=0 git clone --quiet --depth 1 https://github.com/garrytan/gstack.git "$TMP"; then
  echo "[gabe] gstack clone failed; continuing without it."; rm -rf "$TMP" 2>/dev/null || true; exit 0
fi
[ -d "$TMP/bin" ] || { echo "[gabe] gstack clone has no bin/; discarding."; rm -rf "$TMP" 2>/dev/null || true; exit 0; }
rm -rf "$GSTACK_DIR" 2>/dev/null || true
mv "$TMP" "$GSTACK_DIR" || { echo "[gabe] gstack move failed."; rm -rf "$TMP" 2>/dev/null || true; exit 0; }
# Setup runs AFTER the move: it records absolute paths in the links it writes.
( cd "$GSTACK_DIR" && ./setup --team --include "$GSTACK_INCLUDE" ) || echo "[gabe] gstack setup failed; run (cd $GSTACK_DIR && ./setup --team) by hand."
exit 0
