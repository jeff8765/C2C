# -*- coding: utf-8 -*-
# markdown era table from era_table.tsv (ordinary: new/live; wonders: new WW/live WW (+new NW))
import os, csv, collections
D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(D, 'era_table.tsv'), encoding='utf-8'), delimiter='\t'))
by = collections.OrderedDict()
for r in rows:
    by.setdefault((r['era'], r['scope']), {})[r['key']] = r
COLS = [('n', 'n'), ('YieldChanges.F', 'food'), ('YieldChanges.P', 'prod'), ('CommerceChanges.gold', 'gold'),
        ('CommerceChanges.res', 'res'), ('CommerceChanges.cult', 'cult'), ('YieldModifiers.P', 'prod%'),
        ('CommerceModifiers.gold', 'gold%'), ('CommerceModifiers.res', 'res%'), ('iHappiness', 'happy'),
        ('iHealth', 'health'), ('iGreatPeopleRateChange', 'GPP'), ('iTradeRoutes', 'routes'),
        ('SpecialistCounts', 'slots'), ('PM.CRIME', 'crime'), ('PM.DISEASE', 'disease'), ('PM.EDUCATION', 'educ'),
        ('PM.AIR_POLLUTION', 'airpol')]
ERA = {'PREHISTORIC': 'Pre', 'ANCIENT': 'Anc', 'CLASSICAL': 'Cla', 'MEDIEVAL': 'Med', 'RENAISSANCE': 'Ren',
       'INDUSTRIAL': 'Ind', 'ATOMIC': 'Ato', 'INFORMATION': 'Inf', 'NANOTECH': 'Nan', 'TRANSHUMAN': 'Tra',
       'GALACTIC': 'Ste'}


def f(x):
    x = float(x)
    return ('%d' % x) if x == int(x) else ('%.1f' % x)


def table(a, b, extra=None, title=''):
    out = ['| era | ' + ' | '.join(l for k, l in COLS) + ' |', '|' + '---|' * (len(COLS) + 1)]
    for (era, scope), d in by.items():
        cells = []
        for k, l in COLS:
            r = d.get(k)
            if not r:
                cells.append('')
                continue
            x, y = float(r[a]), float(r[b])
            if x == 0 and y == 0 and not (extra and float(r[extra])):
                cells.append('')
                continue
            s = '%s/%s' % (f(x), f(y))
            if extra and float(r[extra]):
                s += '+%s' % f(r[extra])
            if k != 'n' and y and abs(x / y) >= 0.25 and abs(x) >= 2:
                s = '**' + s + '**'
            elif k != 'n' and not y and abs(x) >= 2:
                s = '**' + s + '**'
            cells.append(s)
        out.append('| %s %s | ' % (ERA.get(era, era), 'E' if scope == 'EARTH' else 'S') + ' | '.join(cells) + ' |')
    return '\n'.join(out)


txt = ['Ordinary buildings, new / live (sum over every ordinary building of the era; bold = new >= 25 percent of live, or live none)',
       '', table('new_REG', 'live_REG'), '',
       'World Wonders new / live (+ new National Wonders)', '', table('new_WW', 'live_WW', 'new_NW')]
open(os.path.join(D, 'era_table.md'), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
