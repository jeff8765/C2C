# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TJ\_work\gen_tj.py', [
    ("  eff=[('CommerceModifiers', commerce(5)), ('iMilitaryProductionModifier', 10)],",
     "  eff=[('CommerceChanges', commerce(2)), ('CommerceModifiers', commerce(1)), ('iMilitaryProductionModifier', 10)],"),
    ("  eff=[('CommerceChanges', commerce(0, 0, 0, 1)), ('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 10)],",
     "  eff=[('CommerceChanges', commerce(0, 0, 0, 1)), ('iForeignTradeRouteModifier', 15)],"),
    ('  strategy="Adds a trade route and makes foreign trade routes richer: a good building for trading cities with many "',
     '  strategy="Makes foreign trade routes clearly richer: a good building for trading cities with many "'),
    ("gbec([('BUILDING_HZ_ASSIZE_COURT', (2, 1)),", "gbec([('BUILDING_HZ_ASSIZE_COURT', (1, 1)),"),
    ("('BUILDING_HZ_CORONERS_OFFICE', (2, 0, 0, 1)),", "('BUILDING_HZ_CORONERS_OFFICE', (1, 0, 0, 1)),"),
    ("('BUILDING_HZ_LEGAL_AID_OFFICE', (0, 2, 1))]))],", "('BUILDING_HZ_LEGAL_AID_OFFICE', (0, 1, 1))]))],"),
])
apply(ST + r'\TJ\notes_TJ.md', [
    ("| +5 percent gold, +10 percent military production;", "| +2 gold, +1 percent gold, +10 percent military production (review R7: was +5 percent gold);"),
    ("| +1 trade route, +10 percent foreign trade, +1 espionage |", "| +15 percent foreign trade, +1 espionage (review R7: was +1 trade route, +10 percent) |"),
    ("every Assize Court +2 gold +1 research, Coroner's Office +2 gold +1 espionage, Legal Aid Office +2 research +1 culture;",
     "every Assize Court +1 gold +1 research, Coroner's Office +1 gold +1 espionage, Legal Aid Office +1 research +1 culture (review R7: the 2s became 1);"),
])
