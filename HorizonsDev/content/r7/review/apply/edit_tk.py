# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editlib import apply, ST
apply(ST + r'\TK\_work\gen_tk.py', [
    ("  eff=[('YieldModifiers', yields(0, 15)), ('iHappiness', -1)],\n  props=[], flav=[('PRODUCTION', 6)],\n"
     "  summary='+15 percent production, -1 happiness; needs a Factory',",
     "  eff=[('YieldModifiers', yields(0, 5)), ('iHappiness', -1)],\n  props=[], flav=[('PRODUCTION', 6)],\n"
     "  summary='+5 percent production, -1 happiness; needs a Factory',"),
    ("  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(5))],\n  props=[], flav=[('GOLD', 5)],\n"
     "  summary='+3 gold, +5 percent gold; needs a Telegraph Station or Telephone Network',",
     "  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(1))],\n  props=[], flav=[('GOLD', 5)],\n"
     "  summary='+3 gold, +1 percent gold; needs a Telegraph Station or Telephone Network',"),
    ("  eff=[('YieldModifiers', yields(0, 5)), ('CommerceModifiers', commerce(0, 5))],\n"
     "  props=[], flav=[('SCIENCE', 4), ('PRODUCTION', 3)],\n"
     "  summary='+5 percent production, +5 percent research; needs a Broadcast Tower or a later tower',",
     "  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 2)), ('CommerceModifiers', commerce(0, 1))],\n"
     "  props=[], flav=[('SCIENCE', 4), ('PRODUCTION', 3)],\n"
     "  summary='+5 percent production, +2 research, +1 percent research; needs a Broadcast Tower or a later tower',"),
])
apply(ST + r'\TK\notes_TK.md', [
    ("| Factory Time Clock | ordinary | Standard Time | 800 | +15 percent production, -1 happiness | Factory |",
     "| Factory Time Clock | ordinary | Standard Time | 800 | +5 percent production, -1 happiness (review R7: was +15) | Factory |"),
    ("| Time Service Office | ordinary | Standard Time | 800 | +3 gold, +5 percent gold |",
     "| Time Service Office | ordinary | Standard Time | 800 | +3 gold, +1 percent gold (review R7: was +5 percent) |"),
    ("| Radio Time Signal Station | ordinary | Atomic Timekeeping | 1280 | +5 percent production, +5 percent research |",
     "| Radio Time Signal Station | ordinary | Atomic Timekeeping | 1280 | +5 percent production, +2 research, +1 percent research (review R7: was +5 percent research) |"),
    ("Factory Time Clock (+15 percent production for -1 happiness) is a deliberate trade-off.",
     "Factory Time Clock (+5 percent production for -1 happiness since the round-7 review, was +15) is a deliberate trade-off."),
])
