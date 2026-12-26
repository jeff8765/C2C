#!/bin/sh
# var.sh: the plot-art variants of engine\gfx\variants (README order): stage with rc3, swap a variant over the staged
# plot-art file, start a new game (Small, 1 turn), "loads" = the hook wrote START NEW; V1 first, then V2 if V1 loads,
# else V3, then V4 only if V3 exits.  At the end the staged file goes back and the stage is removed.  (r10-bench)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
VAR="$HZ/content/r10/engine/gfx/variants"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_var.txt" 2>&1 || { echo "STAGE REFUSED"; exit 1; }
cp -p "$ART" "$RUN/CIV4PlotLSystem.staged_var.xml"
echo "staged plot-art $(sha1sum "$ART" | cut -c1-12)"
try() {
  V="$1"
  cp "$VAR/$V/CIV4PlotLSystem.xml" "$ART"
  echo "== $V: $(sha1sum "$ART" | cut -c1-12)"
  (cd "$HZ/bench" && python bench.py run "var_$V" timeout=1200 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=1 2>&1 | grep -v "^  " | grep "DONE\|EXITED\|TIMEOUT")
  if tasklist | grep -qi civ4beyond; then python "$HZ/bench/bench.py" finish | tail -1; fi
  python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1
  if grep -q "^START NEW" "$HZ/bench/out/var_$V/bench.log" 2>/dev/null; then echo "$V LOADS"; return 0; else echo "$V EXITS"; return 1; fi
}
if try V1_generic_live; then
  try V2_band_one_prod
else
  if ! try V3_both; then try V4_both_live_art; fi
fi
cp -p "$RUN/CIV4PlotLSystem.staged_var.xml" "$ART"
python tools/test_stage.py remove > "$RUN/stage_remove_var.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_var.txt"
python engine/dllswap.py status | head -1
echo "VAR END"
