#!/usr/bin/env python3
"""(local tool) the tooltips' words from a manual: tips.py <slug> <out TipsText.h>
Every row of the manual's panel sections ('CUTOFF, RESONANCE' : 'Brightness; whistle.') becomes one entry a label
('CUTOFF': 'Brightness.', 'RESONANCE': 'Whistle.'); keys as SwtdHelp.h's describe() normalises them."""
import html, json, re, sys

slug, out = sys.argv[1], sys.argv[2]
m = json.loads(re.sub(r'\{\{(.)\}\}', r'\1', open(f'/tmp/man/json/{slug}.json').read()))   # (the glowing letters are the web manual's)

def norm(s):
    s = s.upper()
    for ch in '_-/.:':
        s = s.replace(ch, ' ')
    s = ''.join(c for c in s if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 +>&')
    return re.sub(' +', ' ', s).strip()

def clean(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t).strip()
    return t

def sentence(t):
    t = re.sub(r'^(and|or)\s+', '', t.strip(), flags=re.I).rstrip('.;,')
    if not t:
        return ''
    return t[0].upper() + t[1:] + '.'

tips, seen = {}, {}
def put(k, t, tag):
    k = norm(k)
    if not k or not t or len(k) > 40:
        return
    for key in (norm(tag + ' ' + k), k):
        seen.setdefault(key, set()).add(t)
        tips.setdefault(key, t)

for ch in m['chapters']:
    for sg in ch.get('signs', []):
        if sg['title'] == 'VOICE LIMIT':          # (a card, not a row of the panel's: the same line in every synth)
            put('VOICE LIMIT', 'Never more voices than this at once: less CPU. Kept with your project, not with the sound.', '')
    for sec in ch.get('sections', []):
        for label, text in sec.get('rows', []):
            label, text = clean(label), clean(text)
            if re.search(r'\b([Cc]lick|[Dd]rag|[Hh]old|[Pp]ress|[Ss]hift|[Rr]ight-click|[Dd]ouble-click|[Kk]eys?)\b', label) and ',' not in label:
                continue                         # (how-to rows, not controls: a control's label is in capitals, KEY HOLD)
            labels = [l.strip() for l in re.split(r',| / ', label) if l.strip()]
            parts = [p.strip() for p in re.split(r';\s*', text.rstrip('.')) if p.strip()]
            tag = clean(sec.get('tag', ''))
            commas = [p.strip() for p in re.split(r',\s*', text.rstrip('.')) if p.strip()]
            if len(commas) == len(labels) - 1 and ' and ' in commas[-1]:
                commas = commas[:-1] + [x.strip() for x in commas[-1].rsplit(' and ', 1)]
            if len(labels) == 1:
                put(labels[0], sentence(text), tag)
            elif len(parts) == len(labels):
                for l, p in zip(labels, parts):
                    put(l, sentence(p), tag)
            elif len(commas) == len(labels):
                for l, p in zip(labels, commas):
                    put(l, sentence(p), tag)
            elif len(labels) > 1 and len(sents := [x.strip() for x in re.split(r'(?<=\.)\s+', text) if x.strip()]) == len(labels):
                for l, p in zip(labels, sents):
                    put(l, sentence(p), tag)
            elif len(labels) == 2 and len(parts) == 1:
                for l in labels:
                    put(l, sentence(text), tag)
            else:                                # (no line of its own: but the label is taken here)
                for l in labels:
                    seen.setdefault(norm(l), set()).add('?' + tag)
tips = {k: t for k, t in tips.items() if len(seen[k]) == 1}      # (a label that means different things: no line)

if m.get('tips'):                        # (words of their own, by the controls' full names: they replace the rows')
    tips = {norm(k): clean(t) for k, t in m['tips'].items()}

def c(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

with open(out, 'w') as f:
    f.write(f'/* the tooltips\' words, from the {m["name"]} manual (swtdr34mz-afk.github.io/manuals/{slug}/).\n'
            '   Made by the manual tools: edit the manual\'s words there, not here. */\n#pragma once\n#include "SwtdHelp.h"\n\n')
    f.write('static const swtd::TipText kTips[] = {\n')
    for k, t in tips.items():
        f.write(f'    {{ {c(k)}, u8{c(t)} }},\n')
    if not tips:
        f.write('    { "", "" },\n')
    f.write('};\n')
print(slug, len(tips))
