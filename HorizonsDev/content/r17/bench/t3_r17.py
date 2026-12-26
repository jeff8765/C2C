"""T3 offline (r17-bench, 2026-12-19): the player's save copy with round 17 - read only, writes R17/bench/runs/t3_*.txt.

    python -B t3_r17.py census <run>               buildable.tsv / wonders.tsv / BBAI.log of the census run
    python -B t3_r17.py states <runA>:<tag> <runB>:<tag>   compare two state files (e.g. r17_T3n1:load r17_T3c:recalc)
"""
import collections
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(HZ, 'bench', 'out')


def tsv(p):
    rows = open(p, encoding='latin-1').read().splitlines()
    h = rows[0].split('\t')
    return [dict(zip(h, r.split('\t'))) for r in rows[1:] if r.strip()]


def census(run):
    d = os.path.join(OUT, run)
    out = []
    w = out.append
    b = tsv(os.path.join(d, 'buildable.tsv'))
    per = collections.OrderedDict()
    for r in b:
        k = r['city']
        per.setdefault(k, {'pop': int(r['pop']), 'prod': int(r['production']), 'n': 0, 'h': 0, 'turns': [], 'kinds': collections.Counter(),
                           'batch': collections.Counter()})
        x = per[k]
        x['n'] += 1
        x['h'] += int(r['hammers'])
        x['turns'].append(int(r['turns']))
        x['kinds'][r['kind']] += 1
        x['batch'][r['batch']] += 1
    w('# T3 census %s: round-17 buildings player 0 can build right now (canConstruct(b, False, False, False))' % run)
    w('city | pop | production / turn | buildable | ORD / NW / WW | hammers total | hammers / production (turns of the whole city) | median turns each')
    allb = collections.Counter()
    for r in b:
        allb[r['type']] += 1
    for k, x in per.items():
        w('%s | %d | %d | %d | %d / %d / %d | %d | %.0f | %s' % (k, x['pop'], x['prod'], x['n'], x['kinds']['ORD'], x['kinds']['NW'], x['kinds']['WW'], x['h'],
                                                            x['h'] / max(1, x['prod']), statistics.median(x['turns']) if x['turns'] else '-'))
    ns = [x['n'] for x in per.values()]
    w('cities %d (with any: %d); buildable per city min %d / median %s / max %d; distinct round-17 buildings buildable somewhere: %d; pairs %d' % (
        len(per), sum(1 for n in ns if n), min(ns) if ns else 0, statistics.median(ns) if ns else '-', max(ns) if ns else 0, len(allb), len(b)))
    bb = collections.Counter()
    for r in b:
        bb[r['batch']] += 1
    w('pairs by batch: %s' % dict(bb))
    w('distinct by batch: %s' % dict(collections.Counter(r['batch'] for r in {r['type']: r for r in b}.values())))
    wo = tsv(os.path.join(d, 'wonders.tsv'))
    for kind in ('WW', 'NW'):
        op = [r for r in wo if r['kind'] == kind and int(r['cities_can_build_now']) > 0]
        known = [r for r in wo if r['kind'] == kind and r['tech_known'] == '1']
        w('%s: %d of %d have their technology known; %d open now (buildable in >= 1 city): %s' % (
            kind, len(known), sum(1 for r in wo if r['kind'] == kind), len(op), ', '.join('%s (%s, %s cities)' % (r['type'][12:], r['batch'], r['cities_can_build_now']) for r in op)))
        nb = [r['type'][12:] for r in known if int(r['cities_can_build_now']) == 0]
        if nb:
            w('   %s with the technology known but not buildable now: %s' % (kind, ', '.join(nb)))
    # the capital's AI values
    cand = tsv(os.path.join(d, 'ai_candidates.tsv'))
    bydesc = {}
    for r in cand:
        bydesc.setdefault(r['desc'], r)
    p = os.path.join(d, 'logs', 'BBAI.log')
    if os.path.isfile(p):
        log = open(p, encoding='latin-1', errors='replace').read().splitlines()
        cap = cand[0]['city'] if cand else '?'
        rx = re.compile(r'City (.+?) base value for (.+?) \(flags ([0-9a-f]+)\)=(-?\d+)')
        rf = re.compile(r'\s+final value (-?\d+)')
        rp = re.compile(r'City (.+?) pushes production of (building|unit|project|process) (.+?)( with .*)?$')
        vals = collections.defaultdict(dict)
        pushes = []
        cur = None
        for line in log:
            m = rp.search(line)
            if m and m.group(1) == cap:
                pushes.append('%s %s' % (m.group(2), m.group(3).strip()))
                continue
            m = rx.search(line)
            if m:
                cur = None
                if m.group(1) == cap:
                    cur = (m.group(3), m.group(2))
                    vals[cur[0]][cur[1]] = [int(m.group(4)), None]
                continue
            m = rf.match(line)
            if m and cur:
                vals[cur[0]][cur[1]][1] = int(m.group(1))
                cur = None
        w('\n# capital %s: BBAI.log %d lines; value calls by flags: %s' % (cap, len(log), ', '.join('%s:%d' % (f, len(v)) for f, v in sorted(vals.items()))))
        w('   pushes: %s' % '; '.join(pushes[:12]))
        for f, v in sorted(vals.items()):
            rows = []
            for desc, (base, final) in v.items():
                c = bydesc.get(desc)
                if not c:
                    continue
                fin = final if final is not None else base
                score = fin * 1.125 * 100 / (int(c['turns']) + 3)
                rows.append((score, fin, c))
            rows.sort(key=lambda x: -x[0])
            r17 = [x for x in rows if x[2]['group'] == 'r17']
            w('\n   flags %s: %d valued (%d round 17, %d of them > 0); best round-17 rank %s' % (f, len(rows), len(r17), sum(1 for x in r17 if x[1] > 0),
                                                                                  next((i + 1 for i, x in enumerate(rows) if x[2]['group'] == 'r17'), '-')))
            w('   top 10 overall: %s' % '; '.join('%s (%s) %d' % (x[2]['desc'], x[2]['group'], x[1]) for x in rows[:10]))
            w('   round 17 HIGHEST 10 (value, rank of %d): %s' % (len(rows), '; '.join('%s [%s %s] %d (#%d)' % (x[2]['desc'], x[2]['batch'], x[2]['kind'], x[1], rows.index(x) + 1) for x in r17[:10])))
            w('   round 17 LOWEST 10: %s' % '; '.join('%s [%s %s] %d (#%d)' % (x[2]['desc'], x[2]['batch'], x[2]['kind'], x[1], rows.index(x) + 1) for x in r17[-10:]))
    txt = '\n'.join(out) + '\n'
    open(os.path.join(HERE, 'runs', 't3_census_%s.txt' % run), 'w', encoding='utf-8').write(txt)
    print(txt)


def state(spec):
    run, tag = spec.split(':')
    p = os.path.join(OUT, run, 'state_%s.tsv' % tag)
    return [l for l in open(p, encoding='latin-1').read().splitlines() if l.strip()]


def states(a, b):
    A = state(a)
    B = state(b)
    da = [l for l in A if l not in B]
    db = [l for l in B if l not in A]
    out = ['# %s vs %s: %d / %d lines, %d only in A, %d only in B' % (a, b, len(A), len(B), len(da), len(db))]
    for l in da[:20]:
        out.append('A only: ' + l[:300])
    for l in db[:20]:
        out.append('B only: ' + l[:300])
    print('\n'.join(out))
    open(os.path.join(HERE, 'runs', 't3_states_%s_%s.txt' % (a.replace(':', '-'), b.replace(':', '-'))), 'w', encoding='utf-8').write('\n'.join(out) + '\n')


if sys.argv[1] == 'census':
    census(sys.argv[2])
else:
    states(sys.argv[2], sys.argv[3])
