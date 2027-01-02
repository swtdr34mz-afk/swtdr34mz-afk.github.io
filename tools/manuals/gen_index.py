# (local tool) the manuals' index page: gen_index.py <site dir>
# reads every <site>/<slug>/ that has an index.html and /tmp/man/json/<slug>.json, writes <site>/index.html
# and a small thumb.webp per manual
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen2 import E, DEFS, say
from PIL import Image

site = sys.argv[1]
ORDER = ['lapidar', 'badumtsss', 'gaensehaut', 'molloch', 'brummbaer', 'windbeutel', 'luftgitarre', 'engelbert', 'saitensprung', 'doedel', 'droehnt', 'peter-maier', 'hatschi', 'trauerkloss', 'klapperschlange', 'wuestenwind', 'pequod', 'heisse-luft', 'heiligs-blechle', 'heilandzack', 'fluegelschlag', 'pustekuchen', 'nachteule', 'papagei', 'vorspiel', 'ar5ch', 'heulsuse', 'ba-55-vst', 'problem-6-vst', 'aria', 'solaris-23', 'drohne', 'holzweg', 'uboot', 'nique-d0', 'reeves', 'fake5', 'pipapo', 'gala_sh-1t', 'treegone',
         'hydrate', 'hartermist', 'konsequent-37', 'ulis-dmna', 'fikh-st', 'jd-nein', 'dr34mless', 'schultz', 'kirre', 'matratze', 'super-gemein', 'yr-1998',
         'problem-12', 'unfassbar-m', 'superlova', 'oase', 'oberbuergermeister', 'fr4nky', 'szpieg', 'ponyhof', 'stablo9000', 'diggatoni',
         'rindviech', 'dicht', 'hexer', 'mf-franzb-r', 'drumfruit', 'hexenkessel', 'dampf', 'pilsner-23', 't000r', 'herzrasen', 'dauerwelle', 'hd-0815', 'collapse-vst',
         'schall-raum', 'dreckschleuder', 'replikant', 'mutprobe', 'kornkreis',
         'c0pyc4t', 'h4nd', 'str34m1x', 'br41nrod', 'v0ln4', 't0x1c', 'r3w1nd', 'pump3', 'cl0n3', 'r3pl1c4', 'sync0p', 'v0lt', 'sl1d3', 'm1cr0',
         'gargoyle', 'fikh-s', 'ba-55', 'monsun', 'rand', 'offworld', 'problem-6', 'grain_piano', 'collapse',
         'six_machines', 'stranger_synth', 'insert_coin', 'chord_run']
from collection import PACKS
COLL = [s for q in PACKS for s in q]
ORDER[ORDER.index('kornkreis') + 1:ORDER.index('kornkreis') + 1] = COLL
CAT = {'rindviech': 'drum', 'dicht': 'drum', 'collapse-vst': 'drum', 'mf-franzb-r': 'drum', 'drumfruit': 'drum', 'hexenkessel': 'drum', 'dampf': 'drum', 'pilsner-23': 'drum', 't000r': 'drum', 'herzrasen': 'drum', 'dauerwelle': 'drum', 'hd-0815': 'drum',
       'schall-raum': 'fx', 'replikant': 'fx', 'kornkreis': 'fx', 'mutprobe': 'fx', 'c0pyc4t': 'tool', 'h4nd': 'tool', 'str34m1x': 'tool', 'dreckschleuder': 'fx', 'timezone': 'fx'}
CAT.update({k: 'fx' for k in COLL})
CAT.update({k: 'tool' for k in ['br41nrod', 'v0ln4', 't0x1c', 'r3w1nd', 'pump3', 'cl0n3', 'r3pl1c4', 'sync0p', 'v0lt', 'sl1d3', 'm1cr0']})
CAT.update({k: 'fm1' for k in ['gargoyle', 'fikh-s', 'ba-55', 'monsun', 'rand', 'offworld', 'problem-6', 'grain_piano', 'collapse', 'six_machines', 'stranger_synth', 'insert_coin', 'chord_run']})
CAT.update({k: 'instr' for k in ['lapidar', 'badumtsss', 'gaensehaut', 'molloch', 'brummbaer', 'windbeutel', 'luftgitarre', 'engelbert', 'saitensprung', 'doedel', 'droehnt', 'peter-maier', 'hatschi', 'trauerkloss', 'klapperschlange', 'wuestenwind', 'pequod', 'heisse-luft', 'heiligs-blechle', 'heilandzack', 'fluegelschlag', 'pustekuchen', 'nachteule', 'grain-piano-vst']})
GROUPS = [('synth', 'Synths'), ('instr', 'Instruments'), ('drum', 'Drum machines'), ('fx', 'Effects'), ('tool', 'Audio tools'), ('fm1', 'FM-1 mods')]

cards = {g: [] for g, _ in GROUPS}
for slug in ORDER:
    if not os.path.exists(f'{site}/{slug}/index.html'):
        continue
    m = json.load(open(f'/tmp/man/json/{slug}.json'))
    src = f'{site}/{slug}/img/{m.get("hero", "full")}.webp'
    th = f'{site}/{slug}/img/thumb.webp'
    im = Image.open(src).convert('RGB')
    im.thumbnail((640, 640))
    im.save(th, 'WEBP', quality=82)
    lead = m.get('lead', '')
    cards[CAT.get(slug, 'synth')].append(
        f'<a class="mcard" href="{slug}/"><img src="{slug}/img/thumb.webp" alt="{E(m["name"])} panel" loading="lazy">'
        f'<span class="mname">{E(m["name"])}</span><span class="mlead">{lead}</span></a>')

body = ''.join(
    f'<section class="band{" dots" if i % 2 else ""}"><div class="wrap"><h2>{t}</h2><div class="mgrid">{"".join(cards[g])}</div></div></section>'
    for i, (g, t) in enumerate(GROUPS) if cards[g])
css = open(os.path.join(os.path.dirname(__file__), 'style.css.txt')).read()
extra = '''<style>
.mgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px;margin-top:18px}
.mcard{display:flex;flex-direction:column;gap:8px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px;color:var(--text);text-decoration:none;transition:transform .15s,border-color .15s}
.mcard:hover,.mcard:focus-visible{transform:translateY(-3px);border-color:var(--cyan)}
.mcard img{aspect-ratio:16/9;object-fit:cover;width:100%}
.mname{font-family:Anton,Impact,sans-serif;font-size:26px;letter-spacing:.01em}
.mlead{font-size:14px;color:var(--muted);line-height:1.45}
.msbox{display:flex;justify-content:center;padding-top:36px}
.msearch{display:block;width:100%;max-width:560px;margin:0 auto;text-align:center;padding:12px 16px;font:inherit;font-size:16px;color:var(--text);background:var(--panel);border:1px solid var(--line);border-radius:10px;outline:none}
.msearch:focus{border-color:var(--cyan)}
.mnone{margin:24px auto;opacity:.75}
.mcard[hidden],main section[hidden],.mnone[hidden]{display:none!important}
</style>'''
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Manuals | swtdr34mz</title>
<meta name="description" content="Short manuals with pictures for every swtdr34mz plugin, read by a tired knob called P0TI.">
<link href="/fonts/fonts.css" rel="stylesheet">
{css}
{extra}
</head>
<body>
{DEFS}
<header class="band hero dots">
  <div class="wrap">
    <div class="kicker">One manual per plugin. Short ones. With pictures.</div>
    <h1>The <span>manuals</span></h1>
    {say("Hi. I'm <b>P0TI</b>. I explain all of these. Every single one. I can't play any of them. Pick one, I'll be waiting inside.")}
  </div>
</header>
<main>
<div class="wrap msbox"><input class="msearch" id="msearch" type="search" placeholder="Find a manual: name or original synth…" aria-label="Search manuals" autocomplete="off"></div>
{body}
<p class="wrap mnone" id="mnone" hidden>Nothing found. Try the original's name, like "Prophet" or "Moog".</p>
<script>
(() => {{
  const q = document.getElementById('msearch'), none = document.getElementById('mnone');
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ');
  const cards = [...document.querySelectorAll('.mcard')].map(c => [c, norm(c.textContent + ' ' + c.getAttribute('href'))]);
  q.addEventListener('input', () => {{
    const words = norm(q.value).split(' ').filter(Boolean);
    let hits = 0;
    for (const [c, t] of cards) {{ const on = words.every(w => t.includes(w)); c.hidden = !on; hits += on; }}
    document.querySelectorAll('main section').forEach(s => s.hidden = !s.querySelector('.mcard:not([hidden])'));
    none.hidden = hits > 0;
  }});
}})();
</script>
</main>
<footer class="band end">
  <div class="wrap">
    <a class="btn solid" href="https://swtdr34mz-afk.github.io/">All plugins</a>
    <a class="btn" href="https://discord.gg/QEp8KqBcdG">Discord</a>
    <a class="btn" href="https://ko-fi.com/swtdr34mz">Buy me a coffee</a>
  </div>
<p style="margin:14px 0 0;font-size:13px;opacity:.75"><a href="/impressum.html">Impressum</a> · <a href="/datenschutz.html">Datenschutz / Privacy</a></p>
</footer>
</body>
</html>
'''
open(f'{site}/index.html', 'w').write(page)
print('index', sum(len(v) for v in cards.values()))
