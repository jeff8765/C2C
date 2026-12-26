# -*- coding: ascii -*-
"""Own check of batch FI (round 17): every plan row (thin_techs_r17.tsv, batch FI) has at least `need` items
homed on it, and every PrereqTech of the staged BuildingInfos is a plan tech of the batch.
    python -B verify_fi.py      (exit 1 on any fault)"""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
BATCH = 'FI'
WORK = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(WORK)
R17 = os.path.dirname(os.path.dirname(OUT))
plan = {}
for ln in io.open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = ln.split('\t')
    if c[0] == BATCH:
        plan[c[1]] = int(c[9])
xml = io.open(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH),
              encoding='utf-8').read()
homed = {}
faults = []
for body in re.findall(r'<BuildingInfo>(.*?)</BuildingInfo>', xml, re.S):
    t = re.search(r'<Type>(\w+)</Type>', body).group(1)
    techs = re.findall(r'<PrereqTech>(\w+)</PrereqTech>', body)
    if len(techs) != 1:
        faults.append('%s: %d PrereqTech' % (t, len(techs)))
    for x in techs:
        if x not in plan:
            faults.append('%s: PrereqTech %s is not a plan tech of %s' % (t, x, BATCH))
        homed[x] = homed.get(x, 0) + 1
for tech, need in sorted(plan.items()):
    if homed.get(tech, 0) < need:
        faults.append('%s: %d homed, need %d' % (tech, homed.get(tech, 0), need))
n = sum(homed.values())
print('%s: %d plan rows, need %d, staged %d; faults %d' % (BATCH, len(plan), sum(plan.values()), n, len(faults)))
for f in faults:
    print('FAULT ' + f)
sys.exit(1 if faults else 0)
