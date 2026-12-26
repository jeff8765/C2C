#!/bin/bash
# Round 12 engine rebuilt15: FinalRelease build in C:\Users\jeffr\HorizonsStore\engine\c2cbuild15 (a copy of the read-only
# c2cbuild14 with the patch scripts of HorizonsDev\content\r12\engine applied).  Modelled on
# HorizonsDev\content\r10\engine\dll\rebuilt8-rc1\build8.sh.  Nothing is installed: the copy has no ..\Assets, so the
# post-build deploy step of _Build.ps1 only reports a path error.  FBuild runs with -j6 (already in the copy's _Build.ps1).
# Usage: build15.sh <tag>      log: c2cbuild15/build<tag>_FinalRelease.log, last line "exit=<code>"
TAG="${1:-15}"
B="/c/Users/jeffr/HorizonsStore/engine/c2cbuild15"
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
