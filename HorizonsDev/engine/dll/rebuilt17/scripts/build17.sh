#!/bin/bash
# Round 14 engine rebuilt17: FinalRelease build in C:\Users\jeffr\HorizonsStore\engine\c2cbuild17 (a robocopy of the
# read-only c2cbuild16 = rebuilt16 source, Build\unity\Unity*.cpp deleted (absolute c2cbuild16 include paths), then
# apply_patches17recalc.py applied).  Same as round 13's build16.sh (content\r13\engine), other tree.
# Nothing is installed: the copy has no ..\Assets, so the post-build deploy step of _Build.ps1 only reports a path error.
# Usage: build17.sh <tag>      log: c2cbuild17/build<tag>_FinalRelease.log, last line "exit=<code>"
TAG="${1:-17}"
B="/c/Users/jeffr/HorizonsStore/engine/c2cbuild17"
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
