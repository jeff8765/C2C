# -*- coding: ascii -*-
"""Reviewer r14-rev-c: apply the ZX review fixes to gen_zx.py (exact string replaces, each must match once)."""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, 'gen_zx.py')
if not os.path.exists(G + '.pre_review'):
    shutil.copy2(G, G + '.pre_review')
s = open(G, encoding='utf-8').read()

R = [
    # ---- decision 19: living persons out (Erlandson, Roth, Green, Brundtland, Robertson)
    ('"have begun with a new Romantic movement in the 1960s. The author Sven Erlandson described it as a movement in "\n'
     '        "America in his book Spiritual but not Religious in 2000. A Pew',
     '"have begun with a new Romantic movement in the 1960s. A book of 2000, Spiritual but not Religious, described it "\n'
     '        "as a movement in America. A Pew'),
    ('"that such crimes threaten the international community as a whole, and Kenneth Roth of Human Rights Watch argued "\n'
     '        "that the principle allowed Israel',
     '"that such crimes threaten the international community as a whole, and "\n'
     '        "that the principle allowed Israel'),
    ('"biodiversity. The two strategies were compared by Green and colleagues in 2005. The case',
     '"biodiversity. The two strategies were set side by side in a study of 2005. The case'),
    ('"Commission on Environment and Development chaired by Gro Harlem Brundtland, a former Prime Minister of Norway, "\n'
     '        "published in October 1987.',
     '"Commission on Environment and Development, "\n'
     '        "published by the United Nations in October 1987.'),
    ('"by Finance Minister Grant Robertson on 30 May 2019.',
     '"by the Minister of Finance on 30 May 2019.'),
    # ---- facts
    ('"tonnes of chemical byproducts in the 1940s before selling the land to a school district in 1953. The Basel "\n'
     '        "Convention of 1992 sought to stop such waste flowing to poorer countries."',
     '"tonnes of chemical byproducts in the 1940s before selling the land to a school district in 1953. The Basel "\n'
     '        "Convention, signed in 1989 and in force from 1992, sought to restrict such waste flowing to poorer countries."'),
    ('"better balance between work and life, lower stress and higher productivity, though economists doubt that the "\n'
     '        "gains carry over to manual work, where some jobs would only grow more stressful.',
     '"better balance between work and life, lower stress and higher productivity, though experts doubt that the "\n'
     '        "gains carry over to manual work, where little time is wasted and workers would have to work faster.'),
    # ---- numbers (hand judgement against both neighbours)
    # Free Movement Area: Points-Based Immigration (109, same HIGH upkeep) beat it in great people, production, research
    ("eff=[('iTradeRoutes', 1), ('TradeYieldModifiers', (0, 0, 5)), ('PropertyManipulators', [('PROPERTY_CRIME', 2)]),",
     "eff=[('iTradeRoutes', 1), ('TradeYieldModifiers', (0, 0, 5)), ('CommerceModifiers', (3, 0, 0, 0)),  # r14-rev-c: + gold 3\n"
     "       ('PropertyManipulators', [('PROPERTY_CRIME', 2)]),"),
    ('strategy="Borders open among partners: you gain a trade route, trade pays more and cities grow faster, but a little "',
     'strategy="Borders open among partners: you gain a trade route, trade and gold pay more and cities grow faster, but a little "'),
    # Regenerative Agriculture: Lab-Grown Food (141) has the same -10 / -10 pollution plus food, gold, happiness
    ("eff=[('iExtraHealth', 2), ('YieldModifiers', (-3, 0, 0)),\n       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -10), ('PROPERTY_WATER_POLLUTION', -10)])],\n  flav=[('GROWTH', 3)],\n  pedia=\"Regenerative",
     "eff=[('iExtraHealth', 2), ('YieldModifiers', (-3, 0, 0)),  # r14-rev-c: pollution was -10 / -10\n       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -15), ('PROPERTY_WATER_POLLUTION', -15)])],\n  flav=[('GROWTH', 3)],\n  pedia=\"Regenerative"),
    # Hazardous Waste Manifests: Recycled (109, same HIGH upkeep) was better in every line but disease
    ("eff=[('iExtraHealth', 2), ('YieldModifiers', (0, -1, 0)),\n       ('PropertyManipulators', [('PROPERTY_WATER_POLLUTION', -10), ('PROPERTY_DISEASE', -3)])],",
     "eff=[('iExtraHealth', 3),  # r14-rev-c: health was 2, production -1 dropped, disease was -3\n       ('PropertyManipulators', [('PROPERTY_WATER_POLLUTION', -10), ('PROPERTY_DISEASE', -5)])],"),
    ('"but industry pays in production."',
     '"for a high upkeep."'),
    # Climate Diplomacy: Solar Compact (131) and Planetary Defense Coalition (161) beat it in nearly every line
    ("eff=[('iExtraHealth', 1), ('CommerceModifiers', (-1, 0, 2, 0)), ('iAttitudeShareMod', 1),\n       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -10)])],",
     "eff=[('iExtraHealth', 2), ('CommerceModifiers', (-1, 0, 4, 0)), ('iAttitudeShareMod', 1),  # r14-rev-c: was health 1, culture 2\n"
     "       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -15)])],  # r14-rev-c: was -10"),
    ('strategy="Lead the world\'s climate talks: pollution falls, cities are a little healthier, culture rises and members "',
     'strategy="Lead the world\'s climate talks: pollution falls, cities are healthier, culture rises and members "'),
    # Universal Jurisdiction: Rehabilitative (104, HIGH) and Restorative Justice (131, MEDIUM) beat it at peace
    ("tech='TECH_FORENSICS', upkeep='HIGH', anarchy=1, ai=2,\n  eff=[('iWarWearinessModifier', -10), ('CommerceModifiers', (-2, 0, 3, 0)),",
     "tech='TECH_FORENSICS', upkeep='MEDIUM', anarchy=1, ai=2,  # r14-rev-c: upkeep was HIGH\n  eff=[('iWarWearinessModifier', -10), ('CommerceModifiers', (-2, 0, 5, 0)),  # r14-rev-c: culture was 3"),
    ('"falls a little, for a high upkeep and some gold."',
     '"falls a little, at the cost of some gold."'),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %s' % (n, a[:100]))
    s = s.replace(a, b)
open(G, 'w', encoding='utf-8', newline='').write(s)
print('applied', len(R))
