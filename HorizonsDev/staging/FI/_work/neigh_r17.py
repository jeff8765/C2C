# -*- coding: ascii -*-
"""Read-only helper of batch FI / FO (round 17): per plan technology the Civilopedia text, prerequisites and the live
buildings of the same column (from the balance audit's building_values.tsv).
    python -B neigh_r17.py FI|FO [pedia chars]   -> _work/neigh_<B>.txt"""
import io, os, sys, csv, re
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
AUD = os.path.join(HZ, 'content', 'audit', 'balance')
sys.path.insert(0, os.path.join(AUD, '_work'))
import load as LD  # noqa

B = sys.argv[1]
NCH = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 900
data = LD.load()
if '--keys' in sys.argv:
    print(type(data), list(data.keys()) if isinstance(data, dict) else '')
    for k, v in data.items():
        print(k, type(v), len(v) if hasattr(v, '__len__') else '')
    sys.exit()
techs = dict((k[1], v) for k, v in data['recs'].items() if k[0] == 'tech')
text = data['text']


def rows(p):
    with io.open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


plan = [r for r in rows(os.path.join(HZ, 'content', 'r17', 'research', 'thin_techs_r17.tsv')) if r['batch'] == B]
bv = rows(os.path.join(AUD, 'building_values.tsv'))
dens = rows(os.path.join(HZ, 'content', 'r17', 'research', 'tech_density_r17.tsv'))
colof = dict((r['tech'], r['col']) for r in dens)
out = []


def tx(k):
    v = text.get(k) if k else None
    return re.sub(r'\s+', ' ', v or '')


for r in plan:
    t = r['tech']
    e = techs.get(t, {})
    rec = e.get('tags', {})
    pedia = tx(rec.get('Civilopedia'))
    out.append('=== %s %s col %s row %s need %s | has: %s | weak: %s | special: %s | units: %s' % (
        t, r['name'], r['col'], r['row'], r['need'], r['has'], r['weak'], r['special'], r['units']))
    pre = []
    for k in ('OrPreReqs', 'AndPreReqs'):
        v = rec.get(k)
        if isinstance(v, list):
            pre += ['%s(%s)' % (x[1], colof.get(x[1], '?')) for x in v if isinstance(x, tuple)]
    out.append('   prereqs: ' + ', '.join(pre))
    out.append('   pedia: ' + pedia[:NCH])
    same = [b for b in bv if b['tech_col'] == r['col'] and b['class'] in ('ordinary', 'national wonder', 'world wonder')]
    same.sort(key=lambda b: (b["tech"] != t, b["class"]))
    for b in same[:9]:
        out.append('   . %-12s %-34s %-30s %6s v/k %6s | %s' % (b['class'][:12], b['name'][:34], b['tech'][:30], b['cost'],
                                                             b['value_per_1000h'], b['main_tags'][:70]))
io.open(os.path.join(HERE, 'neigh_%s.txt' % B), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('written', len(plan))
