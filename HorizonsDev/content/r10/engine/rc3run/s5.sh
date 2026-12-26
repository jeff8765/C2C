#!/bin/sh
# s5.sh: block S5 - checks on the INSTALLED round 10 (rebuilt8 = rc3, eight batches + XB).  NO test stage, NO DLL
# swap: the game is started as installed and left so.  Baseline fingerprint of the installed state first; four bench
# games (bench.py closes only its own game since the own-pid fix), each with the watcher WITHOUT the debugger:
#   1 pictures + mouse (strata_gfx_tests_s5.py: sites l m i w x z + overview, hover / click on (b)) - load check here
#   2 C1 rules (strata_core2_tests_rc3b.py)      3 C3 AI (ai\strata_ai_tests.py)
#   4 fixed-seed Industrial game, option as a new game gets it, 60 turns (strata_ai_tests_soak2.py, census 770 / 800)
# A run that does not end with DONE stops the block.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
S5="$RUN/s5"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$S5"
cleanup() { cd "$HZ/bench"; python bench.py finish | tail -2; echo "S5 END $(date +%H:%M:%S)"; }
trap cleanup EXIT
cd "$HZ"
python engine/dllswap.py status | head -1
python tools/fingerprint.py take tools/fp_installed_s5.json --art
cd "$HZ/bench"
one() {   # one <name> <maxwatch> <bench args...>
  NAME="$1"; MX="$2"; shift 2
  echo "== $NAME $(date +%H:%M:%S)"
  python "$RUN/memwatch.py" "$S5/mem_$NAME.txt" "$OUT/$NAME" --max "$MX" &
  python bench.py run "$NAME" "$@" > "$S5/run_$NAME.txt" 2>&1
  grep -v "^  " "$S5/run_$NAME.txt" | grep "DONE\|EXITED\|TIMEOUT\|FRONT\|FATAL\|pictures\|front:"
  echo "   ended $(date +%H:%M:%S)"; sleep 15
  grep -q "^DONE" "$S5/run_$NAME.txt" || { echo "$NAME DID NOT END WITH DONE - block stopped"; exit 0; }
}
( sleep 90; python "$HZ/content/r10/engine/probe/run/mouseserver.py" "$OUT/s5_pics" 1500 ) &
one s5_pics 3000 turns=50 timeout=2700 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$RUN/strata_gfx_tests_s5.py" ctl:scn_mouse=1
one s5_c1 2000 timeout=1800 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=4 "ctl:scenario=$RUN/strata_core2_tests_rc3b.py" ctl:scn_mode=rules
one s5_c3 3000 timeout=2700 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL Era=C2C_ERA_INDUSTRIAL turns=35 "ctl:scenario=$HZ/content/r10/engine/ai/strata_ai_tests.py" ctl:scn_mode=cityai ctl:scn_safe=0 ctl:scn_turns=30
one s5_ind60 3600 timeout=3300 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 turns=60 ctl:fingerprint=1 "ctl:scenario=$RUN/strata_ai_tests_soak2.py" ctl:scn_mode=usage ctl:scn_turns=60 ctl:scn_every=30
