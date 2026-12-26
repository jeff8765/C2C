#!/bin/bash
# Engine rebuilt21 (performance round, NOTES_REBUILT21.md): FinalRelease build in C:\Users\jeffr\HorizonsStore\engine\c2cbuild21 (a robocopy of
# c2cbuild20d = rebuilt20 source, *.log and .git excluded, Build\unity\Unity*.cpp deleted, DLL/PDB renamed *.old), then
# apply_patches21.py applied.  Same as build18.sh, other tree.
# Nothing is installed: the copy has no ..\Assets, so the post-build deploy step of _Build.ps1 only reports a path error.
# Usage: build18.sh <tag>      log: c2cbuild21/build<tag>_FinalRelease.log, last line "exit=<code>"
TAG="${1:-21}"
B="/c/Users/jeffr/HorizonsStore/engine/c2cbuild21"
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
