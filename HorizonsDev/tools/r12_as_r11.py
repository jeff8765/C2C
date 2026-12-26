# -*- coding: utf-8 -*-
"""Round 12 (r12-tools, 2026-12-01): give round 11's tools round 12's facts, in THIS process only.

    import r12_as_r11            (before importing validate_r11 / names_r11 - they read hz_r11 at import and call time)

hz_r11 is the round-11 knowledge module of tools/validate_r11.py and tools/names_r11.py. Round 12 is judged with the
same machinery against the game AS INSTALLED TODAY (rounds 1-11: tools/hz_refs_r11_installed.json,
content/r11/names_existing_r11.tsv); only these facts change (nothing on disk is changed):
  * the batch registry  -> content/r12/BATCHES_R12.tsv (tools/hz_r12.py; the "group" of a row is its kind);
  * the cut-off         -> column 26 (DECISIONS_R12 6: nothing of round 12 at column 26 or earlier);
  * the technologies    -> the round-12 plan: content/r12/weave/out's module tech file when the weave has emitted
                           (only the Types the installed game lacks), with columns from content/r12/plan/techs.tsv
                           (col = the column the weave puts it in, cost_col); the plan alone while the weave is not out;
  * the plan is final   (DECISIONS_R12 11: the content plan is accepted; numbers in its tables are binding).
"""
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r11   # noqa: E402
import hz_r12   # noqa: E402

PLAN12 = os.path.join(hz_r12.R12_DIR, 'plan', 'techs.tsv')
WEAVE12 = os.path.join(hz_r12.R12_DIR, 'weave', 'out')


def load_registry():
    """(active, dropped) in hz_r11's form, from content/r12/BATCHES_R12.tsv."""
    active, dropped = collections.OrderedDict(), set()
    for r in hz_r12.ROWS:
        if r['code'] in hz_r12.DROPPED:
            dropped.add(r['code'])
            continue
        active[r['code']] = {'group': r['kind'], 'title': r['note'], 'status': r['status'], 'note': r['note'],
                             'act': r['act']}
    return active, dropped


TECH_PLAN12 = os.path.join(hz_r12.R12_DIR, 'TECH_PLAN_R12.tsv')     # the weave's plan (r12-kt), round 11's columns
TYPES12 = os.path.join(hz_r12.R12_DIR, 'plan', 'tech_types_KT.tsv')
_TYPES_LIVE = []


def installed_tech_types():
    """TECH_ Types of the ARCHIVED round-11 module tech file (tools/tech_units/r11 - what the game holds without Act I),
    else of the installed module tech file"""
    if not _TYPES_LIVE:
        out = set()
        for p in (os.path.join(HERE, 'tech_units', 'r11', 'Horizons_TX_CIV4TechInfos.xml'),
                  os.path.join(hz_r11.MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')):
            if os.path.isfile(p):
                s = re.sub(r'<!--.*?-->', '', open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
                out = set(re.findall(r'<Type>\s*(TECH_[A-Z0-9_]+)\s*</Type>', s))
                break
        _TYPES_LIVE.append(out)
    return _TYPES_LIVE[0]


def load_tech_plan():
    """(techs, source) in hz_r11's form: Type -> {thread, name, era, x, y, cost_col, cost, state} of every round-12
    technology: the rows with round 12 of content/r12/TECH_PLAN_R12.tsv (the weave's plan: x_new = the column after
    the weave) when it exists, else content/r12/plan/techs.tsv (col; thread = its side Earth / Sol)."""
    out = collections.OrderedDict()
    for r in hz_r11.read_tsv(TECH_PLAN12) or []:
        t = (r.get('type') or '').strip()
        if t.startswith('TECH_') and (r.get('round') or '').strip() == '12':
            out[t] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                      'x': hz_r11._int(r.get('x_new') or r.get('x')), 'y': hz_r11._int(r.get('y')),
                      'cost_col': hz_r11._int(r.get('cost_col')), 'cost': hz_r11._int(r.get('cost')), 'state': 'final'}
    # DECISIONS_R12 15: content/r12/plan/tech_types_KT.tsv is the binding Type / column / era list, and the weave's
    # module tech file defines them - a Type in either that the plan rows lack is known too (its column from the list)
    for r in hz_r11.read_tsv(TYPES12) or []:
        t = (r.get('type') or '').strip()
        if t.startswith('TECH_') and t not in out:
            out[t] = {'thread': 'KT', 'name': r.get('name', ''), 'era': r.get('era', ''), 'x': hz_r11._int(r.get('column')),
                      'y': hz_r11._int(r.get('row')), 'cost_col': None, 'cost': None, 'state': 'final'}
    for t in sorted(weave_types()):
        if t not in out and t.startswith('TECH_HZ_') and t not in installed_tech_types():
            out[t] = {'thread': 'KT', 'name': t, 'era': '', 'x': None, 'y': None, 'cost_col': None, 'cost': None,
                      'state': 'final'}
    if out:
        return out, 'plan'
    for r in hz_r11.read_tsv(PLAN12) or []:
        t = (r.get('type') or '').strip()
        if not t.startswith('TECH_'):
            continue
        out[t] = {'thread': r.get('side', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                  'x': hz_r11._int(r.get('col')), 'y': None, 'cost_col': hz_r11._int(r.get('cost_col')), 'cost': None,
                  'state': 'final'}
    return out, ('plan' if out else 'none')


def weave_types():
    """The TECH_ Types of the round-12 weave's module tech file (content/r12/weave/out), or an empty set."""
    out = set()
    if os.path.isdir(WEAVE12):
        for f in os.listdir(WEAVE12):
            if 'techinfos' in f.lower() and f.lower().endswith('.xml'):
                s = open(os.path.join(WEAVE12, f), encoding='utf-8', errors='replace').read()
                out |= set(re.findall(r'<Type>\s*(TECH_[A-Z0-9_]+)\s*</Type>', re.sub(r'<!--.*?-->', '', s, flags=re.S)))
    return out


_R11_COST_ROWS = hz_r11.cost_rows()        # round 11's placed technologies, read BEFORE hz_r11 is given round 12's plan


def r12_inserted_x():
    """live x of every column round 12's weave inserted (content/r12/weave/columns.tsv)"""
    return set(hz_r11._int(r.get('x_new')) for r in hz_r11.read_tsv(os.path.join(hz_r12.R12_DIR, 'weave', 'columns.tsv')) or [])


def cost_rows():
    """[(Type, cost_col, pos, name, era, x)] of round 11's placed technologies (installed now; the frozen cost table
    content/r7/cost_columns.tsv has no rows for them) AND round 12's (pos = cost_col + 0.5 in a column the round-12 weave
    inserted, as rounds 7-11)."""
    out = list(_R11_COST_ROWS)
    have = set(r[0] for r in out)
    ins = r12_inserted_x()
    for t, p in load_tech_plan()[0].items():
        if t not in have and p.get('cost_col') is not None:
            cc = p['cost_col']
            out.append((t, cc, cc + 0.5 if p.get('x') in ins else float(cc), p['name'], p['era'], p.get('x')))
    return out


hz_r11.CUTOFF = hz_r12.CUTOFF_COLUMN
hz_r11.BATCHES_TSV = hz_r12.REGISTRY
hz_r11.load_registry = load_registry
hz_r11.r11_batches = lambda: list(load_registry()[0])
hz_r11.load_tech_plan = load_tech_plan
hz_r11.plan_is_final = lambda: True
hz_r11.draft_rows = lambda: {}
hz_r11.cost_rows = cost_rows
hz_r11.ROUND = 12
# the frozen cost view of the validators (hz_r7.cost_columns_view) completed with rounds 11 and 12 (hz_r11's own
# patch_cost_view, which now reads cost_rows above; idempotent per process)
import hz_r7    # noqa: E402
hz_r11.patch_cost_view(hz_r7)
