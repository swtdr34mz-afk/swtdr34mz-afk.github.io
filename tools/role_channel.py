#!/usr/bin/env python3
"""The channel only people with an earned role can see (C0NTR1BUT0R, BUGHUNT3R, SUPP0RT3R).

Run by .github/workflows/role-channel.yml. Safe to run again: an existing channel only gets its permissions set.
Secret: DISCORD_BOT_TOKEN = the "swtd presets" bot (Manage Channels, Manage Roles).
"""
from rules_quiz import GUILD, HISTORY, SEND, VIEW, dc

NAME = "🔑・contributors"
PARENT = "1575776298393927711"      # COMMUNITY
TOPIC = "Only for people with a role. Share your own stuff here, download links welcome."
PEOPLE = ("C0NTR1BUT0R", "BUGHUNT3R", "SUPP0RT3R")
BOTS = ("swtd presets", "BabelBot")  # the bot itself (or it locks itself out) and the translator


def main():
    roles = dc(f"/guilds/{GUILD}/roles")
    print("::notice::roles: " + ", ".join(r["name"] + (" (bot)" if (r.get("tags") or {}).get("bot_id") else "") for r in roles))
    ows = [{"id": GUILD, "type": 0, "allow": "0", "deny": str(VIEW)}]
    for want in PEOPLE + BOTS:
        r = next((r for r in roles if want in r["name"]), None)
        if r:
            ows.append({"id": r["id"], "type": 0, "allow": str(VIEW | SEND | HISTORY), "deny": "0"})
        elif want != "BabelBot":
            raise SystemExit(f"::error::role {want} not found")
    chan = next((c for c in dc(f"/guilds/{GUILD}/channels") if c["name"] == NAME), None)
    if chan:
        chan = dc(f"/channels/{chan['id']}", "PATCH", {"permission_overwrites": ows, "topic": TOPIC})
    else:
        chan = dc(f"/guilds/{GUILD}/channels", "POST", {"name": NAME, "type": 0, "parent_id": PARENT, "topic": TOPIC,
                                                        "permission_overwrites": ows}, "channel for people with a role")
    names = {r["id"]: r["name"] for r in roles}
    print(f"::notice::channel {chan['id']} {chan['name']} parent {chan.get('parent_id')}: " + "; ".join(
        f"{names.get(o['id'], o['id'])} allow {o['allow']} deny {o['deny']}" for o in chan["permission_overwrites"]))


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        print("::error::" + str(e).replace("\n", " ")[:900])
        raise
