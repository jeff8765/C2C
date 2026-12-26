"""Check plan B tables: techs live / not global / col >= 40, names free, civic neighbours.  Fills tech_col, now, prev/next.

    python check_b.py      (paths are fixed; rewrites the three plan tables in place, prints a report)
"""
import csv
import os
import re
from collections import Counter, defaultdict

PLAN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R14 = os.path.dirname(PLAN)
CEN = os.path.join(R14, 'research', '_work_census', 'out')
OUT = os.path.join(PLAN, '_work_b', 'out')


def rd(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def wr(p, rows):
    keys = list(rows[0].keys())
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(keys) + '\n')
        for r in rows:
            f.write('\t'.join(str(r[k]) for k in keys) + '\n')


def norm(s):
    s = s.upper().replace("'", '')
    return re.sub(r'[^A-Z0-9]+', '_', s).strip('_')


T = {r['type']: r for r in rd(os.path.join(OUT, 'techs_b.tsv'))}
LIVE = rd(os.path.join(CEN, 'names_live_r14.tsv'))
HAY = [(r['type'], r['name'], norm(r['name'])) for r in LIVE]
TYPES = set(r['type'] for r in LIVE)
NAMES = defaultdict(list)
for t, n, k in HAY:
    NAMES[k].append(t)


def tech_ok(t, where):
    v = T.get(t)
    if not v:
        return 'MISSING TECH %s (%s)' % (t, where)
    errs = []
    if v['dis'] != '0':
        errs.append('disabled')
    if v['global'] != '0':
        errs.append('bGlobal')
    if int(v['col']) < 40:
        errs.append('col<40')
    return ('%s %s: %s' % (where, t, ','.join(errs))) if errs else ''


def name_hits(name, strip=()):
    k = norm(name)
    for s in strip:
        k = re.sub(s, '', k).strip('_')
    exact = NAMES.get(k, [])
    sub = [t for t, n, h in HAY if k and len(k) >= 6 and (k in h or (len(h) >= 8 and h in k and h not in ('BUILDING',)))]
    return exact, sub


report = []
seen = Counter()
# ---- wonders
W = rd(os.path.join(PLAN, 'wonders_r14.tsv'))
taken_p = os.path.join(PLAN, 'wonders_taken_by_threads.tsv')
taken = set()
if os.path.exists(taken_p):
    for r in rd(taken_p):
        for v in r.values():
            if v:
                taken.add(norm(v))
report.append('wonders_taken_by_threads.tsv: %s (%d keys)' % ('present' if taken else 'absent', len(taken)))
for r in W:
    e = tech_ok(r['tech'], r['name'])
    if e:
        report.append('W TECH ' + e)
    if r['tech'] in T:
        r['tech_col'] = T[r['tech']]['col']
    ex, sub = name_hits(r['name'], strip=(r'_?\(?(PROPOSAL|CONCEPT|STUDY|PLAN)\)?$',))
    if ex or sub:
        report.append('W NAME %s: exact %s sub %s' % (r['name'], ex[:3], sub[:4]))
    if norm(r['name']) in taken:
        report.append('W TAKEN BY THREADS: ' + r['name'])
    seen[norm(r['name'])] += 1
wr(os.path.join(PLAN, 'wonders_r14.tsv'), W)


def grp(c):
    c = int(c)
    return 'W1' if c <= 60 else 'W2' if c <= 77 else 'W3' if c <= 95 else 'W4' if c <= 119 else 'W5' if c <= 137 else 'W6'


for r in W:
    if grp(r['tech_col']) != r['batch']:
        report.append('W BATCH %s: col %s -> %s, table says %s' % (r['name'], r['tech_col'], grp(r['tech_col']), r['batch']))
eu = sum(1 for r in W if r['region'].startswith('Europe'))
report.append('wonders: %d rows (%s); main %d; Europe-first rows %d (limit %d)' % (
    len(W), dict(Counter(r['batch'] for r in W)), sum(r['slot'] == 'main' for r in W), eu, len(W) // 3))

# ---- civics
LC = [r for r in rd(os.path.join(CEN, 'civics_r14.tsv')) if r['dead'] == '0']
C = rd(os.path.join(PLAN, 'civics_r14.tsv'))
bycat = defaultdict(list)
for r in LC:
    bycat[r['option_name']].append((int(r['col']), r['name'], 'live'))
for r in C:
    e = tech_ok(r['tech'], r['name'])
    if e:
        report.append('C TECH ' + e)
    if r['tech'] in T:
        r['tech_col'] = T[r['tech']]['col']
    if r['category'] not in bycat:
        report.append('C CATEGORY unknown ' + r['category'])
    ex, sub = name_hits(r['name'])
    if ex or sub:
        report.append('C NAME %s: exact %s sub %s' % (r['name'], ex[:3], sub[:4]))
    if r['type'] in TYPES:
        report.append('C TYPE TAKEN ' + r['type'])
    seen[norm(r['name'])] += 1
    seen['T:' + r['type']] += 1
for r in C:
    col = int(r['tech_col'])
    rungs = sorted(bycat[r['category']] + [(int(x['tech_col']), x['name'], 'new') for x in C if x['category'] == r['category'] and x is not r])
    prev = [x for x in rungs if x[0] <= col]
    nxt = [x for x in rungs if x[0] > col]
    r['prev_rung'] = '%d %s%s' % (prev[-1][0], prev[-1][1], ' (new)' if prev[-1][2] == 'new' else '') if prev else '-'
    r['next_rung'] = '%d %s%s' % (nxt[0][0], nxt[0][1], ' (new)' if nxt[0][2] == 'new' else '') if nxt else '-'
    if r['kind'] == 'ladder' and any(x[0] == col for x in rungs):
        report.append('C LADDER equal column %s %d' % (r['name'], col))
wr(os.path.join(PLAN, 'civics_r14.tsv'), C)
cnt = Counter(r['category'] for r in C)
report.append('civics: %d rows %s; per category new/total: %s' % (len(C), dict(Counter(r['batch'] for r in C)),
              ', '.join('%s +%d=%d' % (k, v, len(bycat[k]) + v) for k, v in sorted(cnt.items()))))
report.append('civics in 100-137: %d, 138-151: %d, other: %d' % (
    sum(100 <= int(r['tech_col']) <= 137 for r in C), sum(138 <= int(r['tech_col']) <= 151 for r in C),
    sum(not 100 <= int(r['tech_col']) <= 151 for r in C)))
techuse = Counter(r['tech'] for r in C)
report.append('civic techs used twice: %s' % [t for t, n in techuse.items() if n > 1])

# ---- infill
I = rd(os.path.join(PLAN, 'infill_r14.tsv'))
for r in I:
    e = tech_ok(r['tech'], r['name'])
    if e:
        report.append('I TECH ' + e)
    v = T.get(r['tech'])
    if v:
        r['tech_col'] = v['col']
        r['now'] = v['n_ord']
        if v['src'] != 'pack':
            report.append('I not a pack tech: ' + r['tech'])
    ex, sub = name_hits(r['name'])
    if ex or sub:
        report.append('I NAME %s: exact %s sub %s' % (r['name'], ex[:3], sub[:4]))
    seen[norm(r['name'])] += 1
wr(os.path.join(PLAN, 'infill_r14.tsv'), I)
ai = sum(96 <= int(r['tech_col']) <= 137 for r in I)
report.append('infill: %d rows %s; Atomic+Information %d' % (len(I), dict(Counter(r['batch'] for r in I)), ai))
dup = [k for k, n in seen.items() if n > 1]
report.append('duplicates inside plan B: %s' % dup)
with open(os.path.join(OUT, 'check_b_report.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(report) + '\n')
print('\n'.join(report))
