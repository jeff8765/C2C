#!/bin/bash
# Round 16 engine rebuilt19b "Sun Room" fixes (GROW_PLAN_R16 part F): FinalRelease build in C:/Users/jeffr/HorizonsStore/engine/c2cbuild19
# (a robocopy of c2cbuild18 = rebuilt18, *.log excluded, Build/unity/Unity*.cpp deleted, then apply_patches19sunroom.py + apply_patches19b.py applied).
# Same as engine/build18.sh, other tree. Nothing is installed (the copy has no ../Assets; the deploy step only reports a path error).
# Usage: build19b.sh <tag>      log: c2cbuild19b/build<tag>_FinalRelease.log, last line "exit=<code>"
TAG="${1:-19b}"
B="/c/Users/jeffr/HorizonsStore/engine/c2cbuild19b"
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
