# -*- coding: ascii -*-
"""units per unit combat class (main Combat tag and SubCombatTypes)"""
import sys, collections
import live_tv as L
live = L.Live()
tx = live.texts(); techs = live.techs()
want = sys.argv[1:]
by = collections.defaultdict(list)
for t, (e, f) in live.infos('unit').items():
    cs = [L.kidtxt(e, 'Combat', '')]
    sc = L.kid(e, 'SubCombatTypes')
    if sc is not None:
        cs += [(x.text or '').strip() for x in sc]
    tech = L.kidtxt(e, 'PrereqTech', 'NONE')
    for c in cs:
        if c in want:
            by[c].append((techs.get(tech, {}).get('x', -1), t, tx.get(L.kidtxt(e, 'Description', ''), ''), 'main' if c == cs[0] else 'sub'))
for c in want:
    print('==', c, len(by[c]))
    print('   ' + '; '.join('x%s %s (%s)%s' % (x, t.replace('UNIT_', ''), n, '' if m == 'main' else ' [sub]') for x, t, n, m in sorted(by[c])))
