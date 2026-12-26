# -*- coding: utf-8 -*-
"""Round-7 review: loads the live game (cached) and the staged round-7 buildings into flat records.
Read-only on everything outside HZ\\content\\r7\\review."""
import os, sys, json, re, csv, collections
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R7 = os.path.join(HZ, 'content', 'r7')
OUT = os.path.join(R7, 'review')
sys.path.insert(0, os.path.join(HZ, 'survey'))
BATCHES = "TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD TR".split()
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'GALACTIC', 'COSMIC', 'TRANSCENDENT', 'FUTURE']
YL = ['F', 'P', 'C']
CL = ['gold', 'res', 'cult', 'esp']


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c)]


def txt(e):
    return (e.text or '').strip() if e is not None else ''


def num(s):
    try:
        return int(s)
    except Exception:
        try:
            return float(s)
        except Exception:
            return None


# ---------------------------------------------------------------- tables
def read_tsv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


PLAN = {r['type']: r for r in read_tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv'))}
COSTCOL = {r['type']: int(r['cost_col']) for r in read_tsv(os.path.join(R7, 'cost_columns.tsv'))}
GRAPH = {r['type']: r for r in read_tsv(os.path.join(R7, 'tech_graph.tsv'))}
XNEW = {r['type']: int(r['x_new']) for r in read_tsv(os.path.join(R7, 'weave', 'grid_after.tsv'))}
for t, r in PLAN.items():
    COSTCOL[t] = int(r['cost_col'])
    XNEW[t] = int(r['x_new'])
TECH_ERA = {}
for t, r in GRAPH.items():
    TECH_ERA[t] = r['era']
for t, r in PLAN.items():
    TECH_ERA[t] = 'GALACTIC' if r['era'] == 'STELLAR' else r['era']
TECH_NAME = {t: r['name'] for t, r in GRAPH.items()}
for t, r in PLAN.items():
    TECH_NAME[t] = r['name']
DISABLED = set(t for t, r in GRAPH.items() if r.get('disabled') == '1')

HOUSE = {}
for line in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 6 and p[0].isdigit():
        vals = [x for x in p[1:] if x.strip().isdigit()]
        HOUSE[int(p[0])] = int(vals[0])


def house_cost(col, cls):
    return HOUSE.get(col, 0) * {'REG': 1, 'NW': 2, 'WW': 6}[cls]


# ---------------------------------------------------------------- flattening
NOSUM = set('''iCost iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier iHurryCostModifier
iAsset iConquestProb iAIWeight fVisibilityPriority iPrereqPopulation iMaxGlobalInstances iMaxPlayerInstances iMaxTeamInstances
iMinAreaSize iNumCitiesPrereq iUnitLevelPrereq iMinLatitude iMaxLatitude iOrderPriority iVictoryPrereq iFreeStartEra
iMaxStartEra iObsoleteSafeTech iNumTeamsPrereq iPrereqVicinityBonus iMinPopulation iMinCultureLevel iCityLimit'''.split())
REQ_TAGS = set('''PrereqTech TechTypes PrereqBonuses Bonus RawVicinityBonus PrereqVicinityBonuses PrereqRawVicinityBonuses
PrereqInCityBuildings PrereqOrBuildings PrereqNotInCityBuildings PrereqAmountBuildings ConstructCondition PrereqOrTerrain
PrereqAndTerrain PrereqOrFeature PrereqOrImprovement iPrereqPopulation bWater bRiver bPrereqPower bFreshWater
iMinAreaSize bForceNoPrereqScaling MapCategoryTypes ObsoleteTech PrereqOrCivics PrereqAndCivics PrereqReligion
StateReligion ReligionType SpecialBuildingType bNeedStateReligionInCity'''.split())
META = set('''Type Description Civilopedia Strategy Help Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset
ConstructSound iCost iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier iHurryCostModifier
iConquestProb bNukeImmune bNeverCapture iAIWeight bGraphicalOnly iMaxGlobalInstances iMaxPlayerInstances iMaxTeamInstances
NotShowInCity'''.split())


def comp(el):
    ks = kids(el)
    if not ks:
        return txt(el)
    allleaf = all(not kids(k) for k in ks)
    names = set(ln(k) for k in ks)
    if allleaf and len(names) == 1 and list(names)[0] in ('iYield', 'iCommerce', 'iCommercePercent', 'BuildingType',
                                                          'MapCategoryType', 'Bonus', 'TerrainType', 'TechType',
                                                          'iTechYield', 'BonusType', 'FeatureType', 'iFlavor'):
        return '[' + ','.join(txt(k) for k in ks) + ']'
    return '{' + ' '.join('%s=%s' % (ln(k), comp(k)) for k in ks) + '}'


def short(s):
    for a in ('MAPCATEGORY_', 'BUILDING_', 'TECH_', 'SPECIALIST_', 'TERRAIN_', 'BONUS_', 'PROPERTY_', 'PROPERTYSOURCE_',
              'UNITCOMBAT_', 'DOMAIN_', 'UNIT_', 'PROMOTION_', 'FEATURE_', 'ATTRIBUTE_', 'GOM_'):
        s = s.replace(a, '')
    return s


def flatten(tags):
    """tags: OrderedDict name->element. Returns (sum dict, compact string of effects, compact string of requirements)."""
    f = collections.Counter()
    eff, req = [], []
    for k, el in tags.items():
        if k in META:
            continue
        c = short(comp(el))
        if k in REQ_TAGS:
            req.append('%s=%s' % (k, c))
            continue
        eff.append('%s=%s' % (k, c))
        ks = kids(el)
        if not ks:
            v = num(txt(el))
            if v is not None and k not in NOSUM and (k.startswith('i') or k in ('bPower', 'bProvidesFreshWater', 'bFreshWater')):
                f[k] += v
            continue
        names = set(ln(x) for x in ks)
        if names <= {'iYield', 'iCommerce'} and all(not kids(x) for x in ks):
            lab = YL if 'iYield' in names else CL
            if k == 'CommerceChangeDoubleTimes':
                continue
            div = 100.0 if k in ('YieldPerPopChanges', 'CommercePerPopChanges') else 1
            for i, x in enumerate(ks):
                v = num(txt(x))
                if v and i < len(lab):
                    f['%s.%s' % (k, lab[i])] += v / div
            continue
        if k in ('SpecialistCounts', 'FreeSpecialistCounts'):
            for sc in ks:
                st = ''.join(txt(x) for x in kids(sc) if ln(x) == 'SpecialistType')
                for x in kids(sc):
                    if ln(x).startswith('i'):
                        v = num(txt(x)) or 0
                        f[k] += v
                        f['%s.%s' % (k, short(st))] += v
            continue
        if k == 'Properties':
            for pr in ks:
                d = dict((ln(x), txt(x)) for x in kids(pr))
                f['Prop.' + short(d.get('PropertyType', '?'))] += num(d.get('iPropertyValue', '0')) or 0
            continue
        if k == 'PropertyManipulators':
            for ps in ks:
                d = dict((ln(x), txt(x)) for x in kids(ps))
                stype = d.get('PropertySourceType', '?')
                key = 'PM.' + short(d.get('PropertyType', '?'))
                if stype != 'PROPERTYSOURCE_CONSTANT':
                    key += '@' + short(stype)
                f[key] += num(d.get('iAmountPerTurn', '0')) or 0
            continue
        if k in ('ExtraFreeBonuses',):
            for x in ks:
                d = dict((ln(y), txt(y)) for y in kids(x))
                f['FreeBonus'] += num(d.get('iNumFreeBonuses', '1')) or 1
            continue
        if k in ('TechCommerceChanges',):
            for x in ks:
                for y in kids(x):
                    if ln(y) == 'CommercePercents':
                        for i, z in enumerate(kids(y)):
                            v = num(txt(z))
                            if v and i < 4:
                                f['TechCommerce.' + CL[i]] += v / 100.0
            continue
        if k in ('GlobalBuildingExtraCommerces',):
            for x in ks:
                for y in kids(x):
                    if ln(y) == 'CommerceChanges':
                        for i, z in enumerate(kids(y)):
                            v = num(txt(z))
                            if v and i < 4:
                                f['GBExtraCommerce.' + CL[i]] += v
            continue
        f['has.' + k] += 1
    return f, '; '.join(eff), '; '.join(req)


def classify(tags):
    if txt(tags.get('iMaxGlobalInstances')) == '1':
        return 'WW'
    if txt(tags.get('iMaxPlayerInstances')) == '1':
        return 'NW'
    if txt(tags.get('iMaxTeamInstances')) == '1':
        return 'TEAM'
    return 'REG'


def entry_tags(info):
    tags = collections.OrderedDict()
    for c in kids(info):
        n = ln(c)
        if n not in tags:
            tags[n] = c
    return tags


def listvals(tags, name):
    el = tags.get(name)
    if el is None:
        return []
    ks = kids(el)
    if not ks:
        return [txt(el)] if txt(el) else []
    return [txt(x) for x in el.iter() if ln(x) and not kids(x)]


# ---------------------------------------------------------------- staged
def gametext(path):
    d = {}
    if not os.path.isfile(path):
        return d
    root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    for t in root.iter():
        if ln(t) == 'TEXT':
            tag = en = None
            for c in kids(t):
                if ln(c) == 'Tag':
                    tag = txt(c)
                elif ln(c) == 'English':
                    sub = kids(c)
                    en = txt(sub[0]) if sub else txt(c)
            if tag:
                d[tag] = en
    return d


def load_staged():
    out = []
    texts = {}
    for b in BATCHES:
        p = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
        texts.update(gametext(os.path.join(HZ, 'staging', b, 'XML', 'GameText', 'Modules', 'Horizons',
                                           'Horizons_%s_CIV4GameText.xml' % b)))
        root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
        for info in root.iter():
            if ln(info) != 'BuildingInfo':
                continue
            tags = entry_tags(info)
            out.append(make_rec(tags, b, texts))
    return out, texts


def make_rec(tags, batch, texts):
    r = {}
    r['batch'] = batch
    r['type'] = txt(tags.get('Type'))
    r['name'] = texts.get(txt(tags.get('Description')), '') if texts is not None else ''
    r['cls'] = classify(tags)
    r['tech'] = txt(tags.get('PrereqTech'))
    r['techtypes'] = listvals(tags, 'TechTypes')
    r['cost'] = num(txt(tags.get('iCost'))) or 0
    r['hurry'] = num(txt(tags.get('iHurryCostModifier')))
    r['obsolete'] = txt(tags.get('ObsoleteTech'))
    r['mapcats'] = [short(x) for x in listvals(tags, 'MapCategoryTypes')]
    r['special'] = txt(tags.get('SpecialBuildingType'))
    r['auto'] = txt(tags.get('bAutoBuild')) == '1'
    f, eff, req = flatten(tags)
    r['f'] = dict(f)
    r['eff'] = eff
    r['req'] = req
    r['incity'] = listvals(tags, 'PrereqInCityBuildings')
    r['orb'] = listvals(tags, 'PrereqOrBuildings')
    r['replacement'] = listvals(tags, 'ReplacementBuildings')
    r['obs_to'] = listvals(tags, 'ObsoletesToBuilding')
    amt = []
    el = tags.get('PrereqAmountBuildings')
    if el is not None:
        for pb in kids(el):
            d = dict((ln(x), txt(x)) for x in kids(pb))
            amt.append((d.get('BuildingType'), num(d.get('iNumBuildingNeeded', '0'))))
    r['amount'] = amt
    r['noscale'] = txt(tags.get('bForceNoPrereqScaling')) == '1'
    r['bonus'] = listvals(tags, 'Bonus')
    r['prereqbonuses'] = listvals(tags, 'PrereqBonuses')
    r['rawvic'] = listvals(tags, 'RawVicinityBonus')
    r['vicinity'] = listvals(tags, 'PrereqVicinityBonuses') + listvals(tags, 'PrereqRawVicinityBonuses')
    eb = []
    el = tags.get('ExtraFreeBonuses')
    if el is not None:
        for x in kids(el):
            d = dict((ln(y), txt(y)) for y in kids(x))
            eb.append(d.get('FreeBonus'))
    if txt(tags.get('FreeBonus')):
        eb.append(txt(tags.get('FreeBonus')))
    r['freebonus'] = eb
    # bonus-conditional effect tags: the bonus types they name
    cb = []
    for k in ('BonusYieldModifiers', 'BonusYieldChanges', 'BonusCommercePercentChanges', 'BonusHappinessChanges',
              'BonusHealthChanges', 'BonusProductionModifiers', 'BonusCommerceModifiers', 'VicinityBonusYieldChanges'):
        el = tags.get(k)
        if el is not None:
            for x in el.iter():
                if ln(x) in ('BonusType', 'Bonus'):
                    cb.append((k, txt(x)))
    r['condbonus'] = cb
    r['cc'] = short(comp(tags['ConstructCondition'])) if 'ConstructCondition' in tags else ''
    r['strategy_key'] = txt(tags.get('Strategy'))
    allt = set()
    for x in tags.values():
        for y in x.iter():
            if ln(y) and txt(y).startswith('TECH_'):
                allt.add(txt(y))
    r['alltechs'] = sorted(allt)
    blds = set()
    for k, x in tags.items():
        if k == 'Type':
            continue
        for y in x.iter():
            if ln(y) and txt(y).startswith('BUILDING_'):
                blds.add(txt(y))
    r['named_buildings'] = sorted(blds)
    return r


def col_of(tech):
    return COSTCOL.get(tech)


# ---------------------------------------------------------------- live (cached)
CACHE = os.path.join(OUT, 'live_cache.json')


def load_live(force=False):
    if os.path.isfile(CACHE) and not force:
        with open(CACHE, encoding='utf-8') as f:
            return json.load(f)
    import c2c_model as M
    m = M.build()
    blds = []
    for t, e in m.buildings.items():
        r = make_rec(e.tags, 'LIVE', None)
        r['name'] = M.english(m, e.get('Description')) or ''
        r['src'] = M.rel(e.defined_in)
        r['strategy'] = M.english(m, e.get('Strategy')) or ''
        blds.append(r)
    # bonuses
    files = [os.path.join(M.XML, 'Terrain', 'CIV4BonusInfos.xml')]
    files += M.files_matching(os.path.join(M.XML, 'Terrain'), '_CIV4BonusInfos.xml', recursive=False)
    for d in m.leaves:
        files += M.files_matching(d, '_CIV4BonusInfos.xml')
    bon, _ = M.load_infos(files, 'BonusInfo')
    bonuses = {}
    for t, e in bon.items():
        bonuses[t] = {'name': M.english(m, e.get('Description')) or '', 'trade': e.get('TechCityTrade') or '',
                      'reveal': e.get('TechReveal') or '', 'obsolete': e.get('TechObsolete') or '',
                      'placement': e.get('iPlacementOrder') or '', 'class': e.get('BonusClassType') or ''}
    techs = {}
    for t, e in m.techs.items():
        techs[t] = {'era': e.get('Era'), 'x': e.get('iGridX'), 'disable': e.get('bDisable') or '0'}
    data = {'buildings': blds, 'bonuses': bonuses, 'techs': techs}
    with open(CACHE, 'w', encoding='utf-8') as f:
        json.dump(data, f)
    return data


def load_tr_bonuses():
    p = os.path.join(HZ, 'staging', 'TR', 'Modules', 'Horizons', 'Horizons_TR_CIV4BonusInfos.xml')
    root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
    out = {}
    for info in root.iter():
        if ln(info) != 'BonusInfo':
            continue
        tags = entry_tags(info)
        out[txt(tags.get('Type'))] = {'name': '', 'trade': txt(tags.get('TechCityTrade')),
                                      'reveal': txt(tags.get('TechReveal')), 'obsolete': txt(tags.get('TechObsolete')),
                                      'placement': txt(tags.get('iPlacementOrder')), 'class': ''}
    return out


if __name__ == '__main__':
    d = load_live(force='--force' in sys.argv)
    print('live buildings', len(d['buildings']), 'bonuses', len(d['bonuses']))
    s, t = load_staged()
    print('staged', len(s))
