# Deep scan, 2 January 2027

Every finished plugin (119, the releases of that morning) loaded as a DAW does, on Windows and Linux: `host/deep.cpp`, workflow
`deep scan` (push a branch `deep/<name>` whose `list.txt` names the plugins). Six parts: memory, sound, wild knobs, saved states,
sound and window at once, unloading. Then 600 throws of all knobs each (`parts=wild many=600`).

## Result
- No crash in any part on either system. All projects come back. No NaN.
- **Ran away**: SUPERLOVA (CHORUS QUAD / ENSEMBLE with FEEDBACK at its ends), fixed in 2.4. Still loud there with everything at its end
  (90 x full level): a net at the output, ready. All others stay below 11 x, most below 1.5 x.
- **Memory asked for in the sound**: PROBLEM 6 (148 times a block), HERRIN (2): ready. M1CR0, C0PYC4T (1, tools): left.
- **Window memory**: TIMEZONE 387 MB, 207 with the fix (the eras' 4500 x 2800 pictures stayed unpacked); KORNKREIS 344 on Windows
  (pictures of the graphics card's kind, `resource()` without `swtd::soft`): ready. The 21 effects of the D4WN COLLECTION have the
  same line in `fx/FxEditor.cpp`: 62 MB each on Windows, 23 on Linux, and once per instance (`pictures()`; KORNKREIS shares them).
- **Processor, Windows without a fast graphics card**: WINDBEUTEL two cores while notes play (ready: 30 pictures a second, SoftWindow).
  The instruments never got SoftWindow: BADUMTSSS BRUMMBAER DOEDEL DROEHNT ENGELBERT GAENSEHAUT HATSCHI HEILANDZACK HEILIGS-BLECHLE
  HEISSE-LUFT KLAPPERSCHLANGE LAPIDAR LUFTGITARRE MOLLOCH NACHTEULE PEQUOD PETER-MAIER PUSTEKUCHEN SAITENSPRUNG TRAUERKLOSS
  WUESTENWIND. Trial: GAENSEHAUT #8 (hold), one knob 57 -> 38 %, ten the same (there the knobs' own pictures cost most).
- **A menu left open while the window closes** reached into the closed window in twelve plugins (read in the code, `showMenuAsync` with
  `this`, going on after 0): C0PYC4T DICHT ENDEGELAENDE H4ND HERZRASEN HEXENKESSEL HYDRATE PUMP3 SOLARIUM-23A T000R T0X1C V0LT: ready.
- Fonts: 86 MB in all files together, whole families. Cut to the letters used they would be about a tenth.

"Ready" = written and tried that morning. All of it went out the same day, see below.

## Afterwards (the same day, Windows, before -> after)
- KLEBSTOFF, the pattern for all 21 effects: 63 -> 28 MB after the window was open; one set of pictures for all instances.
  KORNKREIS 345 -> 72 MB, TIMEZONE 222 -> 119 MB, WINDBEUTEL 177 -> 95 % of a core while notes play. The pictures are the same.
- The instruments with SoftWindow (`bench/soft-all`), percent of one core, notes playing | one knob | ten knobs:
  BRUMMBAER 20>12 24>11 25>8, DOEDEL 8>4 43>31 69>72, ENGELBERT 10>8 13>10 41>30, HATSCHI 44>12 57>21 121>73,
  HEILANDZACK 63>20 83>25 84>26, HEILIGS-BLECHLE 6>3 7>5 17>8, HEISSE-LUFT 40>20 43>17 63>33, KLAPPERSCHLANGE 66>47 14>9 34>9,
  LAPIDAR 26>15 25>16 28>12, LUFTGITARRE 33>22 37>23 65>26, MOLLOCH 26>22 34>23 52>28, NACHTEULE 38>12 54>13 68>15,
  PEQUOD 27>24 41>23 69>27, PETER-MAIER 14>9 31>15 77>62, PUSTEKUCHEN 29>14 66>43 70>49, TRAUERKLOSS 24>11 29>16 69>47,
  WUESTENWIND 25>21 39>26 83>72, GAENSEHAUT one 57>38, BADUMTSSS idle 20>10.
  **Left as they were, no clear gain**: SAITENSPRUNG (43>52 55>52 67>56), DROEHNT (21>20 59>50 72>83).
- Still heavy: TIMEZONE with ten knobs (205 %), WINDBEUTEL while notes play (95 %), SAITENSPRUNG.

## Numbers (Windows; percent of one core, MB)
mem = one instance, 2nd = one more, win = more once the window was open and closed again; play = ten notes, idle / one / ten = window
untouched, one and ten knobs automated

| plugin | mem | 2nd | win | silent | play | idle | one | ten |
|---|---|---|---|---|---|---|---|---|
| AR5CH | 8 | 7 | 12 | 0.0 | 2 | 2 | 10 | 9 |
| BA-55-VST | 8 | 7 | 79 | 0.31 | 3 | 1 | 15 | 8 |
| BADUMTSSS | 77 | 8 | 14 | 0.31 | 2 | 16 | 11 | 12 |
| BANDSALAT | 7 | 6 | 63 | 1.25 | 1 | 9 | 29 | 40 |
| BLUTDRUCK | 7 | 6 | 63 | 0.94 | 1 | 2 | 6 | 14 |
| BREITWAND | 7 | 6 | 62 | 0.31 | 1 | 0 | 17 | 25 |
| BRUMMBAER | 8 | 7 | 22 | 0.0 | 6 | 1 | 24 | 28 |
| BRUTKASTEN | 13 | 12 | 11 | 0.31 | 32 | 4 | 5 | 8 |
| C0PYC4T | 33 | 33 | 25 | 0.31 | 0 | 29 | 31 | 33 |
| CL0N3 | 7 | 6 | 14 | 0.0 | 0 | 8 | 12 | 18 |
| COLLAPSE-VST | 11 | 10 | 131 | 0.31 | 13 | 99 | 87 | 107 |
| CRUISE | 10 | 8 | 12 | 0.62 | 3 | 2 | 6 | 7 |
| DAMPF | 9 | 8 | 52 | 0.94 | 1 | 4 | 10 | 6 |
| DAUERWELLE | 48 | 46 | 20 | 0.94 | 1 | 8 | 9 | 12 |
| DICHT | 11 | 10 | 9 | 3.44 | 5 | 1 | 22 | 21 |
| DIGGATONI | 41 | 39 | 35 | 0.0 | 4 | 8 | 19 | 24 |
| DOEDEL | 10 | 9 | 22 | 0.31 | 3 | 6 | 54 | 73 |
| DOPPELGAENGER | 7 | 7 | 63 | 0.94 | 1 | 2 | 23 | 33 |
| DOPPELKOPF | 8 | 7 | 26 | 0.0 | 6 | 2 | 31 | 138 |
| DR34MLESS | 8 | 7 | 21 | 0.31 | 6 | 2 | 6 | 6 |
| DRECKSCHLEUDER | 7 | 7 | 56 | 0.0 | 0 | 2 | 5 | 12 |
| DROEHNT | 9 | 9 | 19 | 2.81 | 5 | 2 | 54 | 76 |
| DROHNE | 47 | 46 | 13 | 1.56 | 2 | 7 | 6 | 9 |
| DRUMFRUIT | 9 | 9 | 39 | 0.94 | 2 | 3 | 14 | 95 |
| ENDEGELAENDE | 37 | 36 | 13 | 0.31 | 2 | 1 | 2 | 14 |
| ENDSTATION | 7 | 6 | 62 | 2.81 | 4 | 5 | 6 | 15 |
| ENGELBERT | 17 | 16 | 20 | 2.19 | 7 | 2 | 11 | 38 |
| F1VE | 10 | 9 | 19 | 0.31 | 8 | 2 | 8 | 7 |
| FAUSTSCHLAG | 7 | 6 | 64 | 0.94 | 1 | 9 | 10 | 30 |
| FETTNAPF | 7 | 6 | 62 | 0.62 | 1 | 2 | 14 | 26 |
| FIKH-ST | 8 | 7 | 20 | 1.88 | 2 | 14 | 30 | 35 |
| FLUEGELSCHLAG | 11 | 10 | 10 | 0.94 | 12 | 2 | 9 | 10 |
| FR4NKY | 119 | 98 | 34 | 0.0 | 10 | 2 | 8 | 10 |
| GAENSEHAUT | 66 | 14 | 17 | 0.0 | 3 | 2 | 71 | 101 |
| GALA_SH-1T | 10 | 9 | 12 | 0.31 | 2 | 4 | 6 | 6 |
| GARGOYLE-VST | 30 | 9 | 10 | 0.0 | 4 | 19 | 20 | 34 |
| GELENKBUSFAHRER | 8 | 7 | 13 | 0.31 | 2 | 1 | 12 | 11 |
| GEWALTENTEILUNG | 7 | 6 | 63 | 0.94 | 1 | 5 | 6 | 14 |
| GLANZSTUECK | 7 | 6 | 64 | 2.5 | 3 | 6 | 23 | 31 |
| GRAIN-PIANO-VST | 117 | 10 | 10 | 0.0 | 10 | 1 | 20 | 22 |
| H4ND | 2 | 2 | 12 | 0.0 | 0 | 4 | 8 | 17 |
| HARTERMIST | 12 | 11 | 11 | 0.31 | 10 | 2 | 8 | 10 |
| HATSCHI | 8 | 8 | 21 | 0.94 | 4 | 2 | 73 | 84 |
| HD-0815 | 10 | 8 | 13 | 0.0 | 4 | 2 | 2 | 4 |
| HEILANDZACK | 26 | 26 | 23 | 0.31 | 8 | 8 | 71 | 70 |
| HEILIGS-BLECHLE | 130 | 10 | 26 | 0.31 | 7 | 1 | 6 | 11 |
| HEISSE-LUFT | 61 | 13 | 27 | 0.0 | 5 | 4 | 42 | 72 |
| HELLSEHER | 7 | 6 | 63 | 0.31 | 1 | 2 | 4 | 13 |
| HERZRASEN | 44 | 42 | 10 | 0.94 | 2 | 6 | 7 | 7 |
| HEULSUSE | 21 | 8 | 8 | 0.0 | 3 | 2 | 6 | 9 |
| HEXENKESSEL | 22 | 12 | 16 | 1.25 | 2 | 3 | 6 | 21 |
| HEXER | 10 | 9 | 11 | 1.25 | 2 | 2 | 41 | 45 |
| HOLYMOLY | 12 | 11 | 21 | 0.0 | 7 | 4 | 6 | 9 |
| HOLZWEG | 8 | 7 | 21 | 0.0 | 1 | 1 | 3 | 8 |
| HYDRATE | 31 | 12 | 66 | 0.31 | 10 | 9 | 43 | 31 |
| JD-NEIN | 16 | 12 | 18 | 2.5 | 8 | 4 | 13 | 5 |
| KARUSSELL | 7 | 6 | 63 | 0.62 | 1 | 2 | 28 | 41 |
| KIRRE | 14 | 9 | 10 | 0.94 | 8 | 3 | 6 | 5 |
| KLAPPERSCHLANGE | 10 | 9 | 82 | 1.88 | 5 | 3 | 21 | 36 |
| KLEBSTOFF | 7 | 6 | 63 | 0.0 | 0 | 1 | 5 | 9 |
| KORNKREIS | 15 | 15 | 344 | 0.0 | 0 | 2 | 3 | 17 |
| Konsequent-37 | 8 | 7 | 16 | 3.75 | 4 | 5 | 6 | 9 |
| LAPIDAR | 42 | 7 | 19 | 0.31 | 2 | 2 | 18 | 25 |
| LUFTGITARRE | 62 | 10 | 20 | 0.31 | 2 | 2 | 27 | 50 |
| LUFTPUMPE | 7 | 6 | 64 | 0.31 | 0 | 2 | 26 | 26 |
| M1CR0 | 7 | 6 | 12 | 0.0 | 0 | 0 | 10 | 36 |
| MF-FRANZB-R | 8 | 7 | 50 | 0.31 | 1 | 1 | 9 | 6 |
| MOLLOCH | 138 | 12 | 28 | 0.0 | 5 | 3 | 52 | 61 |
| MUTPROBE | 7 | 6 | 65 | 2.19 | 2 | 6 | 26 | 29 |
| Matratze | 8 | 8 | 25 | 0.94 | 5 | 1 | 5 | 5 |
| NACHTEULE | 9 | 8 | 24 | 0.94 | 3 | 3 | 61 | 78 |
| OASE | 10 | 9 | 30 | 0.0 | 2 | 3 | 6 | 5 |
| OBERBUERGERMEISTER | 10 | 10 | 21 | 0.31 | 15 | 2 | 15 | 18 |
| PAPAGEI | 8 | 8 | 14 | 0.31 | 6 | 2 | 9 | 21 |
| PEQUOD | 12 | 11 | 27 | 0.0 | 6 | 20 | 38 | 70 |
| PETER-MAIER | 8 | 8 | 16 | 1.56 | 3 | 2 | 25 | 67 |
| PILSNER-23 | 8 | 7 | 17 | 0.62 | 1 | 3 | 5 | 42 |
| PIPAPO | 16 | 12 | 37 | 0.31 | 8 | 1 | 3 | 5 |
| PONYHOF | 11 | 10 | 10 | 1.56 | 1 | 4 | 4 | 8 |
| PROBLEM-10 | 8 | 7 | 9 | 0.31 | 21 | 1 | 12 | 3 |
| PROBLEM-12 | 27 | 22 | 11 | 0.31 | 12 | 2 | 2 | 6 |
| PROBLEM-6-VST | 10 | 9 | 30 | 0.62 | 5 | 2 | 4 | 6 |
| PUMP3 | 8 | 7 | 14 | 0.0 | 0 | 10 | 8 | 20 |
| PUSTEKUCHEN | 13 | 13 | 27 | 0.31 | 2 | 1 | 57 | 56 |
| R3PL1C4 | 10 | 9 | 14 | 0.31 | 0 | 1 | 4 | 92 |
| REEVES | 12 | 10 | 16 | 0.31 | 18 | 2 | 5 | 4 |
| REPLIKANT | 9 | 9 | 11 | 0.0 | 0 | 6 | 11 | 18 |
| SAITENSPRUNG | 72 | 12 | 32 | 0.0 | 9 | 2 | 56 | 66 |
| SAUNA | 10 | 9 | 31 | 0.0 | 2 | 0 | 5 | 7 |
| SCHALL-RAUM | 8 | 7 | 36 | 1.56 | 2 | 2 | 8 | 9 |
| SCHATTENMANN | 7 | 6 | 63 | 0.31 | 0 | 3 | 8 | 16 |
| SCHLAFWAGEN | 7 | 6 | 63 | 1.25 | 2 | 2 | 8 | 14 |
| SCHLUCKAUF | 15 | 14 | 63 | 0.31 | 0 | 2 | 4 | 14 |
| SCHULTZ | 8 | 7 | 14 | 1.56 | 2 | 2 | 4 | 6 |
| SOLARIUM-23A | 13 | 12 | 13 | 1.56 | 2 | 6 | 49 | 44 |
| STABLO9000 | 14 | 13 | 13 | 0.31 | 0 | 1 | 3 | 4 |
| STR34M1X | 4 | 4 | 132 | 0.31 | 0 | 8 | 11 | 11 |
| SUEDPOL-1A | 13 | 8 | 13 | 0.62 | 11 | 3 | 12 | 14 |
| SUPER-GEMEIN | 14 | 9 | 15 | 0.0 | 17 | 2 | 6 | 6 |
| SUPERLOVA | 10 | 9 | 22 | 1.25 | 10 | 2 | 15 | 4 |
| SZPIEG | 7 | 6 | 15 | 0.31 | 0 | 13 | 9 | 10 |
| T000R | 10 | 8 | 12 | 0.62 | 1 | 2 | 5 | 9 |
| T0X1C | 8 | 8 | 27 | 0.0 | 0 | 1 | 2 | 1 |
| TIEFGARAGE | 7 | 7 | 61 | 0.0 | 0 | 2 | 8 | 11 |
| TIMEZONE | 29 | 28 | 220 | 0.0 | 0 | 2 | 91 | 206 |
| TRAUERKLOSS | 9 | 9 | 28 | 0.0 | 3 | 1 | 36 | 56 |
| TREEGONE | 11 | 10 | 26 | 0.31 | 5 | 2 | 3 | 7 |
| TUERSTEHER | 7 | 6 | 62 | 0.0 | 0 | 2 | 6 | 12 |
| U-BOOT | 8 | 7 | 21 | 0.31 | 4 | 1 | 4 | 9 |
| ULIS-DMNA | 34 | 9 | 48 | 0.0 | 18 | 4 | 9 | 10 |
| UNFASSBAR-M | 30 | 7 | 67 | 0.31 | 8 | 5 | 10 | 8 |
| V0LN4 | 8 | 7 | 43 | 0.0 | 0 | 70 | 62 | 134 |
| V0LT | 8 | 7 | 12 | 0.62 | 1 | 12 | 12 | 18 |
| VORSPIEL | 13 | 12 | 7 | 0.0 | 8 | 2 | 6 | 7 |
| WACHHUND | 7 | 7 | 62 | 1.25 | 1 | 2 | 30 | 38 |
| WINDBEUTEL | 19 | 7 | 27 | 0.0 | 4 | 4 | 203 | 131 |
| WUESTENWIND | 8 | 8 | 15 | 0.0 | 2 | 2 | 32 | 71 |
| YR-1998 | 9 | 9 | 52 | 0.31 | 2 | 2 | 6 | 10 |
| ZAHNARZT | 7 | 6 | 62 | 0.62 | 1 | 3 | 9 | 15 |
