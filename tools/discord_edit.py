#!/usr/bin/env python3
"""Changes the top line of a post that our webhook made (a wrong heading, a typo), by hand:
Actions -> "Discord edit" -> Run workflow, with the message's link (in Discord: right-click the post -> Copy Message
Link) and the new line. Only posts of the same channel's webhook can be changed.

  python3 tools/discord_edit.py <message link or id> <vst|mpc|fm1> "<new top line>" [--delete]
"""
import json, os, sys, urllib.request

link, area, text = sys.argv[1].strip(), sys.argv[2].lower(), sys.argv[3]
mid = link.rstrip("/").split("/")[-1]
if not mid.isdigit():
    sys.exit("no message id in " + link)
hook = os.environ.get(f"DISCORD_WEBHOOK_{area.upper()}", "")
if not hook:
    sys.exit(f"no webhook for {area}")
delete = "--delete" in sys.argv
req = urllib.request.Request(f"{hook}/messages/{mid}", method="DELETE" if delete else "PATCH",
                             data=None if delete else json.dumps({"content": text}).encode(),
                             headers={"Content-Type": "application/json", "User-Agent": "swtdr34mz-site"})
urllib.request.urlopen(req, timeout=20).read()
print(("deleted " if delete else "changed ") + mid)
