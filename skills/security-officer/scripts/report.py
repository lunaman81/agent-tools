#!/usr/bin/env python3
"""Score a security-officer results file and write the scorecard.

    report.py --validate              check the catalogue in ../checks
    report.py RESULTS.json [--out DIR]

Writes scorecard-<date>.html and summary-<date>.md beside the results (or in DIR),
readable only by their owner. Standard library only. No network.
"""
import argparse
import datetime as dt
import html
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEIGHT = {"critical": 10, "high": 5, "medium": 2, "low": 1}
HOW = {"auto", "browser", "ask"}
STATUSES = {"pass", "fail", "partial", "not_checked", "na"}
AREA_KEYS = ["area", "title", "way_in", "order", "why", "checks"]
REQUIRED = ["id", "title", "weight", "how", "check", "pass", "fix", "do", "minutes", "who", "source"]
OPTIONAL = ["applies_question", "guided", "then_ask"]
DO_WORDS, FOUND_WORDS, FIND_OUT_MINUTES = 10, 14, 5
CHECK_ID = re.compile(r"\b[A-Z]+-\d+\b")
BANDS = [(90, "Locked down"), (70, "Solid"), (40, "Getting there"), (0, "At risk")]
TIERS = [("Serious", "Do these this week."), ("Important", "Do these this month."), ("Minor", "When you have a spare half hour.")]
STATUS = {"open": ("!", "Open"), "weak": ("▲", "Weak"), "good": ("✓", "Good"), "unknown": ("?", "Not scanned")}
e = html.escape


def load_catalogue():
    areas, seen, errors = [], set(), []
    for path in sorted((ROOT / "checks").glob("*.json")):
        try:
            area = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}: not valid JSON ({exc})")
            continue
        errors += [f"{path.name}: missing '{key}'" for key in AREA_KEYS if key not in area]
        for check in area.get("checks", []):
            errors += check_errors(check)
            if check.get("id") in seen:
                errors.append(f"{check.get('id')}: duplicate id")
            seen.add(check.get("id"))
        areas.append(area)
    areas.sort(key=lambda a: a.get("order", 99))
    return areas, errors


def check_errors(check):
    """What is wrong with one catalogue entry. An unknown key is an error, so a misspelt field can't be ignored."""
    cid, errors = check.get("id", "?"), []
    errors += [f"{cid}: missing '{key}'" for key in REQUIRED if key not in check]
    errors += [f"{cid}: unknown field '{key}'" for key in check if key not in REQUIRED + OPTIONAL]
    if check.get("weight") not in WEIGHT:
        errors.append(f"{cid}: weight must be one of {sorted(WEIGHT)}")
    if check.get("how") not in HOW:
        errors.append(f"{cid}: how must be one of {sorted(HOW)}")
    if check.get("how") == "auto" and not check.get("guided"):
        errors.append(f"{cid}: an auto check needs a 'guided' route for people without a terminal")
    if "then_ask" in check:
        question = check["then_ask"]
        if check.get("how") == "ask":
            errors.append(f"{cid}: then_ask is for auto and browser checks; an ask check asks already")
        if not isinstance(question, str) or not question.strip().endswith("?"):
            errors.append(f"{cid}: then_ask must be one plain question ending in '?'")
    if check.get("who") not in {"you", "agent"}:
        errors.append(f"{cid}: who must be 'you' or 'agent'")
    do = str(check.get("do", ""))
    if len(do.split()) > DO_WORDS or CHECK_ID.search(do):
        errors.append(f"{cid}: do must be {DO_WORDS} words or fewer, with no check id")
    return errors


def results_errors(run, areas):
    """What is wrong with a results file. A problem without the words for what was seen can't reach the scorecard."""
    known, bad = {c["id"] for a in areas for c in a["checks"]}, []
    for r in run.get("results", []):
        rid, status = r.get("id", "?"), r.get("status")
        if rid not in known or status not in STATUSES:
            bad.append(f"{rid} (unknown id or status)")
        if status == "na" and not r.get("reason"):
            bad.append(f"{rid} (na needs a reason)")
        if status in ("pass", "fail", "partial") and not r.get("evidence"):
            bad.append(f"{rid} (needs evidence)")
        if status in ("fail", "partial") and not r.get("found"):
            bad.append(f"{rid} (needs found: what was seen, in plain words)")
        if "look" in r and status != "not_checked":
            bad.append(f"{rid} (look is only for a 'not sure' answer)")
        for key in ("found", "look"):
            if len(str(r.get(key, "")).split()) > FOUND_WORDS:
                bad.append(f"{rid} ({key} must be {FOUND_WORDS} words or fewer)")
    return bad


def tier(check, status):
    """Serious = a critical check that failed outright. Important = any other critical or high problem."""
    if check["weight"] == "critical" and status == "fail":
        return 0
    return 1 if check["weight"] in ("critical", "high") else 2


def score(areas, run):
    """Rows, next steps and the score. Only what was looked at counts, so an unanswered check never lowers it."""
    given = {r["id"]: r for r in run["results"]}
    off = run.get("areas_off", {})
    rows, steps, earned, possible = [], [], 0.0, 0
    left = {"scan": 0, "ask": 0}
    for area in areas:
        if area["area"] in off:
            continue
        seen, found = 0, []
        for c in area["checks"]:
            r = given.get(c["id"], {})
            s = r.get("status", "not_checked")
            if s == "na":
                continue
            if s == "not_checked":
                if r.get("look"):
                    steps.append({**c, "tier": tier(c, s), "do": f"Find out if this is true: {c['title']}",
                                  "found": r["look"], "minutes": FIND_OUT_MINUTES, "who": "you"})
                elif c["weight"] == "critical":
                    left["ask" if c["how"] == "ask" else "scan"] += 1
                continue
            seen += 1
            possible += WEIGHT[c["weight"]]
            earned += WEIGHT[c["weight"]] * {"pass": 1, "partial": float(r.get("fraction", 0.5)), "fail": 0}[s]
            if s in ("fail", "partial"):
                step = {**c, "tier": tier(c, s), "found": r["found"]}
                found.append(step)
                steps.append(step)
        found.sort(key=lambda x: (x["tier"], x["minutes"]))
        state = "unknown" if not seen else "good" if not found else "open" if found[0]["tier"] == 0 else "weak"
        rows.append({"way_in": area["way_in"], "state": state, "found": found, "seen": seen,
                     "of": len(area["checks"]), "serious": sum(f["tier"] == 0 for f in found)})
    rows.sort(key=lambda r: (list(STATUS).index(r["state"]), -r["serious"], -r["seen"]))
    steps.sort(key=lambda x: (x["tier"], x["minutes"]))
    points = round(100 * earned / possible) if possible else None
    count = {k: sum(r["state"] == k for r in rows) for k in STATUS}
    # The band can never read better than "At risk" while any way in is open.
    band = None if points is None else "At risk" if count["open"] else next(n for floor, n in BANDS if points >= floor)
    off_ways = [(a["way_in"], off[a["area"]]) for a in areas if a["area"] in off]
    return {"rows": rows, "steps": steps, "score": points, "band": band, "count": count, "left": left, "off": off_ways}


def who(step):
    return "I can do it, with your OK" if step["who"] == "agent" else "You do it"


def render(run, card):
    rows, steps, count, left = card["rows"], card["steps"], card["count"], card["left"]
    looked, total = sum(r["seen"] for r in rows), sum(r["of"] for r in rows)
    blocks = "".join(f'<i class="{r["state"]}"></i>' for r in rows)
    key = " · ".join(f'{count[k]} {STATUS[k][1].lower()}' for k in STATUS if count[k])
    first = "".join(f'<li><div><strong>{e(s["do"])}</strong></div><span class="meta">{s["minutes"]} min<small>{who(s)}</small></span></li>'
                    for s in steps[:3])
    body = ""
    for r in rows:
        f = r["found"]
        if f:
            more = f' <span class="dim">+ {len(f) - 1} more</span>' if len(f) > 1 else ""
            what, fix = e(f[0]["found"]), f'<strong>{e(f[0]["do"])}</strong>{more}<small>{f[0]["minutes"]} min · {who(f[0])}</small>'
        elif r["seen"]:
            what, fix = "Nothing wrong in what was looked at.", '<span class="dim">Nothing to fix</span>'
        else:
            what, fix = "Not looked at yet.", '<span class="dim">Scan it on the next run</span>'
        body += (f'<tr class="{r["state"]}"><td class="rate"><b class="chip {r["state"]}">{STATUS[r["state"]][0]}</b>{STATUS[r["state"]][1]}</td>'
                 f'<td><strong>{e(r["way_in"])}</strong><small>{what}</small></td><td>{fix}</td></tr>')
    todo, n = "", 0
    for t, (name, when) in enumerate(TIERS):
        group = [s for s in steps if s["tier"] == t]
        if group:
            todo += f'<h3><span class="tier t{t}">{name}</span> {when}</h3><ol style="--s:{n + 1}">'
            for s in group:
                n += 1
                todo += (f'<li><div><strong>{e(s["do"])}</strong><small>{e(s["found"])}</small></div>'
                         f'<span class="meta">{s["minutes"]} min<small>{who(s)}</small></span></li>')
            todo += "</ol>"
    day = dt.date.fromisoformat(run["date"]).strftime("%-d %B %Y") + (" · made-up sample" if run.get("sample") else "")
    unknown = left["scan"] + left["ask"]
    rest = f'\n{unknown} of the rest could be serious: {left["scan"]} I can read myself and {left["ask"]} need one answer from you.' if unknown else ""
    skipped = "".join(f" Left out because it doesn't apply: {e(w)} ({e(why.rstrip('.'))})." for w, why in card["off"])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Security scorecard</title><style>
:root{{--bad:var(--destructive,#b3261e);--mid:var(--warning,#a15c00);--ok:var(--success,#1e7d45);--dim:var(--muted-foreground,#6b6f76);--rule:var(--border,#d9dbdf);--ink:var(--foreground,#1a1c1f)}}
*{{box-sizing:border-box}}body{{margin:0;font:18px/1.4 var(--font-sans,system-ui,sans-serif);color:var(--ink)}}
p{{margin:0}}.dim,small{{color:var(--dim)}}small{{display:block;font-size:16px;font-weight:400}}
.top{{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:28px;align-items:start;margin-bottom:26px}}
.eyebrow{{font-size:16px;font-weight:650;color:var(--dim);margin-bottom:2px}}
.num{{font-size:84px;font-weight:750;line-height:1;letter-spacing:-.03em}}.num span{{font-size:22px;font-weight:500;letter-spacing:0;color:var(--dim)}}
.band{{font-size:22px;font-weight:700;margin:6px 0 12px}}.band.risk{{color:var(--bad)}}
.bar{{display:grid;grid-template-columns:repeat({len(rows)},1fr);gap:4px;margin:0 0 8px}}.bar i{{height:16px;border-radius:4px;border:2px solid var(--dim)}}
.bar .open{{background:var(--bad);border-color:var(--bad)}}.bar .weak{{border-color:var(--mid);background:repeating-linear-gradient(135deg,transparent 0 4px,var(--mid) 4px 7px)}}
.bar .good{{border-color:var(--ok);background:var(--ok)}}.bar .unknown{{border-style:dashed}}
.firsts{{border:2px solid var(--ink);border-radius:var(--radius,12px);padding:14px 16px 4px}}
ol{{list-style:none;margin:0;padding:0;counter-reset:n calc(var(--s,1) - 1)}}
ol li{{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-top:1px solid var(--rule);counter-increment:n}}
ol li::before{{content:counter(n);flex:none;width:24px;font-weight:700}}ol li>div{{flex:1;min-width:0}}.firsts li:first-child{{border-top:0}}
.meta{{flex:none;text-align:right;font-weight:650;min-width:96px}}
table{{width:100%;border-collapse:collapse}}th{{text-align:left;font-size:16px;font-weight:650;color:var(--dim);padding:0 12px 8px 0}}
td{{vertical-align:top;padding:11px 12px 11px 0;border-top:1px solid var(--rule)}}td:last-child{{padding-right:0;width:38%}}
.rate{{white-space:nowrap;font-weight:700;width:118px}}tr.open .rate{{color:var(--bad)}}tr.weak .rate{{color:var(--mid)}}tr.good .rate{{color:var(--ok)}}
.chip{{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;font-size:15px;color:#fff;background:var(--dim);margin-right:8px;vertical-align:-4px}}
.chip.open{{background:var(--bad)}}.chip.weak{{background:var(--mid)}}.chip.good{{background:var(--ok)}}
details{{margin-top:22px;border-top:1px solid var(--rule)}}summary{{cursor:pointer;font-weight:650;padding:14px 0;min-height:44px}}
h3{{font-size:18px;font-weight:400;margin:14px 0 2px;color:var(--dim)}}.tier{{font-weight:700;color:var(--ink);margin-right:6px}}.t0{{color:var(--bad)}}.t1{{color:var(--mid)}}
.foot{{margin-top:16px}}
@media (max-width:600px){{.top{{grid-template-columns:1fr}}thead{{display:none}}tr{{display:block;padding:10px 0;border-top:1px solid var(--rule)}}td,td:last-child{{display:block;width:auto;border:0;padding:2px 0}}}}
</style>
<div class="top">
<div><p class="eyebrow">Your security score · {day}</p>
<p class="num">{card["score"]}<span> out of 100</span></p>
<p class="band {'risk' if card["band"] == 'At risk' else ''}">{card["band"]}</p>
<div class="bar" role="img" aria-label="{key}">{blocks}</div>
<p class="dim">{key}</p></div>
<div class="firsts"><p class="eyebrow">Do these three first</p><ol>{first}</ol></div>
</div>
<table><thead><tr><th>Rating</th><th>How a thief gets in</th><th>Fix this first</th></tr></thead><tbody>{body}</tbody></table>
<details><summary>See all {len(steps)} fixes, most serious first</summary>{todo}</details>
<p class="foot dim">The score counts only the {looked} things looked at so far, out of {total}. It cannot read better than "At risk" while any way in is open.{rest}{skipped}</p>
</html>"""


def summary(card):
    count, steps = card["count"], card["steps"]
    lines = [f"Security score {card['score']} out of 100: {card['band']}.",
             " · ".join(f"{count[k]} {STATUS[k][1].lower()}" for k in STATUS if count[k]) + ".",
             "Do these three first:"]
    lines += [f"{n}. {s['do']} ({s['minutes']} min, {who(s)})" for n, s in enumerate(steps[:3], 1)] or ["Nothing open."]
    lines.append(f"{len(steps)} fixes: " + ", ".join(f"{sum(s['tier'] == t for s in steps)} {name.lower()}" for t, (name, _) in enumerate(TIERS)) + ".")
    return "\n".join(lines) + "\n"


def write_private(path, text):
    """Write a file only its owner can read (600), also when an older copy was readable by others."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results", nargs="?")
    parser.add_argument("--out")
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args()

    areas, errors = load_catalogue()
    if errors:
        sys.exit("Catalogue problems:\n" + "\n".join(errors))
    if args.validate or not args.results:
        print(f"OK: {len(areas)} areas, {sum(len(a['checks']) for a in areas)} checks")
        return

    run = json.loads(pathlib.Path(args.results).read_text())
    bad = results_errors(run, areas)
    if bad:
        sys.exit("Results problems: " + ", ".join(bad))
    card = score(areas, run)
    if card["score"] is None:
        sys.exit("Nothing was looked at yet. Run the scan first.")
    out_dir = pathlib.Path(args.out or pathlib.Path(args.results).parent)
    out_dir.mkdir(parents=True, exist_ok=True)
    page = write_private(out_dir / f"scorecard-{run['date']}.html", render(run, card))
    text = summary(card)
    write_private(out_dir / f"summary-{run['date']}.md", text)
    print(text, end="")
    print(f"Wrote {page}")


if __name__ == "__main__":
    main()
