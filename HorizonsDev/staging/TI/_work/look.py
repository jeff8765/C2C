# Batch TI helper: look up live types in live_types.tsv.
#   python look.py <kind> <regex on TYPE or NAME> [more regexes ...]      (kind may be "any")
import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HERE, "live_types.tsv"), encoding="utf-8")][1:]
kind = sys.argv[1]
for pat in sys.argv[2:]:
    rx = re.compile(pat, re.I)
    n = 0
    for r in rows:
        if kind != "any" and r[0] != kind:
            continue
        if rx.search(r[1]) or rx.search(r[2]):
            print("%-12s %-52s %-36s %s" % (r[0], r[1], r[2][:36], r[3] if len(r) > 3 else ""))
            n += 1
    print("-- %s: %d" % (pat, n))
