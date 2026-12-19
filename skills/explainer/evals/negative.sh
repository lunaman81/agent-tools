#!/usr/bin/env bash
# Prove the grader catches faults: plant them in copies of a passing explainer; every copy must FAIL.
# Usage: evals/negative.sh PASSING_EXPLAINER_DIR WORK_DIR
set -uo pipefail
skill="$(cd "$(dirname "$0")/.." && pwd)"; src="$1"; work="$2"; mkdir -p "$work"
plant() {  # name, python snippet run inside the copy
  local d="$work/neg-$1-$$"; cp -R "$src" "$d"; mv "$d/checks" "$d/.old-checks" 2>/dev/null || true
  (cd "$d" && python3 -c "$2")
  if node "$skill/scripts/check.cjs" "$d" --allow-say --no-asr --rate 8 > "$d.log" 2>&1; then echo "MISSED  $1"; return 1; fi
  echo "CAUGHT  $1: $(grep -m1 FAIL "$d.log")"
}
ok=0
plant late-caption "import json;t=json.load(open('timeline.json'));c=t['scenes'][-1]['cues'][1];o=c['t'];c['t']=round(o+.5,3);json.dump(t,open('timeline.json','w'));h=open('index.html').read();open('index.html','w').write(h.replace('\"t\":%s,'%json.dumps(o),'\"t\":%s,'%json.dumps(c['t']),1))" || ok=1
plant renamed-tab "h=open('index.html').read();open('index.html','w').write(h.replace('>Cheat sheet</button>','>Tips</button>'))" || ok=1
plant jargon "import json;s=json.load(open('explainer.json'));s['chapters'][0]['card']['body']+=' The webhook calls the API.';json.dump(s,open('explainer.json','w'))" || ok=1
plant no-hover "h=open('index.html').read();open('index.html','w').write(h.replace('data-tip=','data-x='))" || ok=1
plant long-cheat "h=open('index.html').read();open('index.html','w').write(h.replace('const CH = C.cheat.rows;','const CH = C.cheat.rows.concat(C.cheat.rows, C.cheat.rows);'))" || ok=1
plant silent-audio "import subprocess;subprocess.run(['ffmpeg','-y','-loglevel','error','-i','narration.mp3','-af','volume=0','-b:a','56k','n2.mp3'],check=True);import os;os.replace('n2.mp3','narration.mp3')" || ok=1
exit $ok
