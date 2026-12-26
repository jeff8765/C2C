# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TR\_work\tr_table.py', [
    ("    fx=dict(cmod=(0, 0, 10, 0)),\n    one_line='+10 percent culture',",
     "    fx=dict(cmod=(0, 0, 2, 0), commerce=(0, 0, 3, 0)),\n    one_line='+3 culture, +2 percent culture',"),
    ("    fx=dict(cmod=(10, 0, 0, 0), commerce=(1, 0, 0, 0)),\n    one_line='+10 percent gold, +1 gold',",
     "    fx=dict(cmod=(2, 0, 0, 0), commerce=(3, 0, 0, 0)),\n    one_line='+2 percent gold, +3 gold',"),
])
