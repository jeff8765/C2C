# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TB\_work\gen_tb.py', [
    ("def amounts(items):\n    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', 1)]) for b in items])",
     "def amounts(items):\n"
     "    # items: Types (1 each) or (Type, count) pairs\n"
     "    pairs = [(b, 1) if isinstance(b, str) else b for b in items]\n"
     "    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])"),
    ("         # the capstone: needs a root-cutter's garden and a herbarium in the empire - neither ever goes obsolete, so\n"
     "         # the requirement can never be waived (an obsolete prerequisite is waived by the engine)",
     "         # the capstone: needs 3 root-cutter's gardens and 2 herbaria in the empire (review R7: was 1 + 1) - neither\n"
     "         # ever goes obsolete, so the requirement can never be waived (an obsolete prerequisite is waived by the engine)"),
    ("('PrereqAmountBuildings', amounts(['BUILDING_HZ_ROOT_CUTTERS_GARDEN', 'BUILDING_HZ_HERBARIUM']))],",
     "('PrereqAmountBuildings', amounts([('BUILDING_HZ_ROOT_CUTTERS_GARDEN', 3), ('BUILDING_HZ_HERBARIUM', 2)]))],"),
    ('         strat="The crown of the Naturalist\'s thread: it needs a root-cutter\'s garden and a herbarium in your empire, "',
     '         strat="The crown of the Naturalist\'s thread: it needs several root-cutter\'s gardens and herbaria in your empire, "'),
    ('    "The Linnean Society needs a Root-Cutter\'s Garden and a Herbarium somewhere in your empire, and once built it "',
     '    "The Linnean Society needs several Root-Cutter\'s Gardens and Herbaria in your empire, and once built it "'),
])
apply(ST + r'\TB\notes_TB.md', [
    ("| needs a Root-Cutter's Garden and a Herbarium in the empire (scaled),",
     "| needs 3 Root-Cutter's Gardens and 2 Herbaria in the empire (scaled; review R7: was 1 + 1),"),
])
