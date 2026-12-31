#!/usr/bin/env python3
"""Writes hub.json: the list the P0RT4L plugin hub reads (https://github.com/swtdr34mz-afk/P0RT4L).

Every card of the VST section in index.html becomes one entry, with its name, text, picture and tags from the card
and its version and downloads from releases.json (the newest release). Per system the hub gets the one file it
installs: Windows the .zip, the Mac the .tar.gz (or the .zip), Linux the .tar.gz (or the .zip) - never the MPC files.
The hub's own newest release is in "hub", so it can tell when there is a new P0RT4L.

    python3 tools/hub_catalog.py index.html releases.json _site/hub.json [SWTD.audio/index.html _site]

With the SWTD.audio page (its checkout) the SWTD AUDIO tools come in "tools": every <article class="tool"> with
data-repo="REPO" (its newest release asked from GitHub) or data-web="URL" (a tool that runs in the browser). Their
pictures (webp there, which P0RT4L cannot read) are written as JPEGs to <site>/img/tools/<id>.jpg.
"""
import hashlib, html as htmllib, json, os, re, sys, urllib.request
from datetime import datetime, timezone

SITE = "https://swtdr34mz-afk.github.io/"
OWNER = os.environ.get("OWNER", "swtdr34mz-afk")
HUB_REPO = "P0RT4L"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

page_file, rel_file, out_file = sys.argv[1], sys.argv[2], sys.argv[3]
tools_page = sys.argv[4] if len(sys.argv) > 4 else ""
site_dir = sys.argv[5] if len(sys.argv) > 5 else ""
page = open(page_file, encoding="utf-8").read()
releases = json.load(open(rel_file, encoding="utf-8")).get("repos", {})
by_lower = {k.lower(): v for k, v in releases.items()}
# the notes of the last releases of each project (update_releases.py writes them next to releases.json)
try:
    history = {k.lower(): v for k, v in json.load(open(rel_file[:-5] + "-history.json", encoding="utf-8")).items()}
except Exception:
    history = {}


def picture(path, where):
    """The picture's address with a fingerprint of its content (?v=...): P0RT4L keeps every picture it loaded, by
    address - a new GUI under the same file name changes the address, so every P0RT4L loads the new one."""
    url = SITE + path
    try:
        with open(os.path.join(where, path.split("?")[0]), "rb") as f:
            return url.split("?")[0] + "?v=" + hashlib.sha1(f.read()).hexdigest()[:10]
    except OSError:
        return url


def clean(notes):
    """release notes for reading in P0RT4L: without the lines the bots add"""
    notes = re.sub(r"🤖 Generated with.*", "", notes or "", flags=re.S)
    notes = re.sub(r"https://claude\.ai/\S+", "", notes)
    notes = re.sub(r"^(Co-Authored-By|Claude-Session):.*$", "", notes, flags=re.M | re.I)
    notes = re.sub(r"<!--.*?-->", "", notes, flags=re.S)
    return re.sub(r"\n{3,}", "\n\n", notes).strip()


def shown_history(repo, rel):
    """the notes from the release that is offered on down. A newer one that is still being built (its Mac files come
    last) is not offered yet, so its notes must not be there either: P0RT4L had 9.0 and showed the text of 9.1"""
    all_ = [h for h in history.get(repo.lower(), []) if h.get("tag")]
    at = next((i for i, h in enumerate(all_) if h["tag"] == rel.get("tag")), None)
    return all_[at:] if at is not None else []


def releases_of(repo, rel):
    """[{version, date, notes}], newest first - at least the newest release"""
    out = [{"version": version(h.get("tag")), "date": h.get("date") or "", "notes": clean(h.get("notes"))}
           for h in shown_history(repo, rel)]
    if not out and rel.get("tag"):
        out = [{"version": version(rel.get("tag")), "date": rel.get("date") or "", "notes": clean(rel.get("notes"))}]
    return out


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
    names = [n for n in assets if "mpc" not in n.lower() and "standalone" not in n.lower() and not n.lower().endswith(".json")]   # (a separate standalone zip is never the hub's download)
    for system, patterns in PICK.items():
        for p in patterns:
            hits = sorted(n for n in names if re.search(p, n, re.I))
            if hits:
                n = hits[0]
                out[system] = {"name": n, "url": assets[n]}
                break
    return out


# the small updates of a program with a big data file (D4WN's dance clips): the same download without that file, for a
# computer that has it already. Called ...-update-W-1a2b3c4d.zip (W Windows, M Mac, L Linux; the start of the data
# file's SHA-256) - without the system's name, so nothing on the page takes one for the whole download
def hub_files(assets):
    """The hub's own files. The Mac's is called "mac_self": up to 3.2 a P0RT4L installed with the .pkg closed itself
    during its self-update and never came back, at every start again (31.12.2026). Without a "mac" file those versions
    only show the banner with DOWNLOAD; the repaired ones read "mac_self". Never bring "mac" back."""
    f = pick(assets)
    if "mac" in f:
        f["mac_self"] = f.pop("mac")
    return f


def pick_updates(assets):
    out = {}
    for n in sorted(assets):
        m = re.search(r"-update-([WML])-([0-9a-f]{8})\.(?:zip|tar\.gz)$", n)
        if m:
            out[{"W": "windows", "M": "mac", "L": "linux"}[m.group(1)]] = {"name": n, "url": assets[n], "needs": m.group(2)}
    return out


vst = re.search(r'<section id="vst">(.*?)</section>', page, re.S)
fx = re.search(r'<section id="fx">(.*?)</section>', page, re.S)          # (the effects: listed in the hub with the plugins)
plugins, seen = [], set()
for m in re.finditer(r'<article class="card"([^>]*)>(.*?)</article>', (vst.group(1) if vst else "") + (fx.group(1) if fx else ""), re.S):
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
    was = re.search(r'data-was="([^"]+)"', attrs)   # (a renamed plugin: its old repo names, so P0RT4L keeps it)
    plugins.append({
        "was": [w.strip() for w in was.group(1).split(",") if w.strip()] if was else [],
        "id": repo,
        "name": name,
        "description": text(desc.group(1)) if desc else "",
        "image": picture(img.group(1), os.path.dirname(os.path.abspath(page_file))) if img else "",
        "tags": tags,
        "category": (re.search(r'data-cat="([^"]+)"', attrs) or [None, "synth"])[1],   # synth, drum, instrument or fx
        "collection": "D4WN COLLECTION" if "data-pack=" in attrs else "",   # (P0RT4L: one button installs them all)
        "version": version(rel.get("tag")),
        "date": rel.get("date") or "",
        "notes": clean(rel.get("notes")),
        "releases": releases_of(repo, rel),
        "page": f"https://github.com/{OWNER}/{repo}",
        "downloads": 0,   # (for MOST DOWNLOADED; the MPC files not counted)
        "files": pick(rel.get("assets", {})),
    })

def api(path):
    req = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{path}", headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def newest(repo):
    """the newest release of a repo, in the shape of releases.json (with all its downloads counted)"""
    j = api(f"{repo}/releases/latest")
    n = 0
    try:
        rels = api(f"{repo}/releases?per_page=100")
        for r in rels:
            n += sum(a.get("download_count", 0) for a in r.get("assets", []) if not a["name"].lower().endswith(".json"))
        history.setdefault(repo.lower(), [{"tag": r.get("tag_name"), "date": r.get("published_at"), "notes": (r.get("body") or "")[:4000]}
                                          for r in rels if not r.get("draft") and not r.get("prerelease")][:12])
    except Exception:
        pass
    return {"tag": j.get("tag_name"), "date": j.get("published_at"), "url": j.get("html_url"), "notes": (j.get("body") or "")[:900],
            "assets": {a["name"]: a["browser_download_url"] for a in j.get("assets", [])}, "downloads": {"main": n}}


# the hub itself: from releases.json if it has a card, otherwise asked from GitHub directly
hub = by_lower.get(HUB_REPO.lower())
if not hub:
    try:
        hub = newest(HUB_REPO)
    except Exception as e:
        print(f"{HUB_REPO}: no release yet ({e})")
        hub = {}

# the SWTD AUDIO tools, from their own page
tools = []
if tools_page and os.path.exists(tools_page):
    tpage = open(tools_page, encoding="utf-8").read()
    tdir = os.path.dirname(tools_page)
    for m in re.finditer(r'<article class="tool"([^>]*)>(.*?)</article>', tpage, re.S):
        attrs, body = m.group(1), m.group(2)
        repo = re.search(r'data-repo="([^"]+)"', attrs)
        web = re.search(r'data-web="([^"]+)"', attrs)
        if not repo and not web:
            continue
        name = text(re.search(r"<h2>(.*?)</h2>", body, re.S).group(1))
        tid = repo.group(1) if repo else name
        sub = re.search(r"<h3>(.*?)</h3>", body, re.S)
        desc = " ".join(text(d) for d in re.findall(r'<p class="desc">(.*?)</p>', body, re.S))
        tags = [text(t) for t in re.findall(r"<li>(.*?)</li>", (re.search(r'<ul class="facts">(.*?)</ul>', body, re.S) or [None, ""])[1])]
        # the picture: the film's poster or the screenshot, as a JPEG on this site
        pic = re.search(r'poster="([^"]+)"', body) or re.search(r'<img src="([^"]+)"', body)
        image = ""
        if pic and site_dir:
            try:
                from PIL import Image
                im = Image.open(os.path.join(tdir, pic.group(1))).convert("RGB")
                if im.width > 1200:
                    im = im.resize((1200, im.height * 1200 // im.width), Image.LANCZOS)
                os.makedirs(os.path.join(site_dir, "img/tools"), exist_ok=True)
                im.save(os.path.join(site_dir, "img/tools", tid.lower() + ".jpg"), quality=86)
                image = picture("img/tools/" + tid.lower() + ".jpg", site_dir)
            except Exception as e:
                print(f"{tid}: no picture ({e})")
        entry = {"id": tid, "name": name, "subtitle": text(sub.group(1)) if sub else "", "description": desc,
                 "image": image, "tags": tags, "kind": "web" if web else "app"}
        if web:
            entry.update({"open": web.group(1), "page": web.group(1), "version": "", "date": "", "notes": "", "files": {}, "downloads": 0})
        else:
            try:
                rel = newest(repo.group(1))
            except Exception as e:
                print(f"{tid}: no release yet ({e})")
                rel = {}
            entry.update({"version": version(rel.get("tag")), "date": rel.get("date") or "", "notes": clean(rel.get("notes")),
                          "releases": releases_of(repo.group(1), rel),
                          "page": f"https://github.com/{OWNER}/{repo.group(1)}", "files": pick(rel.get("assets", {})),
                          "downloads": 0})
        tools.append(entry)

# the DAW (its own section on the homepage): in P0RT4L with the apps, installed and updated like a tool
# the section may carry more attributes (class, data-repo ...) - the tag itself counts as part of it
d4 = re.search(r'<section\b([^>]*\bid="d4wn"[^>]*)>(.*?)</section>', page, re.S)
sec = (d4.group(1) + d4.group(2)) if d4 else ""
# the repo comes from whatever in the section carries data-repo (a card, or the big D4WN grid)
for m in re.finditer(r'data-repo="([^"]+)"', sec):
    body = sec
    repo = m.group(1)
    h3 = re.search(r"<h3>(.*?)</h3>", body, re.S) or re.search(r"<h2>(.*?)</h2>", body, re.S)
    desc = re.search(r'<div class="sec-head">.*?<p>(.*?)</p>', body, re.S) or re.search(r"<p>(.*?)</p>", body, re.S)
    # the section shows a film, so its picture for P0RT4L is named by data-thumb (the cyberpunk title)
    img = re.search(r'data-thumb="([^"]+)"', body) or re.search(r'<img src="([^"]+)"', body)
    rel = by_lower.get(repo.lower())
    if not rel:
        try:
            rel = newest(repo)
        except Exception as e:
            print(f"{repo}: no release yet ({e})")
            rel = {}
    tools.insert(0, {"id": repo, "name": repo,
                     "subtitle": "The DAW - every SWTD synth built in", "description": text(desc.group(1)) if desc else "",
                     "image": picture(img.group(1), os.path.dirname(os.path.abspath(page_file))) if img else "",
                     "tags": [text(t) for t in re.findall(r"<span>(.*?)</span>", (re.search(r'<div class="tags">(.*?)</div>', body, re.S) or [None, ""])[1])],
                     "kind": "app", "version": version(rel.get("tag")), "date": rel.get("date") or "", "notes": clean(rel.get("notes")),
                     "releases": releases_of(repo, rel), "page": f"https://github.com/{OWNER}/{repo}",
                     "files": pick(rel.get("assets", {})), "updates": pick_updates(rel.get("assets", {})), "downloads": 0})
    break   # one entry, even if more than one element names the repo

if d4 and not any(t.get("id") == "D4WN" for t in tools):
    print("WARNING: the homepage has a D4WN section but P0RT4L would not list D4WN - check its data-repo")

out = {
    "format": 1,
    "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "hub": {
        "version": version(hub.get("tag")),
        "page": hub.get("url") or f"https://github.com/{OWNER}/{HUB_REPO}/releases/latest",
        "files": hub_files(hub.get("assets", {})),
    },
    "plugins": plugins,
    "tools": tools,
}
os.makedirs(os.path.dirname(out_file) or ".", exist_ok=True)
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print(f"hub.json: {len(plugins)} plugins, {len(tools)} tools, hub {out['hub']['version'] or '-'}")
