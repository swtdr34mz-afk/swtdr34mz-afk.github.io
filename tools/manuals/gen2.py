#!/usr/bin/env python3
"""A plugin's manual page from its JSON: gen2.py <manual.json> <out dir>

The JSON: slug, name, kicker, lead, hero (an image name), hello (P0TI's first line), chapters (a list, see below),
disclaimer. Images are names of files in the out dir's img/ (webp). Text may hold <b>, <kbd>, <i>.

Chapters (each: type, id, nav, title, and the fields of its type):
  strip     text?, say?, sayr?, panels: [{no, title, text, img?}]
  concept   text, cards: [{l, small, c}], signs?, say?
  sections  text, img?, say?, sections: [{tag, title, c, img, intro, rows: [[name, text]]}]
  envelope  kind: "adsr" | "jd" | "ad", text, say?
  signs     text?, say?, sayr?, signs: [{icon, title, text, warn?}]
  imgtext   text, img, signs?, say?
  mouse     (the standard mouse tricks; cc74: false leaves that sign out), say?
  nerd      text?, details: [{summary, rows?: [[a, b]], list?: [[group, [[name, remark]]]]}]
"""
import html, json, os, re, sys

E = html.escape
POTI = '''<svg class="poti" viewBox="0 0 140 150" aria-hidden="true">
  <ellipse cx="70" cy="142" rx="40" ry="6" fill="#000" opacity=".5"/>
  <rect x="48" y="112" width="10" height="24" rx="4" fill="#2a2f34"/><rect x="82" y="112" width="10" height="24" rx="4" fill="#2a2f34"/>
  <rect x="40" y="131" width="22" height="9" rx="4.5" fill="#3a4148"/><rect x="78" y="131" width="22" height="9" rx="4.5" fill="#3a4148"/>
  <g class="arm"><path d="M114 74 q18 -10 16 -30" stroke="#2a2f34" stroke-width="8" stroke-linecap="round" fill="none"/><circle cx="130" cy="42" r="7" fill="#3a4148"/></g>
  <path d="M26 78 q-14 10 -10 26" stroke="#2a2f34" stroke-width="8" stroke-linecap="round" fill="none"/><circle cx="16" cy="106" r="7" fill="#3a4148"/>
  <circle cx="70" cy="70" r="50" fill="#1b1f23"/>
  <circle cx="70" cy="70" r="50" fill="none" stroke="#3b4248" stroke-width="7" stroke-dasharray="2.2 3.4"/>
  <circle cx="70" cy="70" r="38" fill="url(#capG)"/>
  <path d="M70 70 L70 34" stroke="#00f6ff" stroke-width="4" stroke-linecap="round"/>
  <g class="eyes"><circle cx="56" cy="68" r="11" fill="url(#eyeG)"/><circle cx="84" cy="68" r="11" fill="url(#eyeG)"/>
  <circle cx="56" cy="70" r="4" fill="#e9ffff"/><circle cx="84" cy="70" r="4" fill="#e9ffff"/></g>
  <path d="M43 66 q13 -8 26 2 V56 H43Z M71 68 q13 -10 26 -2 V56 H71Z" fill="#2a2f34"/>
  <path d="M43 66 q13 -8 26 2 M71 68 q13 -10 26 -2" stroke="#5c646b" stroke-width="2" fill="none"/>
  <path d="M60 92 q10 -5 20 0" stroke="#00f6ff" stroke-width="3" stroke-linecap="round" fill="none"/>
</svg>'''
DEFS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <radialGradient id="capG" cx="40%" cy="32%" r="70%"><stop offset="0" stop-color="#5c646b"/><stop offset=".55" stop-color="#2a2f34"/><stop offset="1" stop-color="#14171a"/></radialGradient>
  <radialGradient id="eyeG"><stop offset="0" stop-color="#e9ffff"/><stop offset=".35" stop-color="#00f6ff"/><stop offset="1" stop-color="#00f6ff00"/></radialGradient>
</defs></svg>'''

ICON = {
 'drag': '<rect x="20" y="8" width="24" height="48" rx="4" fill="none" stroke="currentColor" stroke-width="4"/><rect x="16" y="26" width="32" height="10" rx="2" fill="currentColor"/><path d="M8 18 l4-8 4 8M8 46 l4 8 4-8" stroke="currentColor" stroke-width="3" fill="none"/>',
 'shift': '<path d="M32 8 L56 34 H42 V56 H22 V34 H8 Z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/>',
 'dbl': '<rect x="16" y="6" width="32" height="52" rx="16" fill="none" stroke="currentColor" stroke-width="4"/><path d="M32 6 V26 M16 26 H48" stroke="currentColor" stroke-width="4"/><text x="40" y="22" font-size="13" font-weight="900" fill="currentColor">2x</text>',
 'wheel': '<rect x="16" y="6" width="32" height="52" rx="16" fill="none" stroke="currentColor" stroke-width="4"/><rect x="29" y="14" width="6" height="12" rx="3" fill="currentColor"/>',
 'right': '<rect x="16" y="6" width="32" height="52" rx="16" fill="none" stroke="currentColor" stroke-width="4"/><path d="M32 6 V26 H48 V22 A16 16 0 0 0 32 6Z" fill="currentColor"/>',
 'cc': '<circle cx="32" cy="32" r="22" fill="none" stroke="currentColor" stroke-width="4"/><text x="32" y="38" text-anchor="middle" font-size="17" font-weight="900" fill="currentColor">74</text>',
 'save': '<path d="M10 8 H46 L56 18 V56 H10 Z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/><rect x="20" y="8" width="20" height="14" fill="currentColor"/><rect x="18" y="34" width="28" height="16" fill="none" stroke="currentColor" stroke-width="3"/>',
 'hide': '<path d="M6 32 Q32 8 58 32 Q32 56 6 32Z" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="32" cy="32" r="7" fill="currentColor"/><path d="M10 54 L54 10" stroke="currentColor" stroke-width="5"/>',
 'zoom': '<circle cx="26" cy="26" r="16" fill="none" stroke="currentColor" stroke-width="5"/><path d="M38 38 L56 56" stroke="currentColor" stroke-width="7" stroke-linecap="round"/>',
 'phone': '<rect x="18" y="4" width="28" height="56" rx="5" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="32" cy="51" r="3" fill="currentColor"/><path d="M44 16 q10 8 0 16 M50 10 q18 14 0 28" stroke="currentColor" stroke-width="3" fill="none"/>',
 'resize': '<path d="M10 54 L54 10 M34 10 H54 V30 M10 34 V54 H30" stroke="currentColor" stroke-width="5" fill="none" stroke-linejoin="round"/>',
 'ear': '<path d="M20 40 q-8 -26 14 -30 q20 -2 20 18 q0 12 -10 16 q-6 3 -6 12 q0 8 -9 8" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>',
 'fire': '<path d="M32 4 q14 16 10 28 q8 -4 8 -12 q10 18 -2 32 q-8 10 -16 10 q-16 0 -20 -16 q-4 -14 8 -26 q2 10 8 12 q-6 -16 4 -28Z" fill="currentColor"/>',
 'hand': '<path d="M22 58 V24 q0 -6 5 -6 q5 0 5 6 V8 q0 -6 5 -6 q5 0 5 6 v28 q4 -6 8 -3 q4 3 0 9 l-10 16 Z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/>',
 'folder': '<path d="M6 16 H26 L32 22 H58 V54 H6 Z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/>',
 'list': '<path d="M14 16 H54 M14 32 H54 M14 48 H54" stroke="currentColor" stroke-width="5" stroke-linecap="round"/><circle cx="7" cy="16" r="3" fill="currentColor"/><circle cx="7" cy="32" r="3" fill="currentColor"/><circle cx="7" cy="48" r="3" fill="currentColor"/>',
 'arrows': '<path d="M14 32 L28 20 V44Z M50 32 L36 20 V44Z" fill="currentColor"/>',
 'updown': '<path d="M32 12 L44 26 H20Z M32 52 L44 38 H20Z" fill="currentColor"/>',
 'voices': '<circle cx="20" cy="22" r="8" fill="currentColor"/><circle cx="44" cy="22" r="8" fill="currentColor"/><path d="M6 54 q14 -22 28 0 M30 54 q14 -22 28 0" stroke="currentColor" stroke-width="5" fill="none"/>',
 'split': '<rect x="6" y="20" width="52" height="28" rx="3" fill="none" stroke="currentColor" stroke-width="4"/><path d="M26 14 V54" stroke="currentColor" stroke-width="5" stroke-dasharray="5 4"/>',
 'syx': '<rect x="10" y="14" width="44" height="36" rx="4" fill="none" stroke="currentColor" stroke-width="4"/><text x="32" y="38" text-anchor="middle" font-size="14" font-weight="900" fill="currentColor">.syx</text>',
 'seq': '<rect x="6" y="24" width="10" height="16" fill="currentColor"/><rect x="20" y="24" width="10" height="16" fill="none" stroke="currentColor" stroke-width="3"/><rect x="34" y="24" width="10" height="16" fill="currentColor"/><rect x="48" y="24" width="10" height="16" fill="none" stroke="currentColor" stroke-width="3"/>',
 'dice': '<rect x="10" y="10" width="44" height="44" rx="8" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="22" cy="22" r="4" fill="currentColor"/><circle cx="42" cy="42" r="4" fill="currentColor"/><circle cx="32" cy="32" r="4" fill="currentColor"/>',
 'clock': '<circle cx="32" cy="32" r="24" fill="none" stroke="currentColor" stroke-width="4"/><path d="M32 16 V32 L44 40" stroke="currentColor" stroke-width="4" fill="none" stroke-linecap="round"/>',
 'chord': '<circle cx="18" cy="44" r="7" fill="currentColor"/><circle cx="32" cy="34" r="7" fill="currentColor"/><circle cx="46" cy="24" r="7" fill="currentColor"/><path d="M25 44 V12 M39 34 V8 M53 24 V6" stroke="currentColor" stroke-width="3"/>',
 'eye': '<path d="M6 32 Q32 8 58 32 Q32 56 6 32Z" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="32" cy="32" r="8" fill="currentColor"/>',
 'drum': '<ellipse cx="32" cy="22" rx="24" ry="9" fill="none" stroke="currentColor" stroke-width="4"/><path d="M8 22 V44 q24 14 48 0 V22" fill="none" stroke="currentColor" stroke-width="4"/>',
 'knob': '<circle cx="32" cy="34" r="20" fill="none" stroke="currentColor" stroke-width="4"/><path d="M32 34 L32 18" stroke="currentColor" stroke-width="5" stroke-linecap="round"/><path d="M14 54 l-4 4 M50 54 l4 4" stroke="currentColor" stroke-width="4"/>',
 'mpc': '<rect x="8" y="8" width="48" height="48" rx="5" fill="none" stroke="currentColor" stroke-width="4"/><rect x="16" y="30" width="9" height="9" fill="currentColor"/><rect x="28" y="30" width="9" height="9" fill="currentColor"/><rect x="40" y="30" width="9" height="9" fill="currentColor"/><rect x="16" y="42" width="9" height="9" fill="currentColor"/><rect x="28" y="42" width="9" height="9" fill="currentColor"/><rect x="40" y="42" width="9" height="9" fill="currentColor"/><rect x="16" y="14" width="33" height="10" fill="none" stroke="currentColor" stroke-width="3"/>',
}

def sign(icon):
    return f'<div class="sign"><svg viewBox="0 0 64 64" aria-hidden="true">{ICON[icon]}</svg></div>'

def say(text, right=False):
    return f'<div class="say{" r" if right else ""}">{POTI}<div class="bubble">{text}</div></div>'

def signs(lst):
    return '<div class="signs">' + ''.join(
        f'<div class="sg{" warn" if s.get("warn") else ""}">{sign(s["icon"])}<div><b>{s["title"]}</b><span>{s["text"]}</span></div></div>'
        for s in lst) + '</div>'

def img(name, alt, cls=''):
    return f'<img{(" class=" + chr(34) + cls + chr(34)) if cls else ""} src="img/{name}.webp" alt="{E(alt)}" loading="lazy">'

def p(text):
    return f'<p>{text}</p>' if text else ''

def sayblocks(c):
    o = ''
    if c.get('say'):
        o += say(c['say'])
    if c.get('sayr'):
        o += say(c['sayr'], True)
    return o

ENV = {
 'adsr': ('A sound\'s life after you press a key: <b>A</b>ttack (how fast it starts), <b>D</b>ecay (how fast it falls), <b>S</b>ustain (the level while you hold the key), <b>R</b>elease (how long it fades after you let go).',
  '''<svg viewBox="0 0 900 300" role="img" aria-label="An ADSR envelope: attack rises, decay falls to the sustain level, which holds while the key is down, release falls to zero">
    <line x1="40" y1="250" x2="870" y2="250" stroke="#ffffff30" stroke-width="2"/><rect x="330" y="40" width="330" height="220" fill="#00f6ff0c"/>
    <text x="495" y="285" text-anchor="middle" fill="#8fb0b2" style="font-size:16px">key held down</text>
    <polyline points="40,250 170,50 330,140 660,140 860,250" fill="none" stroke="#e48a33" stroke-width="6" stroke-linejoin="round"/>
    <g fill="#e6fbfc"><circle cx="170" cy="50" r="8"/><circle cx="330" cy="140" r="8"/><circle cx="660" cy="140" r="8"/><circle cx="860" cy="250" r="8"/></g>
    <g fill="#ffd23f"><text x="80" y="140">ATTACK</text><text x="255" y="78">DECAY</text><text x="440" y="125">SUSTAIN</text><text x="745" y="182">RELEASE</text></g></svg>'''),
 'ad': ('A drum sound\'s life is short: <b>attack</b> (the hit) and <b>decay</b> (how long it rings). No sustain. Drums don\'t wait for you.',
  '''<svg viewBox="0 0 900 300" role="img" aria-label="An attack-decay envelope: a fast rise and a long fall">
    <line x1="40" y1="250" x2="870" y2="250" stroke="#ffffff30" stroke-width="2"/>
    <path d="M40 250 L90 50 Q300 230 860 248" fill="none" stroke="#e48a33" stroke-width="6" stroke-linejoin="round"/>
    <circle cx="90" cy="50" r="8" fill="#e6fbfc"/>
    <g fill="#ffd23f"><text x="20" y="150">ATTACK</text><text x="360" y="200">DECAY: short = tight, long = boom</text></g></svg>'''),
 'jd': ('An envelope says how something changes after you press a key. <b>T</b> = time (how long), <b>L</b> = level (how far). <b>LS</b> is the level while you hold the key. After you let go, the last time fades it out.',
  '''<svg viewBox="0 0 900 300" role="img" aria-label="An envelope: T1 rises to L1, T2 falls to L2, T3 to the sustain level LS, which holds while the key is down, then T4 falls to L4">
    <line x1="40" y1="250" x2="870" y2="250" stroke="#ffffff30" stroke-width="2"/><rect x="430" y="40" width="250" height="220" fill="#00f6ff0c"/>
    <text x="555" y="285" text-anchor="middle" fill="#8fb0b2" style="font-size:16px">key held down</text>
    <polyline points="40,250 160,50 280,120 430,150 680,150 860,250" fill="none" stroke="#e48a33" stroke-width="6" stroke-linejoin="round"/>
    <g fill="#e6fbfc"><circle cx="160" cy="50" r="8"/><circle cx="280" cy="120" r="8"/><circle cx="430" cy="150" r="8"/><circle cx="680" cy="150" r="8"/><circle cx="860" cy="250" r="8"/></g>
    <g fill="#ffd23f"><text x="90" y="135">T1</text><text x="215" y="70">T2</text><text x="345" y="122">T3</text><text x="770" y="185">T4</text></g>
    <g fill="#00f6ff"><text x="150" y="32">L1</text><text x="290" y="108">L2</text><text x="545" y="135">LS</text><text x="840" y="232">L4</text></g></svg>'''),
}

MOUSE = [
 {'icon': 'drag', 'title': 'Drag', 'text': 'Up and down moves a knob or slider.'},
 {'icon': 'shift', 'title': 'Shift + drag', 'text': 'Fine moves. For surgeons, and people with fingers.'},
 {'icon': 'dbl', 'title': 'Double-click', 'text': 'Back to the default value.'},
 {'icon': 'wheel', 'title': 'Mouse wheel', 'text': 'Small steps.'},
 {'icon': 'right', 'title': 'Right-click', 'text': 'Your DAW\'s menu: <b>MIDI Learn</b>, automation.'},
 {'icon': 'cc', 'title': 'MIDI CC 74', 'text': 'Moves the cutoff around where the knob is, without grabbing it.'},
]

def chapter(c):
    t = c['type']
    head = f'<h2>{c["title"]}</h2>'
    if t == 'strip':
        panels = ''.join(f'<div class="panel"><span class="no">{E(x["no"])}</span><h3>{x["title"]}</h3><p>{x["text"]}</p>'
                         + (img(x['img'], x.get('alt', x['title'])) if x.get('img') else '') + '</div>' for x in c['panels'])
        body = head + p(c.get('text')) + sayblocks(c) + f'<div class="strip">{panels}</div>'
    elif t == 'concept':
        cards = ''.join(f'<div class="tone" style="--c:{x["c"]}"><div class="l">{E(x["l"])}</div><small>{x["small"]}</small></div>' for x in c['cards'])
        n = len(c['cards'])
        body = (f'<div class="two"><div>{head}{p(c["text"])}<div class="tones" style="--n:{min(n, 4)}">{cards}</div>'
                + (signs(c['signs']) if c.get('signs') else '') + f'</div><div>{sayblocks(c)}</div></div>')
    elif t == 'sections':
        secs = []
        for s in c['sections']:
            rows = ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in s['rows'])
            secs.append(f'<article class="sec" style="--c:{s["c"]}"><header><span class="tag">{E(s["tag"])}</span><h3>{s["title"]}</h3></header>'
                        f'<p class="intro">{s["intro"]}</p>' + (img(s['img'], 'The ' + s['tag'] + ' section') if s.get('img') else '')
                        + f'<ul class="rows">{rows}</ul></article>')
        body = head + p(c.get('text')) + (img(c['img'], 'The whole panel') if c.get('img') else '') + sayblocks(c) + '<div class="secs">' + ''.join(secs) + '</div>'
    elif t == 'envelope':
        txt, svg = ENV[c.get('kind', 'adsr')]
        body = head + p(c.get('text', txt)) + f'<div class="env">{svg}</div>' + sayblocks(c)
    elif t == 'signs':
        body = head + p(c.get('text')) + sayblocks(c) + signs(c['signs'])
    elif t == 'imgtext':
        body = (f'<div class="two"><div>{head}{p(c["text"])}' + (signs(c['signs']) if c.get('signs') else '')
                + f'</div><div>{img(c["img"], c["title"])}{sayblocks(c)}</div></div>')
    elif t == 'mouse':
        ms = [m for m in MOUSE if c.get('cc74', True) or m['icon'] != 'cc'] + c.get('more', [])
        body = head + sayblocks(c) + signs(ms)
    elif t == 'nerd':
        ds = []
        for d in c['details']:
            inner = ''
            if d.get('rows'):
                inner += '<table class="stack"><thead><tr><th>Thing</th><th>What it does</th></tr></thead><tbody>' + ''.join(
                    f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in d['rows']) + '</tbody></table>'
            if d.get('list'):
                inner += '<div class="wl">' + ''.join(
                    f'<div class="wg"><h4>{E(g)} <small>{len(items)}</small></h4><ul>' + ''.join(
                        f'<li><b>{E(n)}</b>{(" <span>" + E(r) + "</span>") if r else ""}</li>' for n, r in items) + '</ul></div>'
                    for g, items in d['list']) + '</div>'
            ds.append(f'<details><summary>{d["summary"]}</summary>{inner}</details>')
        body = head + p(c.get('text', 'Everything else, for when you want to know exactly. Click to open.')) + ''.join(ds)
    elif t == 'html':
        body = head + p(c.get('text')) + sayblocks(c) + c['html']
    else:
        raise ValueError(t)
    return f'<section class="band{" dots" if c.get("dots") else ""}" id="{c["id"]}"><div class="wrap">{body}</div></section>'

def build(m):
    css = open(os.path.dirname(os.path.abspath(__file__)) + '/style.css.txt').read()
    css = css.replace('.tones{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))', '.tones{display:grid;grid-template-columns:repeat(var(--n,4),minmax(0,1fr))')
    stack = open(os.path.dirname(os.path.abspath(__file__)) + '/stackjs.txt').read()
    chs = m['chapters']
    for i, c in enumerate(chs):
        c['dots'] = i % 2 == 1
    nav = ''.join(f'<a href="#{c["id"]}">{E(c["nav"])}</a>' for c in chs)
    body = '\n'.join(chapter(c) for c in chs)
    tagline = m.get('lead', '')
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(m["name"])}: free plugin manual | swtdr34mz</title>
<meta name="description" content="{E((m["lead"] if len(m["lead"]) <= 158 else m["lead"][:155].rsplit(" ", 1)[0] + "..."))}">
<link href="/fonts/fonts.css" rel="stylesheet">
{css}
{stack}
</head>
<body>
{DEFS}
<header class="band hero dots">
  <div class="wrap">
    <div class="kicker">{m.get("kicker", "The manual nobody reads. Read by a knob who explains it anyway.")}</div>
    <h1>{E(m["name"])} <span>manual</span></h1>
    {img(m["hero"], "The " + m["name"] + " panel", "rack")}
    <p class="lead">{tagline}</p>
    {say(m["hello"])}
  </div>
</header>
<nav class="toc" aria-label="Chapters"><div class="row">{nav}</div></nav>
<main>
{body}
</main>
<footer class="band end">
  <div class="wrap">
    <h2>Still stuck?</h2>
    {say(m.get("bye", "Ask on Discord. Real humans with real hands. Lucky them. I'll be here when the next synth comes out. There's always a next synth."))}
    <a class="btn solid" href="https://discord.gg/QEp8KqBcdG">Ask on Discord</a>
    <a class="btn" href="https://swtdr34mz-afk.github.io/">All plugins</a>
    <a class="btn" href="../">All manuals</a>
    <a class="btn" href="https://ko-fi.com/swtdr34mz">Buy me a coffee</a>
    <p class="small" style="margin:18px auto 0">{m.get("disclaimer", "")}</p>
  </div>
<p style="margin:14px 0 0;font-size:13px;opacity:.75"><a href="/impressum.html">Impressum</a> · <a href="/datenschutz.html">Datenschutz / Privacy</a></p>
</footer>
</body>
</html>
'''

if __name__ == '__main__':
    m = json.load(open(sys.argv[1]))
    page = build(m)
    page = re.sub(r'\{\{(.)\}\}', r'<b class="glow">\1</b>', page)   # letters that glow a little hotter (hidden codes)
    open(sys.argv[2] + '/index.html', 'w').write(page)
    print('ok', m['slug'], len(page))
