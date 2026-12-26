# -*- coding: utf-8 -*-
"""probe_property.py - which live buildings feed a city property (constant per-turn sources), by tech column.
    python probe_property.py PROPERTY_EDUCATION [REG|ALL]
Prints each source (x, building, amount, class) and the running sum of REGULAR (buildable, non-wonder, Earth)
building sources by era end, and the equilibrium value 25 x sum (the property decays 4 percent a turn)."""
import os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

prop = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else 'REG'
m = M.build()
T = m.techs
rows = []
for t, e in m.buildings.items():
    pm = e.el('PropertyManipulators')
    if pm is None:
        continue
    pt = e.get('PrereqTech')
    if pt is None or pt not in T or T[pt].get('bDisable') == '1':
        continue
    x = int(T[pt].get('iGridX') or 0)
    cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
    cats = e.list('MapCategoryTypes')
    if e.get('iCost') in (None, '-1'):
        continue
    for src in pm:
        if M.ln(src) != 'PropertySource':
            continue
        if M.kidtxt(src, 'PropertyType') != prop or M.kidtxt(src, 'PropertySourceType') != 'PROPERTYSOURCE_CONSTANT':
            continue
        amt = M.kid(src, 'iAmountPerTurn')
        if amt is None or len([c for c in amt if M.ln(c)]):
            continue
        try:
            v = int(M.txt(amt))
        except ValueError:
            continue
        rows.append((x, t, v, cls, ','.join(c.replace('MAPCATEGORY_', '')[:5] for c in cats), e.get('ObsoleteTech') or ''))
rows.sort()
era_end = [(18, 'Prehistoric'), (31, 'Ancient'), (40, 'Classical'), (49, 'Medieval'), (60, 'Renaissance'),
           (70, 'Industrial'), (85, 'Atomic'), (98, 'Information'), (109, 'Nanotech'), (122, 'Transhuman'), (137, 'Stellar')]
for x, t, v, cls, cats, ot in rows:
    if mode == 'ALL' or cls == 'REG':
        print('x%-3d %-48s %5d %-3s %-12s obs=%s' % (x, t[9:], v, cls, cats, ot))
print()
for xe, name in era_end:
    s = sum(v for x, t, v, cls, cats, ot in rows if x <= xe and cls == 'REG' and 'EARTH' in cats and v > 0)
    n = sum(1 for x, t, v, cls, cats, ot in rows if x <= xe and cls == 'REG' and 'EARTH' in cats and v > 0)
    print('by end of %-12s: %3d regular Earth sources, sum %5d / turn, equilibrium %7d' % (name, n, s, 25 * s))
