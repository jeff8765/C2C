# -*- coding: utf-8 -*-
"""test_costless.py - negative test of the costless-choice rule in gen_qz.py: the pre-fix INCITATUS and SACRED_GEESE
choices must fail it, the fixed ones must pass, and a choice with a costly follow-up chance must fail."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_qz as g

T = dict((t['name'], t) for t in g.TRIGGERS)
old_incitatus = [g.ev('a', gold=-120, building='BUILDING_HZ_MARBLE_STALL'), g.ev('b', gold=120, rgold=80, anger=2),
                 g.ev('c', gold=-80, culture=120, happyturns=8)]
old_geese = [g.ev('a', gold=-50, building='BUILDING_HZ_SACRED_GOOSE_PEN'), g.ev('b', culture=100, happyturns=6),
             g.ev('c', gold=40, rgold=20, anger=1)]
ok = True
for name, old in (('INCITATUS', old_incitatus), ('SACRED_GEESE', old_geese)):
    before = any(g.costless(T[name], e) for e in old)
    after = [i for i, e in g.choices(T[name]) if g.costless(T[name], e)]
    print('%-13s pre-fix costless: %s   now costless choices: %s' % (name, before, after))
    ok = ok and not before and bool(after)
hg = T['HONEYGUIDE']
greedy = dict(g.choices(hg))[2]                     # gold, but a 50 percent follow-up with anger
print('HONEYGUIDE_2 (gold + 50 pct costly follow-up) costless: %s' % g.costless(hg, greedy))
ok = ok and not g.costless(hg, greedy)
print('test_costless: %s' % ('OK' if ok else 'FAILED'))
sys.exit(0 if ok else 1)
