#!/usr/bin/env python3
"""Print the full text of an X post or X Article, code blocks included.

x.com answers automated fetches with 402, so this reads the public fxtwitter API.
Usage: python3 -I fetch_x_post.py https://x.com/<user>/status/<id> > source.txt
"""
import json
import re
import sys
import urllib.request

m = re.search(r"(?:x|twitter)\.com/([^/]+)/status/(\d+)", sys.argv[1] if len(sys.argv) > 1 else "")
if not m:
    sys.exit("usage: fetch_x_post.py https://x.com/<user>/status/<id>")
url = f"https://api.fxtwitter.com/{m.group(1)}/status/{m.group(2)}"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    tweet = json.load(urllib.request.urlopen(req, timeout=30))["tweet"]
except Exception as e:
    sys.exit(f"fetch failed for {url}: {e}")

author = tweet.get("author", {}).get("name", "")
print(f"AUTHOR: {author}\nDATE: {tweet.get('created_at', '')}\nURL: {sys.argv[1]}\n")
article = tweet.get("article")
if not article:
    print(tweet.get("text", ""))
    sys.exit(0)

content = article["content"]
entities = content.get("entityMap") or content.get("entity_map") or []
if isinstance(entities, dict):
    entities = [{"key": k, "value": v} for k, v in entities.items()]
by_key = {str(e.get("key")): e.get("value", e) for e in entities}

print(f"TITLE: {article.get('title', '')}\n")
for block in content.get("blocks", []):
    kind, text = block.get("type"), block.get("text", "")
    if kind == "atomic":
        for r in block.get("entityRanges", []):
            ent = by_key.get(str(r.get("key")), {})
            data = ent.get("data", {})
            if ent.get("type") == "MARKDOWN":
                print(data.get("markdown", "") + "\n")
            elif ent.get("type") == "TWEET":
                print(f"[embedded post {data.get('tweetId')}]\n")
            else:
                print("[image]\n")
    elif kind.startswith("header"):
        print(f"\n## {text}\n")
    elif kind.endswith("list-item"):
        print(f"- {text}")
    elif kind == "blockquote":
        print(f"> {text}\n")
    else:
        print(text + "\n")
