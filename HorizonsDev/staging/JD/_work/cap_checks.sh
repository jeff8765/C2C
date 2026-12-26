#!/bin/sh
# capstone pass: post-generation checks per batch (read only).  sh cap_checks.sh NL NR ...
ST="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r14/staging"
TO="$ST/../tools"
for b in "$@"; do
  l=$(echo $b | tr A-Z a-z)
  echo "=== $b"
  (cd "$TO" && python names_r14.py --batch $b 2>&1 | grep "clash")
  (cd "$TO" && python validate_r14.py "$ST/$b" 2>&1 | tail -1)
  (cd "$TO" && python cost_r14.py check "$ST/$b" 2>&1 | grep "counting copies\|PRICE / WEAK" | sed 's/.*counting copies/  counting copies/')
  if [ -f "$ST/$b/_work/verify_$l.py" ]; then (cd "$ST/$b/_work" && python verify_$l.py 2>&1 | tail -1)
  elif [ -f "$ST/$b/_work/verify_r14t.py" ]; then (cd "$ST/$b/_work" && python verify_r14t.py $b 2>&1 | tail -1)
  else (cd "$ST/JI/_work" && python verify_r14t.py $b 2>&1 | tail -3 | sed 's/^/  (JI verifier) /'); fi
done
