#!/bin/sh
# trun.sh <run name> <dll> <turns> [notrace]: det1's game with e1_detdump.py under <dll>; unless "notrace", the trace
# switch file bench\rng_trace_on.txt names run\trace\<run name>.txt before the start and is deleted afterwards;
# rebuilt7g is put back by n2run.sh.  (r10-bench, 2026-11-17, Trace 1)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
R="$HZ/content/r10/engine/core1/run"
SW="$HZ/bench/rng_trace_on.txt"
WIN='C:\Program Files (x86)\Steam\steamapps\common\Sid Meier'"'"'s Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r10\engine\core1\run\trace'
NAME="$1"; DLL="$2"; TURNS="$3"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
rm -f "$R/trace/$NAME.txt"
if [ "$4" != "notrace" ]; then printf '%s' "$WIN\\$NAME.txt" > "$SW"; echo "switch: $(cat "$SW")"; fi
sh "$R/n2run.sh" "$NAME" "$DLL" e1_detdump.py turns=$TURNS
rm -f "$SW"
ls -la "$R/trace/$NAME.txt" 2>&1 | tail -1
echo "TRUN END $NAME"
