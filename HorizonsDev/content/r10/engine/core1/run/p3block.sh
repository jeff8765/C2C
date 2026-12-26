#!/bin/sh
# p3block.sh: Parity 3 (decision 35, sanity check only): det1, 15 turns, e1_detdump.py; rebuilt7h two runs in a row,
# then rebuilt8-rc3 three runs in a row (no DLL swap inside a series: run 1 of a series is "cold", the others "warm");
# rebuilt7g put back at the end (trap).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
SCN="$HZ/content/r10/engine/core1/e1_detdump.py"
cleanup() { if tasklist | grep -qi civ4beyond; then python "$HZ/bench/bench.py" finish | tail -1; fi; python "$HZ/engine/dllswap.py" use rebuilt7g | tail -1; }
trap cleanup EXIT
one() {
  if tasklist | grep -qi civ4beyond; then echo "a game is running - stop"; exit 1; fi
  (cd "$HZ/bench" && python bench.py run "$1" timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=15 Era=C2C_ERA_CLASSICAL "ctl:scenario=$SCN" | grep -v "^  " | grep "DONE\|EXITED\|TIMEOUT")
  echo "$1: $(grep '^T ' "$HZ/bench/out/$1/bench.log" 2>/dev/null | sed -n '1p;$p' | cut -d' ' -f1,2,4- | tr '\n' ' ')"
}
python "$HZ/engine/dllswap.py" use rebuilt7h | tail -1
one p3_7h_1; one p3_7h_2
python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1
one p3_rc3_1; one p3_rc3_2; one p3_rc3_3
echo "P3 END"
