#!/usr/bin/env python3
"""One post per instrument in the Discord forum #presets, where players reply with their presets.

The instruments are the cards in the VST and FX sections of index.html; presets/threads.json keeps which ones have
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
        if r not in done and c.get("was") not in done and ({"vst", "fx"} & set(c["areas"]))]
if not hook and not dry:
    print("no DISCORD_WEBHOOK_PRESETS: nothing posted")
    sys.exit(0)
if hook and not dry:   # which channel the webhook posts in (no secret printed)
    try:
        with urllib.request.urlopen(urllib.request.Request(hook, headers={"User-Agent": "swtdr34mz-site"}), timeout=30) as r:
            w = json.load(r)
            print(f"webhook '{w.get('name')}' posts in channel {w.get('channel_id')}")
    except Exception as e:
        print(f"webhook: {e}")
for repo, c in todo:
    what = c["by"].get("vst", c["by"].get("fx", {}))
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
