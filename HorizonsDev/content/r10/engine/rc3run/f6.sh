#!/bin/sh
# f6.sh: block F6 - M1 only (fixed scenario)
# C2 autoplay counters, C6 usage (100 turns, Industrial, fixed seeds), M1 measure on a copy of the player's big save.
# At the end (also when stopped: trap) the generated file goes back, the stage is removed, the save copy deleted.
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
V1="$HZ/content/r10/engine/gfx/variants/V1_generic_live/CIV4PlotLSystem.xml"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
AI="$RUN/strata_ai_tests_rc3.py"
SRC="/c/Users/jeffr/OneDrive/Documents/My Games/Beyond the Sword/Saves/single/jeffr March 21, AD-0895.CivBeyondSwordSave"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\big_3310.CivBeyondSwordSave'
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cleanup() {
  cd "$HZ"
  if tasklist | grep -qi civ4beyond; then python bench/bench.py finish | tail -1; fi
  if [ -f "$RUN/CIV4PlotLSystem.staged_f6.xml" ] && [ -f tools/test_stage_manifest.json ]; then cp -p "$RUN/CIV4PlotLSystem.staged_f6.xml" "$ART"; fi
  python engine/dllswap.py use rebuilt8-rc3 | tail -1
  if [ -f tools/test_stage_manifest.json ]; then python tools/test_stage.py remove > "$RUN/stage_remove_f6.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f6.txt"; fi
  rm -f bench/r10saves/*.CivBeyondSwordSave; rmdir bench/r10saves 2>/dev/null
  python engine/dllswap.py status | head -1
  echo "F6 END"
}
trap cleanup EXIT
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f6.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_f6.txt"; exit 1; }
tail -1 "$RUN/stage_install_f6.txt"
cp -p "$ART" "$RUN/CIV4PlotLSystem.staged_f6.xml"
cp "$V1" "$ART"
echo "plot-art: $(sha1sum "$ART" | cut -c1-12) (V1)"
mkdir -p bench/r10saves; cp "$SRC" bench/r10saves/big_3310.CivBeyondSwordSave
echo "save copy sha256 $(sha256sum bench/r10saves/big_3310.CivBeyondSwordSave | cut -c1-16)"
cd "$HZ/bench"
ensure() { if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi; python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1; }
echo "== M1"; python ab.py m1_rc3d "$SAVE" dll=rebuilt8-rc3 "ctl:scenario=$RUN/m1_measure.py" "stop=^M1 DONE" maxwait=5400 2>&1 | grep -v "^  " | tail -2
