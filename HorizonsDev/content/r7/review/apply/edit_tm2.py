# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TM\notes_TM.md', [
    ("* The population gate on the wonders is the live continuous `iPrereqPopulation` (3 Ancient, 7 later), as live\n"
     "  wonders of the same eras use it; none of them feeds people.",
     "* The population gate on the wonders is the live continuous `iPrereqPopulation` (3 Ancient, 7 later), as live\n"
     "  wonders of the same eras use it; none of them feeds people. Since the round-7 review the two that give health\n"
     "  (Mansuri Bimaristan, Groote Schuur Hospital) use the one-time `ConstructCondition` (population above 6 while\n"
     "  they are built) instead, so a shrinking city does not lose their health.\n"
     "* Round-7 review, applied 2026-11-14 (coordinator's decisions): disease per turn Lazar House -30 -> -15,\n"
     "  Vaccination Station -30 -> -20, Isolation Hospital -40 -> -25; the Diagnostic Imaging Center now needs the\n"
     "  MRI Lab (or its replacement, the Healthcare Megacomplex) in the city and gives +1 health (was +2, with any\n"
     "  hospital), so that it reads as the MRI Lab's extension, not its double; the Ether Dome gives +2 health."),
])
