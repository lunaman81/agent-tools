#!/usr/bin/env python3
"""Checks what a reader of the scorecard can see: the score, the ratings, the band, the next steps,
the catalogue rules and how files are saved. Run: python3 -B scripts/test_report.py"""
import json
import os
import pathlib
import stat
import subprocess
import sys
import tempfile

import report

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = "2026-12-16"


def check(cid, weight, minutes=1):
    return {"id": cid, "title": cid, "weight": weight, "how": "ask", "do": f"Fix {cid}", "minutes": minutes, "who": "you"}


def area(name, checks):
    return {"area": name, "way_in": f"Way in {name}", "checks": checks}


def card(areas, **statuses):
    results = [{"id": cid, "status": s, "found": "seen", "evidence": "seen"} for cid, s in statuses.items()]
    return report.score(areas, {"date": DAY, "results": results})


# An unanswered check never lowers the score: only what was looked at counts.
A = [area("a", [check("H1", "high"), check("H2", "high"), check("C1", "critical")])]
assert card(A, H1="pass")["score"] == 100, "unanswered checks do not count against the score"
assert card(A, H1="pass", H2="pass", C1="pass")["score"] == 100
assert card(A, H1="pass", H2="na")["score"] == 100, "a check that doesn't apply leaves the total"

# One failed critical check makes its row Open and holds the band at "At risk", even at 95.
B = [area("a", [check("C1", "critical")]), area("b", [check(f"H{n}", "high") for n in range(38)])]
passes = {f"H{n}": "pass" for n in range(38)}
held = card(B, C1="fail", **passes)
assert held["score"] == 95 and held["band"] == "At risk", "an open way in holds the band at At risk"

def rating(result):
    return {r["way_in"]: r["state"] for r in result["rows"]}


assert rating(held) == {"Way in a": "open", "Way in b": "good"}
assert card(B, C1="pass", **passes)["band"] == "Locked down"
assert card(B, C1="partial", **passes)["band"] == "Locked down", "a half-done critical check is Weak, not Open"
assert rating(card(B, C1="partial", **passes))["Way in a"] == "weak"
assert rating(card(B, **passes))["Way in a"] == "unknown", "an area with nothing looked at is Not scanned"

# Partial counts half unless the share is given.
P = [area("a", [check("H1", "high")])]
assert card(P, H1="partial")["score"] == 50
assert report.score(P, {"date": DAY, "results": [{"id": "H1", "status": "partial", "fraction": 0.8, "found": "x"}]})["score"] == 80

# Tiers: Serious is a critical check that failed outright; Important is any other critical or high problem;
# Minor is the rest. Shortest first within a tier.
T = [area("a", [check("C-slow", "critical", 30), check("C-fast", "critical", 5), check("C-half", "critical", 1),
                check("H1", "high", 20), check("H2", "high", 2), check("M1", "medium", 1), check("L1", "low", 3)])]
steps = card(T, **{"C-slow": "fail", "C-fast": "fail", "C-half": "partial", "H1": "fail", "H2": "partial", "M1": "fail", "L1": "fail"})["steps"]
assert [(s["tier"], s["id"]) for s in steps] == [(0, "C-fast"), (0, "C-slow"), (1, "C-half"), (1, "H2"), (1, "H1"), (2, "M1"), (2, "L1")]

# A "not sure" answer becomes a find-out step that says where to look, and does not touch the score.
unsure = report.score(T, {"date": DAY, "results": [{"id": "H1", "status": "pass", "evidence": "x"},
                                                    {"id": "C-fast", "status": "not_checked", "look": "Look in the phone company app."}]})
assert unsure["score"] == 100 and unsure["steps"][0]["do"].startswith("Find out") and unsure["steps"][0]["tier"] == 1

# An area that doesn't apply gets no row.
assert len(report.score(B, {"date": DAY, "areas_off": {"a": "No reason"}, "results": []})["rows"]) == 1

# The catalogue: every check has a fix of ten words or fewer, every area its row name,
# and the serious questions for a first run fit in three cards of four.
areas, errors = report.load_catalogue()
assert not errors, errors
assert len(areas) == 12 and sum(len(a["checks"]) for a in areas) == 80
assert all(0 < len(c["do"].split()) <= 10 for a in areas for c in a["checks"]), "every do is ten words or fewer"
assert sum(c["weight"] == "critical" and c["how"] == "ask" for a in areas for c in a["checks"]) <= 12
assert report.check_errors({**areas[0]["checks"][0], "do": "one two three four five six seven eight nine ten eleven"})
assert report.check_errors({**areas[0]["checks"][0], "do": "Fix MONEY-01 now"}), "a check id in do is refused"

# A results file with a problem but no plain words for what was seen is refused.
with tempfile.TemporaryDirectory() as out:
    bad = pathlib.Path(out, "bad.json")
    bad.write_text(json.dumps({"date": DAY, "results": [{"id": "PHONE-01", "status": "fail", "evidence": "Lock off."}]}))
    run = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/report.py"), str(bad)], capture_output=True, text=True)
    assert run.returncode != 0 and "needs found" in run.stderr, run.stderr
    assert not list(pathlib.Path(out).glob("scorecard-*")), "nothing is written for a refused file"

# Each run writes its own dated files, readable only by its owner, even over an older copy readable by all.
with tempfile.TemporaryDirectory() as out:
    old = pathlib.Path(out, f"scorecard-{DAY}.html")
    old.write_text("old")
    old.chmod(0o644)
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/report.py"), str(ROOT / f"sample/results-{DAY}.json"), "--out", out],
                   check=True, capture_output=True)
    assert sorted(os.listdir(out)) == [f"scorecard-{DAY}.html", f"summary-{DAY}.md"]
    for name in os.listdir(out):
        mode = stat.S_IMODE(os.stat(pathlib.Path(out, name)).st_mode)
        assert mode == 0o600, f"{name} is {oct(mode)}, not owner-only"
    assert old.read_text() != "old", "the same day's scorecard is replaced"

print("OK: score, ratings, band, tiers, find-out steps, catalogue and owner-only files hold")
