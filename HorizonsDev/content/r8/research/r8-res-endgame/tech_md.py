import os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'late_techs.tsv'), encoding='utf-8')][1:]
out = ['| era | x | y | tech (TECH_ dropped) | iCost | OR prereqs | AND prereqs | B | U | C | P | R7 |',
       '|---|---|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    era, x, y, ty, name, cost, o, a, nb, nu, nc, np_, projs, civs, r7 = r
    out.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        'TH' if era == 'TRANSHUMAN' else 'ST', x, y, ty.replace('TECH_', ''), '{:,}'.format(int(cost)), o, a, nb, nu, nc,
        np_ + (' (' + projs.replace('PROJECT_', '') + ')' if projs else ''), 'R7' if r7 else ''))
open(os.path.join(HERE, 'late_techs.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
tot = {}
for r in rows:
    k = r[0]
    t = tot.setdefault(k, [0, 0, 0, 0, 0, 0])
    t[0] += 1
    t[1] += int(r[8]); t[2] += int(r[9]); t[3] += int(r[10]); t[4] += int(r[11]); t[5] += 1 if r[14] else 0
print(tot)
