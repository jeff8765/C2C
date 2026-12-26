#!/bin/sh
# f1e.sh: C1 again with strata_core2_tests_rc3b.py (setup fixed, rules one turn later, R12 diagnostics); the same stage, plot-art V1 (the fixed file)
# plot-art file in place for the runs, then the generated file back, stage removed.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
LIVE="$HZ/content/r10/engine/gfx/variants/V1_generic_live/CIV4PlotLSystem.xml"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
SCN="$RUN/strata_core2_tests_rc3b.py"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install5.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install3.txt"; exit 1; }
tail -1 "$RUN/stage_install5.txt"
cp -p "$ART" "$RUN/CIV4PlotLSystem.staged5.xml"
cp -p "$LIVE" "$ART"
cd "$HZ/bench"
echo "== C1"; python bench.py run rc3_rules5 timeout=1800 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=4 "ctl:scenario=$SCN" ctl:scn_mode=rules 2>&1 | grep -v "^  " | tail -2
python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1
echo "== restore"
if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -2; fi
cd "$HZ"
cp -p "$RUN/CIV4PlotLSystem.staged5.xml" "$ART"
python engine/dllswap.py use rebuilt8-rc3 | tail -1
python tools/test_stage.py remove > "$RUN/stage_remove5.txt" 2>&1; echo "remove exit $?"; tail -1 "$RUN/stage_remove3.txt"
python engine/dllswap.py status | head -1
echo "F1E END"
