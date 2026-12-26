#!/bin/sh
# n2run.sh <run name> <dll> <scenario file name in core1\> [extra ctl args]: det1's game for 2 turns under <dll> with
# the scenario, then rebuilt7g is put back at once.  (r10-bench, 2026-11-17, Narrowing 2)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
C1="$HZ/content/r10/engine/core1"
NAME="$1"; DLL="$2"; SCN="$3"; shift 3
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
python "$HZ/engine/dllswap.py" use "$DLL"
cd "$HZ/bench"
python bench.py run "$NAME" timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=2 Era=C2C_ERA_CLASSICAL "ctl:scenario=$C1/$SCN" "$@"
python "$HZ/engine/dllswap.py" use rebuilt7g
python bench.py status | sed -n 2p
echo "N2RUN END $NAME"
