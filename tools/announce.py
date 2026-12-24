#!/usr/bin/env python3
"""Posts new releases to the Discord server's #announcements channels.

Compares the releases.json that is live on the site (what visitors saw until
now) with the one just built. Every project with a new tag gets a post in the
announcements channel of its area (unless its notes carry <!-- no-announce -->): the card's section on the page decides
(vst, fx, mpc, fm1; an FX plugin in the FX channel, or the VST one while there is none; a project in two sections is posted in both; P0RT4L, the plugin hub, in the VST channel). A project that
was not on the page before is announced as a new instrument.

The channels are Discord webhooks, kept as repository secrets:
  DISCORD_WEBHOOK_VST, DISCORD_WEBHOOK_FX, DISCORD_WEBHOOK_MPC, DISCORD_WEBHOOK_FM1
A missing secret: that area is skipped. Without the old file (first run, or
the site unreachable) nothing is posted, so nothing is announced twice.

  python3 tools/announce.py OLD.json NEW.json [--force REPO,REPO [--as-new]] [--only vst,mpc,fm1] [--dry]
"""
import html as htmlmod, json, os, re, sys, urllib.request

SITE = "https://swtdr34mz-afk.github.io/"
OWNER = "swtdr34mz-afk"
AREA = {"vst": "VST plugin", "fx": "FX plugin", "mpc": "MPC plugin", "fm1": "FM-1 mod", "p0rt4l": "plugin hub"}
HOOK = {"p0rt4l": "vst"}                # P0RT4L, the plugin hub: posted in the VST channel
COLOR = 0x22E5FF                        # the cyan of the site
# a release whose notes carry this (in CHANGES.md: an invisible HTML comment) is not posted on its own, e.g. when many
# plugins get the same small change and one joint post says it (tools/discord_post.py)
QUIET = "<!-- no-announce -->"
# a line of the notes that is not about the MPC / FM-1 version (e.g. the phone remote, only in the desktop plugin):
# end it with this, and the post in the MPC (and FM-1) channel leaves it out. Lines about the phone remote are left
# out there even without it. When nothing is left for that channel, it gets no post for this release.
DESKTOP = "<!-- desktop-only -->"
DESKTOP_WORDS = re.compile(r"phone remote|phone page|\bPHONE\b", re.I)

# a line only about the MPC version (e.g. "New: X for the MPC - 11 touch pages ..."): left out of the VST/FX post, so a
# release that only brings the MPC version is posted in the MPC channel alone. Mark it by hand with this, or it is
# found by its words (MPC, Q-Link, touch page) when the line names nothing of the desktop plugin.
MPC_ONLY = "<!-- mpc-only -->"
MPC_WORDS = re.compile(r"\bMPC\b|Q-Links?\b|touch pages?", re.I)
DESKTOP_NAMES = re.compile(r"\bVST3?\b|desktop|\bDAW\b|\bPC\b|Windows|\bmac\s?OS\b|\bMac\b|Linux|plugin window|both versions|all versions", re.I)

# a joint post (announcements/YYYY-MM-DD-*.md, tools/discord_post.py) already said it: a release line that a joint post
# of the last JOINT_DAYS days covers - the post names the plugin and holds most of the line's words - is not posted
# again on its own. Lines it does not cover are still posted; when none are left, the release gets no post.
# A safety net for a forgotten <!-- no-announce -->.
JOINT_DAYS = 7
WORD = re.compile(r"[a-z0-9]{4,}")

def joint_posts(today=None):
    import datetime, glob
    today = today or datetime.date.today()
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "announcements")
    out = []
    for f in sorted(glob.glob(os.path.join(here, "*.md"))):
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})-", os.path.basename(f))
        if not m:
            continue
        if (today - datetime.date(*map(int, m.groups()))).days > JOINT_DAYS:
            continue
        out.append(open(f, encoding="utf-8").read())
    return out

def said_before(notes, names, posts):
    """the notes without the lines a recent joint post naming this plugin already covers"""
    if not notes or not posts:
        return notes
    if "P0RT4L" in names:      # nearly every post says "grab it in P0RT4L": only one with it in a heading is about P0RT4L itself
        posts = [p for p in posts if any(l.lstrip().startswith("#") and "P0RT4L" in l for l in p.split("\n"))]
    mine = [p for p in posts if any(n and re.search(r"(?<![A-Za-z0-9])" + re.escape(n) + r"(?![A-Za-z0-9])", p, re.I) for n in names)]
    if not mine:
        return notes
    known = set(WORD.findall(" ".join(mine).lower()))
    keep = []
    for l in notes.split("\n"):
        w = set(WORD.findall(re.sub(r"<!--.*?-->", "", l).lower()))
        if w and len(w & known) / len(w) >= 0.5 and not l.lstrip().startswith("#"):
            continue
        keep.append(l)
    return "\n".join(keep)

def mpc_only(line):
    return MPC_ONLY in line or (MPC_WORDS.search(line) and not DESKTOP_NAMES.search(line))

def for_area(notes, area):
    """the notes as the channel of this area gets them"""
    if not notes:
        return notes
    if area in ("vst", "fx", "p0rt4l"):
        return "\n".join(l for l in notes.split("\n") if not mpc_only(l))
    if area not in ("mpc", "fm1"):
        return notes
    keep = [l for l in notes.split("\n") if DESKTOP not in l and not DESKTOP_WORDS.search(l)]
    return "\n".join(keep)

def has_news(notes):
    """anything left besides headings, empty lines and comments"""
    body = re.sub(r"<!--.*?-->", "", notes or "", flags=re.S)
    return any(l.strip() and not l.lstrip().startswith("#") for l in body.split("\n"))

def text(s):
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def cards():
    """repo -> {name, what, img, play, areas}, from index.html"""
    page = open("index.html", encoding="utf-8").read()
    out = {}
    for sec in re.finditer(r'<section id="(\w+)">(.*?)</section>', page, re.S):
        area, body = sec.group(1), sec.group(2)
        if area not in AREA:
            continue
        for art in re.finditer(r'<article class="card" data-repo="([^"]+)"([^>]*)>(.*?)</article>', body, re.S):
            repo, attrs, a = art.group(1), art.group(2), art.group(3)
            c = out.setdefault(repo, {"areas": []})
            m = re.search(r'data-was="([^"]+)"', attrs)   # a renamed repo: its old name, so it is not announced as new
            if m:
                c["was"] = m.group(1)
            c["areas"].append(area)
            m = re.search(r"<h3>(.*?)<span", a, re.S)
            c["name"] = text(m.group(1)) if m else repo
            m = re.search(r"<p>(.*?)</p>", a, re.S)
            c["what"] = text(m.group(1)) if m else ""
            m = re.search(r'<img src="([^"]+)"', a)
            c["img"] = SITE + m.group(1) if m else None
            m = re.search(r'href="([^"]+/emu/)"', a)
            c["play"] = m.group(1) if m else None
            c.setdefault("by", {})[area] = {"what": c["what"], "img": c["img"]}   # each section's own text and picture
    return out

def intro(what):
    """one short sentence for new readers: what the instrument is"""
    m = re.match(r"(.+?[.!?:])(\s|$)", what)
    one = (m.group(1) if m else what).rstrip(":")
    return one if len(one) <= 160 else one[:157].rsplit(" ", 1)[0] + "…"

def clean(notes):
    notes = re.sub(r"🤖 Generated with.*", "", notes or "", flags=re.S)
    notes = re.sub(r"https://claude\.ai/\S+", "", notes)
    notes = re.sub(r"^(Co-Authored-By|Claude-Session):.*$", "", notes, flags=re.M | re.I)
    notes = re.sub(r"^#{1,6}\s*(.+?)\s*$", r"**\1**", notes, flags=re.M)   # Markdown headings: Discord shows them huge
    notes = re.sub(r"[ \t]*<!--.*?-->", "", notes, flags=re.S)   # (marks for these tools: Discord would show them)
    return re.sub(r"\n{3,}", "\n\n", notes).strip()

def changes(repo, was, tag):
    """no release notes written: the commit titles between the two releases"""
    if not was:
        return ""
    req = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{repo}/compare/{was}...{tag}",
                                 headers={"User-Agent": "swtdr34mz-site", "Accept": "application/vnd.github+json"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    except Exception as e:
        print(f"  {repo}: no commit list ({e})")
        return ""
    out = []
    for c in data.get("commits", []):
        msg = c["commit"]["message"].strip().split("\n")
        if msg[0].startswith("Merge pull request"):
            title = next((l.strip() for l in msg[1:] if l.strip()), "")
        elif msg[0].startswith("Merge "):
            continue
        else:
            title = msg[0].strip()
        if title and title not in out and not re.match(r"(?i)(bump|release|version)\b.*\d", title):
            out.append(title)
    return "\n".join(f"• {t}" for t in out[-12:])

def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get("repos", {})
    except Exception:
        return None

def picture_file(url):
    """the card picture as a file of this repo (None: not one of the site's own pictures)"""
    if not url.startswith(SITE):
        return None
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", url[len(SITE):].split("?")[0])
    return f if os.path.isfile(f) and os.path.getsize(f) < 8_000_000 else None

def with_picture(payload, path):
    """body and content type of a post that brings its picture along. With only the picture's address Discord fetches it
    itself, once, seconds after the site went live: a new plugin's picture was not there yet and the post stayed without
    one (NACHTEULE 1.0, 23 Dec 2026)."""
    name = os.path.basename(path)
    payload = json.loads(json.dumps(payload))
    payload["embeds"][0]["image"] = {"url": "attachment://" + name}
    payload["attachments"] = [{"id": 0, "filename": name}]
    mark = "swtd" + os.urandom(12).hex()
    kind = "image/png" if name.endswith(".png") else "image/jpeg"
    with open(path, "rb") as f:
        body = (f'--{mark}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'.encode()
                + json.dumps(payload).encode()
                + f'\r\n--{mark}\r\nContent-Disposition: form-data; name="files[0]"; filename="{name}"\r\nContent-Type: {kind}\r\n\r\n'.encode()
                + f.read() + f"\r\n--{mark}--\r\n".encode())
    return body, "multipart/form-data; boundary=" + mark

def post(hook, payload, dry):
    url = (payload["embeds"][0].get("image") or {}).get("url", "")
    pic = picture_file(url)
    if dry:
        print(json.dumps(payload, indent=1, ensure_ascii=False))
        print("picture:", pic or url or "none")
        return
    body, kind = with_picture(payload, pic) if pic else (json.dumps(payload).encode(), "application/json")
    req = urllib.request.Request(hook + ("&" if "?" in hook else "?") + "wait=true", data=body,
                                 method="POST", headers={"Content-Type": kind, "User-Agent": "swtdr34mz-site"})
    with urllib.request.urlopen(req, timeout=30) as r:
        try:      # the message's id in the log: "Discord edit" can change the post later
            m = json.loads(r.read() or b"{}")
            print("  posted", r.status, "message", m.get("id", "?"))
            shown = ((m.get("embeds") or [{}])[0].get("image") or {})
            print("  picture", f"{shown.get('width')}x{shown.get('height')}" if shown else "MISSING")
        except Exception:
            print("  posted", r.status)

def main():
    args = sys.argv[1:]
    dry = "--dry" in args
    force = []
    if "--force" in args:
        force = [x.strip() for x in args[args.index("--force") + 1].split(",") if x.strip()]
    as_new = "--as-new" in args            # (with --force: posted as a new instrument, e.g. after a wrong post was deleted)
    only = []                           # (by hand: post only in these areas' channels)
    if "--only" in args:
        only = [x.strip().lower() for x in args[args.index("--only") + 1].split(",") if x.strip()]
    old, new = load(args[0]), load(args[1])
    if new is None:
        print("no new releases.json")
        return
    if old is None and not force:
        print("no old releases.json: nothing announced (so nothing twice)")
        return
    old = old or {}
    fresh = [r for r in new if r not in old]
    if len(fresh) > 10 and not force:   # (never that many new ones at once: the old list was broken)
        print(f"{len(fresh)} projects would be new: the old list cannot be right, nothing announced")
        return
    info = cards()
    posts = joint_posts()
    for repo, c0 in info.items():           # a renamed repo: what the page showed under its old name
        if repo not in old and c0.get("was") in old:
            old[repo] = old[c0["was"]]
    for repo, rel in sorted(new.items()):
        was = old.get(repo, {}).get("tag")
        if rel["tag"] == was and repo not in force:
            continue
        c = info.get(repo)
        if not c:
            continue
        if QUIET in (rel.get("notes") or "") and repo not in force:
            print(f"{c['name']} {rel['tag']}: release notes say no announcement ({QUIET}): skipped")
            continue
        first = repo not in old or (as_new and repo in force)
        if not first and repo not in force and rel.get("notes"):
            rest = said_before(rel["notes"], [c["name"], repo, c.get("was")], posts)
            if not has_news(rest):
                print(f"{c['name']} {rel['tag']}: a recent joint post already said this: skipped")
                continue
            rel["notes"] = rest
        title = f"{c['name']} {rel['tag']}"
        areas = list(c["areas"])
        notes0 = rel.get("notes") or ""
        if "mpc" not in areas and "vst" in areas and any(mpc_only(l) for l in notes0.split("\n")):
            areas.append("mpc")                    # MPC news of a plugin without an MPC card yet: still the MPC channel
            c["by"]["mpc"] = c["by"]["vst"]
            print(f"  (MPC news without an MPC card: posted in the MPC channel too)")
        lines = []
        again = not first and was == rel["tag"]   # by hand (--force): the same release once more
        if first:
            lines.append(f"**New {', '.join(AREA[a] for a in areas)}!**")
        elif again:
            lines.append(f"**Update:** {rel['tag']}")
        elif was:
            lines.append(f"**Update:** {was} → {rel['tag']}")
        print(f"{title}: {'new' if first else 'update'} -> {', '.join(c['areas'])}")
        head = lines
        for area in areas:
            if only and area not in only:
                continue
            c["what"], c["img"] = c["by"][area]["what"], c["by"][area]["img"]
            raw = for_area(rel.get("notes"), area)
            if not first and rel.get("notes") and not has_news(raw):
                print(f"  {area}: nothing in these notes is about the {AREA[area]}: no post there")
                continue
            lines = list(head)
            if first:
                lines.append(c["what"])            # a new instrument: the whole description
                notes = clean(raw)
                if notes:
                    lines.append("")
                    lines.append(notes[:1500])
            else:
                lines.insert(0, f"*{intro(c['what'])}*")   # one line for new readers, then what changed
                notes = clean(raw) or changes(repo, was, rel["tag"])
                lines.append("")
                if notes:
                    if not notes.startswith("**"):        # the notes bring no heading of their own
                        lines.append(f"**What's new in {rel['tag']}**")
                    lines.append(notes[:2500])
                else:
                    lines.append(f"Details on the [release page]({rel['url']}).")
            links = [f"[Download]({rel['url']})"]
            if c.get("play"):
                links.append(f"[▶ Play in your browser]({c['play']})")
            links.append(f"[Source](https://github.com/{OWNER}/{repo})")
            links.append(f"[All instruments]({SITE})")
            lines.append("")
            lines.append(" · ".join(links))
            embed = {"title": title, "url": rel["url"], "description": "\n".join(lines)[:4000], "color": COLOR}
            if c.get("img"):
                embed["image"] = {"url": c["img"]}
            payload = {"username": "swtdr34mz releases", "embeds": [embed],
                       "content": ("🎉 New: the plugin hub is here!" if area == "p0rt4l" else "🎉 New instrument out now!") if first
                                  else "🔧 New update out now!"}
            hook = os.environ.get(f"DISCORD_WEBHOOK_{HOOK.get(area, area).upper()}", "")
            if not hook and area == "fx":          # (no FX channel yet: the VST one)
                hook = os.environ.get("DISCORD_WEBHOOK_VST", "")
            if not hook and not dry:
                print(f"  no webhook for {area}: skipped")
                continue
            try:
                post(hook, payload, dry)
            except Exception as e:
                print(f"  {area}: {e}")

if __name__ == "__main__":
    main()
