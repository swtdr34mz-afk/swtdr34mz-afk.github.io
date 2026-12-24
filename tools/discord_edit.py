#!/usr/bin/env python3
"""Changes the top line of a post that our webhook made (a wrong heading, a typo), by hand:
Actions -> "Discord edit" -> Run workflow, with the message's link (in Discord: right-click the post -> Copy Message
Link) and the new line. Only posts of the same channel's webhook can be changed.

  python3 tools/discord_edit.py <message link or id> <vst|mpc|fm1> "<new top line>" [--delete]
An empty top line stays as it is. Environment: IMAGE = the new picture's address, NOTES = a file of this repo whose
text replaces the part under "What's new in ..." (the heading and the links below stay). A written announcement
(announcements/X.md, first line "# Title") replaces the whole text, if the post has the same title.
"""
import json, os, re, sys, urllib.request

from announce import clean, for_area   # (the channel's own lines, without the marks: as the post itself is made)

link, area, text = sys.argv[1].strip(), sys.argv[2].lower(), sys.argv[3]
mid = link.rstrip("/").split("/")[-1]
if not mid.isdigit():
    sys.exit("no message id in " + link)
hook = os.environ.get(f"DISCORD_WEBHOOK_{area.upper()}", "")
if not hook:
    sys.exit(f"no webhook for {area}")
delete = "--delete" in sys.argv
image, notes = os.environ.get("IMAGE", "").strip(), os.environ.get("NOTES", "").strip()


def call(method, data=None):
    req = urllib.request.Request(f"{hook}/messages/{mid}", method=method, data=None if data is None else json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "swtdr34mz-site"})
    return urllib.request.urlopen(req, timeout=20).read()


def new_notes(old, new):
    """the description with other notes: from the line after "**What's new in ...**" to the line of links"""
    out, n = re.subn(r"(\*\*What's new in [^\n]*\*\*\n).*?(\n\n\[Download\])", lambda m: m.group(1) + new.strip() + m.group(2), old, count=1, flags=re.S)
    if not n:
        sys.exit("the post has no \"What's new\" part: nothing changed")
    return out


if delete:
    call("DELETE")
else:
    data = {"content": text} if text else {}
    if image or notes:
        embeds = json.loads(call("GET")).get("embeds") or []
        if not embeds:
            sys.exit("the post has no embed: nothing changed")
        e = {k: v for k, v in embeds[0].items() if k in ("title", "url", "description", "color", "footer", "fields")}
        pic = image or (embeds[0].get("image") or {}).get("url")
        if pic and not image and "/attachments/" in pic:    # the post brought its picture along: it stays that one
            pic = "attachment://" + pic.split("?")[0].split("/")[-1]
        if pic:
            e["image"] = {"url": pic}
        if notes:
            words = open(notes, encoding="utf-8").read().strip()
            if words.startswith("# "):   # a written announcement (tools/discord_post.py): the whole text, only on the post with the same title
                title, _, body = words.partition("\n")
                if e.get("title", "") != title[2:].strip()[:256]:
                    sys.exit(f"the post is \"{e.get('title', '')}\", the file \"{title[2:].strip()}\": nothing changed")
                e["description"] = body.strip()[:4000]
            else:
                e["description"] = new_notes(e.get("description", ""), clean(for_area(open(notes, encoding="utf-8").read(), area)))
        data["embeds"] = [e] + embeds[1:]
    if not data:
        sys.exit("nothing to change")
    call("PATCH", data)
print(("deleted " if delete else "changed ") + mid)
