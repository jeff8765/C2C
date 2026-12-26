# -*- coding: utf-8 -*-
"""weave_src_r12.py - GENERATION R14 (content\\r14\\weave): the module `techweave.py build` imports for "the current
round". Round 12's KT rows are no longer here: they are FROZEN in r12_frozen\\TECH_PLAN_R12.tsv. The current round's
rows are round 14's 112 technologies and seven era-end columns, read from r14_rows.py (a byte copy of
content\\r14\\plan\\_work\\r14_rows.py, the source of content\\r14\\plan\\techs_r14.tsv).

N(type, x, row, or_, and_=(), to=(), ...): as round 12's (weave_src_r12.py of content\\r12\\weave); x may also be a
string '<after old column>+<k>' = the k-th inserted column of that gap (a new round-14 column).
"""
import os as _os
import sys as _sys

COLUMNS = []
PRUNE_IMPLIED_ANDS = True
NEW = []


def N(type_, x, row, or_, and_=(), to=(), name=None, era=None, note='', thread='KT', dev=None, leaf=False):
    NEW.append({'type': type_, 'slot': (x if isinstance(x, str) else int(x)), 'y': row,
                'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import r14_rows as _r14     # noqa: E402
_r14.add(N, COLUMNS)

import r15_rows as _r15     # noqa: E402  (round 15 dry run, work copy only)
_r15.add(N, COLUMNS)
