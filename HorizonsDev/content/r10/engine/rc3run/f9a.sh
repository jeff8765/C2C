#!/bin/sh
# f9a.sh: block F9a (decision 40): eight batches staged with rebuilt8-rc3 on the UNCHANGED staging (the stage's own
# generated plot-art file); the soak's save soak_t940 loaded and played on 40 turns on autoplay with the usage scenario
# (strata_ai_tests_f9a.py: every change event with its turn, era log); watcher WITHOUT the debugger (memory log + exit
# code) so the game writes its own minidump.  Run: f9a.sh <name>.  Try 2 (rc3_f9a2): ctl:killhuman=0 (try 1 removed player 0's 161 units at the load: ab.py default).  Restore at the end (trap).  (r10-bench, 2026-11-17)
NAME="${1:-rc3_f9a}"
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
F9="$RUN/f9"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\out\rc3_soak\soak_t940.CivBeyondSwordSave'
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$F9"
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_$NAME.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_$NAME.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F9A END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_$NAME.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_$NAME.txt"; exit 1; }
tail -1 "$RUN/stage_install_$NAME.txt"
echo "staged plot-art: $(stat -c %s "$ART") bytes, sha1 $(sha1sum "$ART" | cut -c1-12)"
cd "$HZ/bench"
python "$RUN/memwatch.py" "$F9/mem_$NAME.txt" "$OUT/$NAME" --max 5400 &
python ab.py "$NAME" "$SAVE" turns=45 "stop=^EAI DONE" maxwait=5000 "ctl:scenario=$RUN/strata_ai_tests_f9a.py" ctl:scn_mode=usage ctl:scn_turns=40 ctl:scn_every=1 ctl:scn_evmax=100000 ctl:killhuman=0 2>&1 | grep -v "^  " | tail -5
sleep 15
