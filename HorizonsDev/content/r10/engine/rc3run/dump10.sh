#!/bin/sh
# dump10.sh: the catalogue's round-10 help dump on the INSTALLED state (no stage, no DLL swap): bench run r10_dump with
# bench\scenarios\strata_dump.py (rows into bench\out\r10_dump\help_dump_more_r10.tsv, hover pictures through the
# guarded mouse server), watcher without debugger, the bench's own finish; fingerprint of the installed state before /
# after.  (r10-bench, 2026-11-17)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
RUN="$HZ/content/r10/engine/rc3run"
OUT="$HZ/bench/out"
if tasklist | grep -qi civ4beyond; then echo "a game is running - nothing started"; exit 1; fi
cleanup() { cd "$HZ/bench"; python bench.py finish | tail -2; echo "DUMP10 END $(date +%H:%M:%S)"; }
trap cleanup EXIT
cd "$HZ"
python engine/dllswap.py status | head -1
python tools/fingerprint.py take tools/fp_installed_dump10.json --art
cd "$HZ/bench"
python "$RUN/memwatch.py" "$RUN/s5/mem_r10_dump.txt" "$OUT/r10_dump" --max 1800 &
( sleep 90; python "$HZ/content/r10/engine/probe/run/mouseserver.py" "$OUT/r10_dump" 1200 ) &
python bench.py run r10_dump turns=2 timeout=1500 autorun=0 quickstart=1 WorldSize=WORLDSIZE_SMALL screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$HZ/bench/scenarios/strata_dump.py" > "$RUN/s5/run_r10_dump.txt" 2>&1
grep -v "^  " "$RUN/s5/run_r10_dump.txt" | grep "DONE\|EXITED\|TIMEOUT\|FRONT\|pictures\|front:"
sleep 10
