# CPU load of the plugin windows: the roll-out

Model: PROBLEM-12 PR #75 (release 2.4). State per repo: `STATUS.md` here (scan of 23 Dec 2026). `bench.cpp` and `bench.yml` are
the measuring program and its workflow, written for PROBLEM-12: class and parameter names have to be adapted per plugin.

## What was found in PROBLEM 12
- The sound was not the problem (12 voices, HIGH: 15-25 % of a core, no more than before).
- **Windows**: a moving panel is expensive with Direct2D when there is no fast graphics card. Two controls automated: 2.1 about
  65 % of a core, 2.3 about 35 %, 2.4 about 10 %.
- **Mac and Linux** never use Direct2D, so the switch does nothing there. What helps them: not drawing the same thing again.

## The changes, in order of effect
1. Windows: the software renderer (`Problem12Editor::parentHierarchyChanged`), **together with** main-memory pictures
   (`rvart::picture`: `SoftwareImageType` on Windows only). One without the other is slower.
2. Resizing: stretch the picture, render it sharp after 180 ms of rest (`Panel::settled`). Needed with 1, or resizing on
   Windows gets slow. Repos marked "yes" in STATUS.md already have something like it.
3. All systems: whatever is computed per pixel in `paint` (glass, shadows, glow) is made once per size and kept.
4. All systems, look for: timers that repaint though nothing changed, one component covering many far-apart LEDs, whole-panel
   repaints for one knob, 60 Hz timers that could be 30, a voice engine that computes while silent.

D4WN 8.2 fixed something else: on every Mac the graphics card had been left out since 3.5 and the processor drew it all.

## The general bench (24 Dec 2026)
`host/` loads any finished VST3 like a DAW and measures it: nothing touched (idle), notes, one and ten knobs automated, the window
resized; percent of one core. Push a branch `bench/<name>` whose `tools/cpu/list.txt` names the plugins (`host/scan.py`: release
against a build run, on the same machine, with a picture of each); the workflow is `cpu-scan.yml`. The columns in STATUS.md
are before -> after on Windows.
- swtd-common `SwtdPicture.h` holds changes 1 and 2 for all (`swtd::picture`, `soft`, `SoftWindow`, `Settle`). `main` and `stable` have it.
- **Not enough where the panel is painted live**: KONSEQUENT 73, CRUISE and SCHULTZ got slower at first. The whole panel has to be
  kept as one picture (`KeptPanel.h` in SCHULTZ), and displays and lamps repaint only when what they show changes.
- Dragging the window: from the second step on `SoftWindow` hangs one picture of the whole editor on it and only stretches that
  (Windows only; the quick way of stretching - the smooth one took HERZRASEN 0.06 s a step, the quick one 0.03). Without it 47 of 81
  were slower to drag than before. Judge `drag_med` / `drag_max` too: a hitch at the start (DRUMFRUIT, 0.25 s) is a reason to skip.
- TIMEZONE prepares its other eras after opening: on one core and longer now (36 s instead of 15 s on all cores). `CPU_WAIT` is
  240 s in the bench for that; a shorter wait counts it as idle load.

## Traps
- Measure with the editor inside an **opaque** parent (`Host` in bench.cpp). A bare editor counts as transparent, Windows then
  redraws all of it every time and the numbers are nonsense.
- No pictures, fonts or threads in statics (crash when the host unloads the plugin): keep them in the shared resources.
- `## Unreleased` also appears in the intro of CHANGES.md: insert at the line that **starts** with it.
- The bench writes the light setting of the machine it runs on; delete that file before comparing pictures.
- CHANGES notes say only what was measured for that plugin.

## Procedure
1. Attach all repos first (`add_repo`, push), so nothing waits for an answer later. Check open PRs per repo.
2. Pilot: three synths with different panel code (REEVES, TREEGONE, OASE). Measure before and after on Windows **and** Mac.
   Same picture as before (pixel comparison on Linux), tests green.
3. Only then the rest, about ten repos at a time, next batch when the last one is released: synths, then drum machines and
   instruments, then effects and tools. Shared code goes into swtd-common if the pilot shows that it fits all.
4. Not better in the measurement, or the picture changes: no release, note it in STATUS.md and go on.
5. Every note with `<!-- no-announce -->`; one joint post at the end (`announcements/`, workflow "Discord post", channel vst).
6. After each batch: check that the releases are complete, update STATUS.md. While builds run, set a wake-up (`send_later`)
   instead of polling.
