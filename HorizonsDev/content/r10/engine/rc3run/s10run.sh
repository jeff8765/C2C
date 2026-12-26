#!/bin/sh
# s10run.sh (copy for S10; extra bench args after the 5th) <name> <WORLDSIZE_X> <turns> <timeout> <pics 0|1>: one S8 game - a NEW C2C_Sol game from the user's ini (Snail,
# Low, Temperate, Prehistoric, the user's GameOptions string), launched the user's way (ctl:modarg=0), s10_sol.py;
# pics=1: autorun=0, pictures first, then the scenario sets autoplay; pics=0: autorun=1.  Watcher WITHOUT the
# debugger.  The bench closes only its own game.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
mkdir -p "$RUN/s10"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cd "$HZ/bench"
python "$RUN/memwatch.py" "$RUN/s10/mem_$1.txt" "$OUT/$1" --max "$4" &
if [ "$5" = "1" ]; then
  python bench.py run "$1" turns="$3" timeout="$4" autorun=0 quickstart=1 WorldSize="$2" ctl:modarg=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$RUN/s10_sol.py"  > "$RUN/s10/run_$1.txt" 2>&1
else
  python bench.py run "$1" turns="$3" timeout="$4" autorun=1 quickstart=1 WorldSize="$2" ctl:modarg=0 "ctl:scenario=$RUN/s10_sol.py" $6 > "$RUN/s10/run_$1.txt" 2>&1
fi
grep -v "^  " "$RUN/s10/run_$1.txt" | grep "DONE\|EXITED\|TIMEOUT\|FATAL\|restored\|PLAYER SAVE\|pictures\|front:"
sleep 12
tail -1 "$RUN/s10/mem_$1.txt"
