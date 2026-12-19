#!/usr/bin/env bash
# Grade every eval explainer with the automated checks. Usage: evals/run.sh [extra check.cjs flags]
# The explainers are made by running the skill on each prompt in evals.json (folders under
# ~/agent-tools/docs/explainers/<slug>), then voiced together in one build run.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; skill="$(dirname "$here")"
root="${EXPLAINERS:-$HOME/agent-tools/docs/explainers}"
fail=0
for slug in $(python3 -c "import json;print(' '.join(e['slug'] for e in json.load(open('$here/evals.json'))['evals']))"); do
  echo "=== $slug"
  node "$skill/scripts/check.cjs" "$root/$slug" --min 60 --max 90 "$@" | tail -n +1 || fail=1
done
exit $fail
