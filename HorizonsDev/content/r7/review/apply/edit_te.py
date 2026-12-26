# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TE\_work\gen_te.py', [
    ("effect='+3 production, +10 percent production, 1 Engineer place; +2 production more with Electricity; air pollution',",
     "effect='+3 production, +5 percent production, 1 Engineer place; +2 production more with Electricity; air pollution',"),
    ("               ('YieldModifiers', yields(0, 10)),\n               ('TechYieldChanges',",
     "               ('YieldModifiers', yields(0, 5)),\n               ('TechYieldChanges',"),
    ("effect='with power: +10 percent production, +5 percent commerce; needs Power Lines',",
     "effect='with power: +5 percent production; needs Power Lines',"),
    ("               ('PowerYieldModifiers', yields(0, 10, 5)),",
     "               ('PowerYieldModifiers', yields(0, 5)),"),
    ('         strategy=("In a city that has power it adds production and commerce. It needs Power Lines; the Adams Power Plant "',
     '         strategy=("In a city that has power it adds a little production. It needs Power Lines; the Adams Power Plant "'),
    ('         strategy=("Power for its city and a free Substation in every city of yours on the continent, which raises the "\n'
     '                   "production of every powered city there. It needs a river, a Hydro Plant and a Substation."),',
     '         strategy=("Power and production for its city, and a free Substation in every city of yours on the continent, "\n'
     '                   "which adds five percent production in every powered city there. It needs a river, a Hydro Plant "\n'
     '                   "and a Substation."),'),
    ("         effect='capstone: +5 research, 2 Engineer places; every Dynamo Works +2 gold, Electrical Laboratory +2 research, '\n"
     "                'Substation +1 gold +1 research, Battery Storage Farm +2 gold',",
     "         effect='capstone: +5 research, 2 Engineer places; every Dynamo Works +1 gold, Electrical Laboratory +1 research, '\n"
     "                'Substation +1 gold +1 research, Battery Storage Farm +1 gold',"),
    ("               ('GlobalBuildingExtraCommerces', [extra_commerce('BUILDING_HZ_DYNAMO_WORKS', 2),\n"
     "                                                 extra_commerce('BUILDING_HZ_ELECTRICAL_LABORATORY', 0, 2),",
     "               ('GlobalBuildingExtraCommerces', [extra_commerce('BUILDING_HZ_DYNAMO_WORKS', 1),\n"
     "                                                 extra_commerce('BUILDING_HZ_ELECTRICAL_LABORATORY', 0, 1),"),
    ("                                                 extra_commerce('BUILDING_HZ_BATTERY_STORAGE_FARM', 2)]),",
     "                                                 extra_commerce('BUILDING_HZ_BATTERY_STORAGE_FARM', 1)]),"),
    ('    "The Adams Power Plant gives a free Substation to every city of yours on its continent, and a Substation adds production and commerce in every city that has power.",',
     '    "The Adams Power Plant gives a free Substation to every city of yours on its continent, and a Substation adds five percent production in every city that has power.",'),
])
