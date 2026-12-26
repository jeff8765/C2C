"""Reviewer: flat yields / commerce of live CORE buildings by live column (audit cache, read only).
python -B flat_rev.py COLMIN COLMAX [class]"""
import csv, pickle, sys
W = 'C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/audit/balance/'
d = pickle.load(open(W + '_work/cache/game.pickle', 'rb'))
recs = d['recs']
lo, hi = int(sys.argv[1]), int(sys.argv[2])
cls = sys.argv[3] if len(sys.argv) > 3 else 'ordinary'
rows = [r for r in csv.DictReader(open(W + 'building_values.tsv', encoding='utf-8'), delimiter='\t')
        if r['origin'] == 'core' and r['class'] == cls and r['tech_col'].isdigit() and lo <= int(r['tech_col']) <= hi]
key0 = next(iter(recs))
def get(t):
    r = recs.get(('building', t))
    return r and r['tags']
def lst(v):
    if v is None:
        return ''
    return '/'.join(b for a, b in v)
big = []
for r in rows:
    rec = get(r['type'])
    if rec is None:
        print('no rec', r['type'], key0); break
    y = rec.get('YieldChanges'); c = rec.get('CommerceChanges')
    s = '%3s %-28s %4s y=%s c=%s h=%s hp=%s flags=%s' % (r['tech_col'], r['name'][:28], r['icost'], lst(y), lst(c),
                                                     rec.get('iHealth', ''), rec.get('iHappiness', ''), r['flags'][:20])
    big.append(s)
print('\n'.join(sorted(big, key=lambda s: int(s[:3]))))
