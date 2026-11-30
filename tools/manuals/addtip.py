#!/usr/bin/env python3
"""(local tool) a public tip() into control classes of a .cpp: addtip.py <file> <Class>=<expression> ...
tip() returns swtd::Found with .param = the expression (the same one the class gives the host's right-click menu)."""
import re, sys
path = sys.argv[1]
s = open(path).read()
for arg in sys.argv[2:]:
    cls, expr = arg.split('=', 1)
    lab = ''
    if '|' in expr:
        expr, lab = expr.split('|', 1)
    m = re.search(r'\n(struct|class)\s+' + cls + r'\b[^\n{;]*\s*\{', s)
    assert m, cls
    # the class's closing "\n};" (the first one at column 0 after it)
    end = s.index('\n};', m.end())
    add = ('\npublic:\n    /* the tooltip\'s parameter (SwtdHelp.h): as the host\'s right-click menu has it */\n'
           f'    swtd::Found tip() {{ swtd::Found f; f.param = {expr};' + (f' f.label = {lab};' if lab else '') + ' return f; }')
    if 'swtd::Found tip()' not in s[m.end():end]:
        s = s[:end] + add + s[end:]
    print(cls, 'ok')
open(path, 'w').write(s)
