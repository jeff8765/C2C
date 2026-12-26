"""T1 / T2 offline: logs of a run and the help dump (r17-bench, 2026-12-19; read only except the two outputs).

    python -B t1_logs_r17.py <run> [<dump file>]
        - logs: PythonErr / Xml_MissingTypes / resmgr.log lines; xml.log error-ish lines and the round-17 files it read
        - dump: keeps the 326 round-17 buildings of ref/r17_buildings.tsv -> R17/bench/help_dump_r17.tsv; raw TXT_KEY
          or empty help texts are listed
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
run = sys.argv[1]
L = os.path.join(HZ, 'bench', 'out', run, 'logs')


def lines(n):
    p = os.path.join(L, n)
    if not os.path.isfile(p):
        return None
    return [l for l in open(p, encoding='latin-1').read().splitlines() if l.strip()]


for n in ('PythonErr.log', 'Xml_MissingTypes.log', 'resmgr.log'):
    v = lines(n)
    print('%-22s %s' % (n, 'no file' if v is None else '%d lines %s' % (len(v), v[:6])))
x = lines('xml.log') or []
bad = [l for l in x if re.search(r'error|fail|missing|not found|warning', l, re.I)]
r17 = [l for l in x if re.search(r'Horizons_(FP|FQ|FH|FL|FM|FR|FI|FT|FU|FO|FS|FG|ZZTEST)_', l)]
print('xml.log %d lines; error-ish %d %s; round-17 file lines %d (%s)' % (len(x), len(bad), bad[:5], len(r17),
      sorted(set(re.sub(r'.*?(Horizons_\w+?_CIV4\w+?\.xml).*', r'\1', l) for l in r17))[:3]))
if len(sys.argv) > 2:
    ref = [l.split('\t')[0] for l in open(os.path.join(HERE, 'ref', 'r17_buildings.tsv'))][1:]
    want = set(ref)
    keep = {}
    for l in open(sys.argv[2], encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 4 and p[0] == 'building' and p[1] in want:
            keep[p[1]] = l
    with open(os.path.join(HERE, 'help_dump_r17.tsv'), 'w', encoding='utf-8') as f:
        f.write('kind\ttype\tname\thelp (\\n = new line)\n')
        for t in ref:
            if t in keep:
                f.write(keep[t])
    raw = [t for t, l in keep.items() if 'TXT_KEY' in l or len(l.split('\t')[3].strip()) < 5]
    print('help dump: %d of %d round-17 buildings; raw TXT_KEY / empty: %d %s' % (len(keep), len(ref), len(raw), raw[:5]))
