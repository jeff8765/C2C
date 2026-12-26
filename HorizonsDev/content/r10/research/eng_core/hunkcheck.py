# Checks whether each hunk of the modmod's unified diffs (third-party, read as DATA only) finds its
# context + removed lines in OUR live file, and at which line offset.  Read only.
# Run:  python -I hunkcheck.py   -> prints a table, writes hunkcheck.txt next to this script
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
DIFFS = os.path.join(MOD, r"HorizonsDev\content\r10\reference\modmod_diffs")
out = []
for fn in sorted(os.listdir(DIFFS)):
    if not fn.endswith(".modmod.diff"):
        continue
    rel = fn[:-len(".modmod.diff")].replace("__", os.sep)
    live = os.path.join(MOD, rel)
    with open(os.path.join(DIFFS, fn), "r", encoding="latin-1") as f:
        dl = f.read().split("\n")
    if not os.path.exists(live):
        out.append("%s\tMISSING live file" % rel)
        continue
    with open(live, "r", encoding="latin-1") as f:
        ll = [x.rstrip("\r") for x in f.read().split("\n")]
    hunks = []
    cur = None
    for x in dl:
        m = re.match(r"^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@", x)
        if m:
            cur = [int(m.group(1)), []]
            hunks.append(cur)
        elif cur is not None and (x.startswith(" ") or x.startswith("-")):
            cur[1].append(x[1:].rstrip("\r"))
        elif cur is not None and x == "":
            pass
    for start, old in hunks:
        n = len(old)
        found = []
        for i in range(0, len(ll) - n + 1):
            if ll[i:i + n] == old:
                found.append(i + 1)
        if not found:
            # whitespace-insensitive retry
            s_old = [o.strip() for o in old]
            for i in range(0, len(ll) - n + 1):
                if [y.strip() for y in ll[i:i + n]] == s_old:
                    found.append(-(i + 1))
        if not found:
            res = "NO MATCH"
        else:
            best = min(found, key=lambda v: abs(abs(v) - start))
            res = ("ws-only " if best < 0 else "") + "at %d (offset %+d)%s" % (abs(best), abs(best) - start, " x%d" % len(found) if len(found) > 1 else "")
        out.append("%s\t@@-%d\t%d lines\t%s" % (rel, start, n, res))
txt = "\n".join(out) + "\n"
with open(os.path.join(HERE, "hunkcheck.txt"), "w", encoding="ascii", errors="replace") as f:
    f.write(txt)
print(txt)
