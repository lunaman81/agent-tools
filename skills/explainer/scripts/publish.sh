#!/usr/bin/env bash
# Copy a built, checked explainer into this session's scratchpad (the Artifact tool only
# publishes from there) and record the standing design pick so the design-pick gate lets it through.
# Usage: publish.sh EXPLAINER_DIR SCRATCHPAD_DIR
set -euo pipefail
src="$(cd "$1" && pwd)"; scratch="$2"
[ -f "$src/checks/report.json" ] || { echo "run check.cjs first"; exit 1; }
python3 - "$src/checks/report.json" <<'PY' || { echo "the last check run did not pass; fix it first"; exit 1; }
import json, sys; r = json.load(open(sys.argv[1])); sys.exit(1 if r["failed"] else 0)
PY
dest="$scratch/explainer-$(basename "$src")"
mkdir -p "$dest"
cp "$src/index.html" "$src/narration.mp3" "$dest/"
gate="$HOME/.claude/hooks/design-pick-gate.py"
if [ -f "$gate" ]; then
  python3 "$gate" record --for "$dest" \
    --picture "https://claude.ai/artifact/WDHpxnjmhaQV2ghsVUVFzP" \
    --what "Explainer built by /explainer from $src, in the standard format Gabe approved on 2026-12-18" \
    --picked "already approved: /explainer standard format (A · Video first), approved 2026-12-18" >/dev/null
fi
echo "$dest"
