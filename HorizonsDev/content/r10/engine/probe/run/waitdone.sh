#!/bin/sh
# waitdone.sh <run name> <max seconds>: waits until the run's bench.log has DONE / the game process is gone after
# having started, then prints the PROBE / FAIL / SHOT-problem lines.  (r10-bench, 2026-11-16)
L="/c/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/bench/out/$1/bench.log"
max=${2:-1500}
t=0
seen=0
while [ $t -lt $max ]; do
  if tasklist 2>/dev/null | grep -qi civ4beyond; then seen=1; fi
  if [ -f "$L" ] && grep -q "^DONE" "$L"; then break; fi
  if [ $seen = 1 ] && ! tasklist 2>/dev/null | grep -qi civ4beyond; then
    sleep 10
    if ! tasklist 2>/dev/null | grep -qi civ4beyond; then echo "GAME PROCESS GONE at $t s"; break; fi
  fi
  sleep 5; t=$((t+5))
done
date
grep -E "PROBE|FAIL|Traceback|Error|DONE|SHOT .*(BAD|MISSED)|FRONT" "$L" | grep -v "^PY " | head -150
