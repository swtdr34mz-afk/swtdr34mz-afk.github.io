#!/usr/bin/env python3
"""Takes the posts of effects out of the Discord forum #presets (only synths and drum machines have one there).
Only a post our own webhook opened, named exactly "<effect> presets", in which nobody else has written, is deleted;
one with a reply of a player stays and is listed. By hand: Actions -> "Preset posts" -> Run workflow, tidy: list / delete.

  python3 tools/preset_threads_tidy.py list|delete
"""
import json, os, sys, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from announce import cards
from community_presets import api, messages, threads

STATE = "presets/threads.json"
delete = sys.argv[1:] == ["delete"]
info = cards()
synths = {c["name"] for c in info.values() if "vst" in c["areas"]}   # (a synth can have an FM-1 or MPC card of the same name)
fx = {f"{c['name']} presets": r for r, c in info.items() if "fx" in c["areas"] and c["name"] not in synths}
done, gone = json.load(open(STATE)), 0
for t in sorted(threads(), key=lambda t: t["name"]):
    if t["name"] not in fx:
        continue
    ms = messages(t["id"])
    people = [m for m in ms if not m.get("webhook_id") and not m["author"].get("bot")]
    ours = bool(ms) and ms[0].get("webhook_id")
    if not ours or people:
        print(f"stays: {t['name']} ({len(people)} by players, {'ours' if ours else 'not ours'})")
        continue
    if not delete:
        print(f"would go: {t['name']} (opened {ms[0]['timestamp'][:16]})")
        continue
    try:
        api(f"/channels/{t['id']}", "DELETE")
    except urllib.error.HTTPError as e:
        sys.exit(f"{t['name']}: {e} {e.read()[:200]!r}")
    print("deleted:", t["name"])
    gone += 1
    if fx[t["name"]] in done:
        done.remove(fx[t["name"]])
        json.dump(done, open(STATE, "w"), indent=1)
print(gone, "deleted")
