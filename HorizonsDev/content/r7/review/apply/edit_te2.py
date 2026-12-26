# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TE\notes_TE.md', [
    ("  (`CvCity.cpp` 4733, 11037-11040) - Substation's {0,10,5};",
     "  (`CvCity.cpp` 4733, 11037-11040) - Substation's {0,5,0} (review R7: was {0,10,5});"),
    ("  Commerces: Dynamo Works +2 gold, Electrical Laboratory +2 research, Substation +1 gold +1 research, Battery Storage\n"
     "  Farm +2 gold.",
     "  Commerces: Dynamo Works +1 gold, Electrical Laboratory +1 research, Substation +1 gold +1 research, Battery Storage\n"
     "  Farm +1 gold (review R7: the 2s became 1).\n"
     "* Round-7 review, applied 2026-11-14 (coordinator's decisions): Dynamo Works +10 -> +5 percent production;\n"
     "  Substation powered bonus {0,10,5} -> {0,5,0}; the Adams Power Plant keeps its free Substations on the continent\n"
     "  (its strategy text now says five percent production)."),
])
