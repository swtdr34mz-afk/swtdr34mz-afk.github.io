#!/usr/bin/env python3
"""(local tool) the offline manual inside a plugin: mantext.py <slug> <out ManualText.h>
Reads /tmp/man/json/<slug>.json (content.py / fmcontent.py) and writes the plain text of the manual - no pictures and no
P0TI lines - as swtd::ManLine rows for SwtdHelp.h's built-in manual (the "?" -> "Manual"). Kinds: 'H' chapter,
'S' sub-heading, 'P' paragraph, 'R' row (a = term, b = what it does)."""
import html, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen2 import ENV, MOUSE

slug, out = sys.argv[1], sys.argv[2]
m = json.loads(re.sub(r'\{\{(.)\}\}', r'\1', open(f'/tmp/man/json/{slug}.json').read()))   # (the glowing letters are the web manual's)
L = []

def clean(t):
    if not t:
        return ''
    t = re.sub(r'<br\s*/?>', '\n', str(t))
    t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'[ \t]+', ' ', html.unescape(t)).strip()

def add(k, a, b=''):
    a, b = clean(a), clean(b)
    if a or b:
        L.append((k, a, b))

add('P', m.get('lead'))
for c in m['chapters']:
    t = c['type']
    add('H', c.get('title'))
    if t == 'envelope':
        add('P', c.get('text', ENV[c.get('kind', 'adsr')][0]))
    elif t != 'html':
        add('P', c.get('text'))
    for pn in c.get('panels', []):
        add('R', ((pn.get('no') or '') + ' ' + (pn.get('title') or '')).strip(), pn.get('text'))
    for s in c.get('sections', []):
        add('S', s.get('title'))
        add('P', s.get('intro'))
        for a, b in s.get('rows', []):
            add('R', a, b)
    signs = list(c.get('signs') or [])
    if t == 'mouse':
        signs = [x for x in MOUSE if c.get('cc74', True) or x['icon'] != 'cc'] + c.get('more', [])
    for s in signs:
        add('R', s.get('title'), s.get('text'))
    for d in c.get('details', []):
        add('S', d.get('summary'))
        for a, b in d.get('rows', []):
            add('R', a, b)
        for g, items in d.get('list', []):
            add('R', g, ', '.join(clean(n) for n, r in items))
    if t == 'html':
        add('P', c.get('text'))
        add('P', c.get('html'))
add('P', m.get('disclaimer'))

def cs(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'

with open(out, 'w') as f:
    f.write(f'/* The offline manual of {m["name"]}: made by mantext.py from the homepage manual ({slug}) - do not edit. */\n')
    f.write('#pragma once\n#include "SwtdHelp.h"\n\n')
    f.write('static const swtd::ManLine kManual[] = {\n')
    for k, a, b in L:
        f.write(f"    {{ '{k}', {cs(a)}, {cs(b)} }},\n")
    f.write('    { 0, nullptr, nullptr }\n};\n')
print(len(L), 'lines ->', out)
