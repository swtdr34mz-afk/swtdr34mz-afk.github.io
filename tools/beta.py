#!/usr/bin/env python3
"""Beta builds for the supporters, for every plugin from one place (this repository holds the webhook).

A pull request in a plugin repository with the label 'beta' (and 'hold', so it does not merge yet): as soon as its
build is green with the Mac, its downloads go to Discord #beta-builds, named NAME-<version>-beta<n>-<OS> (n counts up
per pull request, one post per new commit). Nothing is released, nothing goes on the website.
State: beta-posted.txt on the branch 'beta-state' (repo#pr@sha per line). Needs DISCORD_WEBHOOK_BETA.
"""
import json, os, re, subprocess, sys, tempfile, time, glob, shutil

OWNER = "swtdr34mz-afk"
HOOK = os.environ.get("HOOK", "")
STATE = sys.argv[1]
EXTRA = os.environ.get("EXTRA", "").split()
LIMIT = 10_000_000          # Discord: 10 MB a file


def gh(*a):
    r = subprocess.run(["gh", "api", *a], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


SITE = "swtdr34mz-afk.github.io"   # big betas are kept as pre-releases here (the workflow's own token may write it)
KEEP = 3                           # (per plugin: the newest few, older ones removed)


def shelve(repo, label, paths):
    """Files too big for Discord: a pre-release 'beta-<label>' in this repository, its files public. -> {name: url}"""
    tag = f"beta-{label}"
    rel = gh(f"repos/{OWNER}/{SITE}/releases/tags/{tag}") or gh(
        f"repos/{OWNER}/{SITE}/releases", "-f", f"tag_name={tag}", "-f", "target_commitish=main", "-f", f"name={label}",
        "-F", "prerelease=true", "-f", "body=Beta build for supporters (Discord #beta-builds). Not a release.")
    if not rel:
        return {}
    urls = {}
    tok = os.environ.get("GH_TOKEN", "")
    for p in paths:
        n = os.path.basename(p)
        r = subprocess.run(["curl", "-sf", "-X", "POST", "-H", f"Authorization: Bearer {tok}", "-H", "Content-Type: application/octet-stream",
                            "--data-binary", f"@{p}", f"https://uploads.github.com/repos/{OWNER}/{SITE}/releases/{rel['id']}/assets?name={n}"],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            urls[n] = json.loads(r.stdout).get("browser_download_url", "")
    # the older betas of this plugin go
    mine = [x for x in (gh(f"repos/{OWNER}/{SITE}/releases?per_page=100") or []) if x["tag_name"].startswith(f"beta-{repo}-")]
    for old in sorted(mine, key=lambda x: x["created_at"], reverse=True)[KEEP:]:
        gh("-X", "DELETE", f"repos/{OWNER}/{SITE}/releases/{old['id']}")
        gh("-X", "DELETE", f"repos/{OWNER}/{SITE}/git/refs/tags/{old['tag_name']}")
    return urls


def post(content=None, path=None):
    cmd = ["curl", "-sf", "-X", "POST"]
    if path:
        cmd += ["-F", f"file=@{path}", "-F", 'payload_json={"username":"SWTD BETA"}']
    else:
        cmd += ["-H", "Content-Type: application/json", "--data", json.dumps({"username": "SWTD BETA", "content": content})]
    return subprocess.run(cmd + [HOOK], capture_output=True).returncode == 0


repos = sorted(set(re.findall(r'data-repo="([^"]+)"', open("index.html", encoding="utf-8").read())) | set(EXTRA) | {"COLLAPSE-VST", "FR4NKY"})
NO_MAC = time.gmtime() < time.strptime("2026-12-08", "%Y-%m-%d")   # no Mac builds until 2027: a green Windows build is enough
done = set(open(STATE).read().split()) if os.path.exists(STATE) else set()
new = []
for repo in repos:
    for pr in gh(f"repos/{OWNER}/{repo}/pulls?state=open&per_page=50") or []:
        if "beta" not in [l["name"] for l in pr.get("labels", [])]:
            continue
        sha, num = pr["head"]["sha"], pr["number"]
        key = f"{repo}#{num}@{sha}"
        if key in done:
            continue
        runs = (gh(f"repos/{OWNER}/{repo}/actions/runs?head_sha={sha}&per_page=30") or {}).get("workflow_runs", [])
        run = None
        for r in runs:
            if r["name"] != "build" or r["conclusion"] != "success":
                continue
            jobs = (gh(f"repos/{OWNER}/{repo}/actions/runs/{r['id']}/jobs?per_page=50") or {}).get("jobs", [])
            if any(("macOS" in j["name"] or (NO_MAC and "Windows" in j["name"])) and j["conclusion"] == "success" for j in jobs):
                run = r
                break
        if not run:
            print(f"{key}: no green build yet" + ("" if NO_MAC else " with the Mac"))
            continue
        if not HOOK:
            print("::warning::secret DISCORD_WEBHOOK_BETA missing - nothing posted")
            sys.exit(0)
        n = sum(1 for k in done | set(new) if k.startswith(f"{repo}#{num}@")) + 1
        d = tempfile.mkdtemp()
        subprocess.run(["gh", "run", "download", str(run["id"]), "-R", f"{OWNER}/{repo}", "-D", d,
                        "-p", "*-Windows", "-p", "*-Windows-Standalone", "-p", "*-macOS", "-p", "*-Linux"], check=False)
        out = tempfile.mkdtemp()
        for f in glob.glob(f"{d}/*/*"):
            b = os.path.basename(f)
            shutil.copy(f, os.path.join(out, re.sub(r"-(\d+\.\d+\.\d+)-", rf"-\1-beta{n}-", b, count=1)))
        files = sorted(os.listdir(out))
        if not files:
            print(f"{key}: no downloads in run {run['id']}")
            continue
        if any(f.endswith("-macOS.pkg") for f in files):       # the Mac: the installer is enough
            for f in files:
                if f.endswith("-macOS.zip"):
                    os.remove(os.path.join(out, f))
        for f in glob.glob(f"{out}/*-Linux.tar.gz"):           # Linux too big: without the Standalone
            if os.path.getsize(f) > LIMIT:
                t = tempfile.mkdtemp()
                subprocess.run(["tar", "xzf", f, "-C", t])
                for top in os.listdir(t):
                    for x in os.listdir(os.path.join(t, top)):
                        p = os.path.join(t, top, x)
                        if os.path.isfile(p) and not x.endswith(".md"):
                            os.remove(p)
                subprocess.run(["tar", "czf", f, "-C", t, *os.listdir(t)])
        files = sorted(os.listdir(out))
        m = re.search(r"-(\d+\.\d+\.\d+-beta\d+)-", files[0])
        name = files[0][:m.start()] if m else repo
        own = re.search(r"<!-- beta -->(.*?)<!-- /beta -->", pr.get("body") or "", re.S)   # the PR's own post text, if it has one
        if own:
            msg = f"**{name} {m.group(1) if m else 'beta'}**\n" + own.group(1).strip()
        else:
            msg = f"**{name} {m.group(1) if m else 'beta'}** - beta for supporters, not public yet.\n{pr['title']}\n" + \
                  ("Bugs and feedback right here, please." if NO_MAC else "Mac: the .pkg installs it. Bugs and feedback right here, please.")
        big = [f for f in files if os.path.getsize(os.path.join(out, f)) > LIMIT]
        if big:
            urls = shelve(repo, f"{repo}-{m.group(1) if m else sha[:7]}", [os.path.join(out, f) for f in big])
            for f in big:
                osn = re.search(r"-(Windows|macOS|Linux)", f)
                msg += f"\n{osn.group(1) if osn else f}: " + (urls.get(f) or f"{f} (too big for Discord, ask here)")
        if not post(content=msg):
            print(f"::warning::{key}: the post failed")
            continue
        for f in files:
            if f in big:
                continue
            time.sleep(2)
            if not post(path=os.path.join(out, f)):
                print(f"::warning::{f} not posted")
        new.append(key)
        print(f"{key}: posted as beta{n}")

if new:
    with open(STATE, "a") as fh:
        fh.write("".join(k + "\n" for k in new))
print(f"{len(new)} posted")
