# Print enabled techs between two gridX columns: x, Type, English name, era, number of live WWs on it.  Read-only helper.
import os, sys, csv
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
lo, hi = int(sys.argv[1]), int(sys.argv[2])
flt = [a.upper() for a in sys.argv[3:]]
rows = []
with open(os.path.join(HZ, 'survey', 'tech_coverage.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        x = int(r['iGridX'])
        if lo <= x <= hi:
            rows.append((x, int(r['iGridY']), r['Type'], r['EnglishName'], r['Era'], r['n_WW'], r['WW_names(nonCulture)'][:90]))
rows.sort()
for r in rows:
    line = '%3d %3d %-34s %-28s %-12s WW=%-3s %s' % r
    if not flt or any(f in line.upper() for f in flt):
        print(line)
