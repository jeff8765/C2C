#!/bin/sh
# s6run.sh <name> <WORLDSIZE_X> <timeout> ["--debug <dir>"]: one S6 game - a NEW game from the user's current ini (Map C2C_Sol, Snail, Low,
# Temperate, Prehistoric, the user's GameOptions string) with the world size given, 3 turns of autoplay, s6_info.py,
# watcher without debugger.  The bench closes only its own game.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
mkdir -p "$RUN/s6"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cd "$HZ/bench"
python "$RUN/memwatch.py" "$RUN/s6/mem_$1.txt" "$OUT/$1" $4 --max "$3" &
python bench.py run "$1" turns=3 timeout="$3" autorun=1 quickstart=1 WorldSize="$2" "ctl:scenario=$RUN/s6_info.py" > "$RUN/s6/run_$1.txt" 2>&1
grep -v "^  " "$RUN/s6/run_$1.txt" | grep "DONE\|EXITED\|TIMEOUT\|FATAL\|restored\|PLAYER SAVE"
sleep 12
