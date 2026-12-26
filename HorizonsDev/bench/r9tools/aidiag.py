"""Round 9 Stage 5 follow-up: join the engine's city-AI log (BBAI.log, level 3, one turn) with diag_candidates.tsv.

python aidiag.py <run>      (bench\\out\\<run>\\diag_candidates.tsv + bench\\out\\<run>\\logs\\BBAI.log)

Per orbital city: every candidate's AI value (the LAST "base value" with flags 00000000 = the "choose building by
probability" call, and its "final value"), turns left, the ranking score final * 1.12 * 100 / (turns + 3)
(CvCityAI.cpp 4237-4257, the random factor 100-125 % taken at its mean), and where the best round-9 building ranks.
"""
import collections
import os
import re
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(run):
    out = os.path.join(B, 'out', run)
    cand = collections.defaultdict(dict)
    for i, line in enumerate(open(os.path.join(out, 'diag_candidates.tsv'), encoding='latin-1')):
        p = line.rstrip('\r\n').split('\t')
        if i == 0 or len(p) < 9:
            continue
        cand[p[1]][p[8]] = {'type': p[2], 'r9': p[3] == '1', 'batch': p[4], 'cost': int(p[5]), 'turns': int(p[6]), 'prod': int(p[7])}
    log = open(os.path.join(out, 'logs', 'BBAI.log'), encoding='latin-1', errors='replace').read().splitlines()
    rx = re.compile(r'City (.+?) base value for (.+?) \(flags ([0-9a-f]+)\)=(-?\d+)')
    rf = re.compile(r'\s+final value (-?\d+)')
    vals = collections.defaultdict(dict)   # city -> flags -> desc -> (base, final)
    order = collections.defaultdict(list)  # city -> flags in the order of the calls
    pushes = collections.defaultdict(list)
    rp = re.compile(r'City (.+?) pushes production of building (.+)$')
    cur = None
    for line in log:
        m = rp.search(line)
        if m:
            pushes[m.group(1)].append(m.group(2).strip())
            continue
        m = rx.search(line)
        if m:
            cur = (m.group(1), m.group(3), m.group(2))
            if m.group(3) not in order[m.group(1)]:
                order[m.group(1)].append(m.group(3))
            vals[cur[0]].setdefault(cur[1], {})[cur[2]] = [int(m.group(4)), None]
            continue
        m = rf.match(line)
        if m and cur:
            vals[cur[0]][cur[1]][cur[2]][1] = int(m.group(1))
            cur = None
    print('BBAI.log %d lines; cities with values: %d; orbital cities in the table: %d' % (len(log), len(vals), len(cand)))
    for city in sorted(cand):
        c = cand[city]
        flagsets = vals.get(city, {})
        print('\n== %s: %d candidates (%d round 9), production %d; value calls by flags: %s'
              % (city, len(c), sum(1 for d in c.values() if d['r9']), next(iter(c.values()))['prod'],
                 ', '.join('%s:%d' % (f, len(v)) for f, v in sorted(flagsets.items()))))
        last = order[city] and order[city][-1] or None
        v = flagsets.get('00000000') or (last and flagsets[last]) or {}
        print('  ranking of the LAST call (flags %s, the one that pushed): pushed %s' % (last, pushes.get(city)))
        rows = []
        for desc, (base, final) in v.items():
            d = c.get(desc)
            if d is None:
                continue
            fin = final if final is not None else base
            score = max(1, fin * 112 // (d['turns'] + 3)) if fin > 0 else 0
            rows.append((score, fin, base, desc, d))
        rows.sort(key=lambda r: -r[0])
        notvalued = [desc for desc in c if desc not in v]
        r9rows = [r for r in rows if r[4]['r9']]
        r9zero = [r for r in r9rows if r[1] <= 0]
        print('  valued %d, value <= 0: %d (round 9: %d of %d valued); not in the log: %d (round 9: %d)'
              % (len(rows), sum(1 for r in rows if r[1] <= 0), len(r9zero), len(r9rows), len(notvalued),
                 sum(1 for x in notvalued if c[x]['r9'])))
        pos = dict((r[3], k + 1) for k, r in enumerate(rows))
        print('  pushed buildings ranked: %s' % ', '.join('%s #%s' % (x, pos.get(x, '-')) for x in pushes.get(city, [])))
        for k, r in enumerate(rows[:8]):
            print('  #%d %-40s %s value %6d turns %3d score %7d' % (k + 1, r[3][:40], r[4]['r9'] and 'R9 ' + r[4]['batch'] or '     ', r[1], r[4]['turns'], r[0]))
        for k, r in enumerate(rows):
            if r[4]['r9']:
                print('  best round 9: #%d of %d %s (%s) value %d turns %d score %d (top score %d = %.1f x)'
                      % (k + 1, len(rows), r[3], r[4]['batch'], r[1], r[4]['turns'], r[0], rows[0][0], rows[0][0] / max(1, r[0])))
                break
        if r9rows:
            med = sorted(r[1] for r in r9rows)[len(r9rows) // 2]
            medo = sorted(r[1] for r in rows if not r[4]['r9'])
            medo = medo[len(medo) // 2] if medo else 0
            print('  median value: round 9 %d, other candidates %d' % (med, medo))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'r9s5_diag')
