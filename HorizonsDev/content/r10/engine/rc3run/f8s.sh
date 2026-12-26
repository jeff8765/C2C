#!/bin/sh
# f8s.sh: block F8, picture run 2 in step mode (set-2 sites one at a time on camera); (was) f8p.sh: picture run 2 again, the watcher WITHOUT the debugger (memory log + exit code): with the debugger
# attached the game window could not be brought to the front (rc3_gfx3: FRONT FAILED).
# (was) f8.sh: block F8 (decision 39): eight batches staged with rebuilt8-rc3 - the stage's own generated plot-art file, NO
# swap; picture run 2 (strata_gfx_tests.py, picture set 2), C3 once more (corrected strata_ai_tests.py), the 300-turn
# soak (fixed-seed Industrial game of C6, usage copy with saves every 50 turns and the validator at the end).  Every
# game runs with memwatch.py attached (catcher + memory log).  Restore at the end (trap).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
F8="$RUN/f8"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$F8"
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_f8s.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f8s.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F8 END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f8s.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_f8s.txt"; exit 1; }
tail -1 "$RUN/stage_install_f8s.txt"
echo "staged plot-art: $(stat -c %s "$ART") bytes, sha1 $(sha1sum "$ART" | cut -c1-12)"
cd "$HZ/bench"
watch() { python "$RUN/memwatch.py" "$F8/mem_$1.txt" "$OUT/$1" --max "$2" & }
ensure() { sleep 15; if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi; python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1; sleep 10; }
echo "== pictures 2"
watch rc3_gfx5 3600
python bench.py run rc3_gfx5 turns=50 timeout=3300 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$RUN/strata_gfx_tests_f8.py" ctl:scn_step=1 2>&1 | grep -v "^  " | grep "DONE\|EXITED\|TIMEOUT\|FRONT\|pictures"
ensure
