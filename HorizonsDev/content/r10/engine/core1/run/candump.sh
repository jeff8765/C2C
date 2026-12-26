#!/bin/sh
# candump.sh: the save step's game (big save copy, player turns once) under rebuilt7g and rebuilt8-e1 with the
# e1_candump.py scenario; puts rebuilt7g back at the end (r10-bench)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\big_3310.CivBeyondSwordSave'
SCN="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r10/engine/core1/e1_candump.py"
cd "$HZ/bench"
python ab.py e1n_can_7g "$SAVE" dll=rebuilt7g ctl:fingerprint=2 "ctl:scenario=$SCN" "stop=^E1CAN DONE" maxwait=3600
python ab.py e1n_can_e1 "$SAVE" dll=rebuilt8-e1 ctl:fingerprint=2 "ctl:scenario=$SCN" "stop=^E1CAN DONE" maxwait=3600
python "$HZ/engine/dllswap.py" use rebuilt7g
python bench.py status | sed -n 2p
