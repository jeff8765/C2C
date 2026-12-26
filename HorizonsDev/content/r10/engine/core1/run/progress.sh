#!/bin/sh
# progress.sh <seconds> <file that ends the wait>: waits up to <seconds> (or until the file contains "ALL PASS" /
# "NOT ALL PASS" / an error box appears), then prints the newest bench run, its last log lines and any error box.
# (r10-bench, 2026-11-16)
HZ="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
OUT="$HZ/bench/out"
end=$(( $(date +%s) + ${1:-540} ))
while [ $(date +%s) -lt $end ]; do
  if [ -n "$2" ] && grep -q "ALL PASS\|Traceback" "$2" 2>/dev/null; then break; fi
  if python "$HZ/content/r10/engine/probe/run/dlgtext.py" 2>/dev/null | grep -q "DIALOG 'Error'\|Runtime"; then echo "ERROR BOX:"; python "$HZ/content/r10/engine/probe/run/dlgtext.py"; break; fi
  sleep 10
done
date
[ -n "$2" ] && cat "$2"
n=$(ls -t "$OUT" | head -1)
echo "newest run: $n"
tail -4 "$OUT/$n/bench.log" 2>/dev/null | cut -c1-200
tasklist | grep -i civ4beyond | head -2
