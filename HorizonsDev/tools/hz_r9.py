# -*- coding: utf-8 -*-
"""Round 9 "Firmament": the tables every round-9 tool reads (names_r9.py, validate_r9.py, slots_check_r9.py).

    python hz_r9.py status        what is staged and planned right now

Sources (HZ\\content\\r9, override the folder with environment HZ_R9_DIR for proofs, the staging root with HZ_STAGING):
  names_existing_r9.tsv  every Type and display name of the game as installed (rounds 1-8 included; build_names_r9.py)
  SLOTS_R9.tsv           the slot plan (ROUND9_GUIDE 4): type name era x cost_col slots how earth_n cis_n deep_n ...
  TECH_DEPTH_R9.tsv      per late technology: orbital / Earth counts, orb_wonders (guide 6.9)
  content\\r8\\cost_levels_r8.tsv   the mod's cost table per cost column (rule_REG, rule_NW, rule_WW; guide 5)
Fixed Types: ROUND9_GUIDE 6.6 (the eight charters of batch BG).
"""
import collections
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# HZ\tools since 2026-11-16 (r9-tools); HZ\content\r9\tools_wip before (the copy there is kept as it was)
HZ = os.path.dirname(HERE) if os.path.basename(HERE).lower() == 'tools' else \
    os.path.normpath(os.path.join(HERE, '..', '..', '..'))
R9 = os.environ.get('HZ_R9_DIR') or os.path.join(HZ, 'content', 'r9')
MOD = os.path.dirname(HZ)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
NAMES = os.path.join(R9, 'names_existing_r9.tsv')
SLOTS = os.path.join(R9, 'SLOTS_R9.tsv')
TECH_DEPTH = os.path.join(R9, 'TECH_DEPTH_R9.tsv')
ORB_NOW = os.path.join(R9, 'orbital_buildings_now_r9.tsv')
COST_LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')

# ------------------------------------------------------------------ batch registry (guide 3)
# code -> (kind, name, slots or target count, era for wonder batches)
BATCHES = collections.OrderedDict([
    ('BS', ('slots', 'Instruments', 33, None)),
    ('BL', ('slots', 'Laboratories', 34, None)),
    ('BM', ('slots', 'Wardens', 33, None)),
    ('BI', ('slots', 'Foundries', 33, None)),
    ('BE', ('slots', 'Harbours', 33, None)),
    ('BH', ('slots', 'Commons', 33, None)),
    ('BC', ('slots', 'Agora', 34, None)),
    ('BG', ('slots', 'Charters', 40, None)),
    ('BZ', ('slots', 'Reaches', 32, None)),
    ('BR', ('lodes', 'Lodes', 14, None)),
    ('BX', ('wonders', 'Wonders I', 16, 'Nanotech')),
    ('BY', ('wonders', 'Wonders II', 18, 'Transhuman')),
    ('BQ', ('wonders', 'Wonders III', 21, 'Stellar')),
])
R9_BATCHES = list(BATCHES)
# the round's two support batches (2026-11-16, r9-tools): not content batches of the guide's rules - BA = the round's
# Python (the Lodes survey: one trigger, its events, texts, Python), BK = the generated guide (tools/gen_bk.py). What
# each may hold: validate_r9.py rule R9-F6.
SUPPORT_BATCHES = collections.OrderedDict([
    ('BA', ('python', 'Survey (the round\'s Python)', ('EventTriggerInfo', 'EventInfo'),
            ('Python/Contrib/HzFirmament.py', 'Python/wrappers_BA.py', 'Python/patch_hztapestry_BA.md'))),
    ('BK', ('guide', 'Guide pages', ('NewConceptInfo', 'HintInfo', 'UnitInfo'), ())),
])
SLOT_BATCHES = [b for b, v in BATCHES.items() if v[0] == 'slots']
WONDER_BATCHES = [b for b, v in BATCHES.items() if v[0] == 'wonders']
ERAS = ['Nanotech', 'Transhuman', 'Stellar']
ERA_TYPE = {'Nanotech': 'C2C_ERA_NANOTECH', 'Transhuman': 'C2C_ERA_TRANSHUMAN', 'Stellar': 'C2C_ERA_GALACTIC'}
ERA_OF_TYPE = dict((v, k) for k, v in ERA_TYPE.items())

# ------------------------------------------------------------------ fixed Types (guide 6.6)
CHARTER_WORDS = ['ACADEMY', 'SHIPYARD', 'GRANARY', 'FREE_PORT', 'RETREAT', 'BASTION', 'FOUNDRY', 'FORUM']
CHARTERS = ['BUILDING_HZ_CHARTER_' + w for w in CHARTER_WORDS]
FIXED = collections.OrderedDict((t, ('building', '', 'BG')) for t in CHARTERS)   # display names are the author's
FIRST_HULL = 'BUILDING_HZ_BERNAL_SPHERE'


def read_tsv(path):
    if not os.path.exists(path):
        return None
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def _int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def load_slots():
    """Type -> {name, era, x, cost_col, slots: [batch, ...], how, cis_n, deep_n, earth_n, orbital_now, earth_now}"""
    out = collections.OrderedDict()
    for r in read_tsv(SLOTS) or []:
        out[r['type']] = {'name': r.get('name', ''), 'era': r.get('era', ''), 'x': _int(r.get('x')),
                          'cost_col': _int(r.get('cost_col')), 'slots': (r.get('slots') or '').split(),
                          'how': r.get('how', ''), 'earth_n': _int(r.get('earth_n')), 'cis_n': _int(r.get('cis_n')),
                          'deep_n': _int(r.get('deep_n')), 'orbital_now': r.get('orbital_now', ''),
                          'earth_now': r.get('earth_now', '')}
    return out


def load_depth():
    out = collections.OrderedDict()
    for r in read_tsv(TECH_DEPTH) or []:
        out[r['type']] = r
    return out


def slots_of(batch, slots=None):
    """Counter tech -> number of slots the batch holds on it"""
    slots = slots if slots is not None else load_slots()
    c = collections.Counter()
    for t, s in slots.items():
        for b in s['slots']:
            if b == batch:
                c[t] += 1
    return c


def load_cost_levels():
    """cost_col -> {'REG': n, 'NW': n, 'WW': n, 'era': ...} from cost_levels_r8.tsv (the rule_* columns)."""
    out = {}
    for r in read_tsv(COST_LEVELS) or []:
        cc = _int(r.get('cost_col'))
        if cc is None or cc in out:
            continue
        out[cc] = {'REG': _int(r.get('rule_REG')), 'NW': _int(r.get('rule_NW')), 'WW': _int(r.get('rule_WW')),
                   'era': r.get('era', '')}
    return out


def r8_plan_cost_cols():
    """TECH_HZ_* of round 8 -> cost_col (TECH_PLAN_R8.tsv rows of round 8)"""
    out = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')) or []:
        if r.get('round') == '8' and r.get('type'):
            cc = _int(r.get('cost_col'))
            if cc is not None:
                out[r['type']] = cc
    return out


def patch_cost_view(hz_r7):
    """content\\r7\\cost_columns.tsv has no row for round 8's 175 technologies (installed 2026-11-15): complete
    hz_r7.cost_columns_view in this process with TECH_PLAN_R8.tsv's cost_col (position cost_col + 0.5, as
    validate_r8.py's load_refs gives them). Idempotent."""
    if getattr(hz_r7.cost_columns_view, '_r9', False):
        return
    orig = hz_r7.cost_columns_view

    def cost_columns_view():
        fc, notes = orig()
        if fc is None:
            return fc, notes
        n = 0
        for t, cc in r8_plan_cost_cols().items():
            if t not in fc:
                fc[t] = {'cc': cc, 'pos': cc + 0.5, 'source': 'TECH_PLAN_R8.tsv (round 8)'}
                n += 1
        return fc, list(notes) + (['round 8: %d technologies from TECH_PLAN_R8.tsv (cost_col; pos = cost_col + 0.5)'
                                   % n] if n else [])
    cost_columns_view._r9 = True
    hz_r7.cost_columns_view = cost_columns_view


def status():
    slots = load_slots()
    print('slot plan: %d late technologies' % len(slots))
    per = collections.Counter(b for s in slots.values() for b in s['slots'])
    print('  slots per batch: ' + ', '.join('%s %d' % (b, per[b]) for b in SLOT_BATCHES))
    for b, (k, n, size, era) in BATCHES.items():
        if k == 'slots' and per[b] != size:
            print('  NOTE: batch %s holds %d slots, the guide says %d' % (b, per[b], size))
    present = [b for b in R9_BATCHES if os.path.isdir(os.path.join(STAGING, b))]
    print('round-9 batch folders staged: %s' % (' '.join(present) or 'none'))
    print('names file: %s (%s)' % (NAMES, 'present' if os.path.exists(NAMES) else 'MISSING'))


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        status()
    else:
        print(__doc__)
