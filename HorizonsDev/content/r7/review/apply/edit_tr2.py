# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TR\notes_TR.md', [
    ("| Ultramarine Grinder | lapis | Oil Painting (51) | 410 | +10 percent culture |",
     "| Ultramarine Grinder | lapis | Oil Painting (51) | 410 | +3 culture, +2 percent culture (review R7: was +10 percent) |"),
    ("| Opal Cutters | opals | Currency (33) | 216 | +10 percent gold, +1 gold |",
     "| Opal Cutters | opals | Currency (33) | 216 | +2 percent gold, +3 gold (review R7: was +10 percent, +1 gold) |"),
])
