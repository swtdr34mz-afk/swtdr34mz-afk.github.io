#!/usr/bin/env python3
"""Counts the server owner's own messages in #general-chat before a cutoff. Read only: it deletes nothing.
The log is public, so it prints numbers only, never message text.

  python3 tools/discord_cleanup.py <cutoff, ISO with offset>
"""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import rules_quiz as q

cutoff = dt.datetime.fromisoformat(sys.argv[1])
MANAGE, ADMIN = 1 << 13, 1 << 3
SYSTEM_OK = {0, 19}  # ordinary message, reply

owner = q.dc(f"/guilds/{q.GUILD}")["owner_id"]
chans = [c for c in q.dc(f"/guilds/{q.GUILD}/channels") if c["type"] == 0 and "general" in c["name"].lower()]
print("channels with 'general':", [(c["name"], c["id"]) for c in chans])
me = q.dc("/users/@me")
mem = q.dc(f"/guilds/{q.GUILD}/members/{me['id']}")
roles = {r["id"]: r for r in q.dc(f"/guilds/{q.GUILD}/roles")}
base = int(roles[q.GUILD]["permissions"])
for r in mem["roles"]:
    base |= int(roles[r]["permissions"])
print("bot:", me["username"])
for c in chans:
    p = base
    ow = {o["id"]: o for o in c.get("permission_overwrites", [])}
    if q.GUILD in ow:
        p = p & ~int(ow[q.GUILD]["deny"]) | int(ow[q.GUILD]["allow"])
    d = a = 0
    for r in mem["roles"]:
        if r in ow:
            d |= int(ow[r]["deny"]); a |= int(ow[r]["allow"])
    p = p & ~d | a
    if me["id"] in ow:
        p = p & ~int(ow[me["id"]]["deny"]) | int(ow[me["id"]]["allow"])
    print(f"#{c['name']}: manage messages = {bool(base & ADMIN or p & MANAGE)}")
    before, total, mine = None, 0, []
    try:
        while True:
            page = q.dc(f"/channels/{c['id']}/messages?limit=100" + (f"&before={before}" if before else ""))
            if not page:
                break
            total += len(page); before = page[-1]["id"]
            mine += [m for m in page if m["author"]["id"] == owner and not m.get("webhook_id")]
    except RuntimeError as e:
        print("  cannot read:", str(e)[:200]); continue
    old = [m for m in mine if dt.datetime.fromisoformat(m["timestamp"]) < cutoff]
    ordinary = [m for m in old if m["type"] in SYSTEM_OK]
    print(f"  all messages: {total}; owner's: {len(mine)}; owner's before cutoff: {len(old)} (ordinary {len(ordinary)})")
    if ordinary:
        print(f"  oldest {ordinary[-1]['timestamp'][:16]}, newest {ordinary[0]['timestamp'][:16]}; "
              f"pinned {sum(m['pinned'] for m in ordinary)}, with files {sum(bool(m['attachments']) for m in ordinary)}, "
              f"with a thread {sum('thread' in m for m in ordinary)}")
