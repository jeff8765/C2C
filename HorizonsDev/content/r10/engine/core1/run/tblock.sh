#!/bin/sh
# tblock.sh <block> : Trace 2 (r10-bench, 2026-11-17).  det1, 2 turns, e1_detdump.py, each run with its own trace file
# (switch file bench\rng_trace_on.txt written before, deleted after every run); the DLL is NOT swapped between runs.
#   t1  : rebuilt7h-trace runs 1-3, then rebuilt7g and back to rebuilt7h-trace, run 4
#   t2  : rebuilt7g-trace runs 1-3
# At the end (or if a run stops) the switch file is deleted and rebuilt7g put back.
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
R="$HZ/content/r10/engine/core1/run"
SW="$HZ/bench/rng_trace_on.txt"
WIN='C:\Program Files (x86)\Steam\steamapps\common\Sid Meier'"'"'s Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r10\engine\core1\run\trace'
SCN="$HZ/content/r10/engine/core1/e1_detdump.py"
cleanup() { rm -f "$SW"; if tasklist | grep -qi civ4beyond; then python "$HZ/bench/bench.py" finish | tail -1; fi; python "$HZ/engine/dllswap.py" use rebuilt7g | tail -1; }
trap cleanup EXIT
one() {
  NAME="$1"
  if tasklist | grep -qi civ4beyond; then echo "a game is running - stop"; exit 1; fi
  rm -f "$R/trace/$NAME.txt"
  printf '%s' "$WIN\\$NAME.txt" > "$SW"
  (cd "$HZ/bench" && python bench.py run "$NAME" timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=2 Era=C2C_ERA_CLASSICAL "ctl:scenario=$SCN" | grep -v "^  " | grep "DONE\|EXITED\|TIMEOUT\|FAIL")
  rm -f "$SW"
  echo "$NAME: trace $(wc -l < "$R/trace/$NAME.txt" 2>/dev/null) lines; $(grep '^T ' "$HZ/bench/out/$NAME/bench.log" 2>/dev/null | cut -d' ' -f1,2,4- | tr '\n' ' ')"
}
case "$1" in
t1)
  python "$HZ/engine/dllswap.py" use rebuilt7h-trace | tail -1
  one tr2_7h_1; one tr2_7h_2; one tr2_7h_3
  python "$HZ/engine/dllswap.py" use rebuilt7g | tail -1
  python "$HZ/engine/dllswap.py" use rebuilt7h-trace | tail -1
  one tr2_7h_4;;
t2)
  python "$HZ/engine/dllswap.py" use rebuilt7g-trace | tail -1
  one tr2_7g_1; one tr2_7g_2; one tr2_7g_3;;
esac
echo "TBLOCK END $1"
