# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TW\notes_TW.md', [
    ("Gives +1 research +1 culture per Bindery, +2 culture per Block Printing House,\n"
     "  +2 gold per Typing Pool and +1 culture per live Printer's Workshop,",
     "Gives +1 research +1 culture per Bindery, +1 culture per Block Printing House,\n"
     "  +1 gold per Typing Pool (review R7: those two were +2) and +1 culture per live Printer's Workshop,"),
])
