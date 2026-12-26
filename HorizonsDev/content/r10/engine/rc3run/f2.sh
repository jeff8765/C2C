#!/bin/sh
# f2.sh: block F2 (decision 35): the eight batches staged with rebuilt8-rc3, plot-art VARIANT V1 (the file that loads)
# in place of the generated one; C1 rerun (strata_core2_tests_rc3b.py), then the drawing pictures (strata_gfx_tests.py,
# ENGINE_RC1 C4, no mouse half); at the end the generated file goes back and the stage is removed.  (r10-bench)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
V1="$HZ/content/r10/engine/gfx/variants/V1_generic_live/CIV4PlotLSystem.xml"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install_f2.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install_f2.txt"; exit 1; }
tail -1 "$RUN/stage_install_f2.txt"
cp -p "$ART" "$RUN/CIV4PlotLSystem.staged_f2.xml"
cp "$V1" "$ART"
echo "plot-art: $(sha1sum "$ART" | cut -c1-12) (V1); staged copy $(sha1sum "$RUN/CIV4PlotLSystem.staged_f2.xml" | cut -c1-12)"
cd "$HZ/bench"
echo "== C1"; python bench.py run rc3_rules6 timeout=1800 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=4 "ctl:scenario=$RUN/strata_core2_tests_rc3b.py" ctl:scn_mode=rules 2>&1 | grep -v "^  " | tail -2
if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi
python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1
echo "== C4 pictures"; python bench.py run rc3_gfx turns=50 timeout=2400 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$HZ/content/r10/engine/gfx/strata_gfx_tests.py" 2>&1 | grep -v "^  " | tail -4
if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -1; fi
echo "== restore"
cd "$HZ"
cp -p "$RUN/CIV4PlotLSystem.staged_f2.xml" "$ART"
python engine/dllswap.py use rebuilt8-rc3 | tail -1
python tools/test_stage.py remove > "$RUN/stage_remove_f2.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove_f2.txt"
python engine/dllswap.py status | head -1
echo "F2 END"
