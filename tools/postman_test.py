#!/usr/bin/env python3
"""Tests of tools/postman.py: python3 tools/postman_test.py (needs git; sends nothing, asks GitHub nothing)."""
import os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import postman as p

SHOWN = {"HYDRATE": "v3.9", "D4WN": "v9.6", "GALA_SH-1T": "v2.5", "HD-0815": "v1.10"}
POST = "<!-- wait: HYDRATE >3.8, D4WN 9.6 -->\n<!-- area: vst -->\n# Smooth\n\nDURST {HYDRATE}, D4WN {D4WN}\n"


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True).stdout


def fails(f, *a):
    try:
        f(*a)
    except ValueError:
        return True
    return False


# the page's list: a renamed repository answers to both names
U = "https://github.com/swtdr34mz-afk/%s/releases/tag/%s"
assert p.versions({"FAKE5": {"tag": "v3.4", "url": U % ("F1VE", "v3.4")}, "OASE": {"tag": "v2.1"}, "NEW": {}}) == {"FAKE5": "v3.4", "F1VE": "v3.4", "OASE": "v2.1"}
# reading the orders
wait, area, text = p.orders(POST)
assert wait == [("HYDRATE", True, "3.8"), ("D4WN", False, "9.6")] and area == "vst"
assert text == "# Smooth\n\nDURST {HYDRATE}, D4WN {D4WN}\n"
assert p.orders("<!-- wait: GALA_SH-1T >2.4,\n HD-0815 >1.9 -->\n# T")[0][1] == ("HD-0815", True, "1.9")
assert fails(p.orders, "# no orders")
assert fails(p.orders, "<!-- wait: HYDRATE bald -->")
assert fails(p.orders, "<!-- wait: HYDRATE >3.8 -->\n<!-- area: general -->\n# T")

# is it out?
assert p.missing(wait, SHOWN) == []
assert p.missing([("HYDRATE", True, "3.9")], SHOWN)           # the same version is not newer
assert not p.missing([("HYDRATE", False, "3.9")], SHOWN)
assert not p.missing([("HD-0815", True, "1.9")], SHOWN)       # 1.10 comes after 1.9
assert p.missing([("NOBODY", True, "1.0")], SHOWN) == ["NOBODY is not on the page"]

# a plugin without a card: its first release counts when the files of all three systems are in it
def release(*files):
    return lambda path, data=None, method=None: {"tag_name": "v1.0", "assets": [{"name": f, "state": "uploaded"} for f in files]}
def none_yet(path, data=None, method=None):
    raise RuntimeError("404")
keep = p.gh
for answer, want in ((release("X-1.0-Windows.zip", "X-1.0-macOS.pkg", "X-1.0-Linux.tar.gz"), "v1.0"), (release(), None),
                     (release("X-1.0-Windows.zip", "X-1.0-Linux.tar.gz"), None), (none_yet, None)):
    p.gh = answer
    assert p.first_release("X") == want, want
p.gh = keep

# the versions in the text
assert p.fill(text, SHOWN) == "# Smooth\n\nDURST 3.9, D4WN 9.6\n"
assert fails(p.fill, "{HYDRAT}", SHOWN)

# pull requests: merged when everything is out, left alone without the label, from a fork, or too early
def pr(n, body, label=p.LABEL, repo=p.REPO, made="2020-01-01T00:00:00Z"):
    return {"number": n, "title": f"T{n}", "body": body, "labels": [{"name": label}], "created_at": made, "html_url": "u",
            "draft": True, "head": {"ref": f"b{n}", "repo": {"full_name": repo}}}
calls = []
def fake(path, data=None, method=None):
    calls.append((path.split(p.REPO)[1], data))
    if path.endswith("/merges") and data["head"] == "b7":
        raise RuntimeError("409 Merge conflict")
    ok, no = "<!-- wait: D4WN 9.6 -->", "<!-- wait: D4WN 9.7 -->"
    return [pr(1, ok), pr(2, no), pr(3, ok, label="x"), pr(4, ok, repo="stranger/x"), pr(5, "no line"), pr(6, None), pr(7, ok)] if "pulls?" in path else None
real_gh, p.gh = p.gh, fake
late = p.pull_requests(SHOWN, False)
assert [d["head"] for c, d in calls if c == "/merges"] == ["b1", "b7"], calls
assert sum("pages.yml/dispatches" in c for c, _ in calls) == 1
assert len(late) == 4 and "9.7" in late[0] and "does not merge" in late[3], late
calls.clear(); p.pull_requests(SHOWN, True)
assert len(calls) == 1, "a dry run changed something"
p.gh = real_gh

# the queue, with a real repository: goes out once, waits when it must, is not sent when it cannot be pushed
top = tempfile.mkdtemp()
home = os.getcwd()
try:
    bare, a, b = (os.path.join(top, x) for x in ("bare.git", "a", "b"))
    sh("git", "init", "-q", "--bare", "-b", "main", bare)
    sh("git", "clone", "-q", bare, a)
    for k, v in (("user.name", "t"), ("user.email", "t@t")):
        sh("git", "config", k, v, cwd=a)
    os.makedirs(os.path.join(a, p.QUEUE))
    open(os.path.join(a, p.QUEUE, "ready.md"), "w").write(POST)
    open(os.path.join(a, p.QUEUE, "ready.png"), "wb").write(b"png")
    open(os.path.join(a, p.QUEUE, "later.md"), "w").write(POST.replace("9.6", "9.7"))
    open(os.path.join(a, p.QUEUE, "typo.md"), "w").write(POST.replace("{D4WN}", "{DAWN}"))
    sh("git", "add", ".", cwd=a); sh("git", "commit", "-qm", "queue", cwd=a); sh("git", "push", "-q", "origin", "HEAD:main", cwd=a)
    sh("git", "clone", "-q", bare, b)            # a second run that started at the same time
    for k, v in (("user.name", "t"), ("user.email", "t@t")):
        sh("git", "config", k, v, cwd=b)
    out = []
    p.send = lambda path, area: out.append((path, area, open(path).read()))
    p.queued_since = lambda path: 13
    os.chdir(a)
    late, red = p.posts(SHOWN, False)
    assert out == [("announcements/ready.md", "vst", "# Smooth\n\nDURST 3.9, D4WN 9.6\n")], out
    assert not red and len(late) == 2 and "later.md" in late[0] and "typo.md" in late[1], late
    assert os.path.exists("announcements/ready.png") and not os.path.exists(p.QUEUE + "/ready.md")
    os.chdir(b)                                  # it still has the old queue on disk: finds the post gone, sends nothing
    p.posts(SHOWN, False)
    assert len(out) == 1, "sent twice"

    os.chdir(a)
    open(os.path.join(p.QUEUE, "second.md"), "w").write(POST)
    p.git("add", "."); p.git("commit", "-qm", "second"); p.git("push", "-q", "origin", "HEAD:main")
    real, p.time.sleep = p.git, lambda s: None
    def no_push(*x):
        if x[0] == "push":
            raise RuntimeError("git push: refused")
        return real(*x)
    p.git = no_push
    late, red = p.posts(SHOWN, False)
    assert red and len(out) == 1, "sent although it could not be pushed"
    p.git = real
    late, red = p.posts(SHOWN, False)            # the next run does it
    assert not red and len(out) == 2 and out[1][0] == "announcements/second.md"

    # a manual waited, the release made the card picture anew in the meantime: main's picture, the branch's manual
    def put(path, text):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True); open(path, "w").write(text); p.git("add", path)
    put("img/x.jpg", "old"); put("manual.html", "old"); p.git("commit", "-qm", "base"); p.git("push", "-q", "origin", "HEAD:main")
    for name, page in (("wait", "manual.html"), ("clash", "other.html")):
        p.git("checkout", "-q", "-b", name); put("img/x.jpg", "mine"); put(page, "new"); p.git("commit", "-qm", name); p.git("push", "-q", "origin", name)
        p.git("reset", "-q", "--hard", "origin/main"); p.git("checkout", "-q", "-")
    p.git("checkout", "-q", "main"); put("img/x.jpg", "release"); p.git("commit", "-qm", "card"); p.git("push", "-q", "origin", "HEAD:main")
    p.merge_here("wait", "Merge #1 (postman)")
    assert sh("git", "--git-dir", bare, "show", "main:img/x.jpg") == "release" and sh("git", "--git-dir", bare, "show", "main:manual.html") == "new"
    put("other.html", "theirs"); p.git("commit", "-qm", "page"); p.git("push", "-q", "origin", "HEAD:main")
    try:
        p.merge_here("clash", "Merge #2 (postman)"); assert False, "a real clash was merged"
    except RuntimeError as e:
        assert "other.html" in str(e), e
    assert sh("git", "--git-dir", bare, "show", "main:other.html") == "theirs" and not p.git("status", "--porcelain")
finally:
    os.chdir(home)
    shutil.rmtree(top, ignore_errors=True)
print("postman: all fine")
