#!/bin/sh
# f1b.sh: block F1 (decision 32) - the eight round-10 batches staged with rebuilt8-rc3, the LIVE plot-art file in place of
# the generated one, then C1, C7, C5, A2; at the end the generated file goes back, the stage is removed and proven.
# (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
MOD="$HZ/.."
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
LIVE="$HZ/content/r10/engine/probe/run/backup/CIV4PlotLSystem.xml.live"
ART="$MOD/Assets/XML/Buildings/CIV4PlotLSystem.xml"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\big_3310.CivBeyondSwordSave'
RT_LONG="$HZ/bench/r10saves/rc3_rt2.CivBeyondSwordSave"
RT_SHORT='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\rc3_rt2.CivBeyondSwordSave'
L1="$HZ/content/r10/engine/core1/strata_core1_layers.py"
C2="$HZ/content/r10/engine/core2/strata_core2_tests.py"
C7="$RUN/strata_core2_tests_c7.py"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cd "$HZ"
python tools/fingerprint.py take tools/fp_before_teststage_r10.json --art
python tools/test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3 > "$RUN/stage_install2.txt" 2>&1 || { echo "STAGE REFUSED"; tail -20 "$RUN/stage_install2.txt"; exit 1; }
tail -3 "$RUN/stage_install2.txt"
cp -p "$ART" "$RUN/CIV4PlotLSystem.staged2.xml"
cp -p "$LIVE" "$ART"
echo "plot-art now: $(sha1sum "$ART" | cut -c1-12) (live), staged copy $(sha1sum "$RUN/CIV4PlotLSystem.staged2.xml" | cut -c1-12)"
cd "$HZ/bench"
echo "== C1"; python bench.py run rc3_rules timeout=1500 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 "ctl:scenario=$C2" ctl:scn_mode=rules 2>&1 | grep -v "^  " | tail -3
python "$HZ/engine/dllswap.py" use rebuilt8-rc3 | tail -1
echo "== C7"; python bench.py run rc3_off timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 "ctl:scenario=$C7" ctl:scn_mode=off ctl:scn_optionoff=1 2>&1 | grep -v "^  " | tail -3
echo "== C5"; rm -f "$RT_LONG"
python ab.py rc3_rt2_write "$SAVE" dll=rebuilt8-rc3 "ctl:scenario=$L1" ctl:scn_mode=write "ctl:scn_savefile=$RT_LONG" "stop=^E1 DONE" maxwait=3600 2>&1 | grep -v "^  " | tail -2
ls -la "$RT_LONG"
python ab.py rc3_rt2_read "$RT_SHORT" dll=rebuilt8-rc3 "ctl:scenario=$L1" ctl:scn_mode=read "ctl:scn_ref=$OUT/rc3_rt2_write/layers.tsv" "ctl:scn_refold=$OUT/rc3_rt2_write/plots_old.tsv" "stop=^E1 DONE" maxwait=3600 2>&1 | grep -v "^  " | tail -2
echo "== A2"
python ab.py rc3_old_7g "$SAVE" dll=rebuilt7g "ctl:scenario=$L1" ctl:scn_mode=dump "stop=^E1 DONE" maxwait=3600 2>&1 | grep -v "^  " | tail -2
python ab.py rc3_old_8 "$SAVE" dll=rebuilt8-rc3 "ctl:scenario=$L1" ctl:scn_mode=read "ctl:scn_refold=$OUT/rc3_old_7g/plots_old.tsv" "stop=^E1 DONE" maxwait=3600 2>&1 | grep -v "^  " | tail -2
echo "== restore"
if tasklist | grep -qi civ4beyond; then python bench.py finish | tail -2; fi
cd "$HZ"
cp -p "$RUN/CIV4PlotLSystem.staged2.xml" "$ART"
python engine/dllswap.py use rebuilt8-rc3 | tail -1
python tools/test_stage.py remove > "$RUN/stage_remove2.txt" 2>&1; echo "remove exit $?"; tail -2 "$RUN/stage_remove2.txt"
python engine/dllswap.py status | head -1
echo "F1B END"
