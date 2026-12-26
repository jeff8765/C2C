# r17-bench: compare two fp17_live fingerprints (Python 3). Usage: python -B fp_cmp_r17.py <a.json> <b.json>
import json
import sys


def load(p):
    d = json.load(open(p, encoding="utf-8"))
    if isinstance(d, dict) and "files" in d and isinstance(d["files"], dict):
        d = d["files"]
    return d


a = load(sys.argv[1])
b = load(sys.argv[2])
ch = [k for k in a if k in b and a[k] != b[k]]
ad = [k for k in b if k not in a]
rm = [k for k in a if k not in b]
print("%d / %d entries: %d changed, %d added, %d removed" % (len(a), len(b), len(ch), len(ad), len(rm)))
for k in (ch + ad + rm)[:10]:
    print("  ", k)
sys.exit(0 if not (ch or ad or rm) else 1)
