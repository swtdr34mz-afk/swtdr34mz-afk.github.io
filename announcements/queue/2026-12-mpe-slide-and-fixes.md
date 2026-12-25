<!-- wait: OASE 2.1, DOPPELKOPF 1.8, F1VE 3.4, BRUTKASTEN 2.8, PIPAPO 2.6, OBERBUERGERMEISTER 2.0, KIRRE 3.3, SAUNA 1.7, DR34MLESS 3.7, YR-1998 2.6, SUPERLOVA 2.0, TREEGONE 3.1, REEVES 3.2, CRUISE 2.9, PROBLEM-6-VST 2.6, PROBLEM-12 2.7, GALA_SH-1T 2.6, UNFASSBAR-M 2.0, ULIS-DMNA 2.0, GELENKBUSFAHRER 1.8, JD-NEIN >1.8, SUPER-GEMEIN >1.9, HERZRASEN >2.5, U-BOOT >1.6, LUFTPUMPE >1.3, TIMEZONE >1.6, PUMP3 >1.4, V0LT >1.2, T0X1C >1.4 -->
<!-- area: vst -->
# MPE slide fixed in 22 synths, plus a round of small fixes

On some controllers, like the Osmose, the slide (CC 74) rests at 0. My synths took that as "filter all the way down", so it shut as soon as you played. Not any more.

- **New in the menu: MPE SLIDE.** UP ONLY is the new default: at rest the filter stays where the knob is, pressing opens it. AROUND KNOB is the old way, OFF leaves the filter alone, and you can set the depth
- **Older projects** keep AROUND KNOB, so they sound as before. Switch them to UP ONLY once if you play such a controller

In: OASE, DOPPELKOPF, F1VE, BRUTKASTEN, PIPAPO, OBERBÜRGERMEISTER, KIRRE, SAUNA, DR34MLESS, JEIN, YR-1998, SUPERLOVA, TREEGONE, REEVES, CRUISE, SUPER GEMEIN, PROBLEM 6, PROBLEM 12, SCH1T, UNFASSBAR M, HERRIN, GELENKBUSFAHRER

**Also fixed**
- **HERZRASEN {HERZRASEN}:** live recording in KEYS mode keeps the notes you play. CHAIN and SONG MODE start with their first pattern. A step you switch off in SOUND keeps its locks
- **JEIN {JD-NEIN}:** the VCM menu does what it says again
- **SUPER GEMEIN {SUPER-GEMEIN} and U-BOOT {U-BOOT}:** controls that stand close together no longer take each other's clicks
- **LUFTPUMPE {LUFTPUMPE}:** right click a point of the curve for MIDI learn
- **TIMEZONE {TIMEZONE}, PUMP3 {PUMP3}, V0LT {V0LT}, T0X1C {T0X1C}:** the window opens smaller the first time and leaves room for your DAW

Download: https://swtdr34mz-afk.github.io
