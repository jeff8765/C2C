# Round 8 bench owner: Stage 2 item 3 - the trainable-units baseline (rebuilt6, round 7) against the run with round 8.
#   python units_cmp.py <base folder> <new folder>
import csv, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def span(d):
    out = {}
    for r in csv.DictReader(open(os.path.join(d, 'units_span.tsv'), encoding='latin-1'), delimiter='\t'):
        out[r['unit']] = r
    return out
base, new = span(sys.argv[1]), span(sys.argv[2])
r8 = {}
for r in csv.DictReader(open(os.path.join(B, 'out', 'r8p1_ref', 'r8_types.tsv'), encoding='latin-1'), delimiter='\t'):
    if r['kind'] == 'UnitInfo':
        r8[r['type']] = (r['batch'], r['merge'])
gone = sorted(u for u in base if u not in new)
added = sorted(u for u in new if u not in base)
print('ever trainable: base %d, with round 8 %d' % (len(base), len(new)))
print('NEW (not in the baseline) %d, of them not round-8 Types: %s' % (len(added), [u for u in added if u not in r8 or r8[u][1] == '1']))
print('GONE (trainable in the baseline, never now) %d:' % len(gone))
for u in gone:
    print('   %-45s base cols %s-%s  %s' % (u, base[u]['first_col'], base[u]['last_col'], ('round-8 merge entry of %s' % r8[u][0]) if u in r8 else 'live, untouched by round 8 XML'))
