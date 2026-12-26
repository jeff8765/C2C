# -*- coding: ascii -*-
"""Engine rebuilt21: performance round (owner 2026-12-14: "Let's do the engine round!" after the turn-growth survey,
memory note turn-growth-survey-2026-12-14).

Built on the rebuilt20 source (C:/Users/jeffr/HorizonsStore/engine/c2cbuild20d, DLL sha1 303ae22ad4e0, the engine in
use); tree C:/Users/jeffr/HorizonsStore/engine/c2cbuild21.  No save-format change, no new data member of a saved
class, no new virtual function.  Every item can be switched off in a running game through the cached global define
HZ_PERF21_OFF (item A0; bit per item, 0 = all on; no XML entry needed).  Paper: engine/NOTES_REBUILT21.md.
The items live in engine/perf21/items_<letter>.py (one file per author, with notes_<letter>.md beside it); this
script only strings them together.  Shared machinery: engine/r21patch.py.

    python apply_patches21.py --src=<tree>\\Sources [--check] [--only=A0,A1,..] [--skip=..] [--list]
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'perf21'))
import r21patch  # noqa: E402

# which item files go in (set when the drafts are reviewed); each has ITEMS
PARTS = ['items_A', 'items_B', 'items_C', 'items_D', 'items_E']
# items of those files that are NOT applied (reviewed and left out; reason in NOTES_REBUILT21.md)
LEFT_OUT = []

ITEMS = []
for part in PARTS:
    mod = __import__(part)
    for it in mod.ITEMS:
        if it[0] not in LEFT_OUT:
            ITEMS.append(it)

if __name__ == '__main__':
    sys.exit(r21patch.apply_items(ITEMS, sys.argv, 'apply_patches21.py'))
