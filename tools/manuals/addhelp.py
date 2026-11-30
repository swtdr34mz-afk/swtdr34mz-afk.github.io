#!/usr/bin/env python3
"""(local tool) tooltips and the ? button into a plugin: addhelp.py <repo dir> <manual slug> <cx> <cy> <d> <finder file>
<finder file>: the C++ lambda's body for tips.setFinder (gets juce::Component &c, juce::Point<int> pt; returns swtd::Found),
written into the editor's constructor in PluginEditor.cpp (where the plugin's control classes are known)."""
import re, shutil, subprocess, sys, os

repo, slug, cx, cy, d, finder_file = sys.argv[1:7]
src = os.path.join(repo, 'src')
shutil.copy('/home/claude/audit/SwtdHelp.h', src)
subprocess.run(['python3', '/home/claude/tools/man/tips.py', slug, os.path.join(src, 'TipsText.h')], check=True)
finder = open(finder_file).read().strip()

# the editor class and its files
hdr = cpp = cls = None
for root, _, files in os.walk(src):
    for f in files:
        if f.endswith('.h'):
            t = open(os.path.join(root, f)).read()
            m = re.search(r'class\s+(\w+)\s*(?:final\s*)?:\s*public\s+juce::AudioProcessorEditor', t)
            if m:
                hdr, cls = os.path.join(root, f), m.group(1)
for root, _, files in os.walk(src):
    for f in files:
        if f.endswith('.cpp') and re.search(rf'\b{cls}::{cls}\s*\(', open(os.path.join(root, f)).read()):
            cpp = os.path.join(root, f)
assert hdr and cpp, (hdr, cpp)

h = open(hdr).read()
if 'TipsText.h' not in h:
    h = h.replace('#pragma once\n', '#pragma once\n#include "TipsText.h"\n', 1)
    i = h.index(re.search(rf'class\s+{cls}\b', h).group(0))
    end = h.index('\n};', i)
    j = h.find('JUCE_DECLARE_NON_COPYABLE', i, end)
    if j < 0:
        j, ind = end + 1, '    '
        h = h[:j] + 'private:\n' + h[j:]; j += len('private:\n')
    else:
        ind = re.search(r'\n([ \t]*)JUCE_DECLARE_NON_COPYABLE', h[i:]).group(1)
    h = h[:j] + (f'/* tooltips (the control under the mouse: its name and the manual\'s line) and the ? button (SwtdHelp.h) */\n'
                 f'{ind}swtd::Tips tips {{ this, "{slug}", kTips }};\n{ind}swtd::HelpButton help {{ "{slug}" }};\n' + ('' if h[j:].startswith('}') else ind)) + h[j:]
    if re.search(r'\n\s*private:\s*\n(?:(?!public:|protected:).)*swtd::Tips tips', h[i:], re.S) is None and 'public:' in h[i:j]:
        pass
    open(hdr, 'w').write(h)

def body(text, start):
    """the index just after the '{' that opens the function at start, and the index of its closing '}'"""
    k = text.index('{', start)
    depth, i = 0, k
    while True:
        if text[i] == '{': depth += 1
        elif text[i] == '}':
            depth -= 1
            if depth == 0: return k + 1, i
        i += 1

c = open(cpp).read()
if 'tips.setFinder' not in c:
    m = re.search(rf'\b{cls}::{cls}\s*\(', c)
    # the constructor's body: past the initialiser list (the first '{' after the closing ')' of the parameters
    # that is not part of a brace-initialiser: we look for a line that is just '{')
    k = c.index('\n{', m.start())
    a, b = body(c, k)
    c = c[:b] + f'    addAndMakeVisible(help);\n    help.place({cx}f, {cy}f, {d}f);\n    tips.setFinder([this](juce::Component &c, juce::Point<int> pt) -> swtd::Found {{\n        juce::ignoreUnused(c, pt);\n        swtd::Found f;\n        {finder}\n        return f;\n    }});\n' + c[b:]
    m = re.search(rf'\bvoid\s+{cls}::resized\s*\(\s*\)', c)
    if m:
        a, b = body(c, m.end())
        c = c[:a] + f'\n    help.place({cx}f, {cy}f, {d}f);' + c[a:]
    else:
        print('NO resized() in', cpp, '- add help.place by hand')
    open(cpp, 'w').write(c)
print('ok', cls, hdr, cpp)
