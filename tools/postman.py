#!/usr/bin/env python3
"""Postman: written posts and finished pull requests that wait for releases, so that no chat has to keep looking.

1. announcements/queue/NAME.md - a post that goes out once, as soon as the page shows the versions it waits for.
   Orders at the top (invisible comments, taken out before it is sent):
     <!-- wait: HYDRATE >3.8, DR34MLESS >3.6, D4WN 9.6 -->    '>' newer than this; without it: this one or newer
     <!-- area: vst -->                                       the channel: vst (when left out), mpc or fm1
   Below them the post as tools/discord_post.py wants it ('# Title', the text, a picture NAME.png beside it).
   {HYDRATE} in the text becomes the version that came out. Names are the repositories' names.
2. A pull request of this repository with the label 'after-release' and such a wait line in its description (a new
   manual, pictures, a queued post): merged as soon as those versions are out. Open it as a draft: auto merge takes
   every other pull request at once.

The versions are the ones the page has just published (releases.json), so everything tools/update_releases.py looks at
is true already: every platform's file is there and the card shows the new picture.

A brand-new plugin has no card yet, so the page cannot know its version: for a pull request that waits for one (it brings
the card) the plugin's own first release counts, once the files for Windows, Mac and Linux are all in it.

Never twice: a post leaves the queue (commit, push) before it is sent; when the push fails, nothing is sent. When the
sending fails, the run turns red and the post lies in announcements/, to be sent by hand (Actions -> "Discord post").
What waits longer than LATE hours goes into one issue ("Postman: ..."), which GitHub mails to the owner; it closes by itself.

  postman.py RELEASES.json [--dry]        (--dry: only say what would happen)
Needs GH_TOKEN (contents, pull requests, issues, actions: write) and the DISCORD_WEBHOOK_* secrets."""
import glob, json, os, re, subprocess, sys, time
from datetime import datetime

REPO = os.environ.get("GITHUB_REPOSITORY", "swtdr34mz-afk/swtdr34mz-afk.github.io")
QUEUE = os.path.join("announcements", "queue")
LABEL = "after-release"
TITLE = "Postman: something waits too long"
LATE = 12        # hours
MOST = 3         # posts in one run: a mistake must not flood the channel
AREAS = ("vst", "mpc", "fm1")
ORDER = re.compile(r"<!--\s*(wait|area)\s*:\s*(.*?)\s*-->[ \t]*\n?", re.I | re.S)


def number(tag):
    return tuple(int(x) for x in re.findall(r"\d+", tag or ""))


def orders(text):
    """the wait list [(name, newer than?, version)], the channel, and the text without the orders"""
    wait, area = [], "vst"
    for kind, value in ORDER.findall(text):
        if kind.lower() == "area":
            area = value.lower()
            continue
        for part in filter(None, (p.strip() for p in value.split(","))):
            m = re.fullmatch(r"([\w.-]+)\s*(>?)\s*v?(\d+(?:\.\d+)*)", part)
            if not m:
                raise ValueError(f"cannot read '{part}' (like this: HYDRATE >3.8)")
            wait.append((m[1], bool(m[2]), m[3]))
    if not wait:
        raise ValueError("has no line <!-- wait: NAME >1.2 -->")
    if area not in AREAS:
        raise ValueError(f"unknown channel '{area}'")
    return wait, area, ORDER.sub("", text).strip() + "\n"


def versions(repos):
    """{name: tag}; a renamed repository under its name of today too (the page knows F1VE as FAKE5, PIPAPO as PEEK)"""
    shown = {}
    for n, r in repos.items():
        if r.get("tag"):
            m = re.match(r"https://github\.com/[^/]+/([^/]+)/", r.get("url") or "")
            shown.setdefault(m[1] if m else n, r["tag"])
            shown[n] = r["tag"]
    return shown


def missing(wait, shown):
    """what is not out yet, in words; shown: {repo: tag}"""
    out = []
    for name, newer, version in wait:
        have = shown.get(name)
        if have is None:
            out.append(f"{name} is not on the page")
        elif number(have) < number(version) or (newer and number(have) == number(version)):
            out.append(f"{name} {'newer than ' if newer else ''}{version} (the page shows {have.lstrip('v')})")
    return out


def first_release(name):
    """the version of a plugin the page does not know yet, once its release has the files of all three systems; else None"""
    try:
        rel = gh(f"repos/{REPO.split('/')[0]}/{name}/releases/latest")
    except RuntimeError:
        return None          # (no release yet)
    files = " ".join(a["name"].lower() for a in (rel or {}).get("assets", []) if a.get("state", "uploaded") == "uploaded")
    return rel["tag_name"] if all(re.search(k, files) for k in ("windows", r"macos|-mac[-_.]", "linux")) else None


def fill(text, shown):
    """{NAME} -> its version; an unknown name is a mistake, better no post than a broken one"""
    def version(m):
        if m[1] not in shown:
            raise ValueError(f"{{{m[1]}}} in the text is no project on the page")
        return shown[m[1]].lstrip("v")
    return re.sub(r"\{([A-Z0-9][\w.-]*)\}", version, text)


def git(*a):
    r = subprocess.run(["git", *a], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"git {a[0]}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout.strip()


def gh(path, data=None, method=None):
    r = subprocess.run(["gh", "api", path] + (["-X", method] if method else []) + (["--input", "-"] if data is not None else []),
                       input=json.dumps(data) if data is not None else None, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{path}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def take(path, text):
    """the post out of the queue and into announcements/, pushed. Whoever pushes first has it: a second run finds the
    file gone and stops, so it is never sent twice"""
    name = os.path.basename(path)
    final = os.path.join("announcements", name)
    picture = os.path.splitext(path)[0] + ".png"
    for attempt in range(3):
        git("fetch", "-q", "origin", "main")
        git("reset", "-q", "--hard", "origin/main")
        if not os.path.exists(path):
            return None
        if os.path.exists(final):
            raise RuntimeError(f"{final} is there already: give the queued post another name")
        git("mv", path, final)
        if os.path.exists(picture):
            git("mv", picture, os.path.splitext(final)[0] + ".png")
        with open(final, "w", encoding="utf-8") as f:
            f.write(text)
        git("add", "announcements")
        git("commit", "-q", "-m", f"Postman: {name} goes out [skip ci]")
        try:
            git("push", "-q", "origin", "HEAD:main")
            return final
        except RuntimeError as e:
            print(f"  push, try {attempt + 1}: {e}")
            time.sleep(4 * (attempt + 1))
    git("reset", "-q", "--hard", "origin/main")   # (back into the queue: the next run tries again)
    raise RuntimeError(f"{name}: could not be pushed, so it was not sent")


def send(path, area):
    subprocess.run([sys.executable, "tools/discord_post.py", path, area], check=True)


def hours(stamp):
    return (time.time() - datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()) / 3600


def queued_since(path):
    try:
        got = gh(f"repos/{REPO}/commits?path={path}&per_page=100")
        return hours(got[-1]["commit"]["committer"]["date"]) if got else 0
    except (RuntimeError, KeyError, ValueError):
        return 0


def merge_here(head, message):
    """GitHub says the branch does not fit. If that is only about card pictures (img/NAME.jpg), which the release makes
    anew by itself while the pull request waits, main has the right ones: merged here with those. Anything else is a
    person's to decide."""
    if git("rev-parse", "--is-shallow-repository") == "true":
        git("fetch", "-q", "--unshallow", "origin")
    git("fetch", "-q", "origin", "main", f"+refs/heads/{head}:refs/remotes/origin/{head}")
    git("reset", "-q", "--hard", "origin/main")
    try:
        try:
            git("merge", "-q", "--no-ff", "-m", message, f"origin/{head}")
        except RuntimeError:
            both = git("diff", "--name-only", "--diff-filter=U").splitlines()
            if not both or not all(re.fullmatch(r"img/[^/]+\.(jpg|png|webp)", x) for x in both):
                raise RuntimeError("both sides changed " + (", ".join(both[:4]) or "something"))
            git("checkout", "--ours", "--", *both)
            git("add", "--", *both)
            git("commit", "-q", "-m", message)
        git("push", "-q", "origin", "HEAD:main")
    except RuntimeError:
        git("reset", "-q", "--hard", "origin/main")
        raise


def pull_requests(shown, dry):
    late = []
    for p in gh(f"repos/{REPO}/pulls?state=open&per_page=100") or []:
        if LABEL not in [l["name"] for l in p["labels"]] or (p["head"]["repo"] or {}).get("full_name") != REPO:
            continue
        what = f"#{p['number']} {p['title']}"
        try:
            wait = orders(p["body"] or "")[0]
            new = {n: first_release(n) for n, _, _ in wait if n not in shown}
            gap = missing(wait, {**shown, **{n: v for n, v in new.items() if v}})
        except ValueError as e:
            gap = [str(e)]
        if gap:
            print(f"{what}: waits for {'; '.join(gap)}")
            if hours(p["created_at"]) > LATE:
                late.append(f"[{what}]({p['html_url']}): {'; '.join(gap)}")
            continue
        print(f"{what}: everything is out, merging")
        if dry:
            continue
        try:
            # (the branch itself: a draft cannot be merged as a pull request; GitHub marks it merged all the same)
            try:
                gh(f"repos/{REPO}/merges", {"base": "main", "head": p["head"]["ref"], "commit_message": f"Merge {what} (postman)"}, "POST")
            except RuntimeError as e:
                if "409" not in str(e):
                    raise
                merge_here(p["head"]["ref"], f"Merge {what} (postman)")
            gh(f"repos/{REPO}/actions/workflows/pages.yml/dispatches", {"ref": "main"}, "POST")
        except RuntimeError as e:
            late.append(f"[{what}]({p['html_url']}): everything is out, but it does not merge ({e})")
    return late


def posts(shown, dry):
    late, sent, red = [], 0, False
    for path in sorted(glob.glob(os.path.join(QUEUE, "*.md"))):
        name = os.path.basename(path)
        try:
            wait, area, text = orders(open(path, encoding="utf-8").read())
            gap = missing(wait, shown)
            if gap:
                print(f"{name}: waits for {'; '.join(gap)}")
                if queued_since(path) > LATE:
                    late.append(f"`{name}`: {'; '.join(gap)}")
                continue
            text = fill(text, shown)
        except ValueError as e:
            print(f"::warning::{name}: {e}")
            late.append(f"`{name}`: {e}")
            continue
        if sent == MOST:
            print(f"{name}: ready, goes out with the next run")
            continue
        if dry:
            print(f"{name}: would go out to {area}:\n{text}")
            sent += 1
            continue
        try:
            final = take(path, text)
            if final:
                sent += 1
                send(final, area)
                print(f"{name}: sent to {area}")
        except (RuntimeError, subprocess.CalledProcessError) as e:
            print(f"::error::{name}: {e}")
            late.append(f"`{name}`: {e}")
            red = True
    return late, red


def report(late):
    mine = [i for i in gh(f"repos/{REPO}/issues?state=open&creator=app%2Fgithub-actions&per_page=100") or [] if i["title"] == TITLE]
    if late:
        body = "\n".join(f"- {x}" for x in late) + "\n\nFrom `tools/postman.py`; this closes by itself when nothing waits too long."
        if not mine:
            gh(f"repos/{REPO}/issues", {"title": TITLE, "body": body})
        elif mine[0]["body"].strip().replace("\r", "") != body:
            gh(f"repos/{REPO}/issues/{mine[0]['number']}", {"body": body}, "PATCH")
    elif mine:
        gh(f"repos/{REPO}/issues/{mine[0]['number']}", {"state": "closed"}, "PATCH")


def main():
    dry = "--dry" in sys.argv
    shown = versions(json.load(open(sys.argv[1], encoding="utf-8"))["repos"])
    if len(shown) < 50:   # (a list made while GitHub did not answer)
        sys.exit(f"only {len(shown)} projects in the list: nothing is decided on that")
    late = pull_requests(shown, dry)
    more, red = posts(shown, dry)
    if not dry:
        report(late + more)
    if red:
        sys.exit(1)


if __name__ == "__main__":
    main()
