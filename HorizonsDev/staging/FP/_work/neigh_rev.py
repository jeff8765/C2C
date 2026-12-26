"""Reviewer (r17-rev1): print each staged item beside up to N live CORE buildings of the same class and live column
(audit building_values.tsv, read only). Usage: python -B neigh_rev.py <value_B.tsv> [N]"""
import csv, sys
AUD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/audit/balance/building_values.tsv'
rows = list(csv.DictReader(open(AUD, encoding='utf-8'), delimiter='\t'))
core = [r for r in rows if r['origin'] == 'core']
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3
mine = list(csv.DictReader(open(sys.argv[1], encoding='utf-8'), delimiter='\t'))
CLS = {'REG': 'ordinary', 'NW': 'national wonder', 'WW': 'world wonder'}
def short(r):
    return '%s %s v%.2f/%.0f [%s] %s' % (r['name'][:24], r['icost'], float(r['value_per_turn'] or 0),
                                     float(r['value_per_1000h'] or 0), r['gates'][:20], r['main_tags'][:110])
for m in mine:
    col = m.get('col') or m.get('live_col')
    cls = CLS.get(m['class'], m['class'])
    peers = [r for r in core if r['tech_col'] == str(col) and r['class'] == cls and not r['flags'].strip()]
    peers.sort(key=lambda r: -float(r['value_per_turn'] or 0))
    pick = peers[:1] + peers[len(peers)//2:len(peers)//2+1] + peers[-1:] if len(peers) > N else peers
    print('%-34s %s col %s cost %s v%s' % (m['type'][12:], cls, col, m.get('icost'), m['value_per_turn'] + ' ' + m['parts'][:120]))
    for p in pick:
        print('      ' + short(p))
