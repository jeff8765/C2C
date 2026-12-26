# -*- coding: ascii -*-
"""Batch IB helper (read-only): technology columns on the NEW grid (content\\r11\\weave\\grid_after.tsv, live
technologies) plus the round-11 plan (content\\r11\\TECH_PLAN_R11.tsv x_new) and the draft (no column)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')


def tsv(path):
    rows = open(path, encoding='utf-8').read().splitlines()
    head = rows[0].split('\t')
    return [dict(zip(head, r.split('\t'))) for r in rows[1:] if r.strip()]


def columns():
    """Type -> column on the new grid: live technologies (grid_after x_new) and every technology of the plan."""
    out = {}
    for r in tsv(GRID):
        try:
            out[r['type']] = int(r['x_new'])
        except ValueError:
            pass
    for r in tsv(PLAN):
        try:
            out[r['type']] = int(r['x_new'])
        except ValueError:
            pass
    return out


def plan_rows():
    """Type -> plan row (every row of TECH_PLAN_R11.tsv; round 11 and the earlier rounds' techs it re-places)"""
    return dict((r['type'], r) for r in tsv(PLAN))


def draft_rows():
    return dict((r['type'], r) for r in tsv(DRAFT))


def plan_is_final():
    return os.path.isfile(FINAL)
