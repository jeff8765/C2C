#!/bin/sh
# detdump.sh <run name> <dll>: det1's game for 2 turns with the e1_detdump.py scenario (r10-bench)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
python "$HZ/engine/dllswap.py" use "$2"
cd "$HZ/bench"
python bench.py run "$1" timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=2 Era=C2C_ERA_CLASSICAL "ctl:scenario=C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r10/engine/core1/e1_detdump.py"
