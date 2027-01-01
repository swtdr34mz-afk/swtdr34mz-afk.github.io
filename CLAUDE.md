# Notes for working on this website

swtdr34mz's homepage (swtdr34mz-afk.github.io). The page text is in English; talk to swtdr34mz in German.

## Cards (VST, MPC, FM-1): keep them uniform

Every new card and every release that touches a card follows these rules, so all cards look the same:

- **Description (`<p>` in the card): about 200 to 255 characters**, two or three lines on a desktop.
  Long feature lists belong on the project's own page (the Details link), not on the card.
- **Built after a real instrument: say so at the start**, always in the same form:
  `<Kind of synth> in the spirit of the <Maker> <Model>: <the most important features>.`
  e.g. "Polysynth in the spirit of the Novation Peak, 8 or 16 voices: three oscillators with ...".
- **swtdr34mz's own ideas** name no original. If a mod is inspired by or based on someone else's work, add a small
  credit line under the description: `<p class="cred">Inspired by ...</p>` / `Based on ...`.
- **`data-cat` puts the card on its shelf** on the main page (`synth`, `drum`, `instrument`; effects go into `#fx`, tools into
  `#tools`). Just add the card on top of the one grid in `#vst`; `tools/split_pages.py` makes the shelves, their numbers and buttons.
  `data-pin="1"` to `"4"` gives a card a fixed place at the front of its shelf; behind those: newest release first.
- **1,000,000 downloads**: from 1,000,000 to 1,099,999 the milestone line is a party of the plugins (`milestone()` in index.html), by itself. Preview: `/?million`.
- **NEW** (the neon sign below P0RT4L; the word beside NEW changes: Spanish, Japanese, Russian, Korean, Arabic, Chinese): `tools/split_pages.py` copies the cards of the eight newest plugins (VST, FX, tools; by
  first release, updates do not count) when the site is built. Nothing to do for a new card.
  On the phone (below 700 px) the row drives on by itself every 5.5 s; a touch holds it 5 s, a swipe 9 s, a button for good. It slides with animations off on the phone too (wanted).
  **HEULSUSE is a synth** (decided 27 Dec 2026): `synth` here, Synths in `tools/manuals/gen_index.py`, SYNTH in D4WN. Don't move it back.
- **BADUMTSSS is an instrument** (decided 29 Dec 2026), a real drum kit and no drum machine: `instrument` here, Instruments in
  `tools/manuals/gen_index.py`, INSTR on its card for D4WN. Don't move it back.
- **The bar** (1 Jan 2027): one button, DOWNLOAD P0RT4L (the visitor's own system; on a phone it jumps to the P0RT4L section), and the symbols on the
  right: search (white), Discord, Ko-fi, YouTube, manuals (purple), 90s MODE. No logo, no menus. Don't bring them back.
- **The scope** on top shows only the logo's noise cloud, no other figures (wanted).
- **FM-1 mods** are a shelf at the very bottom of the main page (`split_pages.py`), and have `/fm1/` with the install guide too. MPC only has `/mpc/`.
- Tags (`.tags`) and buttons (`.actions`) are pinned to the bottom of the card by the CSS; don't add spacing.
- Linux download buttons are added by the page itself when the release has a Linux file; a hand-written one is fine
  too (it is not doubled).

## Plugin repos: merge and release by themselves

Since 2.12.2026 a plugin PR merges itself once its build is green (`automerge.yml`) and the release follows
(`auto-release.yml`, notes under `## Unreleased`, never edit VERSION). Don't poll plugin PRs; the rules are in each
plugin's CLAUDE.md ("Working rules").
- No GitHub "Details" link on the cards (removed 9 Dec 2026); a MANUAL link is fine.
- **D4WN announces nothing by itself** (found 29 Dec 2026): it has no card, so `tools/announce.py` skips its releases, whatever its
  notes say. Every D4WN release with news needs a post in `announcements/queue/` (`<!-- wait: D4WN X.Y -->`).
