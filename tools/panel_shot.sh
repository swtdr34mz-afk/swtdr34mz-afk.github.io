#!/usr/bin/env bash
# Draws a plugin's panel at 3x as a PNG with the repo's own picture tool, built here:
#   the plugin's snapshot target (-D<NAME>_SNAPSHOT=ON, <Name>Shot) or tools/panel (<x>_panel).
#   panel_shot.sh SRC_DIR OUT.png      (exits 3 when the repo has no picture tool)
set -euo pipefail
SRC=$1; OUT=$(realpath -m "$2"); SCALE=${SCALE:-3}
cd "$SRC"
OPT=$(grep -oE 'option\(([A-Z0-9_]+_SNAPSHOT)' CMakeLists.txt 2>/dev/null | head -1 | sed 's/option(//' || true)
if [ -n "$OPT" ]; then
  TGT=$(grep -oE 'build ([A-Za-z0-9_]+Shot)' CMakeLists.txt | head -1 | awk '{print $2}')
  cmake -S . -B build-shot -G Ninja -DCMAKE_BUILD_TYPE=Release -D$OPT=ON >/dev/null
  cmake --build build-shot --target "$TGT"
  BIN=$(find build-shot -type f -name "$TGT" -perm -u+x | head -1)
elif [ -f tools/panel/CMakeLists.txt ]; then
  cmake -S tools/panel -B build-shot -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null
  cmake --build build-shot
  BIN=$(find build-shot -type f -name '*_panel' -perm -u+x | head -1)
else
  echo "no picture tool in this repo"; exit 3
fi
echo "running $BIN"
# the card picture shows the synth, not the one-time welcome card (SwtdWelcome.h): a fresh home where it is already "seen"
SHOT_HOME=$(mktemp -d)
# (keys can have spaces, e.g. "SUEDPOL 1A": read them line by line)
# (no such key in a plugin without the welcome card: grep's "nothing found" must not end the script)
{ grep -rhoE 'welcome::(pending|firstRun)\("[^"]+"' src 2>/dev/null || true; } | sed -E 's/.*\("//; s/"$//' | sort -u | while IFS= read -r KEY; do
  mkdir -p "$SHOT_HOME/.config/$KEY" && printf seen > "$SHOT_HOME/.config/$KEY/welcome.txt"
done
# (NOCLICK: some picture tools right-click every control first, as a test; what that opens - the PHONE window over a third
#  of SCH1T's panel - must not be on the picture)
NO=NOCLICK; [ -n "$OPT" ] && NO="${OPT%_SNAPSHOT}_NOCLICK"
export NOCLICK=1 "$NO=1"
HOME="$SHOT_HOME" XDG_CONFIG_HOME="$SHOT_HOME/.config" xvfb-run -a \
  bash -c 'if command -v openbox >/dev/null; then openbox >/dev/null 2>&1 & sleep 1; fi; "$@"; r=$?; pkill -P $$ openbox || true; exit $r' _ "$BIN" "$OUT" "$SCALE"
# (openbox: some picture tools open a popup menu, which JUCE cannot do on a screen without a window manager)
ls -la "$OUT"
