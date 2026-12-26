# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST


def pop(n):
    return ("('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), "
            "('Constant', %d)])]))" % (n - 1))


apply(ST + r'\TA\_work\gen_ta.py', [
    ("  gates=[('iPrereqPopulation', 5), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COVERED_DRAINS']))],",
     "  gates=[" + pop(5) + ", ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COVERED_DRAINS']))],"),
    ("  gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_QANAT_CHANNEL']))],",
     "  gates=[" + pop(4) + ", ('PrereqInCityBuildings', blist(['BUILDING_HZ_QANAT_CHANNEL']))],"),
])
apply(ST + r'\TA\notes_TA.md', [
    ("2 GE points; river, pop 5, Covered Drains |",
     "2 GE points; river, pop 5 while it is built (one-time ConstructCondition since the round-7 review), Covered Drains |"),
    ("2 GE points; pop 4, Qanat Channel |",
     "2 GE points; pop 4 while it is built (one-time ConstructCondition since the round-7 review), Qanat Channel |"),
])
