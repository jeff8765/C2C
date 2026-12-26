#!/bin/bash
# two picture runs of the real game, one after the other: resources + improvements, then the wonders of the second wave
cd "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/bench"
S="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/bench/scenarios"
COMMON=(turns=50 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded")
if [ "$1" != "wonders" ]; then
python -u bench.py run "$1" "${COMMON[@]}" "ctl:scenario=$S/art_pictures.py" "ctl:scn_zooms=0.07,0.18" "ctl:scn_show=$2" 2>&1 | grep -v "^restored" | tail -12
fi
if [ -n "$3" ]; then
python -u bench.py run "$3" "${COMMON[@]}" "ctl:scenario=$S/atlas_pictures.py" "ctl:scn_r6_lists=$S/r6_lists.tsv" "ctl:scn_mode=wonders" "ctl:scn_zooms=0.08,0.18,0.30" "ctl:scn_only=$4" 2>&1 | grep -v "^restored" | tail -12
fi
