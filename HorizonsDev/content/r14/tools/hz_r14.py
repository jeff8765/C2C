# -*- coding: utf-8 -*-
"""Round 14 "Cavalcade" (r14-tools, 2026-12-05): the round's facts in one place for the author tools in this folder
(names_r14.py, validate_r14.py, cost_r14.py). Copies and wrappers only: nothing under HZ\\tools is changed.

    python content\\r14\\tools\\hz_r14.py        registry, plan techs, staged folders, reference files

Read at RUN time:
  content\\r14\\BATCHES_R14.tsv       the plan's registry (code + group/kind + status + title/note; "dropped" rows ignored).
                                     The codes of DECISIONS_R14 10 are always registered: infill ZI..ZN, wonders ZP..ZU,
                                     civics ZV..ZX. ZZ = the tools' probe code, valid only under staging\\_probe.
  content\\r14\\plan\\techs_r14.tsv    round-14 planned technologies (when it exists): a TECH_ "type" column, "name",
                                     "era", the column (first of x_new / col / column / x / tech_col) and "cost_col"
  content\\r14\\plan\\wonders_r14.tsv, civics_r14.tsv, infill_r14.tsv   the Part II-IV picks (names_r14.py prints them as
                                     PLANNED lines; placeholders F1..F6 / W1..W6 / V1..V3 = decision 10's codes)
  content\\r13\\BATCHES_R13.tsv       round 13's batches (staged in HZ\\staging, installed before round 14)
Written by the builders here (never HZ\\tools\\hz_refs*.json): hz_refs_r14.json (build_refs_r14.py),
names_existing_r14.tsv (build_names_r14.py); claims_r14.tsv (names_r14.py --mine).
"""
import collections
import csv
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
TOOLS = os.path.join(HZ, 'tools')
STAGING14 = os.environ.get('HZ_R14_STAGING') or os.path.join(R14, 'staging')
PROBE_DIR = os.path.join(STAGING14, '_probe')
STAGING13 = os.path.join(HZ, 'staging')
REGISTRY = os.path.join(R14, 'BATCHES_R14.tsv')
PLAN_DIR = os.path.join(R14, 'plan')
TECH_PLAN = os.environ.get('HZ_R14_TECH_PLAN') or os.path.join(PLAN_DIR, 'techs_r14.tsv')     # env: proofs only
REFS = os.path.join(HERE, 'hz_refs_r14.json')
NAMES = os.path.join(HERE, 'names_existing_r14.tsv')
CLAIMS = os.path.join(HERE, 'claims_r14.tsv')
R13_REGISTRY = os.path.join(HZ, 'content', 'r13', 'BATCHES_R13.tsv')

FIRST_COLUMN = 40               # DECISIONS_R14 7: nothing of round 14 before column 40
CUTOFF = FIRST_COLUMN - 1       # hz_r11 form: an error at column CUTOFF or earlier
MAX_RUNGS = 21                  # DECISIONS_R14 10: no civic category beyond 21 rungs
FIXED_CODES = collections.OrderedDict(
    [(c, 'infill') for c in ('ZI', 'ZJ', 'ZK', 'ZL', 'ZM', 'ZN')] +
    [(c, 'wonders') for c in ('ZP', 'ZQ', 'ZR', 'ZS', 'ZT', 'ZU')] +
    [(c, 'civics') for c in ('ZV', 'ZW', 'ZX')])
PLACEHOLDER = {'F1': 'ZI', 'F2': 'ZJ', 'F3': 'ZK', 'F4': 'ZL', 'F5': 'ZM', 'F6': 'ZN',
               'W1': 'ZP', 'W2': 'ZQ', 'W3': 'ZR', 'W4': 'ZS', 'W5': 'ZT', 'W6': 'ZU',
               'V1': 'ZV', 'V2': 'ZW', 'V3': 'ZX'}
PROBE_CODE = 'ZZ'
R13_FALLBACK = ('DT', 'DM', 'FD', 'DX', 'YA')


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
    for c, g in FIXED_CODES.items():
        active[c] = {'group': g, 'title': g, 'status': 'final', 'note': 'DECISIONS_R14 10'}
    for r in read_tsv(REGISTRY) or []:
        c = _first(r, 'code', 'batch').upper()
        if not re.match(r'^[A-Z]{2}$', c) or c == PROBE_CODE:
            continue
        st = _first(r, 'status').lower()
        if st.startswith('dropped') and c not in FIXED_CODES:
            dropped.add(c)
            active.pop(c, None)
            continue
        grp = FIXED_CODES.get(c) or _first(r, 'group', 'kind', 'part').lower() or 'thread'
        title = _first(r, 'title', 'thread', 'name', 'note')
        active[c] = {'group': grp, 'title': title, 'status': st, 'note': _first(r, 'note')}
    active[PROBE_CODE] = {'group': 'probe', 'title': 'tools probe (staging\\_probe only)', 'status': 'tools',
                          'note': ''}
    return active, dropped


def codes():
    return [c for c in load_registry()[0] if c != PROBE_CODE]


def r13_codes():
    rows = read_tsv(R13_REGISTRY)
    if rows is None:
        return list(R13_FALLBACK)
    return [r['code'].upper() for r in rows if re.match(r'^[A-Za-z]{2}$', r.get('code', ''))
            and not (r.get('status') or '').lower().startswith('dropped')]


def load_tech_plan():
    """(techs, source) in hz_r11's form: Type -> {thread, name, era, x, y, cost_col, cost, state} of every round-14
    planned technology (content\\r14\\plan\\techs_r14.tsv), or ({}, 'none')."""
    out = collections.OrderedDict()
    for r in read_tsv(TECH_PLAN) or []:
        t = _first(r, 'type', 'tech', 'Type')
        if not t.startswith('TECH_'):
            continue
        if _first(r, 'status').lower().startswith('dropped'):
            continue
        out[t] = {'thread': _first(r, 'thread', 'code', 'batch'), 'name': _first(r, 'name', 'english'),
                  'era': _first(r, 'era'),
                  'x': _int(_first(r, 'x_new', 'col', 'column', 'x', 'tech_col')),
                  'y': _int(_first(r, 'y', 'row')), 'cost_col': _int(_first(r, 'cost_col')),
                  'cost': _int(_first(r, 'cost')), 'state': 'final'}
    return out, ('plan' if out else 'none')


def plan_rows():
    """[(code, kind, Type or '', name, tech, slot, table)] of the Part II-IV tables (placeholders mapped)."""
    out = []
    for fn, kind in (('wonders_r14.tsv', 'wonder'), ('infill_r14.tsv', 'building'), ('civics_r14.tsv', 'civic')):
        for r in read_tsv(os.path.join(PLAN_DIR, fn)) or []:
            b = (r.get('batch') or '').strip().upper()
            nm = (r.get('name') or '').strip()
            if not nm:
                continue
            out.append((PLACEHOLDER.get(b, b), kind, (r.get('type') or '').strip(), nm, (r.get('tech') or '').strip(),
                        (r.get('slot') or '').strip(), fn))
    taken = read_tsv(os.path.join(PLAN_DIR, 'wonders_taken_by_threads.tsv'))
    if taken:
        gone = set(_norm(r.get('name') or r.get('wonder') or '') for r in taken)
        out = [x for x in out if not (x[6] == 'wonders_r14.tsv' and _norm(x[3]) in gone)]
    return out


def _norm(s):
    s = re.sub(r'<[^>]*>', '', s or '').strip().lower()
    return re.sub(r'[^a-z0-9]+', '', re.sub(r'^the\s+', '', s))


def batch_dir(code):
    """the staged folder of a round-14 batch (ZZ: staging\\_probe\\ZZ)"""
    if code == PROBE_CODE:
        return os.path.join(PROBE_DIR, PROBE_CODE)
    return os.path.join(STAGING14, code)


def status():
    act, dropped = load_registry()
    groups = collections.OrderedDict()
    for c, v in act.items():
        groups.setdefault(v['group'], []).append(c)
    print('registry %s (%s) + DECISIONS_R14 10 codes' % (REGISTRY, 'present' if os.path.isfile(REGISTRY) else 'NOT YET'))
    for g, cs in groups.items():
        print('  %-10s %s' % (g, ' '.join(cs)))
    if dropped:
        print('  dropped    %s' % ' '.join(sorted(dropped)))
    techs, src = load_tech_plan()
    print('planned technologies: %d (%s)' % (len(techs), TECH_PLAN if src == 'plan' else 'plan\\techs_r14.tsv NOT YET'))
    print('plan rows (Parts II-IV): %d' % len(plan_rows()))
    st = [c for c in act if os.path.isdir(batch_dir(c))]
    print('staged round-14 folders: %s' % (' '.join(st) or 'none'))
    print('round 13 batches (HZ\\staging): %s' % ' '.join(r13_codes()))
    for p in (REFS, NAMES, CLAIMS):
        print('%s: %s' % (os.path.basename(p), 'present' if os.path.isfile(p) else 'MISSING'))
    print('cut-off: nothing before column %d (DECISIONS_R14 7)' % FIRST_COLUMN)


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    status()
