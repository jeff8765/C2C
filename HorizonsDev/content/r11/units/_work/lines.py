# -*- coding: utf-8 -*-
"""Live upgrade graph by role -> ..\\unit_lines_live.tsv + lines_summary.txt (gaps, ends, era coverage)."""
import collections, io, os
from common import U, T, L, num, generic, strength, HERE
from roles import role, era_of, ERAS

OUT = os.path.dirname(HERE)
G = dict((t, r) for t, r in U.items() if generic(r))
R = dict((t, role(r)) for t, r in G.items())
byrole = collections.defaultdict(list)
for t, ro in R.items():
    byrole[ro].append(t)

rows, summ = [], []
GAP = 15
for ro in sorted(byrole):
    if ro in ('out of scope',):
        continue
    members = set(byrole[ro])
    preds = collections.defaultdict(set)
    for t in members:
        for u in L(G[t], 'UnitUpgrades'):
            if u in members:
                preds[u].add(t)
    roots = sorted([t for t in members if not preds[t]], key=lambda t: (G[t]['_col'] or 0, t))
    seen = set()
    lines = []
    for root in roots + sorted(members, key=lambda t: G[t]['_col'] or 0):
        if root in seen:
            continue
        chain, t, joins = [], root, ''
        while t and t not in seen:
            seen.add(t)
            chain.append(t)
            ups = [u for u in L(G[t], 'UnitUpgrades') if u in G]
            inrole = [u for u in ups if u in members]
            nxt = sorted(inrole or ups, key=lambda u: (G[u]['_col'] or 0, u))
            if not nxt:
                t = None
                break
            n0 = nxt[0]
            if n0 in seen or n0 not in members:
                joins = n0
                t = None
                break
            t = n0
        lines.append((chain, joins))
    for li, (chain, joins) in enumerate(lines, 1):
        for si, t in enumerate(chain):
            r = G[t]
            nxt = chain[si + 1] if si + 1 < len(chain) else joins
            ncol = G[nxt]['_col'] if nxt in G else ''
            gap = (ncol - r['_col']) if (ncol != '' and r['_col'] is not None) else ''
            rows.append([ro, '%s#%d' % (ro.split()[0], li), str(si + 1), t, r['_name'], r['_tech'], str(r['_col']),
                         era_of(r['_col']), str(strength(r)), str(r.get('iCost') or ''), nxt or '-', str(ncol), str(gap),
                         ','.join(u for u in L(r, 'UnitUpgrades')), r['_origin']])
    # summary
    cols = sorted(G[t]['_col'] for t in members if G[t]['_col'] is not None)
    summ.append('== %s: %d units, columns %s-%s' % (ro, len(members), cols[0] if cols else '-', cols[-1] if cols else '-'))
    cov = []
    for n, a, b in ERAS:
        k = len([c for c in cols if a <= c <= b])
        cov.append('%s %d' % (n[:3], k))
    summ.append('   per era: ' + ', '.join(cov))
    # stretches with no new unit of the role, from col 25 on
    cc = [c for c in cols if c >= 25]
    for a, b in zip(cc, cc[1:]):
        if b - a > GAP:
            summ.append('   STRETCH %d -> %d (%d columns without a new unit of the role)' % (a, b, b - a))
    if cc and cc[-1] < 150:
        summ.append('   ENDS at column %d (tail %d)' % (cc[-1], 164 - cc[-1]))
    for chain, joins in lines:
        parts = []
        for t in chain:
            parts.append('%s x%s s%s' % (G[t]['_name'], G[t]['_col'], strength(G[t])))
        tail = (' => joins %s x%s' % (G[joins]['_name'], G[joins]['_col'])) if joins in G else ''
        summ.append('   ' + ' -> '.join(parts) + tail)
    # long edges
    for t in members:
        for u in L(G[t], 'UnitUpgrades'):
            if u in G and G[t]['_col'] is not None and G[u]['_col'] is not None:
                gp = G[u]['_col'] - G[t]['_col']
                if gp > GAP and G[u]['_col'] >= 30:
                    summ.append('   EDGE %s x%d -> %s x%d gap %d' % (G[t]['_name'], G[t]['_col'], G[u]['_name'], G[u]['_col'], gp))

hdr = ['role', 'line', 'step', 'type', 'name', 'tech', 'col', 'era', 'strength', 'cost', 'next', 'next_col', 'gap', 'all_upgrades', 'origin']
with io.open(os.path.join(OUT, 'unit_lines_live.tsv'), 'w', encoding='utf-8') as f:
    f.write('\t'.join(hdr) + '\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
with io.open(os.path.join(HERE, 'lines_summary.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(summ) + '\n')
print(len(rows), 'rows;', len(byrole), 'roles')
