#!/bin/bash
# round-8 engine build, variant rebuilt7 (rounds 1-6 + apply_patches7.py: E1 victories in old saves, F1 food overflow).
# Builds in a copy without spaces / apostrophes; nothing is installed (the "deploy" step is not run).
# Usage: build7.sh <tag>   (tag names the log: build<tag>_FinalRelease.log; end marker line "exit=<code>")
TAG="${1:-7}"
B="/c/Users/jeffr/AppData/Local/Temp/claude/7acef40f1dccca9d/d822031d-68f0-4331-9349-c4b0ddb8ce38/scratchpad/c2cbuild7"
cd "$B/Tools" || exit 1
export C2C_VERSION=v44.BETA.8419
export PATH="$PWD:$PATH"
date "+start %Y-%m-%d %H:%M:%S" > "../build${TAG}_FinalRelease.log"
cmd //c "_MakeDLL.bat FinalRelease build" >> "../build${TAG}_FinalRelease.log" 2>&1
RC=$?
date "+end %Y-%m-%d %H:%M:%S" >> "../build${TAG}_FinalRelease.log"
echo "exit=$RC" >> "../build${TAG}_FinalRelease.log"
