#!/usr/bin/env python3
"""The picture of every instrument's post in the Discord forum #presets: there, and the one its card shows now.

A post used to give Discord only the picture's address; Discord looks once, seconds later, and a new plugin's picture was
often not on the site yet: the post stayed without one (NACHTEULE, PEQUOD, PUSTEKUCHEN, 27.12.2026). Now the picture is
sent along (announce.with_picture), and a post whose card has another picture since (a new GUI) gets that one.
presets/thread_pictures.json keeps which post has which picture; only posts our own webhook opened can be changed.

  python3 tools/preset_thread_pictures.py [list]      (list: only shows what each post has)
"""
import hashlib, json, os, sys, time, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from announce import cards, picture_file, with_picture

STATE = "presets/thread_pictures.json"


def load():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def save(st):
    json.dump(st, open(STATE, "w"), indent=1, sort_keys=True)


def digest(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def wanted(info):
    """repo -> (the post's name, the picture's file, its digest) for every synth and drum machine with a picture"""
    out = {}
    for repo, c in info.items():
        pic = picture_file((c["by"].get("vst") or {}).get("img") or "") if "vst" in c["areas"] else None
        if pic:
            out[repo] = (f"{c['name']} presets"[:100], pic, digest(pic))
    return out


def change(hook, thread, path):
    """the post's picture replaced; the size Discord shows it at, or None (the post's own message has the thread's id)"""
    body, kind = with_picture({"embeds": [{}]}, path)
    req = urllib.request.Request(f"{hook}/messages/{thread}?thread_id={thread}", data=body, method="PATCH",
                                 headers={"Content-Type": kind, "User-Agent": "swtdr34mz-site"})
    for _ in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                shown = ((json.loads(r.read()).get("embeds") or [{}])[0].get("image") or {})
                return f"{shown['width']}x{shown['height']}" if shown.get("width") else None
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(float(json.load(e).get("retry_after", 5)) + 0.5)
    raise RuntimeError("rate limited")


def main():
    from community_presets import api, threads
    only_list = "list" in sys.argv[1:]
    hook = os.environ.get("DISCORD_WEBHOOK_PRESETS", "")
    st, want = load(), wanted(cards())
    todo = {r: w for r, w in want.items() if only_list or st.get(r, {}).get("picture") != w[2]}
    if not todo:
        print("every post has its card's picture")
        return
    posts = {}
    for t in threads():
        posts.setdefault(t["name"].lower(), []).append(t)
    bad = 0
    for repo, (name, pic, sha) in sorted(todo.items()):
        mine = sorted(posts.get(name.lower(), []), key=lambda t: int(t["id"]))
        if not mine:
            print(f"no post: {name}")
            continue
        for t in mine:
            try:
                if only_list:
                    m = api(f"/channels/{t['id']}/messages/{t['id']}")
                    shown = ((m.get("embeds") or [{}])[0].get("image") or {})
                    print(f"{name}: " + (f"{shown['width']}x{shown['height']}" if shown.get("width") else "MISSING")
                          + ("" if m.get("webhook_id") else " (not ours)") + (" archived" if t["thread_metadata"]["archived"] else ""))
                    continue
                size = change(hook, t["id"], pic)
                print(f"{name}: {size or 'MISSING'}")
                bad += not size
                if size:
                    st[repo] = {"thread": t["id"], "picture": sha}
                    save(st)
            except urllib.error.HTTPError as e:
                print(f"{name}: {e} {e.read()[:200]!r}")
                bad += 1
            time.sleep(1)
    if bad:
        print(f"{bad} without a picture: tried again on the next run")


if __name__ == "__main__":
    main()
