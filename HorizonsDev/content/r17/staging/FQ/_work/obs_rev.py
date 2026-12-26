"""Reviewer: live core buildings (ordinary + NW) of given live columns with ObsoleteTech (and its live column) and
ObsoletesToBuilding; audit cache + tech_density table, read only.   python -B obs_rev.py COLMIN COLMAX [regex]"""
import csv, pickle, re, sys
W = 'C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/'
recs = pickle.load(open(W + 'audit/balance/_work/cache/game.pickle', 'rb'))['recs']
col = {}
for r in csv.DictReader(open(W + 'r17/research/tech_density_r17.tsv', encoding='utf-8'), delimiter='\t'):
    col[r.get('tech') or r.get('type')] = r.get('col') or r.get('live_col')
lo, hi = int(sys.argv[1]), int(sys.argv[2])
rx = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
for r in csv.DictReader(open(W + 'audit/balance/building_values.tsv', encoding='utf-8'), delimiter='\t'):
    if r['origin'] != 'core' or r['class'] not in ('ordinary', 'national wonder') or not r['tech_col'].isdigit():
        continue
    if not lo <= int(r['tech_col']) <= hi or (rx and not rx.search(r['name'] + ' ' + r['type'])):
        continue
    t = recs[('building', r['type'])]['tags']
    ob = t.get('ObsoleteTech', '-')
    print('%3s %-30s %-28s obs %-30s (col %s) -> %s' % (r['tech_col'], r['name'][:30], r['tech'][5:33], ob[5:],
                                                     col.get(ob, '?'), t.get('ObsoletesToBuilding', '')[9:]))
