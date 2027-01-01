#!/usr/bin/env python3
"""Splits the source index.html into the published pages.

index.html in the repo keeps every section (the other tools - releases, previews, hub list - read it as before).
For the site it becomes three pages:
  <out>/index.html      everything but the MPC plugins (the FM-1 mods are a shelf at the very bottom)
  <out>/mpc/index.html  the MPC plugins and how to install them
  <out>/fm1/index.html  the FM-1 mods and how to install them

usage: split_pages.py index.html <outdir>
"""
import json
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
out = Path(sys.argv[2])

SUBS = {
    "mpc": ("MPC PLUGINS", "MPC", "SWTDR34MZ — free MPC plugins", "Free plugins for Akai MPC standalone."),
    "fm1": ("FM-1 MODS", "FM-1 Mods", "SWTDR34MZ — FM-1 mods", "Free alternative firmwares for the M-VAVE FM-1."),
}


def section(html, sid):
    m = re.search(r'<section[^>]*\bid="%s"' % sid, html)
    if not m:
        raise SystemExit(f"no section {sid}")
    end = html.index("</section>", m.start()) + len("</section>")
    while end < len(html) and html[end] == "\n":
        end += 1
    return m.start(), end


def drop(html, sid):
    a, b = section(html, sid)
    return html[:a] + html[b:]


def install_box(html, title):
    """start/end of the install box with this <h3>"""
    i = html.index(f"<h3>{title}</h3>")
    a = html.rindex('<div class="box"', 0, i)
    a = html.rindex("\n", 0, a) + 1
    b = html.index("\n    </div>\n", i) + len("\n    </div>\n")
    return a, b


def renumber(html):
    n = 0

    def f(m):
        nonlocal n
        n += 1
        return f'<span class="idx">{n:02d}</span>'
    return re.sub(r'<span class="idx">\d\d</span>', f, html)


# cards that stay in P0RT4L (hub.json is built from the source index.html) but not on the page
HIDE = ["SZPIEG"]


def hide_cards(html):
    for repo in HIDE:
        m = re.search(r'\n\s*<article class="card" data-repo="%s"' % re.escape(repo), html)
        if m:
            end = html.index("</article>", m.end()) + len("</article>")
            html = html[:m.start()] + html[end:]
    return html


src = hide_cards(src)
# no MANUAL link on the cards: the manuals have their own page (menu: MANUALS)
src = re.sub(r'\n\s*<a class="btn ghost" href="manuals/[^"]*">Manual</a>', '', src)
# the counters on the main page: the sections that moved to their own pages are counted here
def count(html, sid):
    a, b = section(html, sid)
    return html[a:b].count('<article class="card"')


for sid in ("vst", "fx", "mpc", "fm1"):
    src = src.replace(f'data-of="{sid}"', f'data-of="{sid}" data-n="{count(src, sid)}"', 1)
boxes = {sid: src[slice(*install_box(src, SUBS[sid][1]))] for sid in SUBS}

# the main page shows the cards on shelves: one row each, a button opens the rest. index.html keeps ONE grid in #vst;
# a card goes on its shelf by its data-cat, so a new card needs nothing but the right data-cat (newest first, as before;
# data-pin="1" ... "4" on a card: a fixed place at the front of its shelf)
SHELVES = [  # id, data-cat, heading (also in the menu and on the button), line under the heading
    ("synths", "synth", "SYNTHESIZERS", None),   # None: the line of the VST section
    ("instruments", "instrument", "INSTRUMENTS",
     "The real thing instead of a synth: flutes, sax, brass, woodwinds, church organ, grand piano, electric piano, timpani."),
    ("drums", "drum", "DRUM MACHINES", "Drum computers, drum synths and grooveboxes, from the warehouse to the eighties."),
]


def more(n, word):
    return (f'  <div class="shmore"><button type="button" aria-expanded="false" data-more="SHOW ALL {n} {word}">'
            f'<span>SHOW ALL {n} {word}</span> <i aria-hidden="true"></i></button></div>\n')


def pinned(cards):
    pin = lambda c: int((re.search(r'data-pin="(\d+)"', c[:c.index(">")]) or [0, 99])[1])
    return sorted(cards, key=pin)


def shelves(html):
    a, b = section(html, "vst")
    sec = html[a:b]
    line = re.search(r'<div class="sec-head">.*?<p>(.*?)</p>', sec, re.S).group(1)
    cards = re.findall(r'[ \t]*<article class="card".*?</article>\n?', sec, re.S)
    by = {}
    for c in cards:
        cat = re.search(r'data-cat="([^"]*)"', c[:c.index(">")])
        cat = cat.group(1) if cat else "synth"
        by.setdefault(cat if cat in ("drum", "instrument") else "synth", []).append(c)
    out_ = ['<section id="vst">\n']
    for sid, cat, head, text in SHELVES:
        cs = pinned(by.get(cat, []))
        if not cs:
            continue
        out_.append(f'<div class="shelf shut" id="{sid}">\n  <div class="sec-head">\n    <span class="idx">00</span><h2>{head} <small>{len(cs)}</small></h2>\n'
                    f'    <p>{text or line}</p>\n  </div>\n  <div class="grid plugins">\n' + "".join(cs) + "  </div>\n" + more(len(cs), head) + "</div>\n")
    if sum(len(x) for x in by.values()) != count(html, "vst"):
        raise SystemExit("shelves: a card got lost")
    html = html[:a] + "".join(out_) + "</section>\n\n" + html[b:]
    # effects and tools: the whole section is one shelf (its first grid gives the row)
    for sid, word in (("fx", "FX"), ("tools", "TOOLS"), ("fm1", "FM-1 MODS")):
        a, b = section(html, sid)
        sec, n = html[a:b], count(html, sid)
        sec = sec.replace(f'<section id="{sid}">', f'<section id="{sid}" class="shelf shut">', 1)
        sec = re.sub(r'(<h2>)([^<]*)(</h2>)', f"<h2>{word} <small>{n}</small></h2>", sec, count=1)
        cs = re.findall(r'[ \t]*<article class="card".*?</article>\n?', sec, re.S)
        for old, new in zip(cs, ["\0%d\0" % k for k in range(len(cs))]): sec = sec.replace(old, new, 1)
        for k, c in enumerate(pinned(cs)): sec = sec.replace("\0%d\0" % k, c, 1)
        i = sec.rindex("</section>")
        html = html[:a] + sec[:i] + more(n, word) + sec[i:] + html[b:]
    return html


# the newest plugins (by their first release, an update does not count) as copies of their cards, under a neon sign below P0RT4L
# (its tubes and letters: the script in index.html).
# NEW + 1: the page shows eight, nine where a row holds three
NEW = 8


def newest(html):
    try:
        repos = json.loads(Path("releases.json").read_text(encoding="utf-8")).get("repos", {})
    except (OSError, ValueError):
        return ""
    cards = []
    for sid in ("vst", "fx", "tools"):
        a, b = section(html, sid)
        for c in re.findall(r'[ \t]*<article class="card".*?</article>\n?', html[a:b], re.S):
            repo = re.search(r'data-repo="([^"]*)"', c[:c.index(">")])
            first = repo and (repos.get(repo.group(1)) or {}).get("first")
            if first:
                cards.append((first, sid, c))
    cards = sorted(cards, key=lambda x: x[0], reverse=True)[:NEW + 1]
    if len(cards) < NEW:
        return ""
    out_ = []
    for _, sid, c in cards:
        c = re.sub(r'\s(?:id|data-pin)="[^"]*"', "", c)     # (a copy: the card on its shelf keeps its name)
        out_.append(c.replace('<article class="card"', f'<article class="card" data-from="{sid}"', 1))
    names = [re.search(r"<h3>\s*([^<]*)", c).group(1).strip() for _, _, c in cards[:NEW]]
    led = "<span>" + "".join(f"{n}<i>///</i>" for n in names) + "FREE<i>///</i>NO ACCOUNT<i>///</i></span>"
    return (f'<section id="new">\n  <div class="nbox">\n  <div class="nhead"><h2>NEW</h2>'
            f'<p>Fresh out of the lab:<br>the newest plugins.</p></div>\n  <div class="grid plugins">\n' + "".join(out_)
            + f'  </div>\n  <div class="nled" aria-hidden="true"><div>{led}{led}</div></div>\n  </div>\n</section>\n\n')


# the main page
main = shelves(src)
b = section(main, "p0rt4l")[1]
main = main[:b] + newest(src) + main[b:]
for sid in SUBS:
    a, b = install_box(main, SUBS[sid][1])
    main = main[:a] + main[b:]
    if sid == "fm1":   # the mods stay on the main page too: a shelf at the very bottom, their own page tells how to install them
        a, b = section(main, sid)
        mods = main[a:b].rstrip().replace('<div class="grid fw">', '<div class="grid plugins fw">', 1)
        i = mods.rindex("</section>")
        mods = mods[:i] + '  <p class="morepg low"><a href="fm1/#install">How to install them &rarr;</a></p>\n</section>\n\n'
        main = drop(main, sid)
        end = max(m.end() for m in re.finditer(r"</section>\n*", main))
        main = main[:end] + mods + main[end:]
        continue
    main = drop(main, sid)
    main = main.replace(f'href="#{sid}"', f'href="{sid}/"')
    main = re.sub(r'<button type="button" data-f="%s">[^<]*</button>' % sid, '', main)
a, b = section(main, "tools")
main = main[:b] + ('<p class="morepg">Also here: <a href="mpc/">MPC plugins &rarr;</a></p>\n\n') + main[b:]
main = renumber(main)
(out / "index.html").write_text(main, encoding="utf-8")

# the two pages of their own
KEEP = {"install"}
for sid, (head, box, title, desc) in SUBS.items():
    p = src
    for other in re.findall(r'<section[^>]*\bid="([\w-]+)"', src):
        if other != sid and other not in KEEP:
            p = drop(p, other)
    # the install section: only this page's box
    for t in re.findall(r'<div class="box"[^>]*>\s*<h3>([^<]+)</h3>', p):
        if t != box:
            a, b = install_box(p, t)
            p = p[:a] + p[b:]
    # links: this page's own sections stay here, everything else goes to the main page
    here = {sid, "install"}
    p = re.sub(r'href="#([\w-]*)"', lambda m: f'href="{sid}/#{m.group(1)}"' if m.group(1) in here
               else f'href="{m.group(1)}/"' if m.group(1) in SUBS else ('href="./"' if not m.group(1) else f'href="./#{m.group(1)}"'), p)
    # the bar has no menu any more: the way back, on top
    other = next(o for o in SUBS if o != sid)
    a = section(p, sid)[0]
    p = (p[:a] + '<p class="morepg up"><a href="./">&larr; All plugins</a> <a href="%s/">%s &rarr;</a></p>\n' % (other, {"mpc": "MPC plugins", "fm1": "FM-1 mods"}[other]) + p[a:])
    p = p.replace("<head>", '<head>\n<base href="../">', 1)
    p = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", p, count=1)
    p = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, p, count=1)
    p = p.replace('content="https://swtdr34mz-afk.github.io/"', f'content="https://swtdr34mz-afk.github.io/{sid}/"')
    p = p.replace('<body', f'<body data-page="{sid}"', 1)
    p = renumber(p)
    (out / sid).mkdir(parents=True, exist_ok=True)
    (out / sid / "index.html").write_text(p, encoding="utf-8")
print("pages: index, " + ", ".join(SUBS))
