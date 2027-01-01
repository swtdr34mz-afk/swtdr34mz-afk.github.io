#!/usr/bin/env python3
"""Rules quiz: new members only see #rules until they pass a short quiz about the rules.

The quiz itself (buttons) runs in the Cloudflare worker quiz/worker.js (answers within Discord's 3 seconds, no PC).
This script does the one-off Discord side, run by .github/workflows/rules-quiz.yml:

  dump    write the rules channel, channels, roles and onboarding state to quiz/dump.json (to write the questions)
  setup   role "Member", the quiz post with its "Start quiz" button in #rules, the worker as the bot's interactions URL
  post    only the text and buttons of the quiz post
  lock    every current member gets "Member"; @everyone then only sees #rules, "Member" adds "View channels" back
  unlock  undo lock (permissions back as they were, from quiz/state.json)

Secret: DISCORD_BOT_TOKEN = the "swtd presets" bot (it has Manage Roles). Env: QUIZ_URL (the worker's URL, for setup).
"""
import json, os, sys, time, urllib.error, urllib.request

GUILD = "1575084208001523804"
STATE = "quiz/state.json"
DUMP = "quiz/dump.json"
TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
VIEW = 1 << 10
HISTORY = 1 << 16
SEND = 1 << 11
ROLE_NAME = "Member"
YOUTUBE = "https://www.youtube.com/channel/UCvzvEEuIgHR-UFKhFqP-S0g/videos"      # newest video first


def dc(path, method="GET", body=None, reason=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Authorization": "Bot " + TOKEN, "Content-Type": "application/json",
         "User-Agent": "swtdr34mz-quiz (github actions, 1.0)"}
    if reason:
        h["X-Audit-Log-Reason"] = reason
    for attempt in range(8):
        req = urllib.request.Request("https://discord.com/api/v10" + path, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            if e.code == 429 or (e.code >= 500 and attempt < 7):
                wait = 5.0
                try:
                    wait = float(json.load(e).get("retry_after", 5))
                except Exception:
                    pass
                time.sleep(min(wait, 60) + 0.3)
                continue
            raise RuntimeError(f"{method} {path}: {e.code} {e.read()[:400]!r}")
    raise RuntimeError(f"{method} {path}: gave up")


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def rules_channel(channels):
    for c in channels:
        if c["type"] in (0, 5) and "rules" in c["name"].lower():
            return c
    raise SystemExit("no channel with 'rules' in its name")


def dump():
    chans = dc(f"/guilds/{GUILD}/channels")
    rc = rules_channel(chans)
    msgs = dc(f"/channels/{rc['id']}/messages?limit=30")
    out = {
        "rules_channel": {"id": rc["id"], "name": rc["name"]},
        "rules_messages": [{"id": m["id"], "author": m["author"]["id"], "bot": m["author"].get("bot", False),
                            "content": m.get("content", ""), "files": len(m.get("attachments", [])),
                            "embeds": [{"title": e.get("title"), "description": e.get("description"),
                                        "fields": e.get("fields")} for e in m.get("embeds", [])]}
                           for m in reversed(msgs)],
        "channels": [{"id": c["id"], "name": c["name"], "type": c["type"], "parent": c.get("parent_id"),
                      "overwrites": c.get("permission_overwrites", [])} for c in chans],
        "roles": [{"id": r["id"], "name": r["name"], "permissions": r["permissions"], "position": r["position"]}
                  for r in dc(f"/guilds/{GUILD}/roles")],
    }
    try:
        ob = dc(f"/guilds/{GUILD}/onboarding")
        out["onboarding"] = {"enabled": ob.get("enabled"), "mode": ob.get("mode"),
                             "default_channel_ids": ob.get("default_channel_ids")}
    except RuntimeError as e:
        out["onboarding"] = str(e)
    me = dc("/applications/@me")
    out["app"] = {"id": me["id"], "name": me["name"], "flags": me.get("flags"),
                  "interactions_endpoint_url": me.get("interactions_endpoint_url")}
    save(DUMP, out)
    print("dump written:", DUMP)


def setup():
    st = load(STATE, {})
    chans = dc(f"/guilds/{GUILD}/channels")
    rc = rules_channel(chans)
    roles = dc(f"/guilds/{GUILD}/roles")
    role = next((r for r in roles if r["name"] == ROLE_NAME), None)
    if not role:
        role = dc(f"/guilds/{GUILD}/roles", "POST", {"name": ROLE_NAME, "permissions": "0", "hoist": False,
                                                     "mentionable": False}, "rules quiz")
        print("role created:", role["id"])
    st["role_id"] = role["id"]
    st["rules_channel"] = rc["id"]

    me = dc("/applications/@me")
    st["public_key"] = me["verify_key"]
    patch = {}
    if not (me.get("flags", 0) & ((1 << 14) | (1 << 15))):       # server members intent (limited) for the member list
        patch["flags"] = me.get("flags", 0) | (1 << 15)
    url = os.environ.get("QUIZ_URL", "").strip()
    if url and me.get("interactions_endpoint_url") != url:
        patch["interactions_endpoint_url"] = url
    if patch:
        for attempt in range(6):          # a freshly deployed worker can take a moment to answer
            try:
                dc("/applications/@me", "PATCH", patch)
                break
            except RuntimeError as e:
                if "INTERACTIONS_ENDPOINT" not in str(e) or attempt == 5:
                    raise
                time.sleep(20)
        print("app updated:", list(patch))

    save(STATE, st)
    # the bot may write in #rules (plain text: it has no "Embed links")
    own = next((r for r in roles if (r.get("tags") or {}).get("bot_id") == me["id"]), None)
    if own:
        dc(f"/channels/{rc['id']}/permissions/{own['id']}", "PUT",
           {"type": 0, "allow": str(VIEW | SEND | HISTORY), "deny": "0"}, "rules quiz")
    post()


def post():
    st = load(STATE, {})
    chan = st["rules_channel"]
    n = len(load("quiz/questions.json", []))
    body = {"content": (f"**Want in? Pass the quiz.**\nRead the rules above, then press **Start quiz**. {n} quick questions. "
                        "One wrong answer and you start over.\n\n"
                        "**The one most people get wrong:** synth and feature requests do **not** go on this server. "
                        "They go **as a comment under my latest YouTube video**."),
            "components": [{"type": 1, "components": [
                {"type": 2, "style": 1, "label": "Start quiz", "custom_id": "quiz:start"},
                {"type": 2, "style": 5, "label": "Post a request on YouTube", "url": YOUTUBE}]}]}
    if st.get("post_id"):
        try:
            dc(f"/channels/{chan}/messages/{st['post_id']}", "PATCH", body)
            print("quiz post updated")
        except RuntimeError as e:
            if ": 404 " not in str(e):
                raise
            st.pop("post_id")
    if not st.get("post_id"):
        st["post_id"] = dc(f"/channels/{chan}/messages", "POST", body)["id"]
        print("quiz post:", st["post_id"])
    save(STATE, st)


def members():
    after = "0"
    while True:
        page = dc(f"/guilds/{GUILD}/members?limit=1000&after={after}")
        if not page:
            return
        yield from page
        after = page[-1]["user"]["id"]
        if len(page) < 1000:
            return


def lock():
    st = load(STATE, {})
    rid, rcid = st["role_id"], st["rules_channel"]
    n = 0
    for m in members():
        if rid not in m["roles"]:
            dc(f"/guilds/{GUILD}/members/{m['user']['id']}/roles/{rid}", "PUT", reason="rules quiz: existing member")
            n += 1
    print("Member given to", n, "existing members")

    roles = {r["id"]: r for r in dc(f"/guilds/{GUILD}/roles")}
    every = int(roles[GUILD]["permissions"])
    if "everyone_perms" not in st:
        st["everyone_perms"] = str(every)
        st["member_perms"] = roles[rid]["permissions"]
        st["overwrites"] = {}
        save(STATE, st)
    orig = int(st["everyone_perms"])
    # Member only adds "View channels"; everything else still comes from @everyone (a bot cannot hand out
    # permissions it does not have itself)
    dc(f"/guilds/{GUILD}/roles/{rid}", "PATCH", {"permissions": str(VIEW)}, "rules quiz")
    dc(f"/guilds/{GUILD}/roles/{GUILD}", "PATCH", {"permissions": str(orig & ~VIEW)}, "rules quiz")

    for c in dc(f"/guilds/{GUILD}/channels"):
        ows = {o["id"]: o for o in c.get("permission_overwrites", [])}
        ev = ows.get(GUILD)
        if c["id"] == rcid:
            allow = int(ev["allow"]) if ev else 0
            deny = int(ev["deny"]) if ev else 0
            st["overwrites"].setdefault(c["id"], ev)
            dc(f"/channels/{c['id']}/permissions/{GUILD}", "PUT",
               {"type": 0, "allow": str(allow | VIEW | HISTORY), "deny": str((deny & ~(VIEW | HISTORY)) | SEND)},
               "rules quiz")
            continue
        if ev and int(ev["allow"]) & VIEW:
            st["overwrites"].setdefault(c["id"], ev)
            dc(f"/channels/{c['id']}/permissions/{GUILD}", "PUT",
               {"type": 0, "allow": str(int(ev["allow"]) & ~VIEW), "deny": ev["deny"]}, "rules quiz")
            mo = ows.get(rid)
            if not mo:
                dc(f"/channels/{c['id']}/permissions/{rid}", "PUT",
                   {"type": 0, "allow": str(VIEW), "deny": "0"}, "rules quiz")
            print("moved view to Member:", c["name"])
        save(STATE, st)
    st["locked"] = True
    save(STATE, st)
    print("locked")


def unlock():
    st = load(STATE, {})
    rid = st["role_id"]
    dc(f"/guilds/{GUILD}/roles/{GUILD}", "PATCH", {"permissions": st["everyone_perms"]}, "rules quiz undo")
    dc(f"/guilds/{GUILD}/roles/{rid}", "PATCH", {"permissions": st["member_perms"]}, "rules quiz undo")
    for cid, ev in st.get("overwrites", {}).items():
        if ev:
            dc(f"/channels/{cid}/permissions/{GUILD}", "PUT",
               {"type": 0, "allow": ev["allow"], "deny": ev["deny"]}, "rules quiz undo")
        else:
            dc(f"/channels/{cid}/permissions/{GUILD}", "DELETE", reason="rules quiz undo")
    st["locked"] = False
    save(STATE, st)
    print("unlocked")


if __name__ == "__main__":
    try:
        {"dump": dump, "setup": setup, "post": post, "lock": lock, "unlock": unlock}[sys.argv[1] if len(sys.argv) > 1 else "dump"]()
    except Exception as e:
        print("::error::" + str(e).replace("\n", " ")[:900])
        raise
