"""D4WN SHARE setup (run by .github/workflows/d4wn-share-setup.yml).
Finds the presets forum, makes sure it has a post "4AM" and a post "K1T" (shared sounds land as replies there), and
gets a webhook "D4WN SHARE" in it. Writes T4AM, TK1T and HOOK (masked) for the next steps; without a webhook
(Discord's limit, or no permission) the worker posts as the bot instead (MODE=bot)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from bugbot import dc, GUILD

INTRO = {
    "4AM": "Sounds made with 4AM, D4WN's own synth. Share yours right from 4AM: hit SHARE next to SAVE - "
           "the panel picture and the preset land here. Load one: 4AM preset menu -> Load a preset file ...",
    "K1T": "Drum kits made with K1T, D4WN's drum engine. Share yours right from K1T: hit SHARE - "
           "the panel picture and the kit file land here. Load one: K1T panel -> LOAD",
}


def out(k, v, secret=False):
    if secret:
        print(f"::add-mask::{v}")
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write(f"{k}={v}\n")


forum = next((c for c in dc(f"/guilds/{GUILD}/channels") if c["type"] == 15 and "preset" in c["name"].lower()), None)
if forum is None:
    sys.exit("No presets forum found (a forum channel with 'preset' in its name).")
print("presets forum:", forum["name"])

threads = [t for t in dc(f"/guilds/{GUILD}/threads/active")["threads"] if t.get("parent_id") == forum["id"]]
threads += dc(f"/channels/{forum['id']}/threads/archived/public?limit=100").get("threads", [])
for kind in ("4AM", "K1T"):
    t = next((t for t in threads if t["name"].strip().upper() in (kind, kind + " PRESETS") or t["name"].upper().startswith(kind + " ")), None)
    if t is None:
        body = {"name": kind, "message": {"content": INTRO[kind]}}
        if forum.get("flags", 0) & 16 and forum.get("available_tags"):      # the forum wants a tag on every post
            body["applied_tags"] = [forum["available_tags"][0]["id"]]
        t = dc(f"/channels/{forum['id']}/threads", "POST", body)
        print("made the post", kind)
    else:
        print("found the post", t["name"])
        if t.get("thread_metadata", {}).get("archived"):
            dc(f"/channels/{t['id']}", "PATCH", {"archived": False})
    out("T" + kind, t["id"])

try:
    hooks = dc(f"/channels/{forum['id']}/webhooks") or []
    hook = next((h for h in hooks if h.get("name") == "D4WN SHARE" and h.get("token")), None)
    if hook is None:
        hook = dc(f"/channels/{forum['id']}/webhooks", "POST", {"name": "D4WN SHARE"})
        print("made the webhook D4WN SHARE")
    else:
        print("found the webhook D4WN SHARE")
    out("HOOK", f"https://discord.com/api/webhooks/{hook['id']}/{hook['token']}", secret=True)
    out("MODE", "hook")
except RuntimeError as e:
    print("no webhook (", str(e)[:120], ") - the worker posts as the bot")
    out("MODE", "bot")
