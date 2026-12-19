#!/usr/bin/env python3
"""Gabe's private explainer library on Spacefast.

The library is one private Space. A local copy of everything in it (the site folder) is the source;
library.json in that folder lists the explainers and index.html is rebuilt from it on every publish.

  library.py add EXPLAINER_DIR --tag TAG [--slug S] [--title T] [--summary S] [--date YYYY-MM-DD]
                 [--length "90-second video"] [--files index.html narration.mp3 ...]
  library.py remove SLUG
  library.py publish [--message TEXT]      check privacy, check nothing in the Space is missing locally,
                                           publish the whole site folder, check privacy again
  library.py check                         privacy check only

Settings live outside the public repo, in ~/.config/explainer-library/config.json:
  {"space": "spc_...", "api_url": "https://api.spacefast.com", "site": "~/agent-tools/docs/explainer-library"}
The Spacefast CLI must already be signed in on this Mac (npx -y spacefast@latest whoami).
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL, "assets", "library.template.html")
CONFIG = os.path.expanduser("~/.config/explainer-library/config.json")
TAGS = ["Personal", "Family office", "Openly", "Orden", "AI setup"]


def die(msg):
    print("library: " + msg, file=sys.stderr)
    sys.exit(1)


def config():
    if not os.path.exists(CONFIG):
        die(f"no settings at {CONFIG}; see the top of this script")
    c = json.load(open(CONFIG))
    c.setdefault("api_url", "https://api.spacefast.com")
    c["site"] = os.path.expanduser(c.get("site", "~/agent-tools/docs/explainer-library"))
    return c


def sf(c, *args):
    """Run the Spacefast CLI with --json; return parsed output. Never prints credentials."""
    cmd = ["npx", "-y", "spacefast@latest", *args, "--json", "--api-url", c["api_url"]]
    p = subprocess.run(cmd, capture_output=True, text=True)
    try:
        out = json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else {}
    except (json.JSONDecodeError, IndexError):
        out = {}
    if p.returncode != 0 or "error" in out:
        e = out.get("error", {})
        die(f"spacefast {args[0]} {args[1] if len(args) > 1 else ''} failed: code={e.get('code')} "
            f"requestId={e.get('requestId')} fix={e.get('fix')} {p.stderr.strip()[-300:] if not e else ''}")
    return out


def privacy(c):
    """Refuse unless the Space is private: no public access, no share links, nobody added."""
    a = sf(c, "access", "show", c["space"])["data"]
    g = a["general"]
    problems = []
    if g["level"] != "private":
        problems.append(f"access level is {g['level']}")
    if g["public"]["on"]:
        problems.append("public access is on")
    if g["parentTeam"]["on"]:
        problems.append("parent team access is on")
    if a["entries"]["count"]:
        problems.append(f"{a['entries']['count']} people or links were added")
    if a["effective"]["anonymous"] != "none":
        problems.append(f"anonymous visitors can {a['effective']['anonymous']}")
    s = sf(c, "spaces", "inspect", c["space"])["data"]["space"]
    if s["audience"]["kind"] != "private":
        problems.append(f"audience is {s['audience']['kind']}")
    if problems:
        die("the library Space is NOT private: " + "; ".join(problems) + ". Nothing was published.")
    return s["audience"]["message"]


def load(site):
    path = os.path.join(site, "library.json")
    return json.load(open(path)) if os.path.exists(path) else {"explainers": []}


def save(site, lib):
    lib["explainers"].sort(key=lambda e: e["date"], reverse=True)
    lib["updated"] = datetime.date.today().isoformat()
    with open(os.path.join(site, "library.json"), "w") as f:
        json.dump(lib, f, indent=1, ensure_ascii=False)
        f.write("\n")


def render(site, lib):
    # Hide Spacefast's floating owner toolbar: it sits over the explainers' play controls.
    cfg = os.path.join(site, "sf.jsonc")
    if not os.path.exists(cfg):
        open(cfg, "w").write('{ "spaceBar": "off" }\n')
    blob = json.dumps(lib, ensure_ascii=False).replace("</", "<\\/")
    html = open(TEMPLATE).read().replace("{{LIBRARY_JSON}}", blob)
    open(os.path.join(site, "index.html"), "w").write(html)


def ensure_site(c):
    """Make sure the local copy exists; if it was lost, download the live Space first."""
    site = c["site"]
    if os.path.exists(os.path.join(site, "library.json")):
        return site
    os.makedirs(site, exist_ok=True)
    if sf(c, "spaces", "inspect", c["space"])["data"].get("liveVersion"):
        sf(c, "spaces", "download", "--space", c["space"], "--output", site, "--force")
    return site


def cmd_add(c, a):
    src = os.path.abspath(os.path.expanduser(a.dir))
    if not os.path.isdir(src):
        die(f"{src} is not a folder")
    site = ensure_site(c)
    meta = {}
    ej = os.path.join(src, "explainer.json")
    if os.path.exists(ej):
        # An /explainer build goes in only after its last check passed.
        rep = os.path.join(src, "checks", "report.json")
        if not os.path.exists(rep) or json.load(open(rep)).get("failed"):
            die("run check.cjs until it prints ALL PASSED before adding this explainer")
        e = json.load(open(ej))
        meta["title"] = e.get("title")
        lede = re.split(r"(?<=[.!?])\s", e.get("lede", "").strip())[0]
        meta["summary"] = lede if lede and "{{" not in lede else e.get("search")
    tl = os.path.join(src, "timeline.json")
    if os.path.exists(tl):
        secs = json.load(open(tl))["duration"]
        meta["length"] = f"{round(secs)}-second video" if secs < 100 else f"{round(secs / 60)}-minute video"
    slug = a.slug or os.path.basename(src)
    entry = {
        "slug": slug,
        "title": a.title or meta.get("title"),
        "summary": a.summary or meta.get("summary"),
        "date": a.date or datetime.date.today().isoformat(),
        "length": a.length or meta.get("length"),
        "tag": a.tag,
    }
    missing = [k for k, v in entry.items() if not v]
    if missing:
        die("missing " + ", ".join(missing) + " (pass them as options)")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        die(f"slug {slug!r} must be lowercase letters, digits and dashes")
    if a.tag not in TAGS:
        print(f"library: note, new topic tag {a.tag!r} (usual: {', '.join(TAGS)})", file=sys.stderr)
    files = a.files or ["index.html", "narration.mp3"]
    dest = os.path.join(site, slug)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    for f in files:
        s = os.path.join(src, f)
        if not os.path.isfile(s):
            die(f"{s} not found")
        target = os.path.join(dest, a.rename.get(f, f) if a.rename else f)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(s, target)
    lib = load(site)
    lib["explainers"] = [x for x in lib["explainers"] if x["slug"] != slug] + [entry]
    save(site, lib)
    render(site, lib)
    print(f"added {slug} ({len(files)} files) to {site}")


def cmd_remove(c, a):
    site = ensure_site(c)
    lib = load(site)
    before = len(lib["explainers"])
    lib["explainers"] = [x for x in lib["explainers"] if x["slug"] != a.slug]
    if len(lib["explainers"]) == before:
        die(f"{a.slug} is not in the library")
    shutil.rmtree(os.path.join(site, a.slug), ignore_errors=True)
    save(site, lib)
    render(site, lib)
    print(f"removed {a.slug} locally; publish to remove it from the Space")


def cmd_publish(c, a):
    site = ensure_site(c)
    lib = load(site)
    render(site, lib)
    before = privacy(c)
    # Never let a publish drop an explainer that is live but missing from this Mac's copy.
    space = sf(c, "spaces", "inspect", c["space"])["data"]
    if space.get("liveVersion"):
        with tempfile.TemporaryDirectory() as tmp:
            sf(c, "spaces", "download", "--space", c["space"], "--output", tmp, "--force")
            live_lib = load(tmp)
            live = {x["slug"] for x in live_lib["explainers"]}
            local = {x["slug"] for x in lib["explainers"]}
            removed = set(a.allow_removed or [])
            lost = live - local - removed
            if lost:
                die("these explainers are in the Space but not in the local copy at " + site + ": "
                    + ", ".join(sorted(lost)) + ". Download the Space first (spaces download). Nothing was published.")
    out = sf(c, "publish", site, "--space", c["space"], "--prebuilt", "--publish-mode", "snapshot",
             "--wait", "--no-open", "--message", a.message or "Update explainer library")
    d = out.get("data", {})
    status = (d.get("version") or {}).get("status")
    after = privacy(c)
    print(json.dumps({"space": c["space"], "liveUrl": (d.get("space") or {}).get("liveUrl"),
                      "version": (d.get("version") or {}).get("id"), "status": status,
                      "explainers": len(lib["explainers"]), "privacy_before": before, "privacy_after": after}, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("dir")
    s.add_argument("--tag", required=True)
    for k in ("slug", "title", "summary", "date", "length"):
        s.add_argument("--" + k)
    s.add_argument("--files", nargs="+")
    s.add_argument("--rename", type=json.loads, help='JSON map of source file name to published name')
    s = sub.add_parser("remove")
    s.add_argument("slug")
    s = sub.add_parser("publish")
    s.add_argument("--message")
    s.add_argument("--allow-removed", nargs="+", help="slugs removed on purpose since the last publish")
    sub.add_parser("check")
    a = p.parse_args()
    c = config()
    if a.cmd == "add":
        cmd_add(c, a)
    elif a.cmd == "remove":
        cmd_remove(c, a)
    elif a.cmd == "publish":
        cmd_publish(c, a)
    else:
        print(privacy(c))


if __name__ == "__main__":
    main()
