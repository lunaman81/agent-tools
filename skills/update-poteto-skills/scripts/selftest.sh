#!/usr/bin/env bash
# Prove install.sh and doctor.mjs behave on the cases a clean rerun never reaches: an unrelated
# symlink, an interrupted or stale Codex role, a foreign role table, and split or symlinked
# project skill roots. Runs in a throwaway $HOME. Exits 1 on the first failed expectation.
set -euo pipefail

src="$(cd "$(dirname "$0")/../../.." && pwd -P)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
home="$work/home" tools="$work/home/agent-tools"
other="$work/other-codex-home"
other_gemini="$work/other-gemini-home"
t3_agy="$home/.t3/userdata/providers/antigravity/test-instance"
mkdir -p "$home/.codex" "$other" "$other_gemini" "$t3_agy"
git init -q "$tools"
cp -a "$src/agents" "$tools/agents"
mkdir -p "$tools/skills"
while read -r name; do cp -a "$src/skills/$name" "$tools/skills/$name"; done < "$src/skills/update-poteto-skills/poteto-set.txt"
: > "$home/.codex/config.toml"
: > "$other/config.toml"
install="$tools/skills/update-poteto-skills/scripts/install.sh"
doctor="$tools/skills/update-poteto-skills/scripts/doctor.mjs"
run() { HOME="$home" CODEX_HOME="${codex_home:-}" GEMINI_HOME="${gemini_home:-}" bash "$install" "$@" > "$work/out" 2>&1; }
pass() { echo "ok: $1"; }
fail() { echo "FAIL: $1"; cat "$work/out"; exit 1; }
# A repaired config must still parse, with exactly one poteto-agent role.
valid() { python3 -c 'import sys,tomllib; c=tomllib.load(open(sys.argv[1],"rb")); assert "poteto-agent" in c["agents"]' "$1" 2>> "$work/out"; }

run && pass "fresh install" || fail "fresh install"
run --check && pass "second run changes nothing" || fail "second run changes nothing"
[ "$(grep -c '^\[agents\.poteto-agent\]' "$home/.codex/config.toml")" = 1 ] && pass "one role per Codex home" || fail "one role per Codex home"
[ -L "$home/.gemini/config/skills/poteto-mode" ] && [ -L "$home/.gemini/config/agents/poteto-agent.md" ] \
  && [ -L "$t3_agy/config/skills/poteto-mode" ] && [ -L "$t3_agy/config/agents/poteto-agent.md" ] \
  && pass "Antigravity ~/.gemini and T3 provider config linked" || fail "Antigravity ~/.gemini and T3 provider config linked"

gemini_home="$other_gemini" run && gemini_home="$other_gemini" run --check \
  && [ -L "$other_gemini/config/skills/poteto-mode" ] && [ -L "$other_gemini/config/agents/poteto-agent.md" ] \
  && pass "GEMINI_HOME and ~/.gemini are both configured" || fail "GEMINI_HOME and ~/.gemini are both configured"

mkdir -p "$work/mine/architect" && echo mine > "$work/mine/architect/SKILL.md"
ln -sfn "$work/mine/architect" "$home/.agents/skills/architect"
! run && grep -q 'conflict:.*architect' "$work/out" && [ "$(readlink "$home/.agents/skills/architect")" = "$work/mine/architect" ] \
  && pass "an unrelated symlink is a conflict and stays" || fail "an unrelated symlink is a conflict and stays"
ln -sfn ../../agent-tools/skills/architect "$home/.agents/skills/architect"

config="$home/.codex/config.toml"
printf '[before]\nx = 1\n' | cat - "$config" > "$work/cut" && printf '[after]\ny = 2' >> "$work/cut" && cat "$work/cut" > "$config"
awk '/^config_file/{next} {print}' "$config" > "$work/cut" && cat "$work/cut" > "$config"
! run --check && run && run --check && valid "$config" && grep -q '^y = 2' "$config" \
  && pass "an interrupted role between other tables converges and parses" || fail "an interrupted role between other tables converges and parses"
sed -i 's#^config_file = .*#config_file = "missing.toml"#' "$config"
! run --check && run && run --check && grep -q 'agents/poteto-agent.toml' "$config" && valid "$config" \
  && pass "a stale role path converges" || fail "a stale role path converges"

printf '[agents.poteto-agent]\nconfig_file = "elsewhere.toml"\n' > "$other/config.toml"
! codex_home="$other" run && grep -q 'conflict:.*without the installer' "$work/out" && pass "a foreign role table is a conflict" || fail "a foreign role table is a conflict"
: > "$other/config.toml"
codex_home="$other" run && codex_home="$other" run --check \
  && grep -q poteto-agent "$config" && grep -q poteto-agent "$other/config.toml" \
  && pass "CODEX_HOME and ~/.codex are both configured" || fail "CODEX_HOME and ~/.codex are both configured"

project() { node "$doctor" project "$1" > "$work/out" 2>&1; }
p="$work/claude-only" && mkdir -p "$p/.claude/skills/verify" && echo '# verify' > "$p/.claude/skills/verify/SKILL.md"
! project "$p" && grep -q 'present: verify' "$work/out" && grep -q 'invisible to Codex' "$work/out" \
  && pass "a Claude-only companion counts and fails as invisible to Codex" || fail "a Claude-only companion counts and fails as invisible to Codex"
p="$work/split" && mkdir -p "$p/.agents/skills/release" "$p/.claude/skills/poteto-mode" && echo '# r' > "$p/.agents/skills/release/SKILL.md" && echo '# p' > "$p/.claude/skills/poteto-mode/SKILL.md"
! project "$p" && grep -q 'shadows' "$work/out" && pass "a shadow in a separate Claude root fails" || fail "a shadow in a separate Claude root fails"
p="$work/linked" && mkdir -p "$p/.agents/skills/poteto-mode" "$p/.claude" && echo '# p' > "$p/.agents/skills/poteto-mode/SKILL.md" && ln -s ../.agents/skills "$p/.claude/skills"
! project "$p" && [ "$(grep -c 'shadows' "$work/out")" = 1 ] && pass "a symlinked root is checked once" || fail "a symlinked root is checked once"

spaced="$work/with space" && mkdir -p "$spaced" && cp -a "$home" "$spaced/home"
HOME="$spaced/home" GEMINI_HOME="" bash "$spaced/home/agent-tools/skills/update-poteto-skills/scripts/install.sh" --check > "$work/out" 2>&1 \
  && [ ! -e "$work/with" ] && pass "a HOME with a space" || fail "a HOME with a space"

p="$work/codex-only" && mkdir -p "$p/.agents/skills/verify" && echo '# v' > "$p/.agents/skills/verify/SKILL.md"
! project "$p" && grep -q 'invisible to Claude Code' "$work/out" && pass "a companion only Codex sees fails" || fail "a companion only Codex sees fails"
p="$work/vendored" && mkdir -p "$p/.agents/skills/shadcn" && echo 'See the **dropdown-menu** skill section.' > "$p/.agents/skills/shadcn/SKILL.md"
echo '{"version":1,"skills":{"shadcn":{}}}' > "$p/skills-lock.json"
project "$p" && pass "a lock-pinned vendored skill is not checked" || fail "a lock-pinned vendored skill is not checked"
rm "$p/skills-lock.json"
! project "$p" && pass "the same text in a project-owned skill fails" || fail "the same text in a project-owned skill fails"

node "$doctor" global > "$work/out" 2>&1 && pass "doctor global is clean" || fail "doctor global is clean"
echo "# all passed"
