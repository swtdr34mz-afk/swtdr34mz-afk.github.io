#!/usr/bin/env python3
"""A post is "fixed" only when the release with the fix is out for everyone (N8oR's D4WN post was told too early,
24 Dec 2026). No network: python3 tools/bugbot_test.py"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bugbot as b

bad = 0


def ok(c, name):
    global bad
    print("ok  " if c else "FAIL", name)
    bad += not c


def run(issue="open", reason="completed", pr=True, page_tag="v8.8", has=("v8.9",), last="hello", runs=1, down=False):
    """one post, one issue; the fix is in the tags of `has`, the page shows page_tag"""
    log = []

    def call(url, method="GET", body=None, headers=None):
        if "releases.json" in url:
            if down:
                raise RuntimeError("no answer")
            return {"repos": {"D4WN": {"tag": page_tag, "url": f"https://github.com/swtdr34mz-afk/D4WN/releases/tag/{page_tag}"}}}
        if "/compare/" in url:
            return {"status": "ahead" if url.split("...")[1] in has else "behind"}
        if url.endswith("/pulls/89"):
            return {"merge_commit_sha": "abc"}
        raise AssertionError(url)

    state = {"state": issue, "state_reason": reason if issue == "closed" else None}

    def gh(path, method="GET", body=None):
        if "timeline" in path:
            return [{"event": "cross-referenced", "source": {"issue": {"body": f"Fixes {b.REPO}#342", "pull_request": {
                "merged_at": "2026-12-24", "url": "https://api.github.com/repos/swtdr34mz-afk/D4WN/pulls/89"}}}}] if pr else []
        if method == "PATCH":
            state.update(body); log.append("issue " + body["state"])
        return dict(state)

    def dc(path, method="GET", body=None):
        if "/messages?" in path:
            return [{"author": {"id": "me"}, "content": last}]
        if method == "POST":
            log.append("say " + body["content"])
        elif method == "PATCH" and "archived" in body:
            log.append("closed")
        return {"id": "1", "applied_tags": []}

    b.call, b.gh, b.dc, b.save = call, gh, dc, lambda st: None
    b.set_tag = lambda t, f, name: log.append("tag " + name)
    st = {"posts": {"1": {"channel": "1", "issue": 342, "user": None}}}
    for _ in range(runs):
        b.fixes(st, {}, "me")
    return log, st["posts"]["1"]


done = ["issue closed", "say Fixed \u2713 in D4WN 8.9, it's out now.", "tag fixed", "closed"]
log, p = run(runs=3)
ok(log == ["tag in progress"] and not p.get("fixed"), "merged, the release still being built: in progress, said nothing, tagged once")
log, p = run(page_tag="v8.9")
ok(log == done and p["fixed"], "the release is out: told, fixed, closed")
log, p = run(page_tag="v9.0", has=("v8.9", "v9.0"))
ok("say Fixed \u2713 in D4WN 9.0, it's out now." in log, "it came with a later release: that one is named")
log, p = run(issue="closed")
ok(log == ["tag in progress"] and not p.get("fixed"), "the issue closed too early, the fix not out: still waits")
log, p = run(issue="closed", pr=False)
ok(log == ["say Fixed \u2713", "tag fixed", "closed"], "closed by hand without a PR: counts as out")
log, p = run(page_tag="v8.9", last="8.9 is out. Enjoy.")
ok(log == ["issue closed", "tag fixed", "closed"], "already told by an answer: not told twice")
log, p = run(issue="closed", reason="not_planned")
ok(log == [] and p["fixed"], "not planned: nothing said")
log, p = run(pr=False)
ok(log == [] and not p.get("fixed"), "no fix yet: left alone")
log, p = run(down=True, page_tag="v8.9")
ok(not p.get("fixed") and "say" not in " ".join(log), "the page does not answer: waits")


def late(msgs, fixed=True, active=True):
    """what a run prints about a fixed post somebody wrote in again (the newest message first, as Discord gives them)"""
    import contextlib, io
    b.dc = lambda path, method="GET", body=None: ({"threads": [{"id": "1", "parent_id": "f"}] if active else []}
                                                  if "threads/active" in path else msgs)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        b.late_replies({"posts": {"1": {"channel": "1", "issue": 415, "fixed": fixed}}}, {"id": "f"}, "me")
    return out.getvalue()


mine, his = {"id": "1", "author": {"id": "me"}, "content": "1.8 is out"}, {"id": "2", "author": {"id": "u", "username": "u"}, "content": "it stutters"}
ok("LATE REPLY #415" in late([his, mine]) and "it stutters" in late([his, mine]), "written again after the fix: shown")
ok(late([dict(mine, id="3"), his]) == "" and late([his, mine], active=False) == "" and late([his, mine], fixed=False) == "",
   "answered, closed or still open: not shown")
print("all good" if not bad else f"{bad} FAILED")
sys.exit(bool(bad))
