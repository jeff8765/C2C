# -*- coding: utf-8 -*-
"""Doubles: shared distinctive key words between a round-7 building name and (a) every existing building / project /
unit / heritage name, (b) the other round-7 buildings. Output doubles.txt (candidates; judged by hand)."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import *
NEW, TEXTS = load_staged()
names = read_tsv(os.path.join(R7, 'names_existing_r7.tsv'))
KINDS = set(['building', 'project', 'unit', 'heritage', 'corporation', 'improvement', 'bonus'])
STOP = set('''the of and for with from house hall works workshop shop office school station plant center centre laboratory
lab society institute institution company royal great grand old new house court national international mill yard
factory farm garden gardens building tower temple museum library market bank works district studio club academy
college works'''.split())


def toks(s):
    s = s.lower().replace("'s", '')
    return [t for t in re.findall(r'[a-z0-9]+', s) if len(t) >= 4 and t not in STOP]


ex = [(n['kind'], n['type'], n['name']) for n in names if n['kind'] in KINDS and n['name']]
freq = collections.Counter()
for k, t, nm in ex:
    for w in set(toks(nm)):
        freq[w] += 1
idx = collections.defaultdict(list)
for k, t, nm in ex:
    for w in set(toks(nm)):
        idx[w].append((k, t, nm))
out = []
for r in NEW:
    hits = []
    for w in set(toks(r['name'])):
        if 0 < freq[w] <= 12:
            for k, t, nm in idx[w]:
                hits.append('%s %s "%s" [%s]' % (k, t, nm, w))
    if hits:
        out.append('%s %s %s "%s":' % (r['batch'], r['cls'], r['type'], r['name']))
        for h in sorted(set(hits))[:14]:
            out.append('      ' + h)
out.append('')
out.append('=== within round 7 (different batches)')
for i, a in enumerate(NEW):
    for b in NEW[i + 1:]:
        if a['batch'] == b['batch']:
            continue
        common = set(toks(a['name'])) & set(toks(b['name']))
        if common:
            out.append('  %s %s "%s"  <->  %s %s "%s"  [%s]' % (a['batch'], a['type'], a['name'], b['batch'], b['type'],
                                                               b['name'], ','.join(sorted(common))))
open(os.path.join(OUT, 'doubles.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out))
