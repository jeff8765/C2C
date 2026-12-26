# -*- coding: utf-8 -*-
"""Round 17 census: how many WORTHWHILE, GENERALLY BUILDABLE buildings and wonders does each live technology unlock?

Reads (read only) the balance audit's tables of 2026-12-13 (the game as installed: rounds 1-16 + the building raise):
  content\\audit\\balance\\building_values.tsv   one row per building: class, tech (= most advanced of PrereqTech +
                                                TechTypes), value per 1000 iCost, core peers' p25 / median, flags, gates
  content\\audit\\balance\\_work\\cache\\game.pickle   technologies, units, texts
Writes next to this folder's parent:  thin_techs_r17.tsv, tech_density_r17.tsv, THIN_SUMMARY_R17.txt

A building COUNTS for its technology when it is
  - buildable (not a marker / trophy / auto-built effect, technology alive),
  - general: no religion / corporation / civic gate and no culture-unit building (those need one people's culture),
  - worthwhile: not FOR-SHOW, not NET-NEGATIVE, value per 1000 at or above the core peers' 25th percentile
    (UNMODELLED buildings are given the benefit of the doubt).
World Wonders, National Wonders and ordinary buildings count alike. FLOOR = 2: a technology below it is THIN and
gets (FLOOR - count) new items in round 17.

Run:  python -B thin_techs_r17.py
"""
import collections
import csv
import os
import pickle
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(os.path.dirname(HERE))
HZ = os.path.dirname(os.path.dirname(R17))
W = os.path.join(HZ, 'content', 'audit', 'balance')
OUT = os.path.dirname(HERE)
FLOOR = 2

g = pickle.load(open(os.path.join(W, '_work', 'cache', 'game.pickle'), 'rb'))
recs, text = g['recs'], g['text']
ERA = {'C2C_ERA_PREHISTORIC': 'PRE', 'C2C_ERA_ANCIENT': 'ANC', 'C2C_ERA_CLASSICAL': 'CLA', 'C2C_ERA_MEDIEVAL': 'MED',
       'C2C_ERA_RENAISSANCE': 'REN', 'C2C_ERA_INDUSTRIAL': 'IND', 'C2C_ERA_ATOMIC': 'ATO',
       'C2C_ERA_INFORMATION': 'INF', 'C2C_ERA_NANOTECH': 'NAN', 'C2C_ERA_TRANSHUMAN': 'TRA',
       'C2C_ERA_GALACTIC': 'GAL', 'C2C_ERA_FUTURE': 'FUT'}
ERAS = ['PRE', 'ANC', 'CLA', 'MED', 'REN', 'IND', 'ATO', 'INF', 'NAN', 'TRA', 'GAL', 'FUT']


def nm(key):
    v = text.get(key, key)
    if isinstance(v, dict):
        v = v.get('English', key)
    return v


live = {}
for (k, t), r in recs.items():
    if k != 'tech':
        continue
    d = r['tags']
    if d.get('bDisable', '0') == '1' or t == 'TECH_DUMMY':
        continue
    try:
        col = int(d.get('iGridX', '-1'))
    except ValueError:
        col = -1
    if col < 0:
        continue
    live[t] = dict(col=col, row=d.get('iGridY', ''), era=ERA.get(d.get('Era', ''), d.get('Era', '?')),
                   name=nm(d.get('Description', t)), glob=d.get('bGlobal', '0') or '0',
                   src='pack' if 'Horizons' in r['file'] else 'core')

rows = list(csv.DictReader(open(os.path.join(W, 'building_values.tsv'), encoding='utf-8'), delimiter='\t'))
S = collections.defaultdict(collections.Counter)
N = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    c = r['class']
    if c.startswith('marker') or r['tech'] not in live:
        continue
    t = r['tech']
    gates = set(x for x in r['gates'].split(',') if x)
    um, fl = r['unmodelled'], r['flags']
    special = bool(gates & {'religion', 'corporation', 'civic'}) or any(
        x in um for x in ('culture-unit', 'ReligionChanges', 'HolyCity', 'FoundsCorporation'))
    k = {'ordinary': 'ord', 'national wonder': 'nw', 'world wonder': 'ww'}[c]
    try:
        v, p25 = float(r['value_per_1000h']), float(r['peer_p25'])
    except ValueError:
        v = p25 = 0.0
    weak = ('FOR-SHOW' in fl) or ('NET-NEGATIVE' in fl) or (v < p25 and 'UNMODELLED' not in fl)
    label = '%s %s' % (k.upper(), r['name']) + (' [space]' if 'space' in gates else '')
    if special:
        S[t]['special'] += 1
        N[t]['special'].append(label)
    elif weak:
        S[t]['weak'] += 1
        N[t]['weak'].append(label)
    else:
        S[t][k] += 1
        S[t]['count'] += 1
        N[t]['has'].append(label)

units = collections.defaultdict(list)
for (k, t), r in recs.items():
    if k != 'unit':
        continue
    d = r['tags']
    cands = [d.get('PrereqTech', '')]
    tt = d.get('TechTypes')
    if isinstance(tt, list):
        cands += [x[1] for x in tt if isinstance(x, tuple) and isinstance(x[1], str)]
    cands = [c for c in cands if c in live]
    if cands:
        units[max(cands, key=lambda c: live[c]['col'])].append(nm(d.get('Description', t)))

# batches: one per era; the two largest eras are split at a column
SPLIT = {'ANC': ('FQ', 'FH'), 'ATO': ('FT', 'FU')}
ONE = {'PRE': 'FP', 'CLA': 'FL', 'MED': 'FM', 'REN': 'FR', 'IND': 'FI', 'INF': 'FO', 'NAN': 'FS', 'TRA': 'FS',
       'GAL': 'FS', 'FUT': 'FS'}
# religion-founding technologies (bGlobal) are EXEMPT: their buildings are the faith's own (religion-gated)
EXEMPT = set(t for t in live if live[t]['glob'] == '1')
thin = [t for t in live if S[t]['count'] < FLOOR and t not in EXEMPT]
cut = {}
for e, (a, b) in SPLIT.items():
    cs = sorted(live[t]['col'] for t in thin if live[t]['era'] == e for _ in range(FLOOR - S[t]['count']))
    cut[e] = cs[len(cs) // 2] if cs else 0


def batch(t):
    e = live[t]['era']
    if e in SPLIT:
        return SPLIT[e][0] if live[t]['col'] < cut[e] else SPLIT[e][1]
    return ONE[e]


cols = ['batch', 'tech', 'name', 'col', 'row', 'era', 'src', 'global', 'count_now', 'need', 'ww_now', 'nw_now',
        'ord_now', 'has', 'weak', 'special', 'units_n', 'units']
out = []
for t, L in live.items():
    s = S[t]
    thin_t = s['count'] < FLOOR and t not in EXEMPT
    out.append(dict(batch=batch(t) if thin_t else '', tech=t, name=L['name'], col=L['col'], row=L['row'],
                    era=L['era'], src=L['src'], count_now=s['count'], need=max(0, FLOOR - s['count']) if thin_t else 0,
                    ww_now=s['ww'], nw_now=s['nw'], ord_now=s['ord'], has='; '.join(N[t]['has']),
                    weak='; '.join(N[t]['weak']), special='; '.join(N[t]['special'][:8]) + (
                        ' (+%d)' % (len(N[t]['special']) - 8) if len(N[t]['special']) > 8 else ''),
                    units_n=len(units[t]), units='; '.join(units[t][:8]), **{'global': L['glob']}))
out.sort(key=lambda r: (r['col'], r['tech']))
with open(os.path.join(OUT, 'tech_density_r17.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, cols, delimiter='\t')
    w.writeheader()
    w.writerows(out)
T = [r for r in out if r['need'] > 0]
T.sort(key=lambda r: (r['batch'], r['col'], r['tech']))
with open(os.path.join(OUT, 'thin_techs_r17.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, cols, delimiter='\t')
    w.writeheader()
    w.writerows(T)

L = ['Round 17 census (thin_techs_r17.py, FLOOR = %d). Live technologies: %d.' % (FLOOR, len(live)), '',
     'era   techs  items/tech  none  one  thin techs  new items needed  WW/tech now']
for e in ERAS:
    R = [r for r in out if r['era'] == e]
    if not R:
        continue
    L.append('%-5s %5d  %9.2f  %4d  %3d  %10d  %16d  %10.2f' % (
        e, len(R), sum(r['count_now'] for r in R) / len(R), sum(1 for r in R if r['count_now'] == 0),
        sum(1 for r in R if r['count_now'] == 1), sum(1 for r in R if r['need']), sum(r['need'] for r in R),
        sum(r['ww_now'] for r in R) / len(R)))
L.append('all   %5d  %9.2f  %4d  %3d  %10d  %16d' % (
    len(out), sum(r['count_now'] for r in out) / len(out), sum(1 for r in out if r['count_now'] == 0),
    sum(1 for r in out if r['count_now'] == 1), len(T), sum(r['need'] for r in T)))
L += ['', 'batch  thin techs  new items  columns  core/pack techs  bGlobal techs']
for b in sorted(set(r['batch'] for r in T)):
    R = [r for r in T if r['batch'] == b]
    L.append('%-5s  %10d  %9d  %3d-%-3d  %4d/%-4d  %d' % (
        b, len(R), sum(r['need'] for r in R), min(r['col'] for r in R), max(r['col'] for r in R),
        sum(1 for r in R if r['src'] == 'core'), sum(1 for r in R if r['src'] == 'pack'),
        sum(1 for r in R if r['global'] == '1')))
open(os.path.join(OUT, 'THIN_SUMMARY_R17.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
