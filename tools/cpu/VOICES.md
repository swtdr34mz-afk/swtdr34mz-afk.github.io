# VOICE LIMIT: which synths need it (measured 26 Dec 2026, nothing built yet)

Model: UNFASSBAR-M 2.1 (PR #67): a parameter `voice_limit`, 1..all, "Off" at the top, default off, at the END of the parameter
list, kept with the project (not with a sound); voices above it let go.
Measured with `host/voices.h` (branch bench/voice-limit): the released Windows VST3s, 48 kHz, 512 samples, percent of ONE core on
GitHub's slower machine (its faster one: about 40 % less). Each number: the dearest of the opening sound, Init and the SIGNATURE sounds,
with 1 / 4 / 8 / so many keys held that every voice is taken (the switch at its highest). "lowest": all voices taken, the switch at its lowest today.

| Synth | 1 / 4 / 8 / all | voices, switch today | lowest | place for the control |
|---|---|---|---|---|
| JEIN | 7 / 20 / 38 / 110 | 24, none | 110 | display COMMON > STRUCTURE, 4th slot (beside VOICE PRIORITY) |
| SUEDPOL 1A | 4 / 12 / 22 / 84 | 64, none | 84 | top bar, a small display beside OVERSAMPLING (the value display shorter) |
| BRUTKASTEN | 6 / 14 / 25 / 70 | 12/24, saved WITH THE SOUND | 35 | Settings list, under Voices |
| GRAIN PIANO | 8 / 12 / 17 / 69 | 64, none | 69 | page KEYS, 4th |
| SCH1T | 3 / 5 / 8 / 48 | 8/16/32/64 | 9 | - |
| SUPERLOVA | 7 / 18 / 34 / 46 | 8..32 | 12 | menu polyphony, page 2, 2nd slot |
| DURST | 5 / 14 / 22 / 42 | 8/16 | 22 | display VOICE, page 3 |
| VORSPIEL | 7 / 13 / 21 / 39 | 8/16 | 21 | display GLOBAL, 5th (beside QUALITY) |
| PIPAPO | 6 / 12 / 20 / 36 | 8/16 | 22 | Settings, a page of its own (3 lines a page, all taken) |
| SUPER GEMEIN | 9 / 28 / 35 / 35 | 20, none | 35 | the display's menu, beside QUALITY |
| HERRIN | 14 / 33 / 33 / 33 | 8, none | 33 | display VOICE/VCF > VOICE VARIATION, the empty 1st slot |
| FR4NKY | 12 / 16 / 21 / 32 | 8/16, WITH THE SOUND | 22 | GLOBAL, beside VOICES |
| REEVES | 8 / 17 / 28 / 28 | 8/16 | 16 | GLOBAL list, under Voices |
| PROBLEM 12 | 2 / 9 / 17 / 26 | 6/12 | 13 | display GLOBAL, a 2nd page |
| F1VE | 6 / 10 / 19 / 23 | 5/10 | 12 | GLOBAL list, under Voices |
| HARTERMIST | 5 / 13 / 22 / 22 | 6/8 | 18 | the menu behind 6/8 VOICE |
| OBERBUERGERMEISTER | 4 / 9 / 15 / 22 | 6/12 | 12 | GLOBAL list, under Voices |
| HOLYMOLY | 3 / 8 / 15 / 21 | 4/8/16 | 11 at 8 | - |
| UNFASSBAR M | 2 / 6 / 10 / 19 | 8/16 + VOICE LIMIT | done | done |
| PROBLEM 10 | 2 / 8 / 15 / 19 | 5/10 | 11 | - |
| KIRRE | 2 / 6 / 10 / 18 | 8/16/24/32 | - | - |
| SAUNA | 3 / 9 / 15 / 15 | 8, none | 15 | - |
| TREEGONE | 3 / 6 / 10 / 13 | 6/12 | 8 | - |
| OASE | 1 / 2 / 4 / 12 | 8/16/32 | - | - |
| PONYHOF | 12 / 12 / 12 / 12 | Para / Poly 4 / Poly 8, WITH THE SOUND | 2 (Para) | see below |
| MATRATZE | 2 / 5 / 10 / 10 | POLY 4/8 (VOICE MODE) | 5 | - |
| DR34MLESS | 3 / 5 / 8 / 8 | 1..8, WITH THE SOUND | - | - |
| GARGOYLE | 3 / 5 / 8 / 8 | 8, none | - | - |
| PROBLEM 6 | 2 / 4 / 7 / 7 | 6, none | - | - |
| DOPPELKOPF | 4 / 6 / 6 / 6 | 4 (Playmode) | - | - |
| CRUISE | 3 / 4 / 6 / 6 | 8, none | - | - |
| YR-1998 | 1 / 2 / 3 / 5 | 4..16 | - | - |
| STABLO9000 | 1 / 1 / 2 / 2 | 6, none | - | - |

Instruments (all keys held): HEILANDZACK 53 (32 keys; 8 keys 15), FLUEGELSCHLAG 46 (64 strings; 16: 14), HEILIGS BLECHLE 22 (20), PUSTEKUCHEN 19
(10, ENSEMBLE only), NACHTEULE 12 (64), PETER MAIER 8, HEULSUSE 3. DIGGATONI: 46 with 64 voices over 16 tracks (OS STOCK), one track 9.
GELENKBUSFAHRER has a POLY mode with 6 voices that was not measured (one note: 3).
Flat, so left out: SOLARIUM-23A, DROHNE, FIKH-ST, KONSEQUENT 73, SCHULTZ (para), BA-55, AR5CH, PAPAGEI, HOLZWEG, U-BOOT, WUESTENWIND,
TRAUERKLOSS, HATSCHI, DROEHNT, PEQUOD, HEISSE LUFT.

## Proposal (the decision is open)
1. Trial: JEIN. 2. SUEDPOL 1A, BRUTKASTEN, GRAIN PIANO, SUPER GEMEIN, HERRIN. 3. DURST, PIPAPO, VORSPIEL, HARTERMIST. The rest: not needed.
- A layered / binaural sound takes up to 4 voices a key: the limit counts voices, one key always sounds whole.
- JEIN: 8 keys still cost 38. Three quarters of the time is its voice loop (stacked waves, 64 table reads a sample and voice): worth making quicker.

## Found on the way
- PONYHOF: POLY 8 computes all eight voices in silence too (11 idle; Paraphonic 1): `Engine::polyChunk` skips no sleeping voice.
- PROBLEM 12 tells the DAW version 1.0.0: `project(PROBLEM12 VERSION 1.0.0)` in CMakeLists.txt does not read the VERSION file.
