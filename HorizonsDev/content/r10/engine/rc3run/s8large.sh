#!/bin/sh
# s8large.sh: S8 step 3 - a GIGANTIC Sol game with the map option "Large Earth".  A quickstart takes the map script's
# default option, so for this one game PrivateMaps\C2C_Sol.py's getCustomMapOptionDefault returns 1; the original file
# is copied aside first and put back byte for byte by the trap (sha256 checked).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MAP="$HZ/../PrivateMaps/C2C_Sol.py"
KEEP="$HZ/content/r10/engine/rc3run/s8/C2C_Sol.py.installed"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cp -p "$MAP" "$KEEP"
H0=$(sha256sum "$MAP" | cut -c1-16)
cleanup() { cp -p "$KEEP" "$MAP"; echo "map script put back: $(sha256sum "$MAP" | cut -c1-16) (was $H0)"; }
trap cleanup EXIT
python - "$MAP" <<'PY'
import sys
p = sys.argv[1]
s = open(p, 'rb').read()
a = b'def getCustomMapOptionDefault(argsList):\r\n\treturn 0' if b'\r\n' in s else b'def getCustomMapOptionDefault(argsList):\n\treturn 0'
assert s.count(a) == 1, 'pattern'
open(p, 'wb').write(s.replace(a, a[:-1] + b'1'))
print('default option set to 1 (Large Earth) for this game')
PY
grep -n -A1 "def getCustomMapOptionDefault" "$MAP"
cd "$HZ"
sh content/r10/engine/rc3run/s8run.sh s8_gig_large WORLDSIZE_GIGANTIC 5 3000 0
