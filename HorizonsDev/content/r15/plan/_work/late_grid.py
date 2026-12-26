# -*- coding: utf-8 -*-
"""late_grid.py - read only: the live tree (generation r14) from column 157 on, as a text grid, plus each tech's
OR / AND prerequisites and dependents.  Reads the weave copy's grid_after.tsv / changes_existing.tsv / plan and the
core graph (inputs\\tech_graph.tsv).  Writes late_grid.txt and late_techs.tsv beside itself."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'wv', 'r14x', 'weave')
sys.path.insert(0, W)
import techweave as tw

before, plan, cols, notes = tw.load_all()
after, errors = tw.expected_after(before, plan, cols)
FROM = int(sys.argv[1]) if len(sys.argv) > 1 else 157
names = {}
for n in plan:
    names[n.type] = n.name
for t, a in before.items():
    names.setdefault(t, getattr(a, 'name', None) or t)
deps = {}
for t, a in after.items():
    if a.disabled:
        continue
    for p in list(a.ors) + list(a.ands):
        deps.setdefault(p, []).append(t)
rows = []
for t, a in after.items():
    if a.disabled or a.x < FROM:
        continue
    rows.append((a.x, a.y, t, names.get(t, t), '|'.join(a.ors), '|'.join(a.ands), '|'.join(sorted(deps.get(t, [])))))
rows.sort()
with open(os.path.join(HERE, 'late_techs.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['x', 'y', 'type', 'name', 'or', 'and', 'dependents'])
    for r in rows:
        w.writerow(r)
with open(os.path.join(HERE, 'late_grid.txt'), 'w', encoding='utf-8') as f:
    last = max(r[0] for r in rows)
    for x in range(FROM, last + 1):
        f.write('--- column %d [%s] %s\n' % (x, cols.label(x), cols.era_of(x)))
        for r in rows:
            if r[0] == x:
                f.write('   y%-2d %-46s or: %s%s\n' % (r[1], r[2].replace('TECH_', ''), r[4].replace('TECH_', ''),
                                                      (' and: ' + r[5].replace('TECH_', '')) if r[5] else ''))
print(len(rows), 'techs from column', FROM)
