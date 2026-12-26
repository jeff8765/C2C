#!/bin/bash
# Round 13 engine rebuilt16: FinalRelease build in C:\Users\jeffr\HorizonsStore\engine\c2cbuild16 (a copy of the read-only
# c2cbuild15 = rebuilt15b source, with apply_patches16rivals.py applied).  Same as round 12's build15.sh, other tree.
# Nothing is installed: the copy has no ..\Assets, so the post-build deploy step of _Build.ps1 only reports a path error.
# Usage: build16.sh <tag>      log: c2cbuild16/build<tag>_FinalRelease.log, last line "exit=<code>"
TAG="${1:-16}"
B="/c/Users/jeffr/HorizonsStore/engine/c2cbuild16"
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
