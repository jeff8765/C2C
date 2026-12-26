import pickle, os, collections, re
W = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(os.path.join(W, 'scan.pkl'), 'rb'))
techs, dead, refs, text = d['techs'], d['dead'], d['refs'], d['text']
def nm(key):
    s = text.get(key, key) or key
    return re.sub(r'\s+', ' ', s)[:60]
out = open(os.path.join(W, 'dead_techs.txt'), 'w', encoding='utf-8')
byera = collections.Counter()
for t in sorted(dead, key=lambda t: (techs[t].get('Era'), int(techs[t].get('iGridX', 0)), t)):
    x = techs[t]
    byera[x.get('Era')] += 1
    out.write('\t'.join([x.get('Era', ''), x.get('iGridX', ''), t, nm(x.get('Description', '')), x['file']]) + '\n')
out.close()
print(byera)
# refs: classify gating vs other
gate = collections.Counter(); kinds = collections.Counter(); tags = collections.Counter()
per = collections.defaultdict(set)
for fp, kind, ty, path, tech in refs:
    tag = path.split('/')[-1]
    tags[(kind, path)] += 1
open(os.path.join(W, 'ref_paths.txt'), 'w').write('\n'.join(f'{n}\t{k}\t{p}' for (k, p), n in tags.most_common()))
print(len(tags))
# live techs, max grid and live era of last 25 columns
live = {t: x for t, x in techs.items() if x.get('bDisable') != '1'}
mx = max(int(x.get('iGridX', 0)) for x in live.values())
print('max live grid', mx, 'live', len(live))
