#!/bin/bash
# Round 10 "Strata", release candidate rebuilt8-rc2 (rc1 + the core2 change of decision 24 item 2) (= rebuilt7g + core1 + core2 + ai + gfx, see RECIPE.txt), incremental in the E1 copy.
# Modelled on HorizonsDev/engine/dll/rebuilt7g/build7.sh. Builds in a copy without spaces / apostrophes; nothing is
# installed (the "deploy" step is not run: the copy has no ../Assets, so _Build.ps1 only reports a Join-Path error).
# Usage: build8.sh <tag>   (tag names the log: build<tag>_FinalRelease.log; end marker line "exit=<code>")
# FBuild is limited to 6 worker processes (-j6) so the 16-core PC keeps room for other work; the line is added to
# the COPY's Tools/_Build.ps1 only (idempotent), never to HorizonsDev/engine/c2c.
TAG="${1:-8rc2}"
B="/c/Users/jeffr/AppData/Local/Temp/claude/7acef40f1dccca9d/c6da7ce4-0fa7-499f-a4cf-8a8d5673dea4/scratchpad/c2cbuild8core"
cd "$B/Tools" || exit 1
grep -q '"-j6"' _Build.ps1 || sed -i 's/^\$FBUILD_ARGS = ("-summary", /$FBUILD_ARGS = ("-j6", "-summary", /' _Build.ps1
export C2C_VERSION=v44.BETA.8419
export PATH="$PWD:$PATH"
LOG="../build${TAG}_FinalRelease.log"
date "+start %Y-%m-%d %H:%M:%S" > "$LOG"
grep '^\$FBUILD_ARGS' _Build.ps1 >> "$LOG"
cmd //c "_MakeDLL.bat FinalRelease build" >> "$LOG" 2>&1
RC=$?
date "+end %Y-%m-%d %H:%M:%S" >> "$LOG"
echo "exit=$RC" >> "$LOG"
