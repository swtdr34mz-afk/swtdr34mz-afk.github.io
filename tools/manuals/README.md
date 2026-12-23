# The manuals' tools

How `/manuals/` is made: the P0TI comic manuals for every plugin and FM-1 mod, and the tooltips inside the plugins
(their words come from the same manuals). Local tools, run on Linux; the paths in them are the ones of the machine they
were written on (`/home/claude/...`, `/tmp/man/...`): change them at the top when you run them elsewhere.

## A plugin's manual

1. **Pictures:** `mkg.sh <repo> <cmake target> <JUCE dir option>` builds `manshot.cpp` against the plugin (JUCE 8 in
   `/home/claude/juce-8.0.9`); `ManShot <outdir>` writes `full.png` (the editor) and `sections.json` (the section zoom's
   sections, in full.png's pixels). `buildall.sh` does it for every line of `plugins.txt` (dir, target, option).
   `TIPALL=1` lists every control's tooltip; `TIPAT="#n,0"` puts the n-th one's tooltip on the panel (`tip.png`).
2. **Crops:** `crop.py <shots> <img dir> [crops/<slug>.json]`: `sec<i>.webp` per section, and named crops from
   fractions of the panel (for plugins without the section zoom).
3. **Words:** `content.py <slug>` (plugins; one `M['<slug>']` entry each), `fmcontent.py <slug>` with `fmtexts.py` (the FM-1
   mods) write `/tmp/man/json/<slug>.json`.
4. **Page:** `gen2.py <json> <outdir>` (the style: `style.css.txt`, `stackjs.txt`). `one.sh <slug>` runs 2-4 for a plugin,
   `fmone.sh <slug> <REPO>` for a mod. `gen_index.py <site>` writes the index with the groups.
5. Copy the site into `manuals/` here and add the card's **Manual** button.

FM-1 mods: their pictures come from each mod's host simulator (`python3 fm1-base/tools/build.py . --host`, then a
script that taps every page and `shot`s it); `fm1panel.py` draws the FM-1 (fm1-base's `web/fm1panel.js`) with the mod's
screen on it.

## Tooltips in a plugin

- `SwtdHelp.h` (into the plugin's `src/`): `swtd::Tips` (the tooltip window: name in bold, the manual's line) and
  `swtd::HelpButton` (the ?: the manual, tooltips on / off for all plugins).
- `tips.py <slug> <src/TipsText.h>`: the manual's rows become one line per printed label.
  A manual with its own `M[slug]['tips']` (full control name: line) gives those instead.
- `addhelp.py <repo> <slug> <cx> <cy> <d> <finder file>`: both into the editor; the finder is the lambda body that finds
  the control under the mouse (its parameter / label), as the plugin's right-click host menu does. `addtip.py` gives
  control classes a public `tip()` for it. `finish.py`: VERSION, CHANGES.md, README line.

A new plugin: write its manual entry first, then `tips.py` makes its tooltips from it.
