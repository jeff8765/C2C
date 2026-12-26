#!/bin/sh
# f9b2.sh: block F9b part 2 (decision 42 gate (2) + (3)) - PREPARED during part 1, started only on the coordinator's word.
# Eight batches staged with rebuilt8-rc3 (fixed staging); (2) a FRESH 300-turn soak of the fixed-seed Industrial game
# (Standard, seeds 777 / 31337, usage scenario strata_ai_tests_soak2.py: counters, a save every 50 turns, era log, the
# validator at the end) with the DEBUGGER watcher (memwatch.py --debug: every first-chance exception logged, a full
# dump on the first two first-chance access violations and on any second-chance exception); (3) the option-OFF
# control: the same game to the same turn with GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS switched OFF at the start
# (scn_optionoff=1), same watcher - for the turn time.  The control runs only when the soak ended normally.
# Restore at the end (trap).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
F9="$RUN/f9"
SCN="$RUN/strata_ai_tests_soak2.py"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$F9/dumps"
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_f9b2.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f9b2.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F9B2 END"
}
trap cleanup EXIT
cd "$HZ"
python "$RUN/mk_soak2.py"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f9b2.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_f9b2.txt"; exit 1; }
tail -1 "$RUN/stage_install_f9b2.txt"
echo "staged plot-art: $(stat -c %s "$ART") bytes, sha1 $(sha1sum "$ART" | cut -c1-12)"
cd "$HZ/bench"
ps_other() { powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -match 'python' -and \$_.CommandLine -match 'assemble|integrate|test_stage|pack_|generat|make_' } | ForEach-Object { \$_.ProcessId.ToString() + ' ' + \$_.CreationDate.ToString('HH:mm:ss') + ' ' + \$_.CommandLine.Substring(0,[Math]::Min(160,\$_.CommandLine.Length)) }"; }
GAME="timeout=14400 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 turns=300 ctl:fingerprint=1"
echo "== soak (option ON) $(date +%H:%M:%S)"; ps_other
python "$RUN/memwatch.py" "$F9/mem_rc3_soak2.txt" "$OUT/rc3_soak2" --debug "$F9/dumps" --max 15000 &
python bench.py run rc3_soak2 $GAME "ctl:scenario=$SCN" ctl:scn_mode=usage ctl:scn_turns=300 ctl:scn_every=10 ctl:scn_saveevery=50 ctl:scn_validate=1 > "$F9/run_soak2.txt" 2>&1
grep -v "^  " "$F9/run_soak2.txt" | grep "DONE\|EXITED\|TIMEOUT"
echo "   ended $(date +%H:%M:%S)"; sleep 15
if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi
ps_other
if ! grep -q "^DONE" "$F9/run_soak2.txt"; then echo "SOAK DID NOT END NORMALLY - stop (no control run)"; exit 0; fi
python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1; sleep 10
echo "== control (option OFF) $(date +%H:%M:%S)"; ps_other
python "$RUN/memwatch.py" "$F9/mem_rc3_off300.txt" "$OUT/rc3_off300" --debug "$F9/dumps" --max 15000 &
python bench.py run rc3_off300 $GAME "ctl:scenario=$SCN" ctl:scn_mode=usage ctl:scn_turns=300 ctl:scn_every=50 ctl:scn_optionoff=1 > "$F9/run_off300.txt" 2>&1
grep -v "^  " "$F9/run_off300.txt" | grep "DONE\|EXITED\|TIMEOUT"
echo "   ended $(date +%H:%M:%S)"; sleep 15
ps_other
