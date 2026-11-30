#!/usr/bin/env python3
"""The FM-1 mods' manuals: fmcontent.py <slug> writes /tmp/man/json/<slug>.json (pictures: fmshots.py)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import S, C

def P(tag, title, c, img, intro, rows):
    """a page of the mod: its button(s) as the tag, the screen as the picture, one row per knob"""
    return S(tag, title, c, img, intro, rows)

FM1 = {'type': 'imgtext', 'id': 'fm1', 'nav': 'The FM-1', 'title': 'The FM-1, in one picture', 'img': 'panel',
       'text': 'A mod turns your FM-1 into a different instrument. The hardware stays the same, so the controls always work the same way:',
       'signs': [{'icon': 'list', 'title': 'The two button rows', 'text': 'Each button opens a <b>page</b> on the screen. Press it again: often a second page.'},
                 {'icon': 'knob', 'title': 'KNOB1-4', 'text': 'Always the four things the screen shows, in the same order: left to right, top to bottom.'},
                 {'icon': 'updown', 'title': 'SELECT, PRESETS, ALGORITHM', 'text': 'The three endless knobs on the left. What they do depends on the mod: see below.'},
                 {'icon': 'hand', 'title': 'MASTER, OCT- / OCT+', 'text': 'Volume, and the keys an octave down or up.'}]}

INSTALL = [{'no': 'STEP 1', 'title': 'Install it', 'text': 'On the homepage, press <b>⚡ Install</b> on the mod\'s card. It installs straight from the browser over USB (Chrome or Edge). Or press <b>▶ Play</b> and try it in the browser first.'},
           {'no': 'STEP 2', 'title': 'Wake it up', 'text': None},
           {'no': 'STEP 3', 'title': 'Turn something', 'text': None}]

def fm_manual(slug, name, lead, hello, step2, step3, pages, extras, rules, nerd, *, idea=None, page_text=None,
              page_say=None, disclaimer='', play=None):
    start = [dict(INSTALL[0]), dict(INSTALL[1], text=step2), dict(INSTALL[2], text=step3)]
    if play:
        start[0]['text'] += f' <a href="{play}">▶ Play {name} in your browser</a>.'
    start[1]['img'] = 'home'
    ch = [{'type': 'strip', 'id': 'start', 'nav': 'Start', 'title': 'A sound in 10 seconds',
           'sayr': 'Three steps. You\'ll be making noise in ten seconds. I\'ll be here. Explaining. Forever.', 'panels': start},
          FM1]
    if idea:
        ch.append(dict(idea, type=idea.get('type', 'concept'), id='idea', nav=idea.get('nav', 'The idea')))
    ch.append({'type': 'sections', 'id': 'pages', 'nav': 'The pages', 'title': 'Page by page',
               'text': page_text or 'Every page as you see it on the screen. The tag says which button opens it.',
               'sayr': page_say or 'One button, one page, four knobs. Even I could do it. If I had a finger.',
               'sections': pages})
    ch.append({'type': 'signs', 'id': 'extras', 'nav': 'Tricks', 'title': 'Tricks', 'signs': extras})
    ch.append({'type': 'signs', 'id': 'rules', 'nav': 'Safety rules', 'title': 'Safety rules',
               'say': 'Safety rules. Written by a knob. Nobody reads them. I\'ve made my peace with that.', 'signs': rules})
    if nerd:
        ch.append({'type': 'nerd', 'id': 'nerds', 'nav': 'Nerd corner', 'title': 'Nerd corner', 'details': nerd})
    return {'slug': slug, 'name': name, 'lead': lead, 'hello': hello, 'hero': 'panel', 'chapters': ch,
            'kicker': 'An FM-1 mod. The manual nobody reads, read by a knob who explains it anyway.',
            'disclaimer': disclaimer or f'{name} by swtdr34mz, for the M-VAVE FM-1. Built on fm1-base by Charles Vestal.'}

SAVEFM = {'icon': 'save', 'title': 'SAVE', 'text': 'Saves your sound. Before you "just try one more thing". I\'ve seen how that ends.'}
OCT = {'icon': 'updown', 'title': 'OCT- / OCT+', 'text': 'The keys an octave down or up.'}
LOUDFM = {'icon': 'ear', 'warn': True, 'title': 'Headphones first', 'text': 'Start with MASTER low. Some of these get loud. On purpose.'}

M = {}
exec(open(os.path.join(os.path.dirname(__file__), 'fmtexts.py')).read())

if __name__ == '__main__':
    for slug in sys.argv[1:]:
        os.makedirs('/tmp/man/json', exist_ok=True)
        json.dump(M[slug], open(f'/tmp/man/json/{slug}.json', 'w'), ensure_ascii=False, indent=1)
        print('json', slug)
