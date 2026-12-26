#!/bin/sh
# runB3.sh: the option picture (new game under rebuilt8-e1, option entry + text installed), then the install is put back
# at once.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
C1="$HZ/content/r10/engine/core1"
sh "$C1/run/xmlstage.sh" in || exit 1
python "$HZ/engine/dllswap.py" use rebuilt8-e1
cd "$HZ/bench"
python bench.py run e1b_optpic turns=50 timeout=1500 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$C1/e1_optpic.py"
python "$HZ/engine/dllswap.py" use rebuilt7g
sh "$C1/run/xmlstage.sh" out
python bench.py status | sed -n 2p
echo "RUNB3 END"
