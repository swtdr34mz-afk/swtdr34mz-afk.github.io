#!/usr/bin/env python3
"""Writes releases.json: the newest release of every project on the page.

The projects are the data-repo="..." cards in index.html, so a new card is
picked up automatically. Runs in the GitHub Action (see .github/workflows).
"""
import json, os, re, sys, urllib.error, urllib.request
from datetime import datetime, timezone

OWNER = os.environ.get("OWNER", "swtdr34mz-afk")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "releases.json"

html = open("index.html", encoding="utf-8").read()
repos = sorted(set(re.findall(r'data-repo="([^"]+)"', html)))

import cards as card_pictures
def card_version(repo):
    """the release the card's picture shows (its ?v=), or None: a card whose picture is made by hand"""
    pic = card_pictures.CARDS.get(repo, (card_pictures.RENDER.get(repo),))[0]
    m = pic and re.search(r'src="img/' + re.escape(pic) + r'\?v=(v[\d.]+)[^"]*"', html)
    return m.group(1) if m else None

waiting = []  # new releases that wait for their card picture
lost = []     # projects without an answer now and without an entry before
failed = []   # questions GitHub did not answer (its hourly limit, a hiccup): not the same as "there is no release"
def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except Exception as e:
        print(f"  {url}: {e}")
        if not (isinstance(e, urllib.error.HTTPError) and e.code == 404):
            failed.append(url)
        return None

data = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "repos": {}}
# what the page showed until now (the workflow puts it here): kept for a project GitHub gives no answer about
try:
    before = json.load(open("old-releases.json", encoding="utf-8")).get("repos", {})
except Exception:
    before = {}
history = {}   # (written next to it as <name>-history.json: not part of the page, only for hub.json)
for repo in repos:
    # (one question a project, not two: GitHub allows the workflows of this repository 1000 an hour. The newest one of
    # the list is the "latest" release)
    asked = len(failed)
    first_page = get(f"https://api.github.com/repos/{OWNER}/{repo}/releases?per_page=100&page=1")
    rel = next((r for r in first_page or [] if not r.get("draft") and not r.get("prerelease")), None)
    if rel and rel["tag_name"] != before.get(repo, {}).get("tag"):   # (news: asked once more what GitHub calls the latest)
        rel = get(f"https://api.github.com/repos/{OWNER}/{repo}/releases/latest")
    if not rel and len(failed) > asked:
        if repo in before:
            b = data["repos"][repo] = before[repo]
            history[repo] = [{"tag": b.get("tag"), "date": b.get("date"), "notes": b.get("notes") or ""}]
        else:
            lost.append(repo)
        print(f"{repo}: no answer, {before.get(repo, {}).get('tag', 'nothing')} kept")
        continue
    if not rel or "tag_name" not in rel:
        print(f"{repo}: no release")
        continue
    # downloads of every release ever made: MPC files apart from the rest, data files not counted
    dl = {"mpc": 0, "main": 0}
    rels_first = []
    born = None      # the oldest release: when the project first came out (the NEW badge counts from it)
    page = 1
    while True:
        rels = (first_page if page == 1 else get(f"https://api.github.com/repos/{OWNER}/{repo}/releases?per_page=100&page={page}")) or []
        if page == 1:
            rels_first = rels
        if page == 1:   # the notes of the last releases (newest first), for P0RT4L's RELEASE NOTES
            history[repo] = [{"tag": r.get("tag_name"), "date": r.get("published_at"), "notes": (r.get("body") or "")[:4000]}
                             for r in rels if not r.get("draft") and not r.get("prerelease")][:12]
        for r in rels:
            if r.get("published_at") and not r.get("draft") and (born is None or r["published_at"] < born):
                born = r["published_at"]
            for a in r.get("assets", []):
                name = a["name"].lower()
                if name.endswith(".json"):
                    continue
                dl["mpc" if "mpc" in name else "main"] += a.get("download_count", 0)
        if len(rels) < 100:
            break
        page += 1
    # a release still being built (its files arrive one by one, the Mac last) is not shown yet: the page, P0RT4L and
    # the Discord post keep the last release that has the files of every platform the one before it had
    def kinds(r):
        k = set()
        for a in r.get("assets", []):
            n = a["name"].lower()
            for w in ("windows", "macos", "linux", "mpc"):
                if w in n:
                    k.add(w)
            if re.search(r"-mac[-_.]", n):   # (D4WN's files say "mac")
                k.add("macos")
        return k
    full = [r for r in (rels_first or []) if not r.get("draft") and not r.get("prerelease")]
    if len(full) >= 2 and full[0].get("tag_name") == rel.get("tag_name"):
        # (what the last few releases had together: right behind a release that is itself still being built, that one
        # alone would lower the bar - SUPERLOVA 1.6 / 1.7 went out without the Mac files that way)
        # Only while the newest is fresh: a platform given up for good must not hold a project back for ever.
        need = kinds(full[1])
        try:
            fresh = (datetime.now(timezone.utc) - datetime.fromisoformat(full[0]["published_at"].replace("Z", "+00:00"))).total_seconds() < 6 * 3600
        except Exception:
            fresh = False
        if fresh:
            need = need.union(*(kinds(r) for r in full[2:4]))
        if not need <= kinds(full[0]):
            done = next((r for r in full[1:] if need <= kinds(r)), None)
            if done is not None:
                print(f"{repo}: {rel['tag_name']} still being built (has {sorted(kinds(full[0]))}, needs {sorted(need)}): showing {done['tag_name']}")
                rel = done
    # a FIRST release has nothing older to fall back on: while it has some platform files but not all three, and is
    # less than 2 hours old, it is still being built - leave it out (no card update, no P0RT4L entry, no Discord post)
    if len(full) == 1 and full[0].get("tag_name") == rel.get("tag_name"):
        have = kinds(full[0]) & {"windows", "macos", "linux"}
        try:
            age = (datetime.now(timezone.utc)
                   - datetime.fromisoformat(rel.get("published_at", "").replace("Z", "+00:00"))).total_seconds()
        except Exception:
            age = 1e9
        if have and have != {"windows", "macos", "linux"} and age < 7200:
            print(f"{repo}: {rel['tag_name']} (first release) still being built (has {sorted(have)}): not shown yet")
            continue
    # the card's picture first: a new release waits until its card shows its own panel (?v=<tag>, tools/cards.py), so
    # the page, P0RT4L and the Discord post never show a new GUI with the old picture (OASE 1.6, 22 Dec 2026). The
    # workflow has the pictures made at once; after 3 hours it goes out as it is.
    shown = card_version(repo)
    if shown and shown != rel["tag_name"] and repo in before and before[repo].get("tag") != rel["tag_name"]:
        try:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(rel["published_at"].replace("Z", "+00:00"))).total_seconds()
        except Exception:
            age = 1e9
        if age < 3 * 3600:
            print(f"{repo}: {rel['tag_name']} waits for its card picture (shows {shown}): {before[repo].get('tag')} kept")
            data["repos"][repo] = before[repo]
            waiting.append(repo)
            continue
        print(f"::warning::{repo} {rel['tag_name']} goes out with the card picture of {shown}: no new one in 3 hours")
    data["repos"][repo] = {
        "downloads": dl,
        "tag": rel["tag_name"],
        "date": rel.get("published_at"),
        "first": born or rel.get("published_at"),
        "url": rel.get("html_url"),
        "assets": {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])},
        "notes": (rel.get("body") or "")[:2400],
    }
    # notes written for the site instead of the release's own (a first release whose notes are a beta's log):
    # announcements/release-notes/<repo>-<tag>.md
    over = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "announcements", "release-notes", f"{repo}-{rel['tag_name']}.md")
    if os.path.exists(over):
        data["repos"][repo]["notes"] = open(over, encoding="utf-8").read()[:2400]
    print(f"{repo}: {rel['tag_name']}")

if len(lost) > 5:   # (22 Dec 2026: over the limit, every project went online without a version and a download)
    sys.exit(f"::error::GitHub gave no answer about {len(lost)} projects: the site stays as it is, the next run tries again")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1)
with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a", encoding="utf-8") as f:
    f.write(f"waiting={' '.join(waiting)}\n")
with open(OUT[:-5] + "-history.json" if OUT.endswith(".json") else OUT + "-history", "w", encoding="utf-8") as f:
    json.dump(history, f)
