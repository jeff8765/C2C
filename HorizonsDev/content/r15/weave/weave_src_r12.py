# -*- coding: utf-8 -*-
"""weave_src_r12.py - GENERATION R15: the module `techweave.py build` imports for "the current round". Round 14's
rows are FROZEN in r14_frozen\\TECH_PLAN_R14.tsv. The current round's rows are round 15's nine technologies (no new
column), read from r15_rows.py (the planner's rows, slot = the LIVE column of generation r14)."""
import os as _os
import sys as _sys

COLUMNS = []
PRUNE_IMPLIED_ANDS = True
NEW = []


def N(type_, x, row, or_, and_=(), to=(), name=None, era=None, note='', thread='LT', dev=None, leaf=False):
    NEW.append({'type': type_, 'slot': (x if isinstance(x, str) else int(x)), 'y': row,
                'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import r15_rows as _r15     # noqa: E402
_r15.add(N, COLUMNS)
