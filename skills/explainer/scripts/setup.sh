#!/usr/bin/env bash
# One-time tools for /explainer: a headless browser for the checks. Safe to rerun.
set -euo pipefail
TOOLS="${EXPLAINER_TOOLS:-$HOME/.local/share/explainer-tools}"
command -v ffmpeg >/dev/null || { echo "needs ffmpeg: brew install ffmpeg"; exit 1; }
command -v uvx >/dev/null || echo "note: uvx missing, so the speech-to-text check needs --no-asr (brew install uv)"
mkdir -p "$TOOLS"
[ -f "$TOOLS/package.json" ] || (cd "$TOOLS" && npm init -y >/dev/null)
[ -d "$TOOLS/node_modules/playwright" ] || (cd "$TOOLS" && npm install --silent playwright)
if ! ls "$HOME/Library/Caches/ms-playwright" 2>/dev/null | grep -q chromium_headless_shell; then
  (cd "$TOOLS" && npx playwright install chromium-headless-shell)
fi
echo "explainer tools ready in $TOOLS"
