#!/bin/sh
# runB1.sh: run B of (a) - option entry + text installed, det1 / det2 under rebuilt7g and rebuilt8-e1 - then the install
# is put back at once (XML out, rebuilt7g), whatever the result.  (r10-bench, 2026-11-16)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
C1="$HZ/content/r10/engine/core1"
SAVE='C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r10saves\big_3310.CivBeyondSwordSave'
sh "$C1/run/xmlstage.sh" in || exit 1
python -u "$C1/parity8.py" rebuilt8-e1 "$SAVE" ref=rebuilt7g steps=det1,det2 tag=e1b maxwait=3600 timeout=3600 det1turns=15 det2turns=15
python "$HZ/engine/dllswap.py" use rebuilt7g
sh "$C1/run/xmlstage.sh" out
python "$HZ/bench/bench.py" status | sed -n 2p
echo "RUNB1 END"
