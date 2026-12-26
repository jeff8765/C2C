#!/bin/sh
# f7.sh: block F7 (decision 38): rc3_new_8 again (same seeds / stage / V1) with a memory + exit-code watcher attached
# as a debugger (memwatch.py: a full dump on an unhandled exception), a save at turn 815, proxy counters every usage
# line and every turn from 810.  If the game exits before turn 840: the turn-815 save under rc3 (staged plot-art V1),
# then under rc3 with the LIVE plot-art file.  Restore at the end (trap).  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
V1="$HZ/content/r10/engine/gfx/variants/V1_generic_live/CIV4PlotLSystem.xml"
LIVE="$HZ/content/r10/engine/probe/run/backup/CIV4PlotLSystem.xml.live"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
AI="$RUN/strata_ai_tests_f7b.py"
F7="$RUN/f7"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
mkdir -p "$F7"
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f tools/test_stage_manifest.json ]; then cp -p "$RUN/CIV4PlotLSystem.staged_f7b.xml" "$ART"; python engine/dllswap.py use rebuilt8-rc3 | tail -1; python tools/test_stage.py remove > "$RUN/stage_remove_f7b.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f7b.txt"; fi
  python engine/dllswap.py status | head -1
  echo "F7 END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f7b.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_f7b.txt"; exit 1; }
cp -p "$ART" "$RUN/CIV4PlotLSystem.staged_f7b.xml"
cp "$V1" "$ART"
echo "plot-art: $(sha1sum "$ART" | cut -c1-12) (V1)"
cd "$HZ/bench"
watch() { python "$RUN/memwatch.py" "$F7/mem_$1.txt" "$OUT/$1" --debug "$F7/dumps" --max 7000 & }
ensure() { if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi; python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1; }
echo "== main run"
watch rc3_new_8c
python bench.py run rc3_new_8c timeout=5400 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 turns=100 ctl:fingerprint=1 "ctl:scenario=$AI" ctl:scn_mode=usage ctl:scn_turns=100 ctl:scn_every=10 ctl:scn_dense=810 ctl:scn_saveturn=815 2>&1 | grep -v "^  " | grep "DONE\|EXITED\|TIMEOUT"
sleep 15; ensure
LASTT=$(grep '^T ' "$OUT/rc3_new_8c/bench.log" | tail -1 | cut -d' ' -f2)
echo "main run last T line: $LASTT"
SAVE="$OUT/rc3_new_8c/f7_t815.CivBeyondSwordSave"
if [ "$LASTT" -lt 839 ] && [ -f "$SAVE" ]; then
  echo "== from the turn-815 save, plot-art V1"
  watch rc3_f7_815v1
  python ab.py rc3_f7_815v1 "$SAVE" dll=rebuilt8-rc3 turns=12 "stop=^DONE" maxwait=2400 2>&1 | grep -v "^  " | tail -2
  sleep 15; ensure
  echo "== from the turn-815 save, plot-art LIVE"
  cp "$LIVE" "$ART"
  watch rc3_f7_815live
  python ab.py rc3_f7_815live "$SAVE" dll=rebuilt8-rc3 turns=12 "stop=^DONE" maxwait=2400 2>&1 | grep -v "^  " | tail -2
  sleep 15; ensure
fi
