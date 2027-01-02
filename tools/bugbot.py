#!/usr/bin/env python3
"""Bug bot: the Discord bug-report forum <-> GitHub issues of this repository, with no PC running.

Every run (GitHub Actions, every 15 minutes):
  1. each new post in the bug forum becomes an issue here (label "bug" + the plugin's name, found in the title or
     text), and the bot answers in the post that it is logged;
  2. new replies in a logged post are added to its issue as comments (extra info, screenshots);
  3. when a plugin PR with "Fixes swtdr34mz-afk/swtdr34mz-afk.github.io#12" is merged, the post waits as "in progress"
     until the release with that fix is out for everyone: every platform's file there, shown on the page (the same rule
     as the page, P0RT4L and the Discord news). Then the bot answers that it is fixed, tags the post "fixed" and closes
     it. An issue closed by hand with no such PR counts as out. Test: tools/bugbot_test.py

  python3 tools/bugbot.py              normal run
  python3 tools/bugbot.py setup        once: create the forum "bug-reports" with its tags (if missing)
  python3 tools/bugbot.py backfill     once: today's messages in the old text channels named *bug* become issues

Secrets: DISCORD_BOT_TOKEN (the bot), GITHUB_TOKEN (Actions). State: bugs/state.json (which post is which issue).
"""
import json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(__file__))

GUILD = "1575084208001523804"
FORUM_NAME = "bug-reports"
STATE = "bugs/state.json"
REPO = os.environ.get("GITHUB_REPOSITORY", "swtdr34mz-afk/swtdr34mz-afk.github.io")
DTOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
GTOKEN = os.environ.get("GITHUB_TOKEN", "")
TAGS = ["Windows", "macOS", "Linux", "MPC", "FM-1", "Logged", "Fixed"]
GUIDE = ("One bug = one post. Put the plugin's name in the title, e.g. \"OBERBÜRGERMEISTER: no sound after preset "
         "change\". Say your OS, DAW and the plugin version, and what you did right before it happened. Screenshots "
         "or a short clip help a lot. The bot logs every post and answers here when it's fixed.")
# people whose posts are not worked on: their threads are deleted on sight (username or display name, lower case)
BLOCKED = {x.strip().lower() for x in os.environ.get("BUGBOT_BLOCKED", "xtremesounds,hypr,hypr1888").split(",") if x.strip()}
MAX_NEW = int(os.environ.get("BUGBOT_MAX", "25"))   # (a lost state file must never flood the issues)

MSG_LOGGED = "Logged ✓ – thanks! I'm tracking this as #{n}. I'll reply here as soon as it's fixed."
MSG_FIXED = "Fixed ✓ in {what}, it's out now."
SITE = "https://swtdr34mz-afk.github.io/"


# ---------- HTTP ----------
def call(url, method="GET", body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(5):
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Content-Type": "application/json", "User-Agent": "swtdr34mz-bugbot (github actions, 1.0)", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            if e.code == 429 or (e.code >= 500 and attempt < 4):
                wait = 5.0
                try:
                    wait = float(json.load(e).get("retry_after", 5))
                except Exception:
                    pass
                time.sleep(min(wait, 60) + 0.5)
                continue
            raise RuntimeError(f"{method} {url}: {e.code} {e.read()[:300]!r}")
    raise RuntimeError(f"{method} {url}: gave up")


def dc(path, method="GET", body=None):
    return call("https://discord.com/api/v10" + path, method, body, {"Authorization": "Bot " + DTOKEN})


def gh(path, method="GET", body=None):
    return call("https://api.github.com/repos/" + REPO + path, method, body,
                {"Authorization": "Bearer " + GTOKEN, "Accept": "application/vnd.github+json"})


# ---------- plugin names -> labels ----------
def norm(s):
    s = s.upper().replace("Ä", "AE").replace("Ö", "OE").replace("Ü", "UE").replace("ß", "SS")
    s = unicodedata.normalize("NFKD", s)
    return " " + re.sub(r"[^A-Z0-9]+", " ", s).strip() + " "


def plugin_names():
    """{normalized alias: card name} from the cards on the page (name, repo, old name)."""
    try:
        from announce import cards
        out = {}
        for repo, c in cards().items():
            for alias in (c["name"], repo, c.get("was") or ""):
                a = norm(alias).strip()
                if len(a) >= 3:
                    out[a] = c["name"]
        return out
    except Exception as e:
        print("card names not readable:", e)
        return {}


def find_plugin(text, names):
    t = norm(text)
    hits = [(len(a), n) for a, n in names.items() if f" {a} " in t]
    return max(hits)[1] if hits else None


def ensure_label(name, color, made):
    if name in made:
        return
    try:
        gh("/labels", "POST", {"name": name[:50], "color": color})
    except RuntimeError as e:
        if "already_exists" not in str(e):
            print("label:", e)
    made.add(name)


# ---------- Discord helpers ----------
def text_of(m):
    parts = [m.get("content") or ""]
    for a in m.get("attachments", []):
        url = a.get("url", "")
        parts.append(f"![{a.get('filename', '')}]({url})" if (a.get("content_type") or "").startswith("image")
                     else f"[{a.get('filename', 'file')}]({url})")
    return "\n".join(p for p in parts if p).strip()


def forum():
    for ch in dc(f"/guilds/{GUILD}/channels"):
        if ch["type"] == 15 and FORUM_NAME in ch["name"]:
            return ch
    return None


def tag_id(f, name):
    for t in f.get("available_tags", []):
        if name.lower() in t["name"].lower():
            return t["id"]
    return None


def set_tag(thread, f, name):
    tid = tag_id(f, name)
    if not tid:
        return
    status = {tag_id(f, "open"), tag_id(f, "in progress"), tag_id(f, "fixed")}
    tags = [t for t in thread.get("applied_tags", []) if t not in status]
    try:
        dc(f"/channels/{thread['id']}", "PATCH", {"applied_tags": (tags + [tid])[:5]})
    except RuntimeError as e:
        print("tag:", e)


def reply(channel, text, to=None, user=None):
    # user: the reporter's Discord id - mentioned, so Discord pings them (reports from the D4WN bug button too)
    body = {"content": (f"<@{user}> " if user else "") + text, "allowed_mentions": {"parse": [], "users": [user] if user else []}}
    if to:
        body["message_reference"] = {"message_id": to, "fail_if_not_exists": False}
    return dc(f"/channels/{channel}/messages", "POST", body)


def user(p):
    if "user" not in p:
        try:
            p["user"] = reporter(dc(f"/channels/{p['channel']}/messages/{p['channel']}"))
        except RuntimeError:
            p["user"] = None
    return p["user"]


def reporter(first):
    """The Discord id of who reported it: the author of a normal post, or - for a report sent from the D4WN bug button
    (posted by the relay's webhook) - the member whose name they typed into the "Discord name" field."""
    if not first.get("webhook_id"):
        return first.get("author", {}).get("id")
    m = re.search(r"\*\*From:\*\*\s*(.+)", first.get("content", ""))
    name = (m.group(1).strip() if m else "").lstrip("@")
    if not name or name.lower() == "anonymous":
        return None
    try:
        found = dc(f"/guilds/{GUILD}/members/search?query={urllib.parse.quote(name)}&limit=10")
    except RuntimeError as e:
        print("member search:", e)
        return None
    low = name.lower()
    for x in found:
        u = x.get("user", {})
        if low in {str(v).lower() for v in (u.get("username"), u.get("global_name"), x.get("nick")) if v}:
            return u.get("id")
    print(f"no member called {name!r}")
    return None


# ---------- state ----------
def load():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"posts": {}}


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w"), indent=1, sort_keys=True)


# ---------- runs ----------
def setup():
    gs = dc("/users/@me/guilds")
    print("bot is on:", [(g["id"], g["name"]) for g in gs])
    f = forum()
    if f:
        missing = [t for t in TAGS if not tag_id(f, t)]
        if missing:
            tags = [{"id": t["id"], "name": t["name"]} for t in f["available_tags"]] + [{"name": t} for t in missing]
            dc(f"/channels/{f['id']}", "PATCH", {"available_tags": tags[:20]})
        print("forum exists:", f["name"], f["id"], "added tags:", missing)
        return
    f = dc(f"/guilds/{GUILD}/channels", "POST", {
        "name": "🐛・" + FORUM_NAME, "type": 15, "topic": GUIDE,
        "available_tags": [{"name": t} for t in TAGS]})
    print("forum created:", f["id"])


DONE_WORDS = ("fix", "solv", "done", "resolv", "erledigt", "closed")


BOT_START = 1582464761856000000   # (15.12.2026 19:30: only posts from before the bot are skipped when marked fixed)


def is_done(t, f):
    """A post from before the bot that was already marked fixed/solved or closed is left alone. Newer posts are
    always logged, whatever tag the reporter picked."""
    if int(t["id"]) > BOT_START:
        return False
    names = [x["name"].lower() for x in f.get("available_tags", []) if x["id"] in t.get("applied_tags", [])]
    return any(w in n for n in names for w in DONE_WORDS) or t.get("thread_metadata", {}).get("locked")


def blocked(m):
    a = m.get("author") or {}
    return any((n or "").strip().lower() in BLOCKED for n in (a.get("username"), a.get("global_name")))


def purge(st, f):
    """Threads started by a blocked person: deleted in the forum, their issue closed as not planned."""
    active = [t["id"] for t in dc(f"/guilds/{GUILD}/threads/active").get("threads", []) if t.get("parent_id") == f["id"]]
    ids = set(active) | {k for k, p in st["posts"].items() if not p.get("fixed") and p.get("channel") == k}
    for tid in sorted(ids):
        try:
            first = dc(f"/channels/{tid}/messages/{tid}")
        except RuntimeError:
            continue
        if not blocked(first):
            continue
        try:
            dc(f"/channels/{tid}", "DELETE")
        except RuntimeError as e:
            print(f"purge: could not delete {tid}: {e}")
            continue
        p = st["posts"].get(tid)
        if p and p.get("issue"):
            gh(f"/issues/{p['issue']}", "PATCH", {"state": "closed", "state_reason": "not_planned"})
        st["posts"][tid] = {"issue": p.get("issue", 0) if p else 0, "channel": tid, "last": tid, "fixed": True}
        save(st)
        print(f"purged: {tid} (#{p.get('issue') if p else '-'}) from {(first.get('author') or {}).get('username')}")


def cleanup(st, f, me, issues):
    """Undo the bot on these issues: its messages and its Logged tag go, the issue is closed quietly."""
    for key, p in st["posts"].items():
        if p["issue"] not in issues:
            continue
        for m in dc(f"/channels/{p['channel']}/messages?limit=50"):
            if m["author"]["id"] == me:
                dc(f"/channels/{p['channel']}/messages/{m['id']}", "DELETE")
        t = dc(f"/channels/{p['channel']}")
        logged = tag_id(f, "Logged")
        if logged in t.get("applied_tags", []):
            dc(f"/channels/{t['id']}", "PATCH", {"applied_tags": [x for x in t["applied_tags"] if x != logged]})
        p["fixed"] = True
        save(st)
        gh(f"/issues/{p['issue']}", "PATCH", {"state": "closed", "state_reason": "completed"})
        print(f"cleaned: #{p['issue']}")


def new_posts(st, f, names, made):
    active = dc(f"/guilds/{GUILD}/threads/active").get("threads", [])
    posts = [t for t in active if t.get("parent_id") == f["id"]]
    for t in posts:
        why = "known" if t["id"] in st["posts"] else "done" if is_done(t, f) else "new"
        tn = [x["name"] for x in f.get("available_tags", []) if x["id"] in t.get("applied_tags", [])]
        print(f"post {t['id']} {why}: {t['name'][:60]!r} tags={tn} locked={t.get('thread_metadata', {}).get('locked')}")
    new = [t for t in posts if t["id"] not in st["posts"] and not is_done(t, f)]
    print("forum tags:", [x["name"] for x in f.get("available_tags", [])])
    if len(new) > MAX_NEW:
        print(f"{len(new)} new posts, more than {MAX_NEW}: only the oldest {MAX_NEW} now, the rest next run")
        new = sorted(new, key=lambda t: int(t["id"]))[:MAX_NEW]
    for t in sorted(new, key=lambda t: int(t["id"])):
        try:
            first = dc(f"/channels/{t['id']}/messages/{t['id']}")
        except RuntimeError:
            first = {"content": "", "attachments": []}
        body_txt = text_of(first)
        tagnames = [x["name"] for x in f.get("available_tags", []) if x["id"] in t.get("applied_tags", [])]
        plugin = find_plugin(t["name"] + "\n" + body_txt, names)
        labels = ["bug", "discord"] + ([plugin] if plugin else [])
        for l in labels:
            ensure_label(l, "d73a4a" if l == "bug" else "5865f2" if l == "discord" else "0e8a16" if l == plugin else "c5def5", made)
        link = f"https://discord.com/channels/{GUILD}/{t['id']}"
        issue = gh("/issues", "POST", {
            "title": t["name"][:200],
            "labels": labels,
            "body": f"{body_txt or '(no text)'}\n\n---\nReported on Discord: {link}\n<!-- discord-thread:{t['id']} -->"})
        user = reporter(first)
        st["posts"][t["id"]] = {"issue": issue["number"], "channel": t["id"], "last": t["id"], "fixed": False, "user": user}
        save(st)
        reply(t["id"], MSG_LOGGED.format(n=issue["number"]), user=user)
        set_tag(t, f, "open")
        print(f"logged: #{issue['number']} {t['name']!r} ({plugin or 'no plugin found'})")
        time.sleep(1)


def follow_ups(st, me):
    for key, p in st["posts"].items():
        if p.get("fixed") or p.get("backfill"):
            continue
        try:
            msgs = dc(f"/channels/{p['channel']}/messages?after={p['last']}&limit=50")
        except RuntimeError as e:
            print("read:", e)
            continue
        for m in sorted(msgs, key=lambda m: int(m["id"])):
            p["last"] = m["id"]
            if m["author"]["id"] == me or not text_of(m):
                continue
            gh(f"/issues/{p['issue']}/comments", "POST", {"body": f"From Discord:\n\n{text_of(m)}"})
        save(st)


def late_replies(st, f, me):
    """Somebody wrote again in a post that was already fixed and closed (that opens it again on Discord; #415: "now it
    stutters every time" went unseen for an hour). Shown at every run until it is answered - posts nothing by itself."""
    active = dc(f"/guilds/{GUILD}/threads/active").get("threads", [])
    open_now = {t["id"] for t in active if t.get("parent_id") == f["id"]}
    for p in st["posts"].values():
        if not p.get("fixed") or p["channel"] not in open_now:
            continue
        try:
            msgs = sorted(dc(f"/channels/{p['channel']}/messages?limit=10"), key=lambda m: int(m["id"]), reverse=True)
        except RuntimeError as e:
            print("read:", e)
            continue
        new = []
        for m in msgs:
            if m["author"]["id"] == me:
                break
            if text_of(m):
                new.append(m)
        for m in reversed(new):
            print(f"LATE REPLY #{p['issue']} [{m.get('timestamp', '')[:16]}] {m['author'].get('username', '?')}: "
                  + text_of(m).replace("\n", " | ")[:600])


def merged_fix(n):
    """The merged plugin PR (or commit) whose text says "Fixes ...github.io#n" (GitHub itself doesn't close issues
    across repos when the bot merges): (repo "owner/name", the commit on main). The newest one; None if there is none."""
    try:
        events = gh(f"/issues/{n}/timeline?per_page=100")
    except RuntimeError:
        return None
    pat = re.compile(r"(fix(es|ed)?|close[sd]?|resolve[sd]?)\s+" + re.escape(REPO) + r"#" + str(n) + r"\b", re.I)
    auth, found = {"Authorization": "Bearer " + GTOKEN}, None
    for e in events or []:
        src = (e.get("source") or {}).get("issue") or {}
        pr = src.get("pull_request") or {}
        try:
            if e.get("event") == "cross-referenced" and pr.get("merged_at") and pat.search(src.get("body") or ""):
                sha = call(pr["url"], headers=auth).get("merge_commit_sha")
                found = (pr["url"].split("/repos/")[1].split("/pulls/")[0], sha)
            elif e.get("event") == "referenced" and e.get("commit_url"):   # (a commit pushed straight to a main branch)
                c = call(e["commit_url"], headers=auth)
                if pat.search(c.get("message") or (c.get("commit") or {}).get("message") or ""):
                    found = (e["commit_url"].split("/repos/")[1].split("/commits/")[0].split("/git/")[0], c["sha"])
        except RuntimeError as err:
            print(f"fix of #{n} not readable:", err)
    return found


def live():
    """What the page shows right now: {repo name, lower case: {tag, url, ...}}. update_releases.py puts a release there
    only when the files of every platform are up."""
    data = call(SITE + f"releases.json?t={int(time.time())}")
    out = {}
    for repo, r in (data.get("repos") or {}).items():
        out[repo.lower()] = r
        m = re.search(r"github\.com/[^/]+/([^/]+)/releases", r.get("url") or "")   # (a renamed repo: its new name too)
        if m:
            out.setdefault(m.group(1).lower(), r)
    return out


def shipped(fix, page):
    """The version that brought this fix to everyone ("1.5"), or None while it is still being built."""
    repo, sha = fix
    if repo.lower() == REPO.lower():
        return ""        # (the website or this bot: out with the merge)
    r = page.get(repo.split("/")[1].lower())
    if not r or not r.get("tag") or not sha:
        return None
    c = call(f"https://api.github.com/repos/{repo}/compare/{sha}...{urllib.parse.quote(r['tag'])}",
             headers={"Authorization": "Bearer " + GTOKEN})
    return r["tag"].lstrip("v") if c.get("status") in ("ahead", "identical") else None


def fixes(st, f, me=None):
    page = None
    for key, p in st["posts"].items():
        if p.get("fixed"):
            continue
        issue = gh(f"/issues/{p['issue']}")
        by_hand = issue["state"] == "closed"
        if by_hand and issue.get("state_reason") != "completed":
            p["fixed"] = True   # (closed as duplicate / not planned: no "fixed" message)
            save(st)
            continue
        fix = merged_fix(p["issue"])
        if not fix and not by_hand:
            continue
        version = ""
        if fix:
            try:
                page = live() if page is None else page
                version = shipped(fix, page)
            except RuntimeError as e:   # (not known: wait, the next run asks again)
                print(f"release of #{p['issue']}:", e)
                version = None
            if version is None:
                print(f"waiting for the release: #{p['issue']} ({fix[0]})")
                if not p.get("waiting"):
                    try:
                        set_tag(dc(f"/channels/{p['channel']}"), f, "in progress")
                        p["waiting"] = True
                        save(st)
                    except RuntimeError as e:
                        print("tag:", e)
                continue
        if not by_hand:
            gh(f"/issues/{p['issue']}", "PATCH", {"state": "closed", "state_reason": "completed"})
        p.pop("waiting", None)
        p["fixed"] = True
        save(st)
        try:
            last = dc(f"/channels/{p['channel']}/messages?limit=1")
            told = bool(last and me and last[0]["author"]["id"] == me and re.search(r"\bis out\b", last[0].get("content") or ""))
            if not told:   # (an answer "1.5 is out ..." already says it)
                name = fix[0].split("/")[1] if fix and version else ""
                reply(p["channel"], MSG_FIXED.format(what=f"{name} {version}") if name else "Fixed ✓", p.get("message"), user(p))
            if not p.get("backfill"):
                set_tag(dc(f"/channels/{p['channel']}"), f, "fixed")
                dc(f"/channels/{p['channel']}", "PATCH", {"archived": True})
            print(f"fixed: #{p['issue']} {version}")
        except RuntimeError as e:
            print("fixed message:", e)


def backfill(st, names, made):
    since = datetime.now(timezone(timedelta(hours=1))).replace(hour=0, minute=0, second=0, microsecond=0)
    if os.environ.get("BACKFILL_SINCE"):
        since = datetime.fromisoformat(os.environ["BACKFILL_SINCE"]).replace(tzinfo=timezone(timedelta(hours=1)))
    snow = str(int((since.timestamp() * 1000 - 1420070400000)) << 22)
    me = dc("/users/@me")["id"]
    for ch in dc(f"/guilds/{GUILD}/channels"):
        if ch["type"] != 0 or "bug" not in ch["name"]:
            continue
        msgs = dc(f"/channels/{ch['id']}/messages?after={snow}&limit=100")
        for m in sorted(msgs, key=lambda m: int(m["id"])):
            if m["author"].get("bot") or m["author"]["id"] == me or m["id"] in st["posts"]:
                continue
            txt = text_of(m)
            if len(m.get("content") or "") < 15 and not m.get("attachments"):
                continue
            plugin = find_plugin(txt, names)
            labels = ["bug", "discord", "backfill"] + ([plugin] if plugin else [])
            for l in labels:
                ensure_label(l, "d73a4a" if l == "bug" else "0e8a16" if l == plugin else "5865f2", made)
            first = (m.get("content") or "bug report").split("\n")[0]
            title = (f"{plugin}: " if plugin and plugin.upper() not in first.upper() else "") + first
            link = f"https://discord.com/channels/{GUILD}/{ch['id']}/{m['id']}"
            issue = gh("/issues", "POST", {"title": title[:120], "labels": labels,
                                           "body": f"{txt}\n\n---\nReported on Discord (#{ch['name']}): {link}"})
            st["posts"][m["id"]] = {"issue": issue["number"], "channel": ch["id"], "message": m["id"],
                                    "last": m["id"], "fixed": False, "backfill": True}
            save(st)
            print(f"backfill: #{issue['number']} {title[:60]!r}")
            time.sleep(1)


def people(f):
    """Who found bugs and asked for features: the special thanks in D4WN. Only counts and titles, nothing is posted."""
    seen, names = {}, {}

    def person(u):
        names[u["id"]] = (u.get("username"), u.get("global_name"))
        return seen.setdefault(u["id"], {"posts": [], "fixed": 0, "messages": {}})

    words = ("bug", "feature", "wish", "idea", "request", "feedback", "suggest")
    active = dc(f"/guilds/{GUILD}/threads/active").get("threads", [])
    for ch in dc(f"/guilds/{GUILD}/channels"):
        if not any(w in ch["name"].lower() for w in words) or ch["type"] not in (0, 15):
            continue
        print(f"channel {ch['name']} ({ch['type']})")
        threads = [t for t in active if t.get("parent_id") == ch["id"]]
        before = ""
        while True:
            try:
                r = dc(f"/channels/{ch['id']}/threads/archived/public?limit=100" + (f"&before={before}" if before else ""))
            except RuntimeError as e:
                print("  archived:", e)
                break
            threads += r.get("threads", [])
            if not r.get("has_more") or not r.get("threads"):
                break
            before = urllib.parse.quote(r["threads"][-1]["thread_metadata"]["archive_timestamp"])
        done = tag_id(ch, "fixed") if ch["type"] == 15 else None
        for t in {t["id"]: t for t in threads}.values():
            try:
                msgs = dc(f"/channels/{t['id']}/messages?limit=100")
            except RuntimeError as e:
                print("  read:", e)
                continue
            first = min(msgs, key=lambda m: int(m["id"]), default=None)
            for m in msgs:
                if m["author"].get("bot") or blocked(m):
                    continue
                p = person(m["author"])
                p["messages"][ch["name"]] = p["messages"].get(ch["name"], 0) + 1
                if m is first:
                    p["posts"].append(t["name"][:70])
                    p["fixed"] += done is not None and done in t.get("applied_tags", [])
        if ch["type"] == 0:
            before = ""
            for _ in range(30):
                msgs = dc(f"/channels/{ch['id']}/messages?limit=100" + (f"&before={before}" if before else ""))
                for m in msgs:
                    if not m["author"].get("bot") and not blocked(m) and len(text_of(m)) > 40:
                        p = person(m["author"])
                        p["messages"][ch["name"]] = p["messages"].get(ch["name"], 0) + 1
                if len(msgs) < 100:
                    break
                before = msgs[-1]["id"]
    for uid, p in sorted(seen.items(), key=lambda x: (-len(x[1]["posts"]), -sum(x[1]["messages"].values()))):
        print(f"{names[uid][0]} | {names[uid][1]} | posts {len(p['posts'])}, fixed {p['fixed']} | {p['messages']} | " + " ; ".join(p["posts"][:25]))


def main():
    if not DTOKEN:
        print("no DISCORD_BOT_TOKEN: nothing to do")
        return
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "setup":
        return setup()
    st, made, names = load(), set(), plugin_names()
    if mode == "backfill":
        return backfill(st, names, made)
    f = forum()
    if not f:
        print(f"no forum named *{FORUM_NAME}*: run the workflow once with 'setup'")
        return
    me = dc("/users/@me")["id"]
    if mode == "fixed":   # (a post the bot never logged: BUGBOT_ISSUES=thread id, BUGBOT_TEXT=answer; tags it fixed, closes it)
        tid = os.environ["BUGBOT_ISSUES"].strip()
        reply(tid, os.environ["BUGBOT_TEXT"], user=user({"channel": tid}))
        t = dc(f"/channels/{tid}")
        set_tag(t, f, "fixed")
        dc(f"/channels/{tid}", "PATCH", {"archived": True})
        st["posts"][tid] = {"issue": 0, "channel": tid, "last": tid, "fixed": True}
        save(st)
        print(f"fixed and closed: {tid}")
        return
    if mode == "say":   # (a message in the Discord post of an issue: BUGBOT_ISSUES=n, BUGBOT_TEXT=...)
        n = int(os.environ["BUGBOT_ISSUES"])
        for p in st["posts"].values():
            if p["issue"] == n:
                reply(p["channel"], os.environ["BUGBOT_TEXT"], p.get("message"), user(p))
                if not p.get("fixed"):   # (answered and being worked on: "in progress"; close sets "fixed" later)
                    try:
                        set_tag(dc(f"/channels/{p['channel']}"), f, "in progress")
                    except RuntimeError as e:
                        print("tag:", e)
                gh(f"/issues/{n}/comments", "POST", {"body": "Asked on Discord:\n\n" + os.environ["BUGBOT_TEXT"]})
                print(f"said in #{n}")
        return
    if mode == "prunetags":   # (only status, system and "other": a forum has room for 20 tags, there are more plugins)
        keepw = ("open", "progress", "fixed", "windows", "mac", "linux", "mpc", "other")
        tags = f.get("available_tags", [])
        keep = [{k: t[k] for k in ("id", "name", "moderated", "emoji_id", "emoji_name") if k in t}
                for t in tags if any(w in t["name"].lower() for w in keepw)]
        print("removing:", [t["name"] for t in tags if t["id"] not in {k["id"] for k in keep}])
        dc(f"/channels/{f['id']}", "PATCH", {"available_tags": keep})
        print("kept:", [k["name"] for k in keep])
        return
    if mode == "tag":   # (a plugin's tag in the forum: BUGBOT_TEXT=name; Discord allows 20 tags in a forum)
        name = os.environ.get("BUGBOT_TEXT", "").strip()
        tags = f.get("available_tags", [])
        print("forum tags:", len(tags), [t["name"] for t in tags])
        if name and not any(t["name"].lower() == name.lower() for t in tags):
            if len(tags) >= 20:
                print("no room: 20 tags already")
            else:
                keep = [{k: t[k] for k in ("id", "name", "moderated", "emoji_id", "emoji_name") if k in t} for t in tags]
                dc(f"/channels/{f['id']}", "PATCH", {"available_tags": keep + [{"name": name[:20]}]})
                print("added tag:", name)
        return
    if mode == "show":   # (read only: the messages of the given issues' posts, archived or not)
        want = {int(x) for x in os.environ.get("BUGBOT_ISSUES", "").split(",") if x.strip()}
        for p in st["posts"].values():
            if p["issue"] in want:
                print(f"=== #{p['issue']}")
                for m in sorted(dc(f"/channels/{p['channel']}/messages?limit=8"), key=lambda m: int(m["id"])):
                    if m["author"]["id"] != me and text_of(m):
                        print(f"  [{m['timestamp'][:16]}] {m['author']['username']}: " + text_of(m).replace("\n", " | ")[:2500])
        return
    if mode == "files":   # (read only: what people attached to the given issues' posts, into ./files; a run keeps it for one day)
        want = {int(x) for x in os.environ.get("BUGBOT_ISSUES", "").split(",") if x.strip()}
        for p in st["posts"].values():
            if p["issue"] in want:
                for m in dc(f"/channels/{p['channel']}/messages?limit=50"):
                    for a in [] if m["author"]["id"] == me else m.get("attachments", []):
                        os.makedirs("files", exist_ok=True)
                        name = f"{p['issue']}-{a['id']}-" + re.sub(r"[^A-Za-z0-9._-]", "_", a["filename"])
                        with urllib.request.urlopen(urllib.request.Request(a["url"], headers={"User-Agent": "swtdr34mz-bugbot"}), timeout=60) as r:
                            open(os.path.join("files", name), "wb").write(r.read())
                        print(name, a["size"])
        return
    if mode == "people":   # (read only: who found how much: posts in the forums and messages in the channels about bugs and wishes)
        people(f)
        return
    if mode == "list":   # (read only: every open forum post with its messages, for the bug chat; posts nothing)
        active = dc(f"/guilds/{GUILD}/threads/active").get("threads", [])
        for t in sorted([t for t in active if t.get("parent_id") == f["id"]], key=lambda t: int(t["id"])):
            tn = [x["name"] for x in f.get("available_tags", []) if x["id"] in t.get("applied_tags", [])]
            known = st["posts"].get(t["id"], {})
            print(f"=== {t['id']} #{known.get('issue', '-')} fixed={known.get('fixed', False)} tags={tn} :: {t['name']}")
            try:
                msgs = dc(f"/channels/{t['id']}/messages?limit=30")
            except RuntimeError as e:
                print("  read:", e)
                continue
            for m in sorted(msgs, key=lambda m: int(m["id"])):
                if m["author"]["id"] == me or not text_of(m):
                    continue
                print(f"  [{m['timestamp'][:16]}] {m['author']['username']}: " + text_of(m).replace("\n", " | ")[:600])
        return
    if mode == "progress":   # (the given issues' posts get the tag "in progress": BUGBOT_ISSUES=173,187,...)
        want = {int(x) for x in os.environ.get("BUGBOT_ISSUES", "").split(",") if x.strip()}
        for p in st["posts"].values():
            if p["issue"] in want:
                if p.get("fixed"):   # (reported again after the fix: open again, the fix wasn't the whole story)
                    p["fixed"] = False
                    p.pop("waiting", None)
                    save(st)
                    gh(f"/issues/{p['issue']}", "PATCH", {"state": "open"})
                try:
                    t = dc(f"/channels/{p['channel']}")
                    if t.get("thread_metadata", {}).get("archived"):
                        dc(f"/channels/{p['channel']}", "PATCH", {"archived": False})
                    set_tag(t, f, "in progress")
                    print(f"in progress: #{p['issue']}")
                except RuntimeError as e:
                    print(f"progress #{p['issue']}:", e)
        return
    if mode == "close":   # (once: every fixed post gets its tag and is closed in the forum; no new issues. BUGBOT_ISSUES=358,401:
        # their last replies were read and are only a thank you, so these close too)
        thanked = {int(x) for x in os.environ.get("BUGBOT_ISSUES", "").split(",") if x.strip()}
        fixes(st, f, me)
        for p in st["posts"].values():
            if not p.get("fixed"):
                continue
            try:
                t = dc(f"/channels/{p['channel']}")
                if not t.get("thread_metadata", {}).get("archived"):
                    last = dc(f"/channels/{p['channel']}/messages?limit=1")
                    if last and last[0]["author"]["id"] != me and p["issue"] not in thanked:   # (the reporter wrote again after the fix: leave it open)
                        print(f"NEW REPLY after fix, left open: #{p['issue']}")
                        continue
                    set_tag(t, f, "fixed")
                    dc(f"/channels/{p['channel']}", "PATCH", {"archived": True})
                    print(f"closed: #{p['issue']}")
            except RuntimeError as e:
                print(f"close #{p['issue']}:", e)
        return
    if mode == "purge":   # (only the blocked people's threads: deleted)
        return purge(st, f)
    if mode == "cleanup":
        return cleanup(st, f, me, [int(x) for x in os.environ.get("BUGBOT_ISSUES", "").split(",") if x])
    purge(st, f)
    new_posts(st, f, names, made)
    follow_ups(st, me)
    fixes(st, f, me)
    late_replies(st, f, me)


if __name__ == "__main__":
    main()
