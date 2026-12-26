# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
POP2 = "('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 2)])]))"
apply(ST + r'\TF\_work\gen_tf.py', [
    # Ammonia Synthesis Plant: no Fertilizers (the Fertilizer Plant makes them)
    ("  eff=[('iHealth', -1), ('CommerceChanges', commerce(4)), ('iMilitaryProductionModifier', 10),\n"
     "       ('ExtraFreeBonuses', ('raw', [('ExtraFreeBonus', [('FreeBonus', 'BONUS_FERTILIZERS'), ('iNumFreeBonuses', 1)])]))],",
     "  eff=[('iHealth', -1), ('CommerceChanges', commerce(4)), ('iMilitaryProductionModifier', 10)],"),
    ('  strat="An industrial city with power can make its own fertilizer here, earn gold and build military units faster, "\n'
     '        "at the price of some pollution.",',
     '  strat="An industrial city with power makes ammonia here: it earns gold and, with nitric acid for explosives, builds "\n'
     '        "military units faster, at the price of some pollution.",'),
    # Ifugao Rice Terraces: one-time population gate (size 3 while it is built)
    ("  gates=[('iPrereqPopulation', 3), ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))],",
     "  gates=[" + POP2 + ", ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))],"),
    # Holkham Hall: +3 food, +1 health
    ("                                                   ('BUILDING_HZ_AGRICULTURAL_SHOW_GROUND', 50)]))] + culture(4),",
     "                                                   ('BUILDING_HZ_AGRICULTURAL_SHOW_GROUND', 50)])),\n"
     "       ('YieldChanges', yields(3)), ('iHealth', 1)] + culture(4),"),
    ('  strat="Its fame spreads the new breeding: every city builds pedigree stock farms and show grounds much faster, and the "\n'
     '        "hall itself draws culture, merchants and visitors.",',
     '  strat="Its fame spreads the new breeding: every city builds pedigree stock farms and show grounds much faster, and the "\n'
     '        "hall\'s own farms feed and strengthen its city while it draws culture, merchants and visitors.",'),
    # IRRI: +1 health in every city instead of +1 citizen
    ("  eff=[('iGlobalPopulationChange', 1),\n       ('GlobalBuildingProductionModifiers', gbpm([('BUILDING_HZ_HIGH_YIELD_SEED_FARM', 50),",
     "  eff=[('iGlobalHealth', 1),\n       ('GlobalBuildingProductionModifiers', gbpm([('BUILDING_HZ_HIGH_YIELD_SEED_FARM', 50),"),
    ('  strat="Every city of yours gains a citizen, and seed farms and tube wells go up quickly everywhere; it needs a large "',
     '  strat="Better rice makes every city of yours healthier, and seed farms and tube wells go up quickly everywhere; it needs a large "'),
    # Royal Agricultural College: the +2s become +1
    ("('BUILDING_HZ_SOIL_ANALYSIS_LABORATORY', (0, 2)),\n                                              ('BUILDING_HZ_HIGH_YIELD_SEED_FARM', (0, 1)),\n"
     "                                              ('BUILDING_HZ_AGRONOMIC_DATA_CENTER', (0, 2))])),",
     "('BUILDING_HZ_SOIL_ANALYSIS_LABORATORY', (0, 1)),\n                                              ('BUILDING_HZ_HIGH_YIELD_SEED_FARM', (0, 1)),\n"
     "                                              ('BUILDING_HZ_AGRONOMIC_DATA_CENTER', (0, 1))])),"),
])
