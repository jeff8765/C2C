#!/bin/sh
# f9b3.sh: F9b-2 follow-up: the soak's last save soak_t1040 loaded (eight batches + rc3 staged as in the soak) and the
# full map validator run once with every MISMATCH plot named with its layers (valsave.py); the soak's own end
# validator printed raw lines only.  Debugger watcher.  Restore at the end (trap).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
F9="$RUN/f9"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\out\RC3_SO~1\soak_t1040.CivBeyondSwordSave'
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_f9b3.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f9b3.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F9B3 END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f9b3.txt" 2>&1 || { echo "STAGE REFUSED"; exit 1; }
tail -1 "$RUN/stage_install_f9b3.txt"
cd "$HZ/bench"
python "$RUN/memwatch.py" "$F9/mem_rc3_valsave.txt" "$OUT/rc3_valsave" --debug "$F9/dumps" --max 2400 &
python ab.py rc3_valsave "$SAVE" turns=1 "stop=^(VS SUMMARY|DONE)" maxwait=2000 "ctl:scenario=$RUN/valsave.py" ctl:killhuman=0 2>&1 | grep -v "^  " | tail -3
sleep 15
