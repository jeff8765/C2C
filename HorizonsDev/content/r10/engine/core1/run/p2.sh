#!/bin/sh
# p2.sh: Parity 2 run P2 - parity8.py rebuilt8-rc3 against rebuilt7h: run A (entry absent: save, roundtrip, det1 60,
# det2 50), then run B (entry + text installed: det1 / det2 15 turns).  rebuilt7g and the original option file are put
# back after each block.  Needs the save copy bench\r10saves\big_3310.CivBeyondSwordSave.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
C1="$HZ/content/r10/engine/core1"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\big_3310.CivBeyondSwordSave'
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
python -u "$C1/parity8.py" rebuilt8-rc3 "$SAVE" ref=rebuilt7h steps=save,roundtrip,det1,det2 tag=rc3a maxwait=3600 timeout=3600
python "$HZ/engine/dllswap.py" use rebuilt7g
echo "P2A END"
sh "$C1/run/xmlstage.sh" in || exit 1
python -u "$C1/parity8.py" rebuilt8-rc3 "$SAVE" ref=rebuilt7h steps=det1,det2 tag=rc3b maxwait=3600 timeout=3600 det1turns=15 det2turns=15
python "$HZ/engine/dllswap.py" use rebuilt7g
sh "$C1/run/xmlstage.sh" out
python "$HZ/bench/bench.py" status | sed -n 2p
echo "P2 END"
