# -*- coding: utf-8 -*-
"""Batch UB: technology columns on ONE grid (read-only).

Round 11 inserts columns (from live 26 on), so a round-11 technology's `x_new` in content\\r11\\TECH_PLAN_R11.tsv
cannot be compared with a LIVE column.  newcol(tech) gives every technology's column on the round-11 grid:
content\\r11\\weave\\grid_after.tsv `x_new` (the architect's layout, every core / pack / new tech), else the plan's
`x_new`, else the live column (then marked in MISSING).  Columns 1-24 are the same on both grids (DECISIONS_R11 3).
"""
import csv, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, os.path.join(R11, 'units', '_work'))
import common as PL  # noqa: E402

LIVE = dict((t, r['col']) for t, r in PL.T.items() if r['live'])
PLAN11, PLANX = {}, {}
for r in csv.DictReader(io.open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t'):
    PLANX[r['type']] = int(r['x_new'])
    if (r.get('round') or '').strip() == '11':
        PLAN11[r['type']] = int(r['x_new'])
GRID = {}
_g = os.path.join(R11, 'weave', 'grid_after.tsv')
if os.path.exists(_g):
    for r in csv.DictReader(io.open(_g, encoding='utf-8-sig'), delimiter='\t'):
        GRID[r['type']] = int(r['x_new'])
MISSING = set()


def newcol(t):
    if t in GRID:
        return GRID[t]
    if t in PLANX:
        return PLANX[t]
    MISSING.add(t)
    return LIVE[t]


def ucol_new(unit_type):
    """a LIVE unit's column on the round-11 grid (highest of its techs)."""
    r = PL.U[unit_type]
    tl = [x for x in [r.get('PrereqTech')] + PL.L(r, 'TechTypes') if x and x != 'NONE']
    return max(newcol(x) for x in tl) if tl else None
