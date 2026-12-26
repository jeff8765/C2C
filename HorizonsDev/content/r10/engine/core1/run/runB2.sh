#!/bin/sh
# runB2.sh: (c) old save under both DLLs, (b) save round-trip with layers, the option picture - all with run B's XML
# installed - then the install is put back at once (XML out, rebuilt7g), whatever the result.  (r10-bench, 2026-11-16)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
C1="$HZ/content/r10/engine/core1"
SCN="$C1/strata_core1_layers.py"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\big_3310.CivBeyondSwordSave'
RT_LONG="$HZ/bench/r10saves/e1_rt.CivBeyondSwordSave"
RT_SHORT='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\e1_rt.CivBeyondSwordSave'
OUT="$HZ/bench/out"
sh "$C1/run/xmlstage.sh" in || exit 1
cd "$HZ/bench"
# (c) a rebuilt7g save (the player's, round-9 XML) under rebuilt7g, then under rebuilt8-e1
python ab.py e1_old_7g "$SAVE" dll=rebuilt7g "ctl:scenario=$SCN" ctl:scn_mode=dump "stop=^E1 DONE" maxwait=3600
python ab.py e1_old_8 "$SAVE" dll=rebuilt8-e1 "ctl:scenario=$SCN" ctl:scn_mode=read "ctl:scn_refold=$OUT/e1_old_7g/plots_old.tsv" "stop=^E1 DONE" maxwait=3600
# (b) layers written, saved, read back by rebuilt8-e1; the same save read by rebuilt7g (must load, skips the block)
rm -f "$RT_LONG"
python ab.py e1_rt_write "$SAVE" dll=rebuilt8-e1 "ctl:scenario=$SCN" ctl:scn_mode=write "ctl:scn_savefile=$RT_LONG" "stop=^E1 DONE" maxwait=3600
ls -la "$RT_LONG"
python ab.py e1_rt_read "$RT_SHORT" dll=rebuilt8-e1 "ctl:scenario=$SCN" ctl:scn_mode=read "ctl:scn_ref=$OUT/e1_rt_write/layers.tsv" "ctl:scn_refold=$OUT/e1_rt_write/plots_old.tsv" "stop=^E1 DONE" maxwait=3600
python ab.py e1_rt_read7g "$RT_SHORT" dll=rebuilt7g "ctl:scenario=$SCN" ctl:scn_mode=read "ctl:scn_refold=$OUT/e1_rt_write/plots_old.tsv" "stop=^E1 DONE" maxwait=3600
# the option in a new game + the in-game settings page (picture)
python "$HZ/engine/dllswap.py" use rebuilt8-e1
python bench.py run e1b_optpic turns=50 timeout=1500 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$C1/e1_optpic.py"
python "$HZ/engine/dllswap.py" use rebuilt7g
sh "$C1/run/xmlstage.sh" out
python bench.py status | sed -n 2p
echo "RUNB2 END"
