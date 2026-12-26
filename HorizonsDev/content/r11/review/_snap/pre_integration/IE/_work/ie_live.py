# -*- coding: ascii -*-
"""Read-only facts for batch IE: the live civics (core + installed Horizons module), technology columns on the NEW grid
(content\\r11\\weave\\grid_after.tsv for live techs, TECH_PLAN_R11.tsv for round-11 techs), eras, the plan state, and
decision 6.4's language-ladder table. Used by gen_ie.py and verify_ie.py. Writes nothing."""
import os, csv, io, json, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
IE = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(IE))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
CORE_CIVICS = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
HZ_MODULE = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
REFS = os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')
NAMES = os.path.join(R11, 'names_existing_r11.tsv')

ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC', 'C2C_ERA_COSMIC', 'C2C_ERA_TRANSCENDENT', 'C2C_ERA_FUTURE']
PLAN_ERA = {'STELLAR': 'C2C_ERA_GALACTIC'}
CUTOFF = 24

# DECISIONS_R11 6.4: gold / research by POSITION on the ladder (position 0 = Nonverbal, 0/0). The ladder's order is the
# order of the civics' technologies on the new grid; values belong to positions, not to civics.
LADDER_TABLE = [(0, 0), (6, 6), (13, 13), (19, 19), (22, 23), (25, 26), (28, 29), (31, 32), (34, 35), (38, 38), (44, 44),
                (47, 47), (50, 50), (53, 53), (56, 57), (61, 61), (70, 70), (76, 80), (82, 90)]
# decision 6.4's own reading of the order (civic per position); NEW positions are this batch's rungs
LADDER_NAMES = ['CIVIC_NONVERBAL', 'CIVIC_NATIVE_LANGUAGE', 'CIVIC_TRADE_LANGUAGE', 'CIVIC_INTERPRETERS',
                'CIVIC_HZ_SACRED_LANGUAGE', 'CIVIC_HZ_VERNACULAR', 'CIVIC_HZ_STANDARD_TONGUE', 'CIVIC_HZ_LANGUAGE_ACADEMIES',
                'CIVIC_HZ_AUXILIARY_LANGUAGE', 'CIVIC_CODIFIED', 'CIVIC_WORLD_LANGUAGE', 'CIVIC_HZ_MULTILINGUALISM',
                'CIVIC_HZ_MACHINE_AIDED_TRANSLATION', 'CIVIC_HZ_PLAIN_LANGUAGE', 'CIVIC_HZ_INTERSPECIES_ACCORD',
                'CIVIC_UNIVERSAL_TRANSLATOR', 'CIVIC_TELEPATHIC', 'CIVIC_HZ_HABITAT_CREOLES', 'CIVIC_XENOSEMIOTIC']
# culture / espionage of the existing rungs after the install (decision 1; 6.4 changes gold / research only)
LADDER_CE = {'CIVIC_NONVERBAL': (0, 0), 'CIVIC_NATIVE_LANGUAGE': (1, 0), 'CIVIC_TRADE_LANGUAGE': (3, 0),
             'CIVIC_INTERPRETERS': (4, 1), 'CIVIC_HZ_SACRED_LANGUAGE': (5, 0), 'CIVIC_HZ_VERNACULAR': (5, 0),
             'CIVIC_HZ_LANGUAGE_ACADEMIES': (6, 0), 'CIVIC_CODIFIED': (5, 0), 'CIVIC_WORLD_LANGUAGE': (7, -2),
             'CIVIC_HZ_MULTILINGUALISM': (8, 0), 'CIVIC_HZ_PLAIN_LANGUAGE': (0, 0), 'CIVIC_UNIVERSAL_TRANSLATOR': (10, -3),
             'CIVIC_TELEPATHIC': (15, -10), 'CIVIC_XENOSEMIOTIC': (20, -5)}
BASELINE = ['CIVIC_NATIVE_LANGUAGE', 'CIVIC_TRADE_LANGUAGE', 'CIVIC_INTERPRETERS', 'CIVIC_CODIFIED', 'CIVIC_WORLD_LANGUAGE',
            'CIVIC_UNIVERSAL_TRANSLATOR', 'CIVIC_TELEPATHIC', 'CIVIC_XENOSEMIOTIC']
UPKEEP_STEP = {'NONE': 0, 'UPKEEP_NONE': 0, 'UPKEEP_LOW': 1, 'UPKEEP_MEDIUM': 2, 'UPKEEP_HIGH': 3, 'UPKEEP_EXTREME': 4}


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def _int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def plan_final():
    return os.path.exists(PLAN_FINAL)


_T = {}


def techs():
    """Type -> {col (new grid), era (C2C_ERA_*), src ('live' / 'plan' / 'draft'), name}"""
    if _T:
        return _T
    refs = json.load(io.open(REFS, encoding='utf-8'))['techs']
    grid = dict((r['type'], _int(r['x_new'])) for r in read_tsv(GRID))
    for t, rec in refs.items():
        _T[t] = {'col': grid.get(t, rec.get('gx', rec.get('x'))), 'era': rec.get('era'), 'src': 'live',
                 'name': rec.get('desc', t), 'enabled': rec.get('enabled', True)}
    for r in read_tsv(PLAN):
        t = r.get('type', '')
        if not t.startswith('TECH_'):
            continue
        era = PLAN_ERA.get(r.get('era', ''), 'C2C_ERA_' + r.get('era', ''))
        if t in _T:
            _T[t]['col'] = _int(r.get('x_new')) or _T[t]['col']
        else:
            _T[t] = {'col': _int(r.get('x_new')), 'era': era, 'src': 'plan', 'name': r.get('name', t), 'enabled': True}
    if not plan_final():
        for r in read_tsv(DRAFT):
            t = r.get('type', '')
            if t.startswith('TECH_') and t not in _T and (r.get('priority') or 'must') == 'must':
                era = PLAN_ERA.get(r.get('era', ''), 'C2C_ERA_' + r.get('era', ''))
                _T[t] = {'col': None, 'era': era, 'src': 'draft', 'name': r.get('name', t), 'enabled': True}
    return _T


def era_index(era):
    return ERAS.index(era) if era in ERAS else None


def live_civics():
    """[(src, element)] of every live CivicInfo (core first, then Horizons module files in name order); merge entries
    without CivicOptionType are skipped"""
    out = []
    files = [CORE_CIVICS] + sorted(os.path.join(HZ_MODULE, f) for f in os.listdir(HZ_MODULE)
                                   if f.lower().endswith('_civ4civicinfos.xml'))
    for p in files:
        src = 'core' if p == CORE_CIVICS else os.path.basename(p).split('_')[1]
        for e in strip_ns(ET.parse(p).getroot()).iter('CivicInfo'):
            if e.findtext('CivicOptionType'):
                out.append((src, e))
    return out


def ints(el):
    return [int(x.text) for x in list(el)] if el is not None else []


def commerce(e):
    v = ints(e.find('CommerceModifiers'))
    return (v + [0, 0, 0, 0])[:4]


def names_kind(kind):
    out = {}
    for r in read_tsv(NAMES):
        if r.get('kind') == kind:
            out[r['type']] = r
    return out


def staged_buildings(code):
    """Type -> PrereqTech of every BuildingInfo staged by round-11 batch `code` (decision 14: a civic may name the
    buildings of its paired thread)"""
    out = {}
    d = os.path.join(HZ, 'staging', code, 'Modules', 'Horizons')
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if f.endswith('_CIV4BuildingInfos.xml') and not f.startswith('zDepend'):
            for e in strip_ns(ET.parse(os.path.join(d, f)).getroot()).iter('BuildingInfo'):
                out[e.findtext('Type')] = e.findtext('PrereqTech')
    return out
