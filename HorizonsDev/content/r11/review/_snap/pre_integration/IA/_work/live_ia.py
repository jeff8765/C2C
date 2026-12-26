# -*- coding: ascii -*-
"""Read-only helpers for batch IA: live civics, technology columns on the NEW grid, eras, live buildings.

    import live_ia
    live_ia.civics()        -> list of dicts (core + every installed module civic file; merge entries skipped)
    live_ia.col(tech)       -> column on the new grid (content\\r11\\weave\\grid_after.tsv) or None
    live_ia.era_of_col(x)   -> era name by the gateway columns of the new grid
    live_ia.plan()          -> {type: row} of content\\r11\\TECH_PLAN_R11.tsv
    live_ia.draft()         -> {type: row} of content\\r11\\TECH_DRAFT_R11.tsv
    live_ia.building(t)     -> (source, PrereqTech, ObsoleteTech, MapCategoryTypes) of a live or staged building, or None

Comments are stripped by the XML parser (AGENT_RULES 4)."""
import csv, glob, os, re
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R11 = os.path.join(HZ, 'content', 'r11')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
FINAL_MARK = os.path.join(R11, 'TECH_PLAN_R11.final')

ERAS = [('PREHISTORIC', None), ('ANCIENT', 'TECH_SEDENTARY_LIFESTYLE'), ('CLASSICAL', 'TECH_CLASSICAL_LIFESTYLE'),
        ('MEDIEVAL', 'TECH_MEDIEVAL_LIFESTYLE'), ('RENAISSANCE', 'TECH_RENAISSANCE_LIFESTYLE'),
        ('INDUSTRIAL', 'TECH_INDUSTRIAL_LIFESTYLE'), ('ATOMIC', 'TECH_ATOMIC_LIFESTYLE'),
        ('INFORMATION', 'TECH_INFORMATION_LIFESTYLE'), ('NANOTECH', 'TECH_NANOTECH_LIFESTYLE'),
        ('TRANSHUMAN', 'TECH_TRANSHUMAN_LIFESTYLE'), ('STELLAR', 'TECH_GALACTIC_LIFESTYLE')]

_cache = {}


def _tsv(path):
    return list(csv.DictReader(open(path, encoding='utf-8', errors='replace'), delimiter='\t'))


def grid():
    if 'grid' not in _cache:
        g = {}
        for r in _tsv(GRID):
            try:
                g[r['type']] = int(r['x_new'])
            except ValueError:
                pass
        _cache['grid'] = g
    return _cache['grid']


def col(tech):
    return grid().get(tech)


def era_starts():
    out = []
    for era, gate in ERAS:
        out.append((era, 1 if gate is None else col(gate)))
    return out


def era_of_col(x):
    if x is None:
        return None
    e = 'PREHISTORIC'
    for era, start in era_starts():
        if x >= start:
            e = era
    return e


def era_range(era):
    st = era_starts()
    for i, (e, s) in enumerate(st):
        if e == era:
            end = st[i + 1][1] - 1 if i + 1 < len(st) else 999
            return s, end
    raise KeyError(era)


def plan():
    if 'plan' not in _cache:
        _cache['plan'] = dict((r['type'], r) for r in _tsv(PLAN))
    return _cache['plan']


def draft():
    if 'draft' not in _cache:
        _cache['draft'] = dict((r['type'], r) for r in _tsv(DRAFT))
    return _cache['draft']


def plan_is_final():
    return os.path.exists(FINAL_MARK)


def _strip(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def _load(path):
    return _strip(ET.parse(path).getroot())


def _txt(e, tag):
    c = e.find(tag)
    return (c.text or '').strip() if c is not None and c.text else ''


def civic_files():
    core = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
    mods = sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*CivicInfos.xml'), recursive=True))
    return [core] + [m for m in mods if not os.path.basename(m).lower().endswith('civicoptioninfos.xml')]


SCALARS = ('iPopulationgrowthratepercentage', 'iExtraHealth', 'iCivicHappiness', 'iGreatPeopleRateModifier',
           'iCivicPercentAnger', 'iLargestCityHappiness', 'iTradeRoutes', 'iWorkerSpeedModifier', 'iFreeSpecialist',
           'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iWarWearinessModifier',
           'iMilitaryProductionModifier', 'iGreatGeneralRateModifier', 'iFreeExperience', 'iAIWeight',
           'iStateReligionHappiness', 'iImprovementUpgradeRateModifier', 'iCorporationMaintenanceModifier',
           'iHomeAreaMaintenanceModifier', 'iOtherAreaMaintenanceModifier', 'iInflation')


def civics():
    """Every live civic: dict(src, option, type, tech, col, era, upkeep, anarchy, fx = {tag: value})."""
    if 'civics' in _cache:
        return _cache['civics']
    out = []
    for path in civic_files():
        try:
            root = _load(path)
        except ET.ParseError:
            continue
        src = 'core' if 'XML' + os.sep + 'Civilizations' in path else os.path.basename(path).replace('_CIV4CivicInfos.xml', '')
        for e in root.iter('CivicInfo'):
            opt = _txt(e, 'CivicOptionType')
            if not opt:
                continue  # merge entry (Cultures zDepend)
            tech = _txt(e, 'TechPrereq') or 'NONE'
            x = col(tech) if tech != 'NONE' else None
            fx = {}
            for tag in SCALARS:
                v = _txt(e, tag)
                if v and v not in ('0',):
                    fx[tag] = int(v)
            for tag, sub in (('YieldModifiers', 'iYield'), ('CommerceModifiers', 'iCommerce'),
                             ('CapitalYieldModifiers', 'iYield'), ('CapitalCommerceModifiers', 'iCommerce')):
                c = e.find(tag)
                if c is not None:
                    vals = [int((s.text or '0').strip()) for s in c.findall(sub)]
                    if any(vals):
                        fx[tag] = tuple(vals)
            for tag, ent, a, b in (('BuildingHappinessChanges', 'BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
                                   ('BuildingHealthChanges', 'BuildingHealthChange', 'BuildingType', 'iHealthChange')):
                c = e.find(tag)
                if c is not None:
                    pairs = [(_txt(s, a), int(_txt(s, b) or 0)) for s in c.findall(ent)]
                    if pairs:
                        fx[tag] = pairs
            pm = e.find('PropertyManipulators')
            if pm is not None:
                fx['PropertyManipulators'] = [(_txt(s, 'PropertyType'), _txt(s, 'iAmountPerTurn'))
                                              for s in pm.findall('PropertySource')]
            out.append(dict(src=src, option=opt, type=_txt(e, 'Type'), tech=tech, col=x, era=era_of_col(x),
                            upkeep=_txt(e, 'Upkeep').replace('UPKEEP_', '') or '-',
                            anarchy=int(_txt(e, 'iAnarchyLength') or 0), fx=fx))
    _cache['civics'] = out
    return out


# ------------------------------------------------------------------------------------------------ buildings
def _building_index():
    if 'b' in _cache:
        return _cache['b']
    idx = {}
    files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml'))
    files += glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True)
    staged = glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', 'Horizons', '*BuildingInfos.xml'))
    for path in files + staged:
        try:
            root = _load(path)
        except ET.ParseError:
            continue
        is_staged = path.startswith(os.path.join(HZ, 'staging'))
        for e in root.iter('BuildingInfo'):
            t = _txt(e, 'Type')
            if not t:
                continue
            cats = [(_c.text or '').strip() for _c in e.iter('MapCategoryType')]
            rec = idx.get(t, {'src': None, 'tech': '', 'obs': '', 'cats': []})
            if rec['src'] is None or not is_staged or rec['src'].startswith('staged'):
                if _txt(e, 'PrereqTech'):
                    rec['tech'] = _txt(e, 'PrereqTech')
                if _txt(e, 'ObsoleteTech'):
                    rec['obs'] = _txt(e, 'ObsoleteTech')
                if cats:
                    rec['cats'] = cats
                if rec['src'] is None:
                    rec['src'] = ('staged ' + path.split(os.sep)[-4]) if is_staged else os.path.basename(path)
            idx[t] = rec
    _cache['b'] = idx
    return idx


def building(t):
    r = _building_index().get(t)
    if r is None:
        return None
    return r['src'], r['tech'], r['obs'], r['cats']


def global_techs():
    """technologies with bGlobal 1 (core + module tech files): only the FIRST team can research them
    (CvPlayer.cpp 8365, canResearch) - never a home for a civic everyone should reach"""
    if 'glob' not in _cache:
        g = set()
        files = [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')]
        files += glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*TechInfos.xml'), recursive=True)
        for path in files:
            try:
                root = _load(path)
            except ET.ParseError:
                continue
            for e in root.iter('TechInfo'):
                if _txt(e, 'bGlobal') == '1':
                    g.add(_txt(e, 'Type'))
        _cache['glob'] = g
    return _cache['glob']


def tech_col_any(tech):
    """column of a live / planned technology on the new grid; for a draft-only technology the plan has not placed
    yet: (None, 'DRAFT era')."""
    x = col(tech)
    if x is not None:
        return x, None
    p = plan().get(tech)
    if p and p.get('x_new'):
        return int(p['x_new']), None
    d = draft().get(tech)
    if d:
        return None, 'DRAFT ' + d['era']
    return None, 'UNKNOWN'
