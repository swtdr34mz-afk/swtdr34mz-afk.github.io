#!/usr/bin/env python3
"""Points the download buttons at the newest release's own files.

The buttons in index.html link to .../releases/latest/download/NAME-Windows.zip. The plugins' files carry their
version in the name (NAME-1.2.0-Windows.zip), so a fixed "latest" name would not be found: each link is rewritten to
the file of the newest release (releases.json) whose name is the link's with a version in it, or the same name.
A Mac link goes to the release's installer (NAME[-version]-macOS.pkg) when there is one.
A link without such a file is left as it is.

    python3 tools/link_assets.py _site/index.html releases.json
"""
import json, re, sys

page, rel_file = sys.argv[1], sys.argv[2]
html = open(page, encoding="utf-8").read()
repos = {k.lower(): v for k, v in json.load(open(rel_file, encoding="utf-8")).get("repos", {}).items()}

LINK = re.compile(r'https://github\.com/([^/"]+)/([^/"]+)/releases/latest/download/([^"\s]+)')
SUFFIX = re.compile(r'^(.*)-((?:Windows|macOS|Linux)\.(?:zip|tar\.gz))$')
changed = 0


def better(m):
    global changed
    repo, name = m.group(2), m.group(3)
    rel = repos.get(repo.lower())
    if not rel:
        return m.group(0)
    assets = rel.get("assets", {})
    s = SUFFIX.match(name)
    if s and s.group(2).startswith("macOS."):
        # the Mac button: the installer (.pkg) when the release has one - no Terminal step for the user
        pkg = re.compile(r'^%s(?:-v?\d+(?:\.\d+)*)?-macOS\.pkg$' % re.escape(s.group(1)))
        for a, url in assets.items():
            if pkg.match(a):
                changed += 1
                return url
    if s:
        want = re.compile(r'^%s-v?\d+(?:\.\d+)*-%s$' % (re.escape(s.group(1)), re.escape(s.group(2))))
        for a, url in assets.items():
            if want.match(a):
                changed += 1
                return url
    if name in assets:
        return m.group(0)                      # (the same name: "latest" finds it)
    if s and not assets.get(name):
        # a new release whose files are still being built (a site build right in between): its release page
        # instead of a file that is not there yet - the next build points at the file again
        return "https://github.com/%s/%s/releases/latest" % (m.group(1), repo)
    return m.group(0)


html = LINK.sub(better, html)
open(page, "w", encoding="utf-8").write(html)
print(f"download links pointed at versioned files: {changed}")
