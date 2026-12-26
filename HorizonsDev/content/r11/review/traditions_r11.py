# -*- coding: utf-8 -*-
"""Round 11 integration, decision 19: can each thread capstone's city train a unit its tradition is valid for?

For each of the thirty PROMOTION_HZ_TRADITION_<THREAD> (staged NA): its UnitCombats; the capstone
BUILDING_HZ_CAPSTONE_<THREAD> (staged thread batch): technology column on the final grid, coastal (bWater) or not.
A unit kind counts at column X when it is trainable there (its column <= X, map category Earth, not hidden by its
upgrade targets - the hiding model of units_r11.py) and its Combat or one of its SubCombatTypes is in the tradition's
list; an inland capstone (no bWater) cannot train DOMAIN_SEA units.  Printed per tradition: column, coastal, the
number of such unit kinds at the capstone's column and at +10 columns, a few examples.  FAIL = none at the capstone's
column AND none within 10 columns after it.
Reads (and re-runs) units_r11.py for the unit set and the hiding model.  Writes TRADITIONS_R11.txt.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import units_r11 as UR  # noqa: E402  (runs the round-wide unit scan; read-only)

HZ = UR.HZ


def kids_of(block):
    return block


def staged_blocks(path, kind):
    s = re.sub(r'<!--.*?-->', '', io.open(path, encoding='utf-8').read(), flags=re.S)
    return re.findall(r'<%s>.*?</%s>' % (kind, kind), s, re.S)


promos = {}
for b in staged_blocks(os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons', 'Horizons_NA_CIV4PromotionInfos.xml'),
                       'PromotionInfo'):
    t = re.search(r'<Type>(\w+)</Type>', b).group(1)
    promos[t] = re.findall(r'<UnitCombatType>(\w+)</UnitCombatType>', b)

threads = []
for l in io.open(os.path.join(UR.R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = l.split('\t')
    if len(c) > 2 and c[1] == 'thread':
        threads.append((c[0], c[2].replace('the ', '').strip().upper()))

units = {}
from common import generic  # noqa: E402  (the planner's test: buildable, not a hero, not a culture unit)
for t, r in list(UR.U.items()):
    if r.get('_status') == 'ok' and generic(r):
        units[t] = r
for t, r in UR.P.items():
    units[t] = r
G1 = UR.graph(True)
hid_cache = {}


def hidden_at(t):
    if t not in hid_cache:
        hid_cache[t] = UR.hidden_from(t, G1, 'MAPCATEGORY_EARTH')
    return hid_cache[t]


def combats(r):
    return set([r.get('Combat') or '']) | set(UR.L(r, 'SubCombatTypes'))


def kinds_at(X, want, coastal):
    out = []
    for t, r in units.items():
        c = UR.ucol(t)
        if not c or c > X:
            continue
        cats = UR.L(r, 'MapCategoryTypes')
        if cats and 'MAPCATEGORY_EARTH' not in cats:
            continue
        if not coastal and (r.get('Domain') or '') == 'DOMAIN_SEA':
            continue
        if not (combats(r) & want):
            continue
        if UR.num(r.get('iCost'), -1) <= 0:
            continue
        h = hidden_at(t)
        if h is not None and h <= X:
            continue
        out.append(t)
    return sorted(out)


lines = []
nfail = 0
for b, w in threads:
    pt = 'PROMOTION_HZ_TRADITION_%s' % w
    ct = 'BUILDING_HZ_CAPSTONE_%s' % w
    f = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
    blk = [x for x in staged_blocks(f, 'BuildingInfo') if '<Type>%s</Type>' % ct in x]
    if not blk or pt not in promos:
        lines.append('%-8s %-34s MISSING (capstone %s, tradition %s)' % (w, b, bool(blk), pt in promos))
        nfail += 1
        continue
    blk = blk[0]
    tech = re.search(r'<PrereqTech>(\w+)</PrereqTech>', blk).group(1)
    X = UR.C.newcol(tech)
    coastal = '<bWater>1</bWater>' in blk
    want = set(promos[pt])
    k0 = kinds_at(X, want, coastal)
    k10 = kinds_at(X + 10, want, coastal)
    ok = 'ok' if k0 else ('NONE AT ITS COLUMN (first within 10)' if k10 else 'FAIL')
    if ok != 'ok':
        nfail += 1
    lines.append('%-8s %-3s %-36s x%-4d %-7s %-3d kinds at x%d, %-3d at x%d  %-30s e.g. %s  [%s]' % (
        w, b, tech, X, 'coastal' if coastal else 'inland', len(k0), X, len(k10), X + 10, ok,
        ', '.join(x.replace('UNIT_', '') for x in (k0 or k10)[:4]),
        ' '.join(sorted(c.replace('UNITCOMBAT_', '') for c in want))))
res = 'RESULT: %d traditions, %d without a valid unit kind the capstone city trains at its column' % (len(lines), nfail)
with io.open(os.path.join(HERE, 'TRADITIONS_R11.txt'), 'w', encoding='utf-8') as f:
    f.write('# round 11 - can each capstone city train a unit its tradition is valid for? (traditions_r11.py)\n\n')
    f.write('\n'.join(lines) + '\n\n' + res + '\n')
print('\n'.join(lines))
print(res)
