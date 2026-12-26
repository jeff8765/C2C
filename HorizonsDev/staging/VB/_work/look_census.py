# -*- coding: ascii -*-
"""Print the census dump blocks of named live civics (Rev tags left out, long lines cut). Read-only helper.
    python look_census.py CIVIC_A CIVIC_B ..."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
lines = open(os.path.join(HERE, "census.txt"), encoding="latin-1").read().split("\n")
start = [i for i, l in enumerate(lines) if l.startswith("== full dump per civic")][0]
want = set(sys.argv[1:])
cur = None
for l in lines[start + 1:]:
    if l and not l.startswith(" "):
        parts = l.split()
        cur = parts[1] if len(parts) > 1 else None
        if cur in want:
            print(l)
        continue
    if cur in want:
        s = l.strip()
        if s.startswith("iRev") or s.startswith("bCommunism") or s.startswith("bCanDoElection") or s.startswith("fRev"):
            continue
        print(l[:230])
