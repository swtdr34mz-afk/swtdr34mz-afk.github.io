#!/usr/bin/env python3
"""Posts one written announcement (a Markdown file in announcements/) to a Discord channel: for news that is not one
release, e.g. one joint post when many plugins get the same change (their own releases then carry
<!-- no-announce --> and are not posted one by one, see tools/announce.py).

The file: its first line '# Title' is the post's title, the rest its text.

  python3 tools/discord_post.py announcements/FILE.md vst [--dry]
vst, mpc or fm1: all go to #plugin-news (webhook DISCORD_WEBHOOK_VST).
"""
import json, os, re, sys, urllib.request

from announce import hook_of   # (every area goes to the one news channel, #plugin-news)

COLOR = 0x22E5FF
path, area = sys.argv[1], sys.argv[2].lower()
dry = "--dry" in sys.argv
lines = open(path, encoding="utf-8").read().strip().split("\n")
title = lines[0].lstrip("# ").strip() if lines and lines[0].startswith("#") else ""
text = "\n".join(lines[1:] if title else lines).strip()
# a picture beside the file (same name, .png): shown large under the text (from main, there as soon as the PR is merged)
picture = os.path.splitext(path)[0] + ".png"
payload = {"username": "swtdr34mz releases", "content": "🔧 News for all Mac users!" if re.search(r"\bmac\b", title.lower()) else "📣 News",
           "embeds": [{"title": title[:256], "description": text[:4000], "color": COLOR,
                       "url": "https://swtdr34mz-afk.github.io/"}]}
if os.path.exists(picture):
    payload["embeds"][0]["image"] = {"url": "https://raw.githubusercontent.com/swtdr34mz-afk/swtdr34mz-afk.github.io/main/" + picture}
if dry:
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    sys.exit(0)
hook = hook_of(area)
if not hook:
    sys.exit(f"no webhook for {area}")
req = urllib.request.Request(hook, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", "User-Agent": "swtdr34mz-site"})
urllib.request.urlopen(req, timeout=20).read()
print(f"posted {path} to {area}")
