# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TW\_work\gen_tw.py', [
    ("                                              ('BUILDING_HZ_BLOCK_PRINTING_HOUSE', (0, 0, 2)),\n"
     "                                              ('BUILDING_HZ_TYPING_POOL', (2,)),",
     "                                              ('BUILDING_HZ_BLOCK_PRINTING_HOUSE', (0, 0, 1)),\n"
     "                                              ('BUILDING_HZ_TYPING_POOL', (1,)),"),
])
