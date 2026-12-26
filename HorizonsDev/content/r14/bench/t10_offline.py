"""T10 offline (r14-bench, 2026-12-06): round-14 buildings against their neighbours in the INSTALLED XML (read only).

    python -I t10_offline.py        -> R14/bench/runs/t10_offline.txt, R14/bench/runs/t10_buildings.tsv

(a) iCost against buildings of the same kind (ordinary / world wonder / national wonder) on technologies at the same
    column +-1 (round 14's grid = the installed grid, tech_dump of r14_T9a);
(c) flavor sums and iAIWeight per group;
(d) building prerequisites (PrereqInCityBuildings / PrereqOrBuildings / PrereqAmountBuildings) per group, and for T6's
    never-buildable round-14 buildings of eras <= 7: how many have one.
Groups: r14 (ref list), pack (other BUILDING_HZ_), core (the rest); by batch kind (thread / infill / wonders).
"""
import collections
import glob
import os
import re
import statistics

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
R14 = os.path.join(HZ, 'content', 'r14')
ref = {}
for l in list(open(os.path.join(R14, 'bench', 'ref', 'r14_buildings.tsv')))[1:]:
    x = l.rstrip('\n').split('\t')
    ref[x[0]] = x[1]
kindof = {}
for l in list(open(os.path.join(R14, 'BATCHES_R14.tsv'), encoding='utf-8'))[1:]:
    x = l.split('\t')
    kindof[x[0]] = x[1]
tech = {}
for l in list(open(os.path.join(HZ, 'bench', 'out', 'r14_T9a', 'tech_dump.tsv'), encoding='utf-8', errors='replace'))[1:]:
    x = l.split('\t')
    tech[x[1]] = (int(x[2]), int(x[4]))


def first(rx, blk, d=''):
    m = re.search(rx, blk)
    return m.group(1) if m else d


B = {}
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*.xml')) + glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True)
for p in sorted(files):
    s = open(p, encoding='utf-8', errors='replace').read()
    for blk in re.findall(r'<BuildingInfo>(.*?)</BuildingInfo>', s, re.S):
        t = first(r'<Type>\s*(BUILDING_[A-Z0-9_]+)', blk)
        if not t:
            continue
        d = B.setdefault(t, {'tech': '', 'cost': None, 'flav': 0, 'nflav': 0, 'aiw': 0, 'mg': '', 'mp': '', 'prb': 0, 'disable': 0})
        if not d['tech']:
            d['tech'] = first(r'<PrereqTech>\s*([A-Z0-9_]+)', blk)
        c = first(r'<iCost>\s*(-?\d+)', blk)
        if c and d['cost'] is None:
            d['cost'] = int(c)
        fl = [int(v) for v in re.findall(r'<iFlavor>\s*(-?\d+)', blk)]
        if fl:
            d['flav'] = sum(fl)
            d['nflav'] = len(fl)
        a = first(r'<iAIWeight>\s*(-?\d+)', blk)
        if a:
            d['aiw'] = int(a)
        for k, tag in (('mg', 'iMaxGlobalInstances'), ('mp', 'iMaxPlayerInstances')):
            v = first(r'<%s>\s*(-?\d+)' % tag, blk)
            if v and not d[k]:
                d[k] = v
        if re.search(r'<(PrereqInCityBuildings|PrereqOrBuildings|PrereqAmountBuildings)>', blk):
            d['prb'] = 1


def group(t):
    return 'r14' if t in ref else ('pack' if t.startswith('BUILDING_HZ_') else 'core')


def kind(t):
    d = B[t]
    if d['mg'] == '1' or 'CAPSTONE' in t and False:
        return 'world wonder'
    if d['mp'] == '1':
        return 'national/capstone'
    return 'ordinary'


rows = []
for t, d in B.items():
    if d['tech'] in tech and d['cost'] and d['cost'] > 0:
        col, era = tech[d['tech']]
        rows.append((t, group(t), kind(t), col, era, d['cost'], d['flav'], d['nflav'], d['aiw'], d['prb']))
by = collections.defaultdict(list)
for r in rows:
    by[(r[2], r[3])].append(r)
out = []
w = out.append
w('## (a) cost: round-14 iCost / median iCost of the non-round-14 buildings of the same kind on columns col-1..col+1')
ratios = collections.defaultdict(list)
for r in rows:
    if r[1] != 'r14':
        continue
    nb = [x[5] for c in (r[3] - 1, r[3], r[3] + 1) for x in by[(r[2], c)] if x[1] != 'r14']
    if len(nb) >= 3:
        ratios[(r[2], r[4])].append(r[5] / statistics.median(nb))
        ratios[(r[2], 'all')].append(r[5] / statistics.median(nb))
        ratios[('batchkind ' + kindof.get(ref[r[0]], '?'), 'all')].append(r[5] / statistics.median(nb))
for k in sorted(ratios, key=str):
    v = ratios[k]
    w('%-34s %-4s n %3d  median ratio %.2f  mean %.2f  quartiles %.2f / %.2f' % (k[0], k[1], len(v), statistics.median(v), statistics.mean(v),
                                                                             statistics.quantiles(v, n=4)[0] if len(v) > 1 else v[0],
                                                                             statistics.quantiles(v, n=4)[2] if len(v) > 1 else v[0]))
w('')
w('## (c) flavor sum per building (sum of iFlavor), number of flavors, iAIWeight; (d) share with a building prerequisite')
for g in ('r14', 'pack', 'core'):
    for kd in ('ordinary', 'world wonder', 'national/capstone'):
        v = [r for r in rows if r[1] == g and r[2] == kd and 2 <= r[4] <= 7]
        if not v:
            continue
        w('%-5s %-18s n %4d  flavor sum mean %.2f (median %s)  flavors %.2f  iAIWeight mean %.2f (non-zero %d)  with building prereq %.0f %%' % (
            g, kd, len(v), statistics.mean(r[6] for r in v), statistics.median(r[6] for r in v), statistics.mean(r[7] for r in v),
            statistics.mean(r[8] for r in v), sum(1 for r in v if r[8]), 100.0 * sum(r[9] for r in v) / len(v)))
for kb in ('thread', 'infill', 'wonders'):
    v = [r for r in rows if r[1] == 'r14' and kindof.get(ref[r[0]]) == kb and 2 <= r[4] <= 7]
    w('r14 %-8s n %3d  flavor sum %.2f  with building prereq %.0f %%' % (kb, len(v), statistics.mean(r[6] for r in v), 100.0 * sum(r[9] for r in v) / len(v)))
w('')
# (d) T6 never-buildable round-14 buildings of eras <= 7
t6 = os.path.join(HZ, 'bench', 'out', 'r14_T6a')
could = set(l.split('\t')[1] for l in list(open(os.path.join(t6, 'soak_could.tsv')))[1:]) | set(l.split('\t')[1] for l in list(open(os.path.join(t6, 'soak_built.tsv')))[1:])
nev = [t for t in ref if t not in could and B.get(t, {}).get('tech') in tech and 2 <= tech[B[t]['tech']][1] <= 7]
w('(d) T6: round-14 buildings of eras 2-7 never buildable anywhere in 209 turns: %d; with a building prerequisite: %d (%s); without: %d' % (
    len(nev), sum(B[t]['prb'] for t in nev), ', '.join(sorted(kind(t) for t in nev if B[t]['prb']).__repr__()[:0] for t in []), sum(1 for t in nev if not B[t]['prb'])))
w('    never-buildable without a building prerequisite: %s' % ', '.join('%s[%s]' % (t.replace('BUILDING_HZ_', ''), ref[t]) for t in sorted(nev) if not B[t]['prb']))
open(os.path.join(R14, 'bench', 'runs', 't10_offline.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
with open(os.path.join(R14, 'bench', 'runs', 't10_buildings.tsv'), 'w', encoding='utf-8') as f:
    f.write('type\tgroup\tkind\tcolumn\tera\tcost\tflavor_sum\tflavors\taiweight\tbuilding_prereq\n')
    for r in rows:
        f.write('\t'.join(str(x) for x in r) + '\n')
print('\n'.join(out))
