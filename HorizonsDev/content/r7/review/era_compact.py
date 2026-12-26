# -*- coding: utf-8 -*-
# compact view of era_table.tsv: main keys per era, and every key whose new/live ratio is >= 0.25
import os, csv, collections
D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(D, 'era_table.tsv'), encoding='utf-8'), delimiter='\t'))
MAIN = [('n', 'n'), ('YieldChanges.F', 'F'), ('YieldChanges.P', 'P'), ('YieldChanges.C', 'C'),
        ('CommerceChanges.gold', 'gold'), ('CommerceChanges.res', 'res'), ('CommerceChanges.cult', 'cult'),
        ('YieldModifiers.P', 'P%'), ('CommerceModifiers.gold', 'gold%'), ('CommerceModifiers.res', 'res%'),
        ('iHappiness', 'hap'), ('iHealth', 'hea'), ('iGreatPeopleRateChange', 'gpp'), ('iTradeRoutes', 'TR'),
        ('SpecialistCounts', 'slots'), ('FreeSpecialistCounts', 'freeSp'), ('PM.CRIME', 'crime'),
        ('PM.DISEASE', 'dis'), ('PM.EDUCATION', 'edu'), ('PM.AIR_POLLUTION', 'airP'), ('PM.WATER_POLLUTION', 'watP'),
        ('PM.TOURISM', 'tour')]
by = collections.OrderedDict()
for r in rows:
    by.setdefault((r['era'], r['scope']), {})[r['key']] = r
out = []
out.append('ORDINARY buildings: new / live (sum over every new resp. live ordinary building of the era)')
for (era, scope), d in by.items():
    cells = []
    for k, lab in MAIN:
        r = d.get(k)
        if not r:
            continue
        a, b = float(r['new_REG']), float(r['live_REG'])
        if a == 0 and b == 0:
            continue
        cells.append('%s %g/%g' % (lab, a, b))
    out.append('%s %s: %s' % (era[:4], scope[:1], '; '.join(cells)))
out.append('')
out.append('WONDERS: new WW / live WW, + new NW')
for (era, scope), d in by.items():
    cells = []
    for k, lab in MAIN:
        r = d.get(k)
        if not r:
            continue
        a, b, c = float(r['new_WW']), float(r['live_WW']), float(r['new_NW'])
        if a == 0 and b == 0 and c == 0:
            continue
        cells.append('%s %g/%g+%g' % (lab, a, b, c))
    out.append('%s %s: %s' % (era[:4], scope[:1], '; '.join(cells)))
out.append('')
out.append('KEYS where new ordinary >= 0.25 x live ordinary (or live has none), |new| >= 2')
for (era, scope), d in by.items():
    for k, r in d.items():
        a, b = float(r['new_REG']), float(r['live_REG'])
        if k == 'n' or abs(a) < 2:
            continue
        if b == 0 or a / b >= 0.25:
            out.append('  %s %s %s: new %g live %g' % (era, scope, k, a, b))
out.append('')
out.append('KEYS where new WW >= 0.25 x live WW (or live has none), |new| >= 2')
for (era, scope), d in by.items():
    for k, r in d.items():
        a, b = float(r['new_WW']), float(r['live_WW'])
        if k == 'n' or abs(a) < 2:
            continue
        if b == 0 or a / b >= 0.25:
            out.append('  %s %s %s: new %g live %g' % (era, scope, k, a, b))
open(os.path.join(D, 'era_compact.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
