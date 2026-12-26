# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TF\notes_TF.md', [
    ("Laboratory (+2 research), High-Yield Seed Farm (+1 research), Agronomic Data Center (+2 research); 2 scientist",
     "Laboratory (+1 research), High-Yield Seed Farm (+1 research), Agronomic Data Center (+1 research) (review R7: the\n"
     "  two +2s became +1); 2 scientist"),
    ("  Human Rights Declaration (iGlobalPopulationChange 1).",
     "  Human Rights Declaration (iGlobalPopulationChange 1).\n"
     "* Round-7 review, applied 2026-11-14 (coordinator's decisions): the Ammonia Synthesis Plant no longer provides\n"
     "  Fertilizers (the re-homed Fertilizer Plant does; the ammonia plant keeps gold and military production); the\n"
     "  IRRI gives +1 health in every city instead of +1 citizen (the live C4 Rice Project already gives the citizen);\n"
     "  Holkham Hall gains +3 food and +1 health; the Ifugao Rice Terraces' size-3 gate is the one-time\n"
     "  ConstructCondition (population above 2 while it is built) instead of the continuous iPrereqPopulation."),
])
