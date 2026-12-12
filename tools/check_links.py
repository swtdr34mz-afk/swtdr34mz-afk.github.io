#!/usr/bin/env python3
"""Checks every download link of the live site and fails (exit 1) when one is dead.

Reads the published page and its releases.json (what visitors really get), collects
- every GitHub release download link on the page (the card buttons, after link_assets.py),
- every file the page's script can point a button at (the assets in releases.json),
and asks GitHub for each one (HEAD, redirects followed). A link that does not answer 200 is listed.

    python3 tools/check_links.py [https://swtdr34mz-afk.github.io/]
"""
import json, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://swtdr34mz-afk.github.io/").rstrip("/") + "/"
UA = {"User-Agent": "swtd-link-check"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8")


page = get(SITE + "?t=%d" % time.time())
links = set(re.findall(r'href="(https://github\.com/[^"]+/releases/[^"]*download/[^"]+)"', page))
repos = {}
try:
    repos = {k.lower(): v for k, v in (json.loads(get(SITE + "releases.json?t=%d" % time.time())).get("repos") or {}).items()}
    for r in repos.values():
        for url in (r.get("assets") or {}).values():
            links.add(url)
except (urllib.error.URLError, ValueError) as e:
    print("releases.json not readable:", e)

OSES = [re.compile(x, re.I) for x in ("windows", "mac", "linux")]


def rescued(url):
    """A .../releases/latest/download/NAME link the page's script repoints (same system, file in releases.json)."""
    m = re.match(r"https://github\.com/[^/]+/([^/]+)/releases/latest/download/(.+)", url)
    if not m:
        return False
    assets = (repos.get(m.group(1).lower()) or {}).get("assets") or {}
    os_ = next((o for o in OSES if o.search(m.group(2))), None)
    return bool(os_ and any(os_.search(n) and not re.search("mpc", n, re.I) for n in assets))


def status(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, method="HEAD", headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:
                return e.code
        except urllib.error.URLError:
            pass
        time.sleep(5 * (attempt + 1))
    return 0


with ThreadPoolExecutor(8) as ex:
    results = list(zip(sorted(links), ex.map(status, sorted(links))))

dead = [(u, s) for u, s in results if s != 200 and not rescued(u)]
print(f"{len(results)} download links checked, {len(dead)} dead")
for u, s in dead:
    print(f"DEAD ({s or 'no answer'}): {u}")
sys.exit(1 if dead else 0)
