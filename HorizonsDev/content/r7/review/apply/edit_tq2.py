# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TQ\notes_TQ.md', [
    ("+2 sea XP, +2 gold per Sail Loft and Ropewalk, +1 per Canoe House,",
     "+2 sea XP, +1 gold per Sail Loft and Ropewalk (review R7: was +2), +1 per Canoe House,"),
])
