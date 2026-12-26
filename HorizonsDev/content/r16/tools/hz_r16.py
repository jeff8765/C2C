# -*- coding: utf-8 -*-
"""Round 16 "Sunward" (r16-census as round 16's tools agent, 2026-12-07): the round's facts in one place for the
author tools in this folder (names_r16.py, validate_r16.py, cost_r16.py). Copies of round 15's tools with round 16's
facts: nothing under HZ\\tools or an older round's folder is changed; nothing is written outside content\\r16.

    python -B content\\r16\\tools\\hz_r16.py        registry, plan rows, staged folders, reference files

Read at RUN time:
  content\\r16\\BATCHES_R16.tsv      the registry: code, group (python / xml generated / xml + art / xml / events /
                                    pictures), title, status. ZZ = the tools' probe, valid only under staging\\_probe.
  content\\r16\\plan\\items_r16.tsv   unit, builds, placeholders, features, merge entries, page, markers, keystone, the
                                    two cost entries (batch, type, name, kind, tech, tech_col)
  content\\r16\\plan\\events_r16.tsv  the 18 story triggers (batch, trigger, name, python_rule)
  content\\r16\\plan\\techs_r16.tsv   the five LIVE technologies the round leans on: NO new technology (CONTENT_PLAN_R16 I)
Written by the builders here: hz_refs_r16.json (build_refs_r16.py), names_existing_r16.tsv (build_names_r16.py),
claims_r16.tsv (names_r16.py --mine).
"""
import collections
import csv
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R16 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R16))
MOD = os.path.dirname(HZ)
TOOLS = os.path.join(HZ, 'tools')
STAGING16 = os.environ.get('HZ_R16_STAGING') or os.path.join(R16, 'staging')
PROBE_DIR = os.path.join(STAGING16, '_probe')
STAGING_OLD = os.path.join(HZ, 'staging')          # rounds 1-15 (Stage B mirrors): all installed
REGISTRY = os.path.join(R16, 'BATCHES_R16.tsv')
PLAN_DIR = os.path.join(R16, 'plan')
TECH_PLAN = os.environ.get('HZ_R16_TECH_PLAN') or os.path.join(PLAN_DIR, 'techs_r16.tsv')     # env: proofs only
ITEMS = os.path.join(PLAN_DIR, 'items_r16.tsv')
EVENTS = os.path.join(PLAN_DIR, 'events_r16.tsv')
REFS = os.path.join(HERE, 'hz_refs_r16.json')
NAMES = os.path.join(HERE, 'names_existing_r16.tsv')
CLAIMS = os.path.join(HERE, 'claims_r16.tsv')
INTERFACE = os.path.join(R16, 'INTERFACE_CHANGES_R16.md')

FIRST_COLUMN = 171              # round 16 hangs on Mercury Disassembly (171) and Swarm Orchestration (177): nothing earlier
CUTOFF = FIRST_COLUMN - 1       # hz_r11 form: an error at column CUTOFF or earlier
PROBE_CODE = 'ZZ'
PREFIX = '_HZ_SW_'              # every new round-16 Type carries it (BUILDING_HZ_SW_..., FEATURE_HZ_SW_..., ...)
FALLBACK = (('SW', 'python'), ('SU', 'python'), ('ST', 'xml generated'), ('MF', 'xml + art'), ('DY', 'xml'),
            ('SF', 'events'), ('SP', 'pictures'))
# what a batch may stage, by its registry group (validate_r16 R16-KIND). GameText is always allowed.
KINDS = {
    'python': ('EventTriggerInfo', 'EventInfo'),             # SW: the one pulse trigger + event; SU: none
    'xml generated': ('BuildingInfo', 'BuildingArtInfo'),    # ST: 33 markers + their OWN button art defines (LK form)
    'xml + art': ('UnitInfo', 'BuildInfo', 'ImprovementInfo', 'FeatureInfo', 'FeatureArtInfo', 'ImprovementArtInfo',
                  'NewConceptInfo', 'HintInfo', 'InterfaceArtInfo', 'UnitArtInfo'),   # MF (KS form: FeatureChange builds etc.)
    'xml': ('BuildingInfo', 'BuildingArtInfo', 'TechInfo'),  # DY: the Keystone + its define + the two cost entries
    'events': ('EventTriggerInfo', 'EventInfo'),
    'pictures': (),
    'probe': ('BuildingInfo', 'ProjectInfo', 'EventTriggerInfo', 'EventInfo', 'BuildingArtInfo', 'UnitInfo',
              'BuildInfo', 'ImprovementInfo', 'FeatureInfo', 'TechInfo'),
}
# T2 (FIXLIST_R16 2026-12-07, decision 12.2): kinds a group may stage only a few times - MF one unit art define (the
# Collector Cohort's own button; its model stays the Swarm Rigger's)
MAX_KIND = {'xml + art': {'UnitArtInfo': 1}}
PYTHON_GROUPS = ('python',)     # only these stage Python files (outside _ folders)
PROJECT_CODES = (PROBE_CODE,)   # round 16 has no project
HOOKS = ('hzSunwardStory', 'hzSunwardPulse')     # PYTHON_SPEC_R16: the two wrappers of the sunward block
PULSE = 'EVENTTRIGGER_HZ_SW_PULSE'
# the live entries round 16 restates on purpose (sparse merge entries), by batch: Type -> (kind, tags allowed)
OVERRIDES = {
    'DY': {'TECH_KARDASHEV_ASCENSION': ('TechInfo', ('Type', 'iCost')),
           'BUILDING_DYSON_SWARM_COORDINATOR': ('BuildingInfo', ('Type', 'iCost'))},
    'MF': {'UNIT_HZ_SWARM_RIGGER': ('UnitInfo', None), 'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM': ('UnitInfo', None),
           'UNIT_HZ_BELT_PROSPECTOR': ('UnitInfo', None)},     # None: tags judged against rehome_model (section C)
}
# ST's markers and effect buildings (and DY's Keystone): never built, no technology, Python gives them
MARKER_RE = re.compile(r'^BUILDING_HZ_SW_(?:ZZ_)?(FIRST_FIELD|STAGE_[1-5]|BEAM_[RIM]_B\d+|RECTENNA_B\d+|FEED_LEDGER|FEEDSTOCK|'
                       r'KEYSTONE)$')
MARKER_CODES = ('ST', 'DY')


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
    """(techs, source) in hz_r11's form. Round 16 plans NO new technology: always empty (the five rows of
    techs_r16.tsv are live technologies, judged from the refs like any other). HZ_R16_TECH_PLAN (proofs only) may name
    a table of planned technologies in round 15's form."""
    out = collections.OrderedDict()
    if not os.environ.get('HZ_R16_TECH_PLAN'):
        return out, 'none (round 16 plans no technology)'
    for r in read_tsv(TECH_PLAN) or []:
        t = _first(r, 'type', 'tech')
        if not t.startswith('TECH_') or _first(r, 'status').lower().startswith('dropped'):
            continue
        out[t] = {'thread': _first(r, 'thread', 'batch'), 'name': _first(r, 'name'), 'era': _first(r, 'era'),
                  'x': _int(_first(r, 'col_live', 'x_new', 'col', 'tech_col')), 'y': _int(_first(r, 'y')),
                  'cost_col': _int(_first(r, 'cost_col')), 'cost': _int(_first(r, 'cost')), 'state': 'final'}
    return out, 'plan'


def live_techs():
    """the five live technologies of techs_r16.tsv: Type -> live column"""
    return dict((_first(r, 'type'), _int(_first(r, 'col_live'))) for r in read_tsv(os.path.join(PLAN_DIR, 'techs_r16.tsv'))
                or [] if _first(r, 'type'))


def plan_types():
    """OrderedDict Type -> (owner batch, kind, name, tech) of every Type the plan names: items, triggers, and the pulse
    trigger of PYTHON_SPEC_R16. These are the round's FIXED Types (shared across batches by design)."""
    out = collections.OrderedDict()
    for t, p in load_tech_plan()[0].items():
        out[t] = ('ZZ', 'technology', p['name'], '')
    for r in read_tsv(ITEMS) or []:
        t = _first(r, 'type')
        if t:
            out[t] = (_first(r, 'batch').upper(), _first(r, 'kind'), _first(r, 'name'), _first(r, 'tech'))
    for r in read_tsv(EVENTS) or []:
        t = _first(r, 'trigger')
        if t:
            out[t] = (_first(r, 'batch').upper(), 'event', _first(r, 'name'), _first(r, 'python_rule'))
    out.setdefault(PULSE, ('SW', 'pulse trigger', '', 'hzSunwardPulse'))
    return out


def is_override(t):
    """(batch, kind, tags) when Type t is a live entry the plan restates on purpose, else None"""
    for b, d in OVERRIDES.items():
        if t in d:
            return (b,) + d[t]
    return None


def plan_rows():
    """[(code, kind, Type, name, tech)] of the plan's named NEW items (names_r16 prints them as PLANNED lines); the
    live entries restated by merge entries are no names of round 16"""
    return [(b, k, t, n, x) for t, (b, k, n, x) in plan_types().items()
            if n and not n.startswith('(live') and not is_override(t)]


def hooks():
    """the Python functions a round-16 trigger may name: HOOKS + every 'def hz...' of SW's staged block text"""
    out = set(HOOKS)
    for p in (os.path.join(STAGING16, 'SW', '_work', 'blocks_SW.md'),):
        if os.path.isfile(p):
            out |= set(re.findall(r'^\s*def\s+(hz\w+)\s*\(', io.open(p, encoding='utf-8', errors='replace').read(), re.M))
    return out


def batch_dir(code):
    """the staged folder of a round-16 batch (ZZ: staging\\_probe\\ZZ)"""
    if code == PROBE_CODE:
        return os.path.join(PROBE_DIR, PROBE_CODE)
    return os.path.join(STAGING16, code)


def status():
    act, dropped = load_registry()
    print('registry %s (%s)' % (REGISTRY, 'present' if os.path.isfile(REGISTRY) else 'MISSING - fallback list'))
    for c, v in act.items():
        print('  %-3s %-14s %-9s %s%s' % (c, v['group'], v['status'], v['title'],
                                         '   [staged]' if os.path.isdir(batch_dir(c)) else ''))
    if dropped:
        print('  dropped: %s' % ' '.join(sorted(dropped)))
    print('planned technologies: none (round 16); live technologies leaned on: %s' % ', '.join(
        '%s %s' % (t, c) for t, c in live_techs().items()))
    pt = plan_types()
    print('plan Types: %d (%s)' % (len(pt), ', '.join('%s %d' % kv for kv in sorted(
        collections.Counter(v[0] for v in pt.values()).items()))))
    print('live entries restated on purpose: %s' % ', '.join('%s %s' % (b, t) for b, d in OVERRIDES.items() for t in d))
    for p in (REFS, NAMES, CLAIMS):
        print('%s: %s' % (os.path.basename(p), 'present' if os.path.isfile(p) else 'MISSING'))
    print('cut-off: nothing before live column %d; new Types carry %s' % (FIRST_COLUMN, PREFIX))


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    status()
