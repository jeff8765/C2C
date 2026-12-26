# -*- coding: utf-8 -*-
"""_rep_orlist.py - repair pass helper: every round-8 row of the CURRENT plan whose OR is not the draft's `from`.
    python _rep_orlist.py [plan.tsv]
Prints: type, era, x, cost_col, OR (its era, x), draft from (its x), and the dev reason from weave_src_r8.py."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('HZ_WEAVE_PROFILE', 'r8')
import techweave as tw  # noqa
import weave_conf as conf  # noqa

plan_p = sys.argv[1] if len(sys.argv) > 1 else conf.PLAN
plan = tw.read_tsv(plan_p)
graph = dict((r['type'], r) for r in tw.read_tsv(conf.GRAPH))
byt = dict((r['type'], r) for r in plan)
name = {}
for t, r in graph.items():
    name[t] = r['name'].lstrip('|')
for r in plan:
    name[r['type']] = r['name']
byname = dict((v.strip().lower(), k) for k, v in name.items())
draft = dict((r['type'], r) for r in tw.read_tsv(conf.R8_DRAFT))
import importlib
src = importlib.import_module('weave_src_r8')
dev = dict((e['type'], e['dev']) for e in src.NEW)


GX = dict((r['type'], int(r['x_new'])) for r in tw.read_tsv(os.path.join(HERE, 'grid_after.tsv')))


def xof(t):
    if t in byt:
        return int(byt[t]['x_new'])
    return GX.get(t, -1)


def eraof(t):
    if t in byt:
        return byt[t]['era']
    return graph[t]['era'] if t in graph else '?'


n = 0
for r in plan:
    if r.get('round') != '8':
        continue
    d = draft.get(r['type'])
    if not d:
        continue
    f = byname.get(d['from'].replace('(R8)', '').strip().lower())
    o = r['or']
    if o == f:
        continue
    n += 1
    print('%-34s %-11s x%-3s cc%-4s OR %-28s (%s x%s) | draft %-26s (x%s) | %s' % (
        r['type'][8:], r['era'], r['x_new'], r['cost_col'], name.get(o, o), eraof(o)[:5], xof(o),
        d['from'], xof(f), (dev.get(r['type']) or '')[:200]))
print(n)
