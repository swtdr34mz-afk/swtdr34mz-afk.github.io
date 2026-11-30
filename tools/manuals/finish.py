#!/usr/bin/env python3
"""(local tool) after addhelp.py: VERSION one minor up, CHANGES.md, a README line. finish.py <repo dir>"""
import re, sys, os
repo = sys.argv[1]
if os.path.exists(f'{repo}/VERSION'):
    v = open(f'{repo}/VERSION').read().strip()
else:                                          # (the version in CMakeLists.txt's project())
    cm = open(f'{repo}/CMakeLists.txt').read()
    v = re.search(r'^project\(\w+ VERSION ([0-9.]+)', cm, re.M).group(1)
a, b, *_ = (v.split('.') + ['0', '0'])[:3]
nv = f'{a}.{int(b) + 1}.0'
if os.path.exists(f'{repo}/VERSION'):
    open(f'{repo}/VERSION', 'w').write(nv + '\n')
else:
    open(f'{repo}/CMakeLists.txt', 'w').write(re.sub(r'^(project\(\w+ VERSION )[0-9.]+', lambda m: m.group(1) + nv, cm, count=1, flags=re.M))
notes = (f'## {nv}\nNew: TOOLTIPS. Hold the mouse over any knob, fader or button: its name and one line on what it does '
         '(the same words as in the new manual). New: the ? button: it opens the manual, and switches the tooltips off and on '
         'again (for all swtdr34mz plugins at once).\n\n')
ch = f'{repo}/CHANGES.md'
if os.path.exists(ch):
    t = open(ch).read()
    m = re.search(r'^## ', t, re.M)
    t = t[:m.start()] + notes + t[m.start():] if m else t.rstrip() + '\n\n' + notes
    open(ch, 'w').write(t)
else:
    open(ch, 'w').write('# Changes\n\nThe newest first.\n\n' + notes)
r = open(f'{repo}/README.md').read()
de = '- **Tooltips:** mit der Maus über einem Regler stehen bleiben: sein Name und eine Zeile, was er tut. Das **?** öffnet das Handbuch und schaltet die Tooltips aus und wieder an (für alle swtdr34mz-Plugins).'
en = '- **Tooltips:** hold the mouse over a control: its name and one line on what it does. The **?** opens the manual and switches the tooltips off and on (for all swtdr34mz plugins).'
if 'Tooltips:' not in r:
    m = re.search(r'^.*\*\*Rechtsklick[^\n]*(?:\n  [^\n]*)*', r, re.M)
    line = de
    if not m:
        m = re.search(r'^.*[Rr]ight[- ]click[^\n]*(?:\n  [^\n]*)*', r, re.M); line = en
    if m:
        pre = '' if m.group(0).lstrip().startswith('-') else '\n'
        r = r[:m.end()] + '\n' + pre + line + r[m.end():]
    else:
        r = r.rstrip() + '\n\n' + en + '\n'
    open(f'{repo}/README.md', 'w').write(r)
print(repo, v, '->', nv)
