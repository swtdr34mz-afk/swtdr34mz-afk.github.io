#!/usr/bin/env python3
"""Release watch: finds releases that got stuck, in every repo that releases by itself (.github/workflows/auto-release.yml).

A repo is reported when, on its main branch,
  - its notes file (CHANGES.md / RELEASE_NOTES.md) has no line '## Unreleased': no release can ever start,
  - notes have waited under '## Unreleased' for more than an hour: merged, but no release came,
  - the version in VERSION has no release, or its release has had no files for more than 4 hours, or a system's file is
    missing in it (the page and P0RT4L then stay at the version before, and nobody is told).
The other watchers are watched too: one that has not finished well for a day, or a night check that cannot build the
plugins, is on the list (28 Dec 2026 to 2 Jan 2027 both were blind, and nobody saw it).
Everything found goes into one issue in this repo ("Release watch"), which GitHub mails to the owner; once all is well
again the issue closes itself. New repos are picked up by themselves. Files are read from raw.githubusercontent.com
and github.com, the API (1000 calls an hour, shared with the download counter) only for the suspicious ones.
  release_watch.py [--dry]     (--dry: only print)"""
import json, os, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

OWNER = os.environ.get("OWNER", "swtdr34mz-afk")
HERE = os.environ.get("REPO", f"{OWNER}/{OWNER}.github.io")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
DRY = "--dry" in sys.argv
TITLE = "Release watch: something is stuck"
WAIT, FILES = 3600, 4 * 3600


def fetch(url, data=None, method=None, api=False):
    """the body, None for a 404; other errors are raised (a check that could not run is not 'all well')"""
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, method=method)
    if api:
        req.add_header("Accept", "application/vnd.github+json")
        if TOKEN:
            req.add_header("Authorization", f"Bearer {TOKEN}")
    for t in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if t == 2:
                raise
        except OSError:
            if t == 2:
                raise
        time.sleep(3 * (t + 1))


def api(path, **kw):
    b = fetch(f"https://api.github.com/{path}", api=True, **kw)
    return json.loads(b) if b else None


def age(stamp):
    return time.time() - datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def notes_state(text):
    """'broken' (no heading), 'waiting' (notes to release), 'empty'"""
    m = re.search(r"^## Unreleased[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return "broken"
    return "waiting" if [l for l in m.group(1).splitlines() if l.strip() and l.strip() != "<!-- no-announce -->"] else "empty"


def check(repo):
    name, branch = repo
    raw = f"https://raw.githubusercontent.com/{OWNER}/{name}/{branch}/"
    flow = fetch(raw + ".github/workflows/auto-release.yml")
    if not flow or "## Unreleased" not in flow:
        return None   # (releases another way)
    path = "CHANGES.md"
    text = fetch(raw + path)
    if text is None and "RELEASE_NOTES.md" in flow:
        path = "RELEASE_NOTES.md"
        text = fetch(raw + path)
    if text is None:
        return []
    state = notes_state(text)
    if state == "broken":
        return [f"`{path}` has no line `## Unreleased`: no release can start. Put the heading back."]
    if state == "waiting":
        if (fetch(raw + "VERSION") or "0.0.0").strip() in ("0.0.0", "0.0", "0", ""):
            return []   # (no first release yet: still being built, the first one waits for approval)
        c = api(f"repos/{OWNER}/{name}/commits?path={path}&sha={branch}&per_page=1")
        if c and age(c[0]["commit"]["committer"]["date"]) > WAIT:
            return ["notes are merged under `## Unreleased`, but no release came. Start the workflow *auto release* by hand and look at why."]
        return []
    ver = (fetch(raw + "VERSION") or "").strip()
    if not re.fullmatch(r"[0-9.]+", ver) or ver in ("0.0.0", "0.0", "0"):
        return []
    page = fetch(f"https://github.com/{OWNER}/{name}/releases/expanded_assets/v{ver}")
    if page is not None and "/releases/download/" in page:
        have = set(re.findall(r"-(Windows|macOS|Linux)[\w-]*\.(?:zip|pkg|tar\.gz)", page))
        if not have or have == {"Windows", "macOS", "Linux"}:
            return []   # (none named like that: a project of another kind)
        r = api(f"repos/{OWNER}/{name}/releases/tags/v{ver}")
        if r and age(r["published_at"]) > FILES:
            return [f"release v{ver} has no file for {' and '.join(sorted({'Windows', 'macOS', 'Linux'} - have))}: the page and P0RT4L stay at the version before."]
        return []
    r = api(f"repos/{OWNER}/{name}/releases/tags/v{ver}")
    if r is None:
        c = api(f"repos/{OWNER}/{name}/commits?path=VERSION&sha={branch}&per_page=1")
        return [f"version {ver} has no release."] if c and age(c[0]["commit"]["committer"]["date"]) > WAIT else []
    if not r.get("assets") and age(r["published_at"]) > FILES:
        return [f"release v{ver} still has no files: look at its build."]
    return []


# workflow -> after how many hours without one good run it counts as broken
WATCHERS = {("swtd-common", "pr-guard.yml"): 24, ("swtd-common", "common-bump.yml"): 50,
            (HERE.split("/")[1], "links.yml"): 50, (HERE.split("/")[1], "bugbot.yml"): 24}


def watchers():
    out = []
    for (repo, flow), hours in WATCHERS.items():
        runs = (api(f"repos/{OWNER}/{repo}/actions/workflows/{flow}/runs?status=success&per_page=1") or {}).get("workflow_runs")
        if runs is not None and (not runs or age(runs[0]["created_at"]) > hours * 3600):
            out.append((repo, f"the watcher `{flow}` has not finished well for more than {hours} hours: look at its log."))
    night = [i for i in api(f"repos/{OWNER}/swtd-common/issues?state=open&creator=app%2Fgithub-actions&per_page=100") or [] if i["title"] == "Night check"]
    blind = (night[0]["body"] or "").count("- does not build") if night else 0
    if blind > 5:
        out.append(("swtd-common", f"the night check could not build {blind} plugins: they are not checked."))
    return out


def main():
    repos, page = [], 1
    while True:
        got = api(f"users/{OWNER}/repos?per_page=100&page={page}") or []
        repos += [(r["name"], r["default_branch"]) for r in got if not r["archived"] and not r["fork"]]
        if len(got) < 100:
            break
        page += 1

    def safe(r):
        try:
            return r[0], check(r), None
        except Exception as e:
            return r[0], None, str(e)
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(safe, repos))
    failed = [(n, e) for n, _, e in res if e]
    bad = sorted((n, p) for n, ps, _ in res for p in (ps or []))
    try:
        bad = watchers() + bad
    except Exception as e:
        failed.append(("watchers", str(e)))
    print(f"{len(repos)} repos, {sum(1 for _, p, _ in res if p is not None)} release by themselves, {len(bad)} stuck, {len(failed)} not readable")
    for n, p in bad + failed:
        print(f"  {n}: {p}")
    if DRY:
        return
    if len(failed) > len(repos) // 4:
        sys.exit("too much could not be read: no verdict this time")
    open_ = [i for i in api(f"repos/{HERE}/issues?state=open&creator=app%2Fgithub-actions&per_page=100") or [] if i["title"] == TITLE]
    if bad:
        body = "\n".join(f"- [{n}](https://github.com/{OWNER}/{n}): {p}" for n, p in bad) + "\n\nChecked by `tools/release_watch.py`; this closes by itself when all is well again."
        if not open_:
            api(f"repos/{HERE}/issues", data={"title": TITLE, "body": body})
        elif open_[0]["body"].strip().replace("\r", "") != body:
            api(f"repos/{HERE}/issues/{open_[0]['number']}", data={"body": body}, method="PATCH")
    elif open_ and not failed:
        api(f"repos/{HERE}/issues/{open_[0]['number']}", data={"state": "closed"}, method="PATCH")


if __name__ == "__main__":
    main()
