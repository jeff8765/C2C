# reviewer r14-rev-f: search live buildings (and staged r13/r14 names) for function keywords
import sys, re, csv
sys.dont_write_bytecode = True
REG = r'C:/Program Files (x86)/Steam/steamapps/common/Sid Meier' + "'" + r's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r14/tools/names_existing_r14.tsv'
rows = []
with open(REG, encoding='utf-8', errors='replace') as f:
    r = csv.reader(f, delimiter='\t')
    head = next(r)
    for row in r:
        row += [''] * (len(head) - len(row))
        d = dict(zip(head, row))
        if d['kind'] in ('building', 'project', 'unit', 'bonus'):
            rows.append(d)
pats = sys.argv[1:]
for p in pats:
    rx = re.compile(p, re.I)
    hits = [d for d in rows if rx.search(d['name']) or rx.search(d['type'])]
    print('== %s : %d' % (p, len(hits)))
    for d in hits[:25]:
        print('   %-8s %-48s %-40s %-10s %s %s %s' % (d['kind'], d['type'][:48], d['name'][:40], d['source'][:10], d['tech_era'], d['tech'], d['dead']))
