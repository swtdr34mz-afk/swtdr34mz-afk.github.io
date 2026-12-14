# Stability update

One update for almost every plugin, after a deep code review. Grab them in P0RT4L or on the website.

**Phone remote**
• a fast swipe on your phone can no longer crash the DAW
• someone on the same Wi-Fi guessing wrong keys no longer locks out your phone
• the remote starts a moment after the plugin loads, so plugin scans (Logic, auval) stay quick and quiet

**Smoother in the DAW**
• program changes no longer click or mix two sounds for a moment
• switching FX TYPE no longer causes dropouts at small buffer sizes
• MIDI Learn now writes clean automation lanes (proper start and end of each move)
• MPE no longer switches itself on after a stuck note

**Your projects**
• a project now remembers its program by name, so adding or deleting presets no longer shows the wrong one
• REEVES: COMPARE could crash when a project's user program is missing on this computer – fixed
• DURST: two instances with scale quantize could leave notes hanging – fixed

Found something off? Tell me in #bugs.
