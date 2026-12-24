#!/usr/bin/env python3
"""python3 tools/hub_catalog_test.py - P0RT4L's list never carries the notes of a release it does not offer yet."""
import json, os, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
card = lambda r: f'<article class="card" data-repo="{r}" data-cat="synth"><h3>{r}</h3><p>x</p></article>'
page = '<section id="vst">' + card("A") + card("B") + card("C") + '</section><section id="d4wn" data-repo="D4WN"><p>x</p></section>'
rel = lambda tag, notes: {"tag": tag, "date": "2026-12-24", "notes": notes, "assets": {}}
hist = lambda *tags: [{"tag": t, "date": "2026-12-24", "notes": "notes of " + t} for t in tags]
with tempfile.TemporaryDirectory() as d:
    f = lambda n: os.path.join(d, n)
    open(f("index.html"), "w").write(page)
    json.dump({"repos": {"D4WN": rel("v9.0", "notes of v9.0"), "A": rel("v1.2", "notes of v1.2"), "B": rel("v2.0", "own text"),
                         "C": rel("v1.0", "notes of v1.0"), "P0RT4L": rel("v2.8", "")}}, open(f("r.json"), "w"))
    json.dump({"D4WN": hist("v9.2", "v9.1", "v9.0", "v8.9"), "A": hist("v1.2", "v1.1"), "B": hist("v3.0"), "C": []}, open(f("r-history.json"), "w"))
    subprocess.run([sys.executable, os.path.join(here, "hub_catalog.py"), f("index.html"), f("r.json"), f("hub.json")], check=True, stdout=subprocess.DEVNULL)
    hub = json.load(open(f("hub.json")))
got = {p["id"]: (p["version"], [r["version"] for r in p["releases"]]) for p in hub["plugins"] + hub["tools"]}
want = {"D4WN": ("9.0", ["9.0", "8.9"]), "A": ("1.2", ["1.2", "1.1"]), "B": ("2.0", ["2.0"]), "C": ("1.0", ["1.0"])}
bad = [f"{k}: {got.get(k)} instead of {v}" for k, v in want.items() if got.get(k) != v]
print("\n".join(bad) or "ok")
sys.exit(1 if bad else 0)
