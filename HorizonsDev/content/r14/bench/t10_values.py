"""T10 (r14-bench, 2026-12-06): the AI's building values per measured city, joined from the engine's city-AI log.

    python -I t10_values.py <run>     (HZ/bench/out/<run>/diag_candidates.tsv + logs/BBAI.log)
                                       -> R14/bench/runs/t10_values_<run>.txt and t10_values_<run>.tsv

Values: per city and building the LAST "base value" / "final value" of the general call (flags 00000000) if the city
made one, else of the call with the most candidates (CvCityAI.cpp 4262 / 4354; final = base - replaced + enabled/2 +
free buildings; AI_buildingValueThreshold, NO flavor - flavor is added only in AI_buildingValue, 4660-4669, which
the production choice does not call). Ranking score = final x 1.125 x 100 / (turns + 3) (4380-4399, random factor at
its mean). Value per hammer = final / cost (cost = getBuildingProductionNeeded). Effects from the installed XML
(read only); effect value per unit = least squares of base value on the effect amounts per city (non-negative
features of ordinary buildings only).
"""
import collections
import glob
import os
import re
import statistics
import sys

import numpy as np

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
R14 = os.path.join(HZ, 'content', 'r14')
run = sys.argv[1]
FLAG = sys.argv[2] if len(sys.argv) > 2 else ''
TAG = run + (('_' + FLAG) if FLAG else '')
OUT = os.path.join(HZ, 'bench', 'out', run)

meta = {}
for l in list(open(os.path.join(R14, 'bench', 'runs', 't10_buildings.tsv')))[1:]:
    x = l.rstrip('\n').split('\t')
    meta[x[0]] = {'kind': x[2], 'col': int(x[3]), 'flav': int(x[6])}
kindof = {}
for l in list(open(os.path.join(R14, 'BATCHES_R14.tsv'), encoding='utf-8'))[1:]:
    x = l.split('\t')
    kindof[x[0]] = x[1]

FEAT = ['yld_food', 'yld_prod', 'yld_comm', 'com_gold', 'com_res', 'com_cult', 'com_esp', 'com_mod', 'yld_mod', 'happy',
        'health', 'gbec', 'prop_n', 'spec', 'gp_rate', 'trade', 'trade_mod', 'maint_mod', 'free_spec', 'defense']


def ints(blk, tag, sub):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), blk, re.S)
    if not m:
        return []
    return [int(v) for v in re.findall(r'<%s>\s*(-?\d+)' % sub, m.group(1))]


def one(blk, tag):
    m = re.search(r'<%s>\s*(-?\d+)' % tag, blk)
    return int(m.group(1)) if m else 0


EFF = {}
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*.xml')) + glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True)
for p in sorted(files):
    s = open(p, encoding='utf-8', errors='replace').read()
    for blk in re.findall(r'<BuildingInfo>(.*?)</BuildingInfo>', s, re.S):
        m = re.search(r'<Type>\s*(BUILDING_[A-Z0-9_]+)', blk)
        if not m or m.group(1) in EFF:
            continue
        g = re.sub(r'<GlobalBuildingExtraCommerces>.*?</GlobalBuildingExtraCommerces>', '', blk, flags=re.S)
        y = (ints(g, 'YieldChanges', 'iYield') + [0, 0, 0])[:3]
        c = (ints(g, 'CommerceChanges', 'iCommerce') + [0, 0, 0, 0])[:4]
        gb = re.search(r'<GlobalBuildingExtraCommerces>(.*?)</GlobalBuildingExtraCommerces>', blk, re.S)
        sc = re.search(r'<SpecialistCounts>(.*?)</SpecialistCounts>', blk, re.S)
        fs = re.search(r'<FreeSpecialistCounts>(.*?)</FreeSpecialistCounts>', blk, re.S)
        pm = re.search(r'<PropertyManipulators>(.*?)</PropertyManipulators>', blk, re.S)
        EFF[m.group(1)] = dict(zip(FEAT, [
            y[0], y[1], y[2], c[0], c[1], c[2], c[3],
            sum(ints(g, 'CommerceModifiers', 'iCommerce')), sum(ints(g, 'YieldModifiers', 'iYield')),
            one(g, 'iHappiness'), one(g, 'iHealth'),
            sum(int(v) for v in re.findall(r'<iCommerce>\s*(-?\d+)', gb.group(1))) if gb else 0,
            len(re.findall(r'<PropertySource>', pm.group(1))) if pm else 0,
            sum(int(v) for v in re.findall(r'<iSpecialistCount>\s*(-?\d+)', sc.group(1))) if sc else 0,
            one(g, 'iGreatPeopleRateChange'), one(g, 'iTradeRoutes'), one(g, 'iTradeRouteModifier'), one(g, 'iMaintenanceModifier'),
            sum(int(v) for v in re.findall(r'<iSpecialistCount>\s*(-?\d+)', fs.group(1))) if fs else 0,
            one(g, 'iDefense')]))

cand = collections.defaultdict(dict)
for i, line in enumerate(open(os.path.join(OUT, 'diag_candidates.tsv'), encoding='latin-1')):
    p = line.rstrip('\r\n').split('\t')
    if i == 0 or len(p) < 11:
        continue
    cand[p[1]][p[10]] = {'player': p[0], 'type': p[2], 'group': p[3], 'batch': p[4], 'era': int(p[5]), 'cost': int(p[6]),
                         'turns': int(p[7]), 'prod': int(p[8])}
log = open(os.path.join(OUT, 'logs', 'BBAI.log'), encoding='latin-1', errors='replace').read().splitlines()
rx = re.compile(r'City (.+?) base value for (.+?) \(flags ([0-9a-f]+)\)=(-?\d+)')
rf = re.compile(r'\s+final value (-?\d+)')
rp = re.compile(r'City (.+?) pushes production of (building|unit|project|process) (.+?)( with .*)?$')
vals = collections.defaultdict(lambda: collections.defaultdict(dict))
pushes = collections.defaultdict(list)
cur = None
for line in log:
    m = rp.search(line)
    if m:
        pushes[m.group(1)].append('%s %s' % (m.group(2), m.group(3).strip()))
        continue
    m = rx.search(line)
    if m:
        cur = (m.group(1), m.group(3), m.group(2))
        vals[cur[0]][cur[1]][cur[2]] = [int(m.group(4)), None]
        continue
    m = rf.match(line)
    if m and cur:
        vals[cur[0]][cur[1]][cur[2]][1] = int(m.group(1))
        cur = None

out = []
w = out.append
w('# T10 values from %s: BBAI.log %d lines' % (run, len(log)))
rows = []
for city in cand:
    c = cand[city]
    fl = vals.get(city, {})
    w('\n== %s (player %s): %d candidates (%d r14), production %d; value calls by flags: %s' % (
        city, next(iter(c.values()))['player'], len(c), sum(1 for d in c.values() if d['group'] == 'r14'),
        next(iter(c.values()))['prod'], ', '.join('%s:%d' % (f, len(v)) for f, v in sorted(fl.items()))))
    w('   pushes: %s' % '; '.join(pushes.get(city, [])[:12]))
    if not fl:
        continue
    f0 = '00000000' if '00000000' in fl else max(fl, key=lambda f: len(fl[f]))
    if FLAG:
        if FLAG not in fl:
            continue
        f0 = FLAG
    v = fl[f0]
    for desc, d in c.items():
        if desc not in v:
            continue
        base, final = v[desc]
        if final is None:
            final = base
        kd = meta.get(d['type'], {}).get('kind', 'other')
        score = final * 1.125 * 100 / (d['turns'] + 3)
        rows.append(dict(d, city=city, flags=f0, base=base, final=final, score=score, vph=1000.0 * final / max(1, d['cost']), kind=kd,
                         bkind=kindof.get(d['batch'], '-') if d['group'] == 'r14' else d['group']))
    cr = sorted([r for r in rows if r['city'] == city], key=lambda r: -r['score'])
    w('   flags %s: %d candidates valued; top 12 by ranking score:' % (f0, len(cr)))
    for k, r in enumerate(cr[:12]):
        w('     %2d %-48s %-4s e%-2d cost %6d turns %3d value %7d  /1000h %8.1f' % (k + 1, r['type'][:48], r['group'], r['era'], r['cost'], r['turns'], r['final'], r['vph']))
    rk = [k + 1 for k, r in enumerate(cr) if r['group'] == 'r14']
    w('   best round-14 rank %s of %d; round-14 ranks quartiles %s' % (rk[0] if rk else '-', len(cr), rk and statistics.quantiles(rk, n=4) or '-'))

w('\n## distributions over all measured cities (ordinary buildings / world wonders), per group and era')
w('group kind era   n   value median   cost median   value per 1000 hammers median (mean)   share value<=0')
G = collections.defaultdict(list)
for r in rows:
    G[(r['group'], r['kind'], r['era'])].append(r)
    G[(r['group'], r['kind'], 'all')].append(r)
for k in sorted(G, key=str):
    v = G[k]
    if len(v) < 5:
        continue
    w('%-5s %-18s %-3s %5d %10.0f %10.0f %12.1f (%8.1f) %6.0f %%' % (k[0], k[1], k[2], len(v), statistics.median(r['final'] for r in v),
                                                                   statistics.median(r['cost'] for r in v), statistics.median(r['vph'] for r in v),
                                                                   statistics.mean(r['vph'] for r in v), 100.0 * sum(1 for r in v if r['final'] <= 0) / len(v)))
w('\n## round 14 by batch kind (ordinary only)')
for bk in ('thread', 'infill', 'wonders'):
    v = [r for r in rows if r['group'] == 'r14' and r['bkind'] == bk and r['kind'] == 'ordinary']
    if v:
        w('  %-8s n %4d value median %7.0f  value/1000h median %7.1f  share <=0 %3.0f %%' % (bk, len(v), statistics.median(r['final'] for r in v),
                                                                                       statistics.median(r['vph'] for r in v), 100.0 * sum(1 for r in v if r['final'] <= 0) / len(v)))
for b in sorted(set(r['batch'] for r in rows if r['group'] == 'r14')):
    v = [r for r in rows if r['batch'] == b and r['kind'] == 'ordinary']
    if len(v) >= 5:
        w('    batch %s (%s) n %3d value/1000h median %7.1f, share <=0 %3.0f %%' % (b, kindof.get(b, '?'), len(v), statistics.median(r['vph'] for r in v), 100.0 * sum(1 for r in v if r['final'] <= 0) / len(v)))

w('\n## (b) value per unit of each effect (least squares of base value on effect amounts, ordinary buildings, per city)')
for city in cand:
    cr = [r for r in rows if r['city'] == city and r['kind'] == 'ordinary' and r['type'] in EFF]
    if len(cr) < 50:
        continue
    X = np.array([[EFF[r['type']][f] for f in FEAT] + [1] for r in cr], dtype=float)
    y = np.array([r['base'] for r in cr], dtype=float)
    keep = [i for i in range(len(FEAT)) if np.count_nonzero(X[:, i]) >= 5] + [len(FEAT)]
    co, res, rk, sv = np.linalg.lstsq(X[:, keep], y, rcond=None)
    pred = X[:, keep] @ co
    r2 = 1 - ((y - pred) ** 2).sum() / max(1e-9, ((y - y.mean()) ** 2).sum())
    w('  %s (n %d, R2 %.2f): %s' % (city, len(cr), r2, ', '.join('%s %.0f' % ((FEAT + ['const'])[i], c) for i, c in zip(keep, co))))
w('\n## effect use: share of buildings with the effect, per group (ordinary, eras 2-7 in this table)')
for f in FEAT:
    line = '  %-10s' % f
    for g in ('r14', 'pack', 'core'):
        v = [r for r in rows if r['group'] == g and r['kind'] == 'ordinary' and r['type'] in EFF and r['city'] == rows[0]['city']]
        if v:
            line += '  %s %3.0f %% (mean %.1f)' % (g, 100.0 * sum(1 for r in v if EFF[r['type']][f]) / len(v), statistics.mean(EFF[r['type']][f] for r in v))
    w(line)
open(os.path.join(R14, 'bench', 'runs', 't10_values_%s.txt' % TAG), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
with open(os.path.join(R14, 'bench', 'runs', 't10_values_%s.tsv' % TAG), 'w', encoding='utf-8') as f:
    keys = ['city', 'player', 'type', 'group', 'batch', 'bkind', 'kind', 'era', 'cost', 'turns', 'flags', 'base', 'final', 'vph', 'score']
    f.write('\t'.join(keys) + '\t' + '\t'.join(FEAT) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[k]) for k in keys) + '\t' + '\t'.join(str(EFF.get(r['type'], {}).get(x, '')) for x in FEAT) + '\n')
print('\n'.join(out))
