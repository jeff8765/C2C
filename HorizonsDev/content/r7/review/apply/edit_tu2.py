# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TU\notes_TU.md', [
    ('with map size); gives +2 research to every Philosophical Society and +1 research (Subscription Library also +1\n'
     '  culture) to every Subscription Library,',
     'with map size); gives +1 research to every Philosophical Society (review R7: was +2) and +1 research (Subscription\n'
     '  Library also +1 culture) to every Subscription Library,'),
])
