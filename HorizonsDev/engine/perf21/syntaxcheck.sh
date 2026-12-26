#!/bin/bash
# syntaxcheck.sh <dir with patched sources> <file.cpp> [...]      (round 21, 2026-12-14)
# Compiles each file with the tree's own VC++ 2003 compiler, syntax only (/Zs), no precompiled header, FinalRelease
# defines.  Compiler and SDK come from the c2cbuild21 tree.  Nothing is written.
# <dir> must be a COMPLETE copy of Sources (a quoted #include looks beside the including file first).
# The real build is a unity build, so a file may lean on headers an earlier file included: EXTRA_FI lists them.
# Output per file: "OK <file> (<s> s)" or the compiler's errors.  ~1-3 min per file.
T="C:/Users/jeffr/HorizonsStore/engine/c2cbuild21"
D="$1"; shift
CL="$T/Build/deps/Microsoft Visual C++ Toolkit 2003/bin/cl.exe"
P="$T/Build/deps/Microsoft SDKs/Windows/v6.0"
K="$T/Build/deps/Microsoft Visual C++ Toolkit 2003"
rc=0
FI=""
for h in CvGameCoreDLL.h CvHeritageInfo.h $EXTRA_FI; do FI="$FI -FI$h"; done
for f in "$@"; do
  s=$(date +%s)
  out=$(cd "$D" && MSYS2_ARG_CONV_EXCL="*" MSYS_NO_PATHCONV=1 "$CL" -nologo -Zs -c -TP "$f" -GR -MD -Gy -W3 -EHsc -Gd -Gm- -arch:SSE2 -Zm200 -DWIN32 -D_WINDOWS -DXERCES_STATIC_LIBRARY \
    -D_MOD_SENTRY -D_MOD_FRACTRADE -D_MOD_GOVWORKERS -DLOG_AI '-DC2C_VERSION="v44.BETA.8419"' -O2 -Oy -Oi -G7 -DNDEBUG -DFINAL_RELEASE -DBUILD_TARGET=FinalRelease \
    -I"$T/Build/deps/Python24/include" -I"$T/Build/deps/Boost-1.55.0/include" -I"$T/Build/deps/Boost-1.32.0/include" -I"$D/include" -I"$D" $FI \
    -I"$K/include" -I"$P/Include" -I"$P/Include/mfc" 2>&1)
  e=$?
  n=$(echo "$out" | grep -c " error \| fatal error ")
  if [ $e -eq 0 ] && [ "$n" = "0" ]; then echo "OK $f ($(( $(date +%s) - s )) s) warnings: $(echo "$out" | grep -c ' warning ')"; else rc=1; echo "FAILED $f (exit $e)"; echo "$out" | grep -v "^$f\$" | head -40; fi
done
exit $rc
