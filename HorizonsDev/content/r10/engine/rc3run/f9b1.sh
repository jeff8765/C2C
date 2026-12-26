#!/bin/sh
# f9b1.sh: block F9b part 1 (decisions 40-42): new fingerprint baseline; eight batches staged with rebuilt8-rc3 on the
# changed staging (KFM rule, art-define overrides, merged _band models); picture run 3 (strata_gfx_tests_f9b.py = the
# new strata_gfx_tests.py + the XB text-key line), watcher WITHOUT the debugger; C3 only when the picture run ended
# normally.  Restore at the end (trap).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
OVR="$MOD/Assets/Modules/Horizons/Horizons_GX_ArtOverrides_CIV4ArtDefines_Improvement.xml"
F9="$RUN/f9"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$F9"
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_f9b1.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f9b1.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F9B1 END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f9b1.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_f9b1.txt"; exit 1; }
tail -1 "$RUN/stage_install_f9b1.txt"
echo "staged plot-art: $(stat -c %s "$ART") bytes, sha1 $(sha1sum "$ART" | cut -c1-12)"
if [ -f "$OVR" ]; then echo "override module file present: $(stat -c %s "$OVR") bytes"; else echo "OVERRIDE MODULE FILE MISSING"; fi
cd "$HZ/bench"
ps_other() { powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -match 'python' -and \$_.CommandLine -match 'assemble|integrate|test_stage|pack_|generat|make_' } | ForEach-Object { \$_.ProcessId.ToString() + ' ' + \$_.CreationDate.ToString('HH:mm:ss') + ' ' + \$_.CommandLine.Substring(0,[Math]::Min(160,\$_.CommandLine.Length)) }"; }
echo "== other pack tools before pictures:"; ps_other
echo "== pictures 3"
python "$RUN/memwatch.py" "$F9/mem_rc3_gfx8.txt" "$OUT/rc3_gfx8" --max 3600 &
python bench.py run rc3_gfx8 turns=50 timeout=3300 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$RUN/strata_gfx_tests_f9b.py" > "$F9/run_gfx8.txt" 2>&1
grep -v "^  " "$F9/run_gfx8.txt" | grep "DONE\|EXITED\|TIMEOUT\|FRONT\|pictures"
sleep 15
if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi
echo "== other pack tools after pictures:"; ps_other
if ! grep -q "^DONE" "$F9/run_gfx8.txt"; then echo "PICTURE RUN DID NOT END NORMALLY - stop"; exit 0; fi
python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1
sleep 10
echo "== C3"
python "$RUN/memwatch.py" "$F9/mem_rc3_city3.txt" "$OUT/rc3_city3" --max 3600 &
python bench.py run rc3_city3 timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL Era=C2C_ERA_INDUSTRIAL turns=35 "ctl:scenario=$HZ/content/r10/engine/ai/strata_ai_tests.py" ctl:scn_mode=cityai ctl:scn_safe=0 ctl:scn_turns=30 2>&1 | grep -v "^  " | grep "DONE\|EXITED\|TIMEOUT"
sleep 15
echo "== other pack tools after C3:"; ps_other
