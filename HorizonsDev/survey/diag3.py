# -*- coding: utf-8 -*-
"""Diagnostics 3: raw index sanity; ConstructCondition / expression usage; building-requirement tags."""
import os
from collections import Counter, defaultdict
import c2c_model as M
import c2c_raw as R

m = M.build('listed')
B = m.buildings
T = m.techs

print("=== raw index vs lxml entry counts ===")
ok = True
for (f, n) in m.building_log['file_counts']:
    p = os.path.join(M.MOD, f)
    es = R.entries(p)
    flag = '' if len(es) == n else '  <-- MISMATCH'
    if flag:
        ok = False
    print("%6d %6d  %s%s" % (n, len(es), f, flag))
print("raw index consistent:", ok)

# ------------------------------------------------------------------ expressions
EXPR_HOLDERS = ('ConstructCondition', 'NewCityFree', 'Active', 'FreePromotionCondition', 'ReplacementCondition', 'TargetCondition')


def sig(el):
    n = M.ln(el)
    ch = [c for c in M.kids(el)]
    if n == 'Has':
        return "Has(%s)" % M.kidtxt(el, 'GOMType')
    if n == 'Is':
        return "Is(%s)" % M.txt(el)
    if not ch:
        t = M.txt(el)
        if n in ('PropertyType', 'GameObjectType', 'RelationType', 'GOMType', 'AttributeType'):
            return "%s=%s" % (n, t)
        if n in ('Constant', 'ID', 'iDistance'):
            return n
        return n
    return "%s[%s]" % (n, ",".join(sig(c) for c in ch))


for holder in EXPR_HOLDERS:
    names = Counter()
    gom = Counter()
    istags = Counter()
    props = Counter()
    shapes = Counter()
    shape_ex = {}
    nb = 0
    for t, e in B.items():
        # holders may be nested (Active inside PropertyManipulators), so search the whole entry
        found = []
        for tag, el in e.tags.items():
            if tag == holder:
                found.append(el)
            else:
                for d in M.descend(el, holder):
                    if d is not el:
                        found.append(d)
        if not found:
            continue
        nb += 1
        for h in found:
            for d in h.iter():
                n = M.ln(d)
                if n is None or d is h:
                    continue
                names[n] += 1
                if n == 'GOMType':
                    gom[M.txt(d)] += 1
                if n == 'Is':
                    istags[M.txt(d)] += 1
                if n == 'PropertyType':
                    props[M.txt(d)] += 1
            s = ";".join(sig(c) for c in M.kids(h))
            shapes[s] += 1
            shape_ex.setdefault(s, []).append(t)
    print("\n=== <%s>: used by %d loaded buildings ===" % (holder, nb))
    if not nb:
        continue
    print("element names:", names.most_common())
    print("GOMType values:", gom.most_common())
    print("Is values:", istags.most_common())
    print("PropertyType values:", props.most_common())
    if holder in ('ConstructCondition', 'NewCityFree', 'FreePromotionCondition'):
        print("shapes (%d distinct):" % len(shapes))
        for s, n in shapes.most_common(60):
            print("%5d  %s   e.g. %s" % (n, s[:300], shape_ex[s][0]))

# ------------------------------------------------------------------ building requirement tags
print("\n=== building-referencing tags (any tag containing <BuildingType> or text BUILDING_*) ===")
refs = Counter()
for t, e in B.items():
    for tag, el in e.tags.items():
        if tag in ('Type',):
            continue
        has = False
        for d in el.iter():
            if M.ln(d) is None:
                continue
            tx = (d.text or '').strip()
            if tx.startswith('BUILDING_'):
                has = True
                break
        if has:
            refs[tag] += 1
for k, n in refs.most_common():
    print("%6d  %s" % (n, k))

print("\n=== PrereqAmountBuildings: iNumBuildingNeeded distribution; bForceNoPrereqScaling ===")
c = Counter()
for t, e in B.items():
    el = e.el('PrereqAmountBuildings')
    if el is None:
        continue
    for pb in M.kids(el, 'PrereqBuilding'):
        c[M.kidtxt(pb, 'iNumBuildingNeeded')] += 1
print(sorted(c.items(), key=lambda x: int(x[0])))
print("buildings with bForceNoPrereqScaling=1:", sum(1 for e in B.values() if e.get('bForceNoPrereqScaling') == '1'),
      " of which have PrereqAmountBuildings:", sum(1 for e in B.values() if e.get('bForceNoPrereqScaling') == '1' and e.el('PrereqAmountBuildings') is not None))
print("buildings with PrereqAmountBuildings:", sum(1 for e in B.values() if e.el('PrereqAmountBuildings') is not None))
cc = Counter()
for t, e in B.items():
    if e.el('PrereqAmountBuildings') is not None:
        k = 'WW' if e.get('iMaxGlobalInstances') == '1' else 'NW' if e.get('iMaxPlayerInstances') == '1' else 'REG'
        cc[(k, os.path.basename(e.defined_in))] += 1
print(sorted(cc.items()))

print("\n=== techs lacking iGridX / iGridY / iCost / Era (enabled only) ===")
for t, e in T.items():
    if e.get('bDisable') == '1':
        continue
    miss = [k for k in ('iGridX', 'iGridY', 'iCost', 'Era') if e.get(k) in (None, '')]
    if miss:
        print("   ", t, miss)
