# -*- coding: ascii -*-
"""One-off editor (kept for the record): the coordinator's decisions of 2026-11-14 on the TG review. Re-running changes nothing."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_tg.py')
s = open(P, encoding='ascii').read()
R = [
    # 1. Vulcanization quotation (1853 printing, wording from the reviewer's scan)
    ("""'"Man has just cause for regret when he sows and no one reaps." - Charles Goodyear', 'Charles Goodyear, Gum-Elastic and Its Varieties (1855); reprinted in A Centennial Volume of the Writings of Charles Goodyear and Thomas Hancock (American Chemical Society, 1939) p. 97'""",
     """'"He was surprised to find that the specimen, being carelessly brought in contact with a hot stove, charred like leather." - Charles Goodyear', 'Charles Goodyear, Gum-Elastic and Its Varieties (New Haven, 1853), on his discovery of 1839; wording checked in the scan of the 1853 printing (archive.org, gumelasticitsva121853good)'"""),
    # 2. Water-Blown Furnace: iron ore and a river; 3. +5 percent
    ("""  gates=[('Bonus', 'BONUS_IRON_INGOTS'), ('PrereqBonuses', bonus_or(['BONUS_CHARCOAL', 'BONUS_COAL'])),
         ('PrereqOrBuildings', blist(['BUILDING_FORGE', 'BUILDING_FOUNDRY', 'BUILDING_METALS_MEGACOMPLEX']))],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 1)), ('YieldModifiers', yields(0, 10))],""",
     """  gates=[('bRiver', 1), ('Bonus', 'BONUS_IRON_ORE'), ('PrereqBonuses', bonus_or(['BONUS_CHARCOAL', 'BONUS_COAL'])),
         ('PrereqOrBuildings', blist(['BUILDING_FORGE', 'BUILDING_FOUNDRY', 'BUILDING_METALS_MEGACOMPLEX']))],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 1)), ('YieldModifiers', yields(0, 5))],"""),
    ("""  eff=[('iHealth', -2), ('YieldModifiers', yields(0, 10)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_IRON_INGOTS', (0, 10))]))],""",
     """  eff=[('iHealth', -2), ('YieldModifiers', yields(0, 5)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_IRON_INGOTS', (0, 5))]))],"""),
    ('''    "More production for every city that works iron and has a forge, fired with charcoal or coal. Its iron feeds the "
    "Finery Forge.")''',
     '''    "Water-blown, so it must stand on a river: a little more production for a river city with iron ore, a forge and "
    "charcoal or coal. Its iron feeds the Finery Forge.")'''),
    ('''"Fame for your ironfounders: culture and Great Engineers, and every Water-Blown Furnace in your empire earns gold. "
    "It must be built in a city with a Water-Blown Furnace and goes faster with iron ingots.")''',
     '''"Fame for your ironfounders: culture and Great Engineers, and every Water-Blown Furnace in your empire earns gold. "
    "It needs a Water-Blown Furnace in the city, so a river city, and goes faster with iron ingots.")'''),
    ('''"Forge in your empire adds research. It needs Water-Blown Furnaces and Coke Ovens in your empire.")''',
     '''"Forge in your empire adds research. It needs Coke Ovens and Water-Blown Furnaces in your empire, which stand only in river cities.")'''),
    ('''    "More production from coal, and more again where the city has iron. Coke Ovens never go out of date, but they "
    "foul the air.")''',
     '''    "A little more production from coal, and a little more again where the city has iron ingots. Coke Ovens never go "
    "out of date, but they foul the air.")'''),
    ('''    "Brings the Water-Blown Furnace and the Finery Forge, more production and gold from iron, and the Iron Lion of "
    "Cangzhou. It leads on to Metallurgy.")''',
     '''    "Brings the Water-Blown Furnace and the Finery Forge, production and gold from iron in river cities, and the "
    "Iron Lion of Cangzhou. It leads on to Metallurgy.")'''),
]
for old, new in R:
    if old in s:
        s = s.replace(old, new, 1)
        print('applied:', old[:60].replace('\n', ' '))
    elif new not in s:
        raise SystemExit('NOT FOUND: ' + old[:80])
open(P, 'w', encoding='ascii', newline='\n').write(s)
