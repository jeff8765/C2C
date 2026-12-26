#!/bin/sh
# f10.sh: block F10 - turn-time A/B WITHOUT the debugger.  Eight batches + rebuilt8-rc3 staged as in F9b; four fresh
# fixed-seed games (Standard, Industrial, seeds 777 / 31337), T 740-799 (60 turns), back to back ON, OFF, ON, OFF
# (OFF = option switched off by script at the start: scn_optionoff=1).  Same scenario load in all four (census at
# 770 and 800, no saves, no validator).  Watcher without debugger (memory log + exit code).  Restore at the end (trap).
# (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
F10="$RUN/f10"
SCN="$RUN/strata_ai_tests_soak2.py"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$F10"
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_f10.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f10.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F10 END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f10.txt" 2>&1 || { echo "STAGE REFUSED"; exit 1; }
tail -1 "$RUN/stage_install_f10.txt"
echo "staged plot-art: $(stat -c %s "$ART") bytes, sha1 $(sha1sum "$ART" | cut -c1-12)"
cd "$HZ/bench"
ps_other() { powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -match 'python' -and \$_.CommandLine -match 'assemble|integrate|test_stage|pack_|generat|make_' } | ForEach-Object { \$_.ProcessId.ToString() + ' ' + \$_.CreationDate.ToString('HH:mm:ss') + ' ' + \$_.CommandLine.Substring(0,[Math]::Min(160,\$_.CommandLine.Length)) }"; }
GAME="timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 turns=60 ctl:fingerprint=1 ctl:scn_mode=usage ctl:scn_turns=60 ctl:scn_every=30"
for R in on1 off1 on2 off2; do
  NAME="rc3_ab_$R"
  EXTRA=""
  case $R in off*) EXTRA="ctl:scn_optionoff=1";; esac
  echo "== $NAME $(date +%H:%M:%S)"; ps_other
  python "$RUN/memwatch.py" "$F10/mem_$NAME.txt" "$OUT/$NAME" --max 4000 &
  python bench.py run "$NAME" $GAME "ctl:scenario=$SCN" $EXTRA > "$F10/run_$NAME.txt" 2>&1
  grep -v "^  " "$F10/run_$NAME.txt" | grep "DONE\|EXITED\|TIMEOUT"
  echo "   ended $(date +%H:%M:%S)"; sleep 15
  if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi
  python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1; sleep 10
done
ps_other
