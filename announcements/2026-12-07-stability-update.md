# Stability update for all synths

Over the weekend every synth went through the same checks - here is what that fixed. The updates are rolling out now, grab them in P0RT4L or on the website.

**No more hanging notes**
• changing the program while you hold keys left notes hanging in 14 synths - letting go now always ends them (thanks Phillix for the report!)

**Chords in the DAW**
• when two chords share a note, that note no longer drops out of the arpeggio or gets cut (19 synths)

**No more clicks**
• every synth now runs a click test on every build. It found and fixed: switching an effect on (REEVES, F1VE, TREEGONE), effect levels jumping (PIPAPO, OASE), wave and shape knobs jumping (KONSEQUENT 73, F1VE), the voice delays' amount (PROBLEM 12), DRIVE (HARTERMIST, TREEGONE) and the output distortion of DRUMFRUIT INSECT
• plus a test that turns every knob at random and checks nothing ever goes silent or blows up

**Presets**
• your own patches stay selected and keep their name in the DAW (9 synths)

**New: type a value**
• Ctrl-click (Cmd-click on Mac) any knob or fader, type the number, Enter - Esc or a click elsewhere closes the box

Found something still off? Tell us in #bugs.
