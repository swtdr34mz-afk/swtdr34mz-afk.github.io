#!/usr/bin/env python3
"""Writes hub.json: the list the P0RT4L plugin hub reads (https://github.com/swtdr34mz-afk/P0RT4L).

Every card of the VST section in index.html becomes one entry, with its name, text, picture and tags from the card
and its version and downloads from releases.json (the newest release). Per system the hub gets the one file it
installs: Windows the .zip, the Mac the .tar.gz (or the .zip), Linux the .tar.gz (or the .zip) - never the MPC files.
The hub's own newest release is in "hub", so it can tell when there is a new P0RT4L.

    python3 tools/hub_catalog.py index.html releases.json _site/hub.json
"""
import html as htmllib, json, os, re, sys, urllib.request
from datetime import datetime, timezone

SITE = "https://swtdr34mz-afk.github.io/"
OWNER = os.environ.get("OWNER", "swtdr34mz-afk")
HUB_REPO = "P0RT4L"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

page_file, rel_file, out_file = sys.argv[1], sys.argv[2], sys.argv[3]
page = open(page_file, encoding="utf-8").read()
releases = json.load(open(rel_file, encoding="utf-8")).get("repos", {})
by_lower = {k.lower(): v for k, v in releases.items()}


def text(s):
    """the text of a bit of HTML: tags out, entities in, spaces tidied"""
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def version(tag):
    return (tag or "").lstrip("vV")


# the files for each system, best first
PICK = {
    "windows": [r"windows.*\.zip$", r"win.*\.zip$"],
    "mac": [r"mac.*\.tar\.gz$", r"mac.*\.zip$", r"osx.*\.zip$"],
    "linux": [r"linux.*\.tar\.gz$", r"linux.*\.zip$"],
}


def pick(assets):
    out = {}
    names = [n for n in assets if "mpc" not in n.lower() and not n.lower().endswith(".json")]
    for system, patterns in PICK.items():
        for p in patterns:
            hits = sorted(n for n in names if re.search(p, n, re.I))
            if hits:
                n = hits[0]
                out[system] = {"name": n, "url": assets[n]}
                break
    return out


vst = re.search(r'<section id="vst">(.*?)</section>', page, re.S)
plugins, seen = [], set()
for m in re.finditer(r'<article class="card"([^>]*)>(.*?)</article>', vst.group(1) if vst else "", re.S):
    attrs, body = m.group(1), m.group(2)
    repo = re.search(r'data-repo="([^"]+)"', attrs)
    if not repo or repo.group(1) in seen:
        continue
    repo = repo.group(1)
    seen.add(repo)
    h3 = re.search(r"<h3>(.*?)</h3>", body, re.S)
    name = text(re.sub(r'<span class="vers">.*', "", h3.group(1), flags=re.S)) if h3 else repo
    desc = re.search(r"<p>(.*?)</p>", body, re.S)
    img = re.search(r'<img src="([^"]+)"', body)
    tags = [text(t) for t in re.findall(r"<span>(.*?)</span>", (re.search(r'<div class="tags">(.*?)</div>', body, re.S) or [None, ""])[1])]
    rel = by_lower.get(repo.lower(), {})
    plugins.append({
        "id": repo,
        "name": name,
        "description": text(desc.group(1)) if desc else "",
        "image": SITE + img.group(1) if img else "",
        "tags": tags,
        "version": version(rel.get("tag")),
        "date": rel.get("date") or "",
        "notes": rel.get("notes") or "",
        "page": f"https://github.com/{OWNER}/{repo}",
        "downloads": (rel.get("downloads") or {}).get("main", 0),   # (for MOST DOWNLOADED; the MPC files not counted)
        "files": pick(rel.get("assets", {})),
    })

# the hub itself: from releases.json if it has a card, otherwise asked from GitHub directly
hub = by_lower.get(HUB_REPO.lower())
if not hub:
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{HUB_REPO}/releases/latest",
                                     headers={"Accept": "application/vnd.github+json"})
        if TOKEN:
            req.add_header("Authorization", f"Bearer {TOKEN}")
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.load(r)
        hub = {"tag": j.get("tag_name"), "url": j.get("html_url"),
               "assets": {a["name"]: a["browser_download_url"] for a in j.get("assets", [])}}
    except Exception as e:
        print(f"{HUB_REPO}: no release yet ({e})")
        hub = {}

out = {
    "format": 1,
    "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "hub": {
        "version": version(hub.get("tag")),
        "page": hub.get("url") or f"https://github.com/{OWNER}/{HUB_REPO}/releases/latest",
        "files": pick(hub.get("assets", {})),
    },
    "plugins": plugins,
}
os.makedirs(os.path.dirname(out_file) or ".", exist_ok=True)
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print(f"hub.json: {len(plugins)} plugins, hub {out['hub']['version'] or '-'}")
