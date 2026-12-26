# -*- coding: utf-8 -*-
"""Name check for batch WT: every display name and Type of the batch against content\\r8\\names_existing_r8.tsv
(all kinds, dead rows included) and against the other staged batches' GameText / XML (round-8 batches written now).

    python names_wt.py            (reads the names from gen_wt.py)
    python names_wt.py "Some Name" ...
"""
import os, io, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(WT))


def norm(s):
    return re.sub(r'[^a-z0-9]', '', re.sub(r'\[LINK=[^\]]*\]|\[\\LINK\]', '', s.lower()))


def existing():
    rows = []
    for l in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
        p = l.split('\t')
        if len(p) >= 3:
            rows.append((p[0], p[1], p[2]))
    return rows


def staged_texts():
    out = []
    for f in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
        b = f.split(os.sep)[-6] if False else os.path.relpath(f, os.path.join(HZ, 'staging')).split(os.sep)[0]
        if b == 'WT':
            continue
        s = io.open(f, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'<Tag>([^<]*)</Tag>\s*<English>([^<]*)</English>', s):
            k = m.group(1)
            if k.endswith(('_PEDIA', '_STRATEGY', '_HELP', '_QUOTE')):
                continue
            out.append((b, k, m.group(2)))
    return out


def check(names, types):
    ex = existing()
    st = staged_texts()
    exn = {}
    for k, t, n in ex:
        exn.setdefault(norm(n), []).append((k, t, n))
    stn = {}
    for b, k, n in st:
        stn.setdefault(norm(n), []).append((b, k, n))
    ext = set(t for k, t, n in ex)
    bad = 0
    for n in names:
        hits = exn.get(norm(n), []) + [('staged ' + b, k, v) for b, k, v in stn.get(norm(n), [])]
        if hits:
            bad += 1
            print('NAME CLASH  %-34s %s' % (n, hits[:3]))
    for t in types:
        if t in ext:
            bad += 1
            print('TYPE CLASH  %s' % t)
    # staged XML Types of other batches
    for f in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', 'Horizons', '*.xml')):
        if os.sep + 'WT' + os.sep in f:
            continue
        s = io.open(f, encoding='utf-8', errors='replace').read()
        for t in types:
            if '<Type>%s</Type>' % t in s:
                bad += 1
                print('TYPE CLASH (staged) %s in %s' % (t, f))
    print('name check: %d names, %d types, %d clashes' % (len(names), len(types), bad))
    return bad


if __name__ == '__main__':
    if len(sys.argv) > 1:
        check(sys.argv[1:], [])
    else:
        sys.path.insert(0, HERE)
        import gen_wt
        check(gen_wt.all_names(), gen_wt.all_types())
