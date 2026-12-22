#!/usr/bin/env python3
"""One post per instrument in the Discord forum #presets, where players reply with their presets.

The instruments are the cards in the VST section of index.html (no effects); presets/threads.json keeps which ones have
their post already, so each instrument gets exactly one (a new card: its post on the next run). The forum's webhook
is the repository secret DISCORD_WEBHOOK_PRESETS; without it nothing is posted.

  python3 tools/preset_threads.py [--dry]
"""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from announce import cards, intro   # (the same card reading as the release posts)

STATE = "presets/threads.json"
dry = "--dry" in sys.argv
hook = os.environ.get("DISCORD_WEBHOOK_PRESETS", "")
done = json.load(open(STATE)) if os.path.exists(STATE) else []
todo = [(r, c) for r, c in sorted(cards().items(), key=lambda x: x[1]["name"].lower())
        if r not in done and c.get("was") not in done and "vst" in c["areas"]]   # (synths and drum machines: effects have no post, 22.12.2026)
if not hook and not dry:
    print("no DISCORD_WEBHOOK_PRESETS: nothing posted")
    sys.exit(0)
most = int(os.environ.get("PRESETS_MAX", "3"))
if len(todo) > most:
    # a lost record must never post the whole forum again: with most cards missing from it nothing is posted.
    # A whole record and many new cards (22.12.2026: 26 on one day): a few now, the rest on the next runs (presets.yml's schedule)
    if len(todo) > len(done):
        print(f"{len(todo)} missing, only {len(done)} in the record: it looks lost, nothing posted.")
        for r, c in todo: print("  missing:", c["name"])
        sys.exit(0 if dry else 1)
    print(f"{len(todo)} missing: {most} now, the others on the next runs")
    todo = todo[:most]
for repo, c in todo:
    what = c["by"].get("vst", {})
    payload = {
        "username": "swtdr34mz presets",
        "thread_name": f"{c['name']} presets"[:100],
        "content": f"**{c['name']}** – {intro(what.get('what', ''))}\n\nReply here with your {c['name']} preset: "
                   "the file, its name and one line on what it is. A short audio clip makes it easy to pick. "
                   "The best sound of the month becomes the Preset of the Month.",
    }
    if what.get("img"):
        payload["embeds"] = [{"image": {"url": what["img"]}}]
    if dry:
        print(json.dumps(payload, ensure_ascii=False)[:300])
        continue
    req = urllib.request.Request(hook + "?wait=true", data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "swtdr34mz-site"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"{c['name']}: posted {r.status}")
            done.append(repo)
            json.dump(sorted(done), open(STATE, "w"), indent=1)   # (written at once, not only at the end)
            break
        except urllib.error.HTTPError as e:
            if e.code == 429:   # (Discord's rate limit: wait as told)
                time.sleep(float(json.load(e).get("retry_after", 5)) + 0.5)
                continue
            print(f"{c['name']}: {e} {e.read()[:300]!r}")
            break
    time.sleep(2.5)
if not dry:
    json.dump(sorted(done), open(STATE, "w"), indent=1)
