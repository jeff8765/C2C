# -*- coding: utf-8 -*-
"""Round 15 "The Long Voyages" (r14-tools as round 15's tools agent, 2026-12-06): the round's facts in one place for
the author tools in this folder (names_r15.py, validate_r15.py, cost_r15.py). Copies and wrappers only: nothing under
HZ\\tools or content\\r14 is changed; nothing is written outside content\\r15.

    python -B content\\r15\\tools\\hz_r15.py        registry, plan rows, staged folders, reference files

Read at RUN time:
  content\\r15\\BATCHES_R15.tsv      the registry: code, group (python / thread / xml / xml generated / events /
                                    pictures), title, status. ZZ = the tools' probe, valid only under staging\\_probe.
  content\\r15\\plan\\techs_r15.tsv   the nine planned technologies (type, name, era, x_new = LIVE column, cost_col)
  content\\r15\\plan\\items_r15.tsv   buildings, wonders, the project, the 48 markers (batch, type, name, kind, tech)
  content\\r15\\plan\\events_r15.tsv  the 54 story triggers (batch, trigger, name, python_rule)
  content\\r15\\plan\\ships_r15.tsv   the twelve stars (key, star, kind worldship / seedship, ...)
Written by the builders here: hz_refs_r15.json (build_refs_r15.py), names_existing_r15.tsv (build_names_r15.py),
claims_r15.tsv (names_r15.py --mine).
"""
import collections
import csv
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R15))
MOD = os.path.dirname(HZ)
TOOLS = os.path.join(HZ, 'tools')
STAGING15 = os.environ.get('HZ_R15_STAGING') or os.path.join(R15, 'staging')
PROBE_DIR = os.path.join(STAGING15, '_probe')
STAGING_OLD = os.path.join(HZ, 'staging')          # rounds 1-13 (+ round 14's Stage B mirror): all installed
REGISTRY = os.path.join(R15, 'BATCHES_R15.tsv')
PLAN_DIR = os.path.join(R15, 'plan')
TECH_PLAN = os.environ.get('HZ_R15_TECH_PLAN') or os.path.join(PLAN_DIR, 'techs_r15.tsv')     # env: proofs only
ITEMS = os.path.join(PLAN_DIR, 'items_r15.tsv')
EVENTS = os.path.join(PLAN_DIR, 'events_r15.tsv')
SHIPS = os.path.join(PLAN_DIR, 'ships_r15.tsv')
REFS = os.path.join(HERE, 'hz_refs_r15.json')
NAMES = os.path.join(HERE, 'names_existing_r15.tsv')
CLAIMS = os.path.join(HERE, 'claims_r15.tsv')
INTERFACE = os.path.join(R15, 'INTERFACE_CHANGES_R15.md')

FIRST_COLUMN = 171              # DECISIONS_R15 4: nothing of round 15 before LIVE column 171 (generation r14)
CUTOFF = FIRST_COLUMN - 1       # hz_r11 form: an error at column CUTOFF or earlier
PROBE_CODE = 'ZZ'
FALLBACK = (('LV', 'python'), ('LO', 'python'), ('LT', 'thread'), ('LH', 'xml'), ('LW', 'xml'), ('LK', 'xml generated'),
            ('LS', 'events'), ('LP', 'events'), ('LI', 'pictures'))
# what a batch may stage, by its registry group (validate_r15 R15-KIND). GameText is always allowed.
KINDS = {
    'python': ('EventTriggerInfo', 'EventInfo'),             # LV: the one pulse trigger; LO: none in practice
    'thread': (),                                            # LT: techs_LT.tsv + GameText; the TechInfo is the weave's
    'xml': ('BuildingInfo', 'ProjectInfo'),                  # LH buildings / NW; LW wonders + the team project
    'xml generated': ('BuildingInfo', 'BuildingArtInfo'),    # LK: 48 markers + their OWN 8 button art defines (DT form)
    'events': ('EventTriggerInfo', 'EventInfo'),
    'pictures': (),
    'probe': ('BuildingInfo', 'ProjectInfo', 'EventTriggerInfo', 'EventInfo', 'BuildingArtInfo'),
}
PYTHON_GROUPS = ('python',)     # only these stage Python files (outside _ folders)
PROJECT_CODES = ('LW', PROBE_CODE)
HOOKS = ('hzVoyagesStory', 'hzVoyagesPulse')     # PYTHON_SPEC_R15 1 + 8: the two wrappers of the voyages block
MARKER_RE = re.compile(r'^BUILDING_HZ_LV_([A-Z0-9_]+)_S([1-4])$')
STAGE_NAMES = ('Landfall', 'Foothold', 'Settlement', 'Daughter World')


def read_tsv(path):
    if not os.path.isfile(path):
        return None
    try:
        with io.open(path, encoding='utf-8-sig', newline='') as f:
            return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                    for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]
    except (OSError, UnicodeDecodeError, csv.Error):
        return None             # a table being rewritten right now: treated as absent for this run


def _int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def _first(r, *keys):
    for k in keys:
        v = (r.get(k) or '').strip()
        if v:
            return v
    return ''


def load_registry():
    """(active, dropped) in hz_r11's form: active = OrderedDict code -> {group, title, status, note}."""
    active, dropped = collections.OrderedDict(), set()
    rows = read_tsv(REGISTRY)
    if rows is None:
        rows = [{'code': c, 'group': g, 'title': g, 'status': 'planned'} for c, g in FALLBACK]
    for r in rows:
        c = _first(r, 'code', 'batch').upper()
        if not re.match(r'^[A-Z]{2}$', c) or c == PROBE_CODE:
            continue
        st = _first(r, 'status').lower()
        if st.startswith('dropped'):
            dropped.add(c)
            continue
        active[c] = {'group': _first(r, 'group').lower() or 'xml', 'title': _first(r, 'title'), 'status': st,
                     'note': _first(r, 'holds')}
    active[PROBE_CODE] = {'group': 'probe', 'title': 'tools probe (staging\\_probe only)', 'status': 'tools', 'note': ''}
    return active, dropped


def codes():
    return [c for c in load_registry()[0] if c != PROBE_CODE]


def group_of(code):
    return load_registry()[0].get(code, {}).get('group', '')


def load_tech_plan():
    """(techs, source) in hz_r11's form: Type -> {thread, name, era, x (LIVE column), y, cost_col, cost, state}."""
    out = collections.OrderedDict()
    for r in read_tsv(TECH_PLAN) or []:
        t = _first(r, 'type', 'tech')
        if not t.startswith('TECH_') or _first(r, 'status').lower().startswith('dropped'):
            continue
        out[t] = {'thread': _first(r, 'thread', 'batch'), 'name': _first(r, 'name'), 'era': _first(r, 'era'),
                  'x': _int(_first(r, 'col_live', 'x_new', 'col', 'tech_col')), 'y': _int(_first(r, 'y')),
                  'cost_col': _int(_first(r, 'cost_col')), 'cost': _int(_first(r, 'cost')), 'state': 'final'}
    return out, ('plan' if out else 'none')


def ships():
    """[{key, star, kind, ...}] of plan\\ships_r15.tsv in file order (12 rows)"""
    return [r for r in read_tsv(SHIPS) or [] if r.get('key')]


def plan_types():
    """OrderedDict Type -> (owner batch, kind, name, tech) of every Type the plan names: items, triggers, techs, and
    the pulse trigger of PYTHON_SPEC_R15 1. These are the round's FIXED Types (shared across batches by design)."""
    out = collections.OrderedDict()
    for t, p in load_tech_plan()[0].items():
        out[t] = ('LT', 'technology', p['name'], '')
    for r in read_tsv(ITEMS) or []:
        t = _first(r, 'type')
        if t:
            out[t] = (_first(r, 'batch').upper(), _first(r, 'kind'), _first(r, 'name'), _first(r, 'tech'))
    for r in read_tsv(EVENTS) or []:
        t = _first(r, 'trigger')
        if t:
            out[t] = (_first(r, 'batch').upper(), 'event', _first(r, 'name'), _first(r, 'python_rule'))
    out.setdefault('EVENTTRIGGER_HZ_LV_PULSE', ('LV', 'pulse trigger', '', 'hzVoyagesPulse'))
    return out


def plan_rows():
    """[(code, kind, Type, name, tech)] of the plan's named items (names_r15 prints them as PLANNED lines)"""
    return [(b, k, t, n, x) for t, (b, k, n, x) in plan_types().items() if n]


def hooks():
    """the Python functions a round-15 trigger may name: HOOKS + every 'def hz...' of LV's staged block text"""
    out = set(HOOKS)
    for p in (os.path.join(STAGING15, 'LV', '_work', 'blocks_LV.md'),):
        if os.path.isfile(p):
            out |= set(re.findall(r'^\s*def\s+(hz\w+)\s*\(', io.open(p, encoding='utf-8', errors='replace').read(), re.M))
    return out


def batch_dir(code):
    """the staged folder of a round-15 batch (ZZ: staging\\_probe\\ZZ)"""
    if code == PROBE_CODE:
        return os.path.join(PROBE_DIR, PROBE_CODE)
    return os.path.join(STAGING15, code)


def status():
    act, dropped = load_registry()
    print('registry %s (%s)' % (REGISTRY, 'present' if os.path.isfile(REGISTRY) else 'MISSING - fallback list'))
    for c, v in act.items():
        print('  %-3s %-14s %-9s %s%s' % (c, v['group'], v['status'], v['title'],
                                         '   [staged]' if os.path.isdir(batch_dir(c)) else ''))
    if dropped:
        print('  dropped: %s' % ' '.join(sorted(dropped)))
    techs, src = load_tech_plan()
    print('planned technologies: %d (%s), columns %s' % (len(techs), os.path.basename(TECH_PLAN),
                                                         ' '.join(str(p['x']) for p in techs.values())))
    pt = plan_types()
    print('plan Types: %d (%s)' % (len(pt), ', '.join('%s %d' % kv for kv in sorted(
        collections.Counter(v[0] for v in pt.values()).items()))))
    print('stars: %d' % len(ships()))
    for p in (REFS, NAMES, CLAIMS):
        print('%s: %s' % (os.path.basename(p), 'present' if os.path.isfile(p) else 'MISSING'))
    print('cut-off: nothing before live column %d (DECISIONS_R15 4)' % FIRST_COLUMN)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    status()
