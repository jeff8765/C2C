# round-8 copy of make_r7_lists.py (2026-11-15, r8-bench): the same rows for round 8's batches, written to r8_lists.tsv
# -*- coding: utf-8 -*-
"""Lists for the round-7 "Tapestry" bench scenarios, read from the INSTALLED pack files (final\\Assets = the game).

    python make_r7_lists.py            writes bench\\scenarios\\r7_lists.tsv and prints a summary
    python make_r7_lists.py --tags     also prints how often each tag occurs in the round-7 building files

r7_lists.tsv, one row per item:  kind <tab> Type <tab> batch <tab> key=value;key=value...
  B  a round-7 building (every BUILDING_HZ_* of the batches T?, Z?):
       tech, techs (further AND technologies), obs (ObsoleteTech), incity (PrereqInCityBuildings), orb (PrereqOrBuildings),
       amount (PrereqAmountBuildings as TYPE:n), bonus (Bonus), orbonus (PrereqBonuses), vic (PrereqVicinityBonus /
       PrereqOrVicinityBonuses), raw (PrereqRawVicinityBonus...), river, water (bWater), pop (iPrereqPopulation), cats
       (MapCategoryTypes), cond (1 = has a ConstructCondition), free (FreeBuilding), freearea (FreeAreaBuilding), repl
       (ReplacementBuildings), cost, ww / nw (world / national wonder), and the plain effects: happy, health, y0-y2
       (YieldChanges), c0-c3 (CommerceChanges), ym0-ym2 (YieldModifiers), cm0-cm3 (CommerceModifiers), terr / feat
       (terrain / feature requirements), other (requirement tags the scenario does not set up)
  T  an event trigger of the story batches ZA ZB ZC: events, era, tech, obs
  R  a map resource BONUS_HZ_* of batch TR
  C  counts per kind of the Types the installed pack defines (for the engine's counts)
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.dirname(HZ)
MDIR = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')
R7 = re.compile(r'^Horizons_(CA|CB|CC|CD|CF|CG|CH|CI|CL|CM|CN|CO|CP|CR|CS|CT|CU|CV|CW|CZ|DA|DC|DF|DG|DK|DS|DV|FA|FB|FC|JA|KY|MA|MB|MC|MD|MS|MU|NS|NT|NV|VA|VB|VP|WA|WC|WI|WT|XA|YE|YP|YS|ZD|ZE|ZF|ZG)_')    # round 8's batches (r8_types.tsv)


def ln(el):
    return el.tag.rsplit('}', 1)[-1]


def kids(el, name):
    return [c for c in el if ln(c) == name]


def val(el, name, default=''):
    c = kids(el, name)
    return (c[0].text or '').strip() if c else default


def texts(el, path):
    """all text values below a chain of element names, e.g. ('PrereqInCityBuildings', 'BuildingType')"""
    cur = [el]
    for nm in path:
        nxt = []
        for e in cur:
            nxt += [c for c in e.iter() if ln(c) == nm and c is not e] if nm == path[-1] and len(path) > 1 else kids(e, nm)
        cur = nxt
    return [(e.text or '').strip() for e in cur if (e.text or '').strip()]


def ints(el, name):
    c = kids(el, name)
    if not c:
        return []
    return [int((x.text or '0').strip() or 0) for x in c[0]]


REQ_KNOWN = set('''Type Description Civilopedia Strategy Help ArtDefineTag Advisor iCost iHurryCostModifier PrereqTech TechTypes ObsoleteTech
PrereqInCityBuildings PrereqOrBuildings PrereqAmountBuildings Bonus PrereqBonuses PrereqVicinityBonus PrereqOrVicinityBonuses
bRiver bWater iPrereqPopulation MapCategoryTypes ConstructCondition FreeBuilding FreeAreaBuilding ReplacementBuildings
iMaxGlobalInstances iMaxTeamInstances iMaxPlayerInstances iHappiness iHealth YieldChanges CommerceChanges YieldModifiers
CommerceModifiers Flavors iAIWeight iAsset iPower iMinAreaSize ConstructSound MovieDefineTag bNeverCapture bNukeImmune
iConquestProb iGreatPeopleRateChange GreatPeopleUnitType iNumFreeBonuses FreeBonus ExtraFreeBonuses bForceNoPrereqScaling
PropertyManipulators SpecialBuildingType'''.split())
REQ_OTHER = ('PrereqOrTerrain', 'PrereqAndTerrain', 'PrereqOrFeature', 'PrereqAndFeature', 'PrereqOrImprovement', 'PrereqBuildingClasses',
             'bPrereqPower', 'PrereqReligion', 'StateReligion', 'PrereqCorporation', 'iNumCitiesPrereq', 'iNumTeamsPrereq', 'iUnitLevelPrereq',
             'iMinLatitude', 'iMaxLatitude', 'bCapital', 'PrereqOrCivics', 'PrereqAndCivics', 'PrereqNotBuildings', 'PrereqOrRawVicinityBonuses',
             'PrereqRawVicinityBonus', 'iPrereqCultureLevel', 'PrereqCultureLevel', 'PrereqOrGameSpeeds', 'bStateReligion', 'iAdjacentDamagePercent',
             'PrereqBuildingClass', 'VictoryPrereq', 'iHolyCity', 'ReligionType', 'PrereqGameOption', 'NotGameOption', 'PrereqNotInCityBuildings')


# plain number tags whose effect the scenario reads back from the city / the player
SCALARS = ('iTradeRoutes', 'iCoastalTradeRoutes', 'iTradeRouteModifier', 'iForeignTradeRouteModifier', 'iMaintenanceModifier',
           'iGlobalMaintenanceModifier', 'iGreatPeopleRateModifier', 'iGlobalGreatPeopleRateModifier', 'iGreatPeopleRateChange', 'iFoodKept',
           'iDefense', 'iEspionageDefense', 'iGlobalHealth', 'iAreaHealth', 'iGlobalHappiness', 'iAreaHappiness',
           'iMilitaryProductionModifier', 'iWarWearinessModifier', 'iGlobalWarWearinessModifier', 'iEnemyWarWearinessModifier',
           'iWorkerSpeedModifier', 'iAnarchyModifier', 'iFreeSpecialist', 'iHealthPercentPerPopulation', 'iGoldenAgeModifier',
           'bPower', 'bProvidesFreshWater', 'iNumFreeBonuses')
# tags that add to the building's own yield / commerce / happiness / health beyond the plain tags (the comparison is then a note)
EXTRA_EFFECTS = ('TechYieldChanges', 'TechCommerceChanges', 'BonusYieldChanges', 'BonusYieldModifiers', 'BonusCommercePercentChanges',
                 'BonusHappinessChanges', 'BonusHealthChanges', 'YieldPerPopChanges', 'CommercePerPopChanges', 'BuildingHappinessChanges',
                 'TerrainYieldChanges', 'PlotYieldChanges', 'LocalSpecialistCommerceChanges', 'CommerceChangeDoubleTimes', 'VicinityBonusYieldChanges',
                 'TechHappinessChanges', 'TechHealthChanges', 'BonusProductionModifiers', 'GlobalBuildingExtraCommerces')


def brow(b):
    """the fields of one BuildingInfo element (see the head of this file)"""
    d = {'tech': val(b, 'PrereqTech'), 'obs': val(b, 'ObsoleteTech'), 'bonus': val(b, 'Bonus'), 'cost': val(b, 'iCost', '0'),
         'pop': val(b, 'iPrereqPopulation', '0'), 'river': val(b, 'bRiver', '0'), 'water': val(b, 'bWater', '0'),
         'free': val(b, 'FreeBuilding'), 'freearea': val(b, 'FreeAreaBuilding'), 'happy': val(b, 'iHappiness', '0'),
         'health': val(b, 'iHealth', '0')}
    d['techs'] = ','.join(texts(b, ('TechTypes', 'PrereqTech')))
    d['incity'] = ','.join(x for x in texts(b, ('PrereqInCityBuildings', 'BuildingType')))
    d['orb'] = ','.join(texts(b, ('PrereqOrBuildings', 'BuildingType')))
    am = []
    for pa in kids(b, 'PrereqAmountBuildings'):
        for e in pa:
            bt = val(e, 'BuildingType')
            n = val(e, 'iPrereqNum', val(e, 'iNumBuildingNeeded', '1'))
            if bt:
                am.append('%s:%s' % (bt, n))
    d['amount'] = ','.join(am)
    d['orbonus'] = ','.join(texts(b, ('PrereqBonuses', 'Bonus')) + texts(b, ('PrereqBonuses', 'BonusType')))
    d['fb'] = ','.join([x for x in [val(b, 'FreeBonus')] if x and x != 'NONE'] + texts(b, ('ExtraFreeBonuses', 'FreeBonus')))
    d['vic'] = ','.join([x for x in [val(b, 'VicinityBonus')] if x and x != 'NONE'] + texts(b, ('PrereqVicinityBonuses', 'BonusType')))
    d['raw'] = ','.join([x for x in [val(b, 'RawVicinityBonus')] if x and x != 'NONE'] + texts(b, ('PrereqRawVicinityBonuses', 'BonusType')))
    d['power'] = val(b, 'bPrereqPower', '0')
    d['fresh'] = val(b, 'bFreshWater', '0')
    d['gp'] = val(b, 'GreatPeopleUnitType')
    for tag in SCALARS:
        v = val(b, tag, '0')
        if v not in ('', '0'):
            d['e_' + tag] = v
    for tag, sub in (('SpecialistCounts', 'SpecialistCount'), ('FreeSpecialistCounts', 'FreeSpecialistCount')):
        out = []
        for lst_ in kids(b, tag):
            for e in lst_:
                vals = [(c.text or '').strip() for c in e]
                if len(vals) == 2:
                    out.append('%s:%s' % (vals[0], vals[1]))
        if out:
            d['l_' + tag] = ','.join(out)
    for nm, key in (('GlobalYieldModifiers', 'gym'), ('GlobalCommerceModifiers', 'gcm'), ('PowerYieldModifiers', 'pym')):
        for k, v in enumerate(ints(b, nm)):
            if v:
                d['%s%d' % (key, k)] = str(v)
    cc = kids(b, 'ConstructCondition')
    if cc:
        consts = [(e.text or '').strip() for e in cc[0].iter() if ln(e) == 'Constant']
        d['condn'] = ','.join(consts)
    d['extra'] = ','.join(sorted(set(ln(c) for c in b if ln(c) in EXTRA_EFFECTS)))
    d['cats'] = ','.join(texts(b, ('MapCategoryTypes', 'MapCategoryType')))
    d['cond'] = '1' if kids(b, 'ConstructCondition') else ''
    d['maxg'] = val(b, 'iMaxGlobalInstances', '-1').replace('-1', '')
    d['maxp'] = val(b, 'iMaxPlayerInstances', '-1').replace('-1', '')
    d['repl'] = ','.join(texts(b, ('ReplacementBuildings', 'BuildingType')))
    d['obsto'] = val(b, 'ObsoletesToBuilding')
    d['terr'] = ','.join(texts(b, ('PrereqOrTerrain', 'TerrainType')) + texts(b, ('PrereqAndTerrain', 'TerrainType')))
    d['feat'] = ','.join(texts(b, ('PrereqOrFeature', 'FeatureType')) + texts(b, ('PrereqAndFeature', 'FeatureType')))
    d['ww'] = '1' if val(b, 'iMaxGlobalInstances', '-1') not in ('-1', '') else ''
    d['nw'] = '1' if val(b, 'iMaxPlayerInstances', '-1') not in ('-1', '') else ''
    d['noscale'] = val(b, 'bForceNoPrereqScaling', '0')
    for nm, key in (('YieldChanges', 'y'), ('YieldModifiers', 'ym'), ('CommerceChanges', 'c'), ('CommerceModifiers', 'cm')):
        for k, v in enumerate(ints(b, nm)):
            if v:
                d['%s%d' % (key, k)] = str(v)
    d['other'] = ','.join(sorted(set(ln(c) for c in b if ln(c) in REQ_OTHER and ((c.text or '').strip() not in ('', '0', 'NONE') or len(c)))))
    return d


def buildings():
    rows = []
    tagcount = {}
    for f in sorted(os.listdir(MDIR)):
        m = R7.match(f)
        if not m or not f.endswith('_CIV4BuildingInfos.xml'):
            continue
        root = ET.parse(os.path.join(MDIR, f)).getroot()
        for lst in root:
            for b in kids(lst, 'BuildingInfo'):
                t = val(b, 'Type')
                for c in b:
                    tagcount[ln(c)] = tagcount.get(ln(c), 0) + 1
                if not t.startswith('BUILDING_HZ_'):
                    continue            # a merge entry on a building of the mod (a re-home)
                d = brow(b)
                rows.append(('B', t, m.group(1), d))
    return rows, tagcount


def triggers():
    """T rows: the story triggers of ZA ZB ZC and the two triggers of TX"""
    rows = []
    for f in sorted(os.listdir(MDIR)):
        m = R7.match(f)
        if not m or not f.endswith('_CIV4EventTriggerInfos.xml'):
            continue
        root = ET.parse(os.path.join(MDIR, f)).getroot()
        for lst in root:
            for t in kids(lst, 'EventTriggerInfo'):
                ty = val(t, 'Type')
                art = val(t, 'EventArt')
                d = {'events': ','.join(texts(t, ('Events', 'Event'))),
                     'tech': ','.join(texts(t, ('AndPreReqs', 'PrereqTech')) + texts(t, ('PrereqTechs', 'PrereqTech'))),
                     'ortech': ','.join(texts(t, ('OrPreReqs', 'PrereqTech'))),
                     'obs': ','.join(texts(t, ('ObsoleteTechs', 'ObsoleteTech'))), 'weight': val(t, 'iWeight'), 'cando': val(t, 'PythonCanDo'),
                     'pickcity': val(t, 'bPickCity', '0'), 'bld': ','.join(texts(t, ('BuildingsRequired', 'Building'))),
                     'nb': val(t, 'iNumBuildings', '0'), 'minpop': val(t, 'iMinPopulation', '0'),
                     'terr': ','.join(texts(t, ('TerrainsRequired', 'TerrainType'))), 'plots': val(t, 'iNumPlotsRequired', '0'),
                     'text': ','.join(texts(t, ('TriggerTexts', 'Text'))), 'news': ','.join(texts(t, ('WorldNewsTexts', 'Text'))), 'art': art}
                if art:
                    d['artok'] = '1' if os.path.exists(os.path.join(MOD, 'Assets', art.replace('/', os.sep))) else 'NO'
                mm = re.match(r'EVENTTRIGGER_HZ_Z[A-Z]_E(\d\d)_', ty)
                d['era'] = mm.group(1) if mm else ''
                rows.append(('T', ty, m.group(1), d))
    return rows


def events():
    """E rows: the events of the story batches with the effects the scenario reads back"""
    rows = []
    for f in sorted(os.listdir(MDIR)):
        m = R7.match(f)
        if not m or not f.endswith('_CIV4EventInfos.xml') or not m.group(1).startswith('Z'):
            continue
        root = ET.parse(os.path.join(MDIR, f)).getroot()
        for lst in root:
            for e in kids(lst, 'EventInfo'):
                spec = []
                for c in kids(e, 'FreeSpecialistCounts'):
                    for x in c:
                        v = [(y.text or '').strip() for y in x]
                        if len(v) == 2:
                            spec.append('%s:%s' % (v[0], v[1]))
                py = []
                for c in kids(e, 'PlotExtraYields'):
                    for x in c:
                        v = [(y.text or '').strip() for y in x]
                        if len(v) == 2:
                            py.append('%s:%s' % (v[0], v[1]))
                known = set(('Type', 'Description', 'bPickCity', 'iCulture', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'Button', 'iAIValue', 'iHealth',
                             'iHappy', 'iHappyTurns', 'FreeSpecialistCounts', 'PlotExtraYields'))
                d = {'desc': val(e, 'Description'), 'gold': val(e, 'iGold', '0'), 'rgold': val(e, 'iRandomGold', '0'),
                     'speed': val(e, 'bGameSpeedScale', '0'), 'culture': val(e, 'iCulture', '0'), 'happy': val(e, 'iHappy', '0'),
                     'health': val(e, 'iHealth', '0'), 'happyturns': val(e, 'iHappyTurns', '0'), 'spec': ','.join(spec), 'plotyield': ','.join(py),
                     'ai': val(e, 'iAIValue', '0'), 'other': ','.join(sorted(set(ln(c) for c in e) - known))}
                rows.append(('E', val(e, 'Type'), m.group(1), d))
    return rows


def resources():
    rows = []
    for f in sorted(os.listdir(MDIR)):
        if not re.match(r'^Horizons_TR_CIV4BonusInfos\.xml$', f):
            continue
        root = ET.parse(os.path.join(MDIR, f)).getroot()
        for lst in root:
            for b in kids(lst, 'BonusInfo'):
                ty = val(b, 'Type')
                if ty.startswith('BONUS_HZ_'):
                    terr = texts(b, ('TerrainBooleans', 'TerrainType'))
                    fterr = texts(b, ('FeatureTerrainBooleans', 'TerrainType'))
                    feats = texts(b, ('FeatureBooleans', 'FeatureType'))
                    sea = [t for t in terr + fterr if [k for k in ('COAST', 'OCEAN', 'SEA', 'LAKE', 'TRENCH') if k in t]]
                    yc = ints(b, 'YieldChanges')
                    rows.append(('R', ty, 'TR', {'reveal': val(b, 'TechReveal'), 'trade': val(b, 'TechCityTrade'), 'cls': val(b, 'BonusClassType'),
                                                  'order': val(b, 'iPlacementOrder', '-1'), 'art': val(b, 'ArtDefineTag'),
                                                  'sea': '1' if sea else '', 'hills': val(b, 'bHills', '0'), 'flat': val(b, 'bFlatlands', '0'),
                                                  'terr': ','.join(terr), 'fterr': ','.join(fterr), 'feat': ','.join(feats),
                                                  'health': val(b, 'iHealth', '0'), 'happy': val(b, 'iHappiness', '0'),
                                                  'yc': ','.join(str(v) for v in yc), 'tiles': val(b, 'iTilesPer', '0'),
                                                  'const': val(b, 'iConstAppearance', '0'), 'minarea': val(b, 'iMinAreaSize', '0'),
                                                  'unique': val(b, 'iUniqueRange', '0'), 'group': val(b, 'iGroupRange', '0'),
                                                  'minlat': val(b, 'iMinLatitude', '0'), 'maxlat': val(b, 'iMaxLatitude', '90'),
                                                  'cats': ','.join(texts(b, ('MapCategoryTypes', 'MapCategoryType')))}))
    return rows


def terrains():
    """M rows: the map categories of every terrain of the mod, core file and modules (no Python API reads them)"""
    cats = {}
    water = {}
    files = []
    for base in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')):
        for root, dirs, fs in os.walk(base):
            for f in fs:
                if f.endswith('TerrainInfos.xml'):
                    files.append(os.path.join(root, f))
    for f in sorted(files, key=lambda f: (os.path.join(MOD, 'Assets', 'Modules') in f, f)):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        for lst in root:
            for t in kids(lst, 'TerrainInfo'):
                ty = val(t, 'Type')
                c = texts(t, ('MapCategoryTypes', 'MapCategoryType'))
                if c or ty not in cats:
                    cats[ty] = c
                if kids(t, 'bWater') or ty not in water:
                    water[ty] = val(t, 'bWater', '0')
    return [('M', ty, '-', {'cats': ','.join(cats[ty]), 'water': water.get(ty, '0')}) for ty in sorted(cats)]


EXTRA_TYPES = ('BUILDING_SVALBARD_GLOBAL_SEED_VAULT', 'BUILDING_HZ_LEGACY_CONSERVATION', 'BUILDING_HZ_WORLDSHIP_YARD',
               'UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI', 'UNIT_HZ_WORLDSHIP_BARNARDS_STAR', 'BUILDING_CARAVAN_POST', 'UNIT_FOOD_CARAVAN',
               'UNIT_TRADE_CARAVAN', 'BUILDING_MINE_BAUXITE', 'BUILDING_SMELTER_ALUMINUM', 'BUILDING_SMITH_ALUMINUM',
               'BUILDING_NATIONAL_SMELTER_ALUMINUM', 'BUILDING_RESOURCES_ALUMINUM_INGOTS', 'BUILDING_FACTORY_RUBBER', 'UNIT_OUTRIGGER', 'UNIT_CARRACK_MERCHANT', 'UNIT_CAPTURED_COMET',
               'UNIT_GALLEY', 'UNIT_CARAVEL')


def all_defs(suffix, tag):
    """{Type: [(file, element), ...]} of every entry of that kind under Assets: the core XML first, then the modules in
    path order, files named zDepend_* last (they are read after the files they patch)"""
    files = []
    for base in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')):
        for root, dirs, fs in os.walk(base):
            for f in fs:
                if f.endswith(suffix):
                    files.append(os.path.join(root, f))
    files.sort(key=lambda f: (os.path.join(MOD, 'Assets', 'Modules') in f, os.path.basename(f).startswith('zDepend_'), f))
    out = {}
    for f in files:
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        for lst in root:
            for e in kids(lst, tag):
                out.setdefault(val(e, 'Type'), []).append((f, e))
    return out


def merged(defs):
    """one element holding, for every tag, the last definition that has it"""
    tags = {}
    order = []
    for f, e in defs:
        for c in e:
            if ln(c) not in tags:
                order.append(ln(c))
            tags[ln(c)] = c
    el = ET.Element('Merged')
    for t in order:
        el.append(tags[t])
    return el


def extras():
    rows = []
    bdefs = all_defs('BuildingInfos.xml', 'BuildingInfo')
    udefs = all_defs('UnitInfos.xml', 'UnitInfo')
    for ty in EXTRA_TYPES:
        if ty.startswith('BUILDING_'):
            if ty not in bdefs:
                rows.append(('X', ty, '-', {'missing': '1'}))
                continue
            d = brow(merged(bdefs[ty]))
            d['ndefs'] = str(len(bdefs[ty]))
            rows.append(('X', ty, '-', d))
        else:
            if ty not in udefs:
                rows.append(('XU', ty, '-', {'missing': '1'}))
                continue
            u = merged(udefs[ty])
            d = {'tech': val(u, 'PrereqTech'), 'techs': ','.join(texts(u, ('TechTypes', 'PrereqTech'))), 'bonus': val(u, 'BonusType'),
                 'orbonus': ','.join(texts(u, ('PrereqBonuses', 'BonusType')) + texts(u, ('PrereqBonuses', 'Bonus'))), 'andb': ','.join(texts(u, ('PrereqAndBuildings', 'BuildingType'))),
                 'orb': ','.join(texts(u, ('PrereqOrBuildings', 'BuildingType'))), 'cats': ','.join(texts(u, ('MapCategoryTypes', 'MapCategoryType'))),
                 'cost': val(u, 'iCost', '0'), 'domain': val(u, 'Domain'), 'combat': val(u, 'Combat'), 'form': val(u, 'FormationType'),
                 'obs': val(u, 'ObsoleteTech'), 'power': val(u, 'bPrereqPower', '0'), 'cond': '1' if kids(u, 'TrainCondition') else '',
                 'ndefs': str(len(udefs[ty])), 'pb': val(u, 'PrereqBuilding'), 'maxg': val(u, 'iMaxGlobalInstances', '-1').replace('-1', ''),
                 'maxp': val(u, 'iMaxPlayerInstances', '-1').replace('-1', '')}
            rows.append(('XU', ty, '-', d))
    return rows


def structs(e):
    """the BonusTypeStructs of an improvement entry as BONUS:makesValid:trade:y0/y1/y2"""
    out = []
    for bts in kids(e, 'BonusTypeStructs'):
        for st in kids(bts, 'BonusTypeStruct'):
            y = (ints(st, 'YieldChanges') + [0, 0, 0])[:3]
            out.append('%s:%s:%s:%s' % (val(st, 'BonusType'), val(st, 'bBonusMakesValid', '0'), val(st, 'bBonusTrade', '0'), '/'.join(str(v) for v in y)))
    return out


def canon(el):
    """an element's content without namespaces and white space: <tag>text children</tag>"""
    return '<%s>%s%s</%s>' % (ln(el), (el.text or '').strip(), ''.join(canon(c) for c in el), ln(el))


def improvements():
    """I rows: the improvements batch TR adds its resources to (merge entries): the new entries, the entries the
    mod's own definitions hold (they must still be true), the upgrade, and whether the restated PropertyManipulators
    block is the mod's own, character for character"""
    rows = []
    tr = os.path.join(MDIR, 'Horizons_TR_CIV4ImprovementInfos.xml')
    if not os.path.exists(tr):
        return rows
    defs = all_defs('ImprovementInfos.xml', 'ImprovementInfo')
    for lst in ET.parse(tr).getroot():
        for e in kids(lst, 'ImprovementInfo'):
            ty = val(e, 'Type')
            old = []
            up = ''
            pm_core = None
            for f, d in defs.get(ty, []):
                if os.path.basename(f).startswith('Horizons_TR_'):
                    continue
                old += structs(d)
                up = val(d, 'ImprovementUpgrade') or up
                if kids(d, 'PropertyManipulators'):
                    pm_core = kids(d, 'PropertyManipulators')[0]
            pm_new = kids(e, 'PropertyManipulators')
            d = {'new': ','.join(structs(e)), 'old': ','.join(old), 'up': up}
            if pm_core is not None:
                d['pm'] = ','.join(sorted(set((x.text or '').strip() for x in pm_core.iter() if ln(x) == 'PropertyType')))
                d['pmsame'] = '1' if pm_new and canon(pm_new[0]) == canon(pm_core) else 'NO'
            elif pm_new:
                d['pmsame'] = 'NO'
            rows.append(('I', ty, 'TR', d))
    return rows


def resource_extras(rrows, irows):
    """adds to the R rows: the improvements that take the resource (chain order), its font character, the simulated
    range of copies on a Duel and a Standard Sol map"""
    chain = {}
    for kind, ty, batch, d in irows:
        for st in d['new'].split(','):
            if st:
                chain.setdefault(st.split(':')[0], []).append(ty)
    glyph = {}
    g = os.path.join(HZ, 'staging', 'TR', 'glyphs_TR.tsv')
    if os.path.exists(g):
        for line in io.open(g, encoding='utf-8').read().split('\n')[1:]:
            parts = line.split('\t')
            if len(parts) >= 3:
                glyph[parts[0]] = parts[2]
    sim = {}
    for key, fn in (('duel', 'sim_duel12_TR.tsv'), ('std', 'sim_std12_TR.tsv')):
        f = os.path.join(HZ, 'staging', 'TR', '_work', 'sim', fn)
        if os.path.exists(f):
            for line in io.open(f, encoding='utf-8').read().split('\n')[1:]:
                parts = line.split('\t')
                if len(parts) >= 7 and parts[0].startswith('BONUS_HZ_'):
                    sim.setdefault(parts[0], {})[key] = '%s:%s' % (parts[4], parts[6])
    # the font cell of each resource (FontButtonIndex of its art define), and of one live resource for the base
    font = {}
    for f in (os.path.join(MDIR, 'Horizons_TR_CIV4ArtDefines_Bonus.xml'), os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Bonus.xml')):
        if os.path.exists(f):
            for lst in ET.parse(f).getroot():
                for e in lst:
                    if val(e, 'Type'):
                        font[val(e, 'Type')] = val(e, 'FontButtonIndex')
    FONT['BONUS_WHEAT'] = font.get('ART_DEF_BONUS_WHEAT', '')
    for kind, ty, batch, d in rrows:
        d['font'] = font.get(d.get('art', ''), '')
        d['chain'] = ','.join(chain.get(ty, []))
        d['char'] = glyph.get(ty, '')
        for key in ('duel', 'std'):
            d[key] = sim.get(ty, {}).get(key, '')


FONT = {}


def counts():
    """{kind: number of distinct _HZ_ Types the installed pack defines}, by file-name suffix"""
    out = {}
    kinds = {'BuildingInfos': 'BuildingInfo', 'UnitInfos': 'UnitInfo', 'BonusInfos': 'BonusInfo', 'EventTriggerInfos': 'EventTriggerInfo',
             'EventInfos': 'EventInfo', 'CivicInfos': 'CivicInfo', 'CivicOptionInfos': 'CivicOptionInfo', 'TechInfos': 'TechInfo',
             'ProjectInfos': 'ProjectInfo', 'FeatureInfos': 'FeatureInfo', 'ImprovementInfos': 'ImprovementInfo', 'LeaderHeadInfos': 'LeaderHeadInfo',
             'CivilizationInfos': 'CivilizationInfo', 'PromotionInfos': 'PromotionInfo', 'ProjectInfo': 'ProjectInfo'}
    seen = {}
    for f in sorted(os.listdir(MDIR)):
        m = re.match(r'^Horizons_.*_CIV4(\w+)\.xml$', f)
        if not m or m.group(1) not in kinds:
            continue
        try:
            root = ET.parse(os.path.join(MDIR, f)).getroot()
        except ET.ParseError:
            continue
        for lst in root:
            for e in kids(lst, kinds[m.group(1)]):
                t = val(e, 'Type')
                if '_HZ_' in t:
                    seen.setdefault(m.group(1), set()).add(t)
    return dict((k, len(v)) for k, v in seen.items())


if __name__ == '__main__':
    b, tagcount = buildings()
    t = triggers()
    ev = events()
    r = resources()
    c = counts()
    m = terrains()
    x = extras()
    im = improvements()
    resource_extras(r, im)
    out = []
    for kind, ty, batch, d in b + t + ev + r + m + x + im:
        out.append('%s\t%s\t%s\t%s' % (kind, ty, batch, ';'.join('%s=%s' % (k, v) for k, v in sorted(d.items()) if v not in ('', '0', None))))
    for k in sorted(c):
        out.append('C\t%s\t-\tn=%d' % (k, c[k]))
    if FONT.get('BONUS_WHEAT'):
        out.append('C\tFontIndexWheat\t-\tn=%s' % FONT['BONUS_WHEAT'])
    io.open(os.path.join(HERE, 'r8_lists.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(out) + '\n')
    per = {}
    for kind, ty, batch, d in b:
        per[batch] = per.get(batch, 0) + 1
    print('buildings %d (%s)' % (len(b), ' '.join('%s %d' % kv for kv in sorted(per.items()))))
    print('  world wonders %d, national wonders %d, with a ConstructCondition %d, with PrereqAmountBuildings %d, river %d, coast %d, vicinity resource %d, '
          'raw vicinity %d, resource needed %d, space-only (no EARTH category) %d, free building %d, free area building %d, replaced %d, obsolete tech %d' % (
              len([1 for x in b if x[3].get('ww')]), len([1 for x in b if x[3].get('nw')]), len([1 for x in b if x[3].get('cond')]),
              len([1 for x in b if x[3].get('amount')]), len([1 for x in b if x[3].get('river') == '1']), len([1 for x in b if x[3].get('water') == '1']),
              len([1 for x in b if x[3].get('vic')]), len([1 for x in b if x[3].get('raw')]), len([1 for x in b if x[3].get('bonus') or x[3].get('orbonus')]),
              len([1 for x in b if x[3].get('cats') and 'MAPCATEGORY_EARTH' not in x[3]['cats']]), len([1 for x in b if x[3].get('free')]),
              len([1 for x in b if x[3].get('freearea')]), len([1 for x in b if x[3].get('repl')]), len([1 for x in b if x[3].get('obs')])))
    oth = {}
    for x in b:
        for o in x[3].get('other', '').split(','):
            if o:
                oth[o] = oth.get(o, 0) + 1
    print('  requirement tags the scenario does not set up: %s' % sorted(oth.items()))
    cats = {}
    for x in b:
        cats[x[3].get('cats', '(none)')] = cats.get(x[3].get('cats', '(none)'), 0) + 1
    print('  map categories: %s' % sorted(cats.items(), key=lambda kv: -kv[1])[:12])
    print('story triggers %d; map resources %d; pack Types per kind: %s' % (len(t), len(r), sorted(c.items())))
    if '--tags' in sys.argv:
        unknown = sorted((k, v) for k, v in tagcount.items() if k not in REQ_KNOWN and k not in REQ_OTHER)
        print('tags in the round-7 building files that this script does not read: %s' % unknown)

