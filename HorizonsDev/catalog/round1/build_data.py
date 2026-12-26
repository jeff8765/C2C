# Builds data.json for the Horizons catalogue page from the INSTALLED mod files.
import os, re, sys, json, glob, html, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1]
A = os.path.join(MOD, 'Assets')
HZ = os.path.join(A, 'Modules', 'Horizons')
TX = os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons')
DEV = os.path.join(MOD, 'HorizonsDev')

def strip(t): return t.split('}')[-1]
def kids(e): return [(strip(c.tag), c) for c in e]
def val(e): return (e.text or '').strip()

refs = json.load(open(os.path.join(DEV, 'tools', 'hz_refs.json'), encoding='utf-8'))
TECHS = refs['techs']; RB = refs['buildings']; ERAS = refs['eras']
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}

# ---------------------------------------------------------------- text
TXT = {}
for f in glob.glob(os.path.join(TX, '*.xml')):
    s = open(f, encoding='utf-8').read()
    for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', s, re.S):
        TXT[k] = html.unescape(v.strip())

ICON_WORD = {'RESEARCH': 'research', 'PRODUCTION': 'production', 'HAPPY': 'happiness', 'HEALTHY': 'health',
             'CULTURE': 'culture', 'FOOD': 'food', 'GOLD': 'gold'}

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[LINK=[^\]]*\]', '', t).replace('[\\LINK]', '')
    t = re.sub(r'\[COLOR_[A-Z_]+\]', '', t)
    t = t.replace('[BOLD]', '<b>').replace('[\\BOLD]', '</b>')
    t = re.sub(r'\[ICON_([A-Z]+)\]', lambda m: ICON_WORD.get(m.group(1), m.group(1).lower()), t)
    t = t.replace('%s2_city', '<i>the city</i>').replace('%s1_civ_adjective', '<i>(your)</i>').replace('%s5_building', '<i>the building</i>')
    left = re.findall(r'\[[A-Z_\\]+[=:\]]', t)
    if left: raise SystemExit('unhandled markup %r' % left)
    return t.strip()

def rich(t):
    """Civ4 pedia markup -> small HTML."""
    out = []; ul = []
    def flush():
        if ul:
            out.append('<ul>' + ''.join('<li>%s</li>' % x for x in ul) + '</ul>'); del ul[:]
    t = re.sub(r'\[PARAGRAPH:\d+\]', '[NEWLINE]', t)
    for line in t.split('[NEWLINE]'):
        line = line.strip()
        if not line: continue
        if line.startswith('[ICON_BULLET]'):
            ul.append(inline(line[len('[ICON_BULLET]'):])); continue
        flush()
        m = re.match(r'^\[BOLD\](.*?)\[\\BOLD\]$', line)
        if m and '[BOLD]' not in m.group(1): out.append('<h4>%s</h4>' % inline(m.group(1)))
        else: out.append('<p>%s</p>' % inline(line))
    flush()
    return ''.join(out)

# ---------------------------------------------------------------- names of things outside the pack
def pretty(t):
    w = t.split('_', 1)[1].replace('_', ' ').title()
    return w
NAME_OVERRIDE = {
    'MAPCATEGORY_EARTH': 'Earth', 'MAPCATEGORY_CISLUNAR': 'Cislunar space', 'MAPCATEGORY_LUNAR': 'Luna',
    'MAPCATEGORY_MARTIAN': 'Mars', 'MAPCATEGORY_VENUSIAN': 'Venus', 'MAPCATEGORY_JOVIAN': 'Jupiter and Saturn systems',
    'MAPCATEGORY_TITANIC': 'Titan', 'MAPCATEGORY_SOLAR_SYSTEM': 'Deep space',
    'TERRAIN_INNER_SOLAR_SYSTEM': 'Inner system space', 'TERRAIN_HILL': 'Hills', 'TERRAIN_PEAK': 'Peak',
    'DOMAIN_AIR': 'air', 'DOMAIN_LAND': 'land', 'DOMAIN_SEA': 'sea', 'DOMAIN_IMMOBILE': 'immobile',
    'PROPERTY_AIR_POLLUTION': 'air pollution', 'PROPERTY_WATER_POLLUTION': 'water pollution', 'PROPERTY_CRIME': 'crime',
    'PROPERTY_DISEASE': 'disease', 'PROPERTY_EDUCATION': 'education', 'PROPERTY_FLAMMABILITY': 'flammability',
    'PROPERTY_TOURISM': 'tourism',
    'SPECIALIST_GREAT_SCIENTIST': 'Great Scientist', 'UNIT_WARGALLEY': 'War Galley', 'UNIT_UBOAT': 'U-Boat', 'UNITCOMBAT_ARMOR_MODERN': 'Modern Armor',
}
UC = {'Recons': 'Recon', 'Hunters': 'Hunter', 'Gunpowders': 'Gunpowder', 'Siege Weapons': 'Siege', 'Stealths': 'Stealth',
      'Dreadnoughts': 'Dreadnought', 'Submarines': 'Submarine', 'Heals As (Naval)': 'Naval', 'Traders': 'Trade', 'Robots': 'Robot'}
def ucname(t):
    n = name(t); return UC.get(n, n)
need = set()
for f in glob.glob(os.path.join(HZ, '*.xml')):
    if 'ArtDefines' in f: continue
    for e in ET.parse(f).iter():
        t = val(e)
        if re.match(r'^(BONUS|UNIT|SPECIALIST|PROMOTION|FEATURE|TERRAIN|UNITCOMBAT)_[A-Z0-9_]+$', t) and '_HZ_' not in t:
            need.add(t)
desc_key = {}
pat = re.compile(r'<Type>(' + '|'.join(sorted(need)) + r')</Type>(.{0,1500}?)<Description>(TXT_KEY_[A-Za-z0-9_]+)</Description>', re.S)
for root in ('XML', 'Modules'):
    for dp, dn, fn in os.walk(os.path.join(A, root)):
        if 'GameText' in dp or 'Horizons' in dp: continue
        for n in fn:
            if not n.lower().endswith('.xml'): continue
            low = n.lower()
            if not any(k in low for k in ('bonusinfo', 'unitinfo', 'specialistinfo', 'promotioninfo', 'featureinfo', 'terraininfo', 'unitcombatinfo')): continue
            try: s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
            except OSError: continue
            for m in pat.finditer(s):
                if '<Type>' in m.group(2): continue
                desc_key.setdefault(m.group(1), m.group(3))
wanted = set(desc_key.values())
ext_txt = {}
tpat = re.compile(r'<Tag>(' + '|'.join(sorted(wanted)) + r')</Tag>\s*<English>(.*?)</English>', re.S) if wanted else None
for dp, dn, fn in os.walk(os.path.join(A, 'XML', 'GameText')):
    for n in fn:
        if not n.lower().endswith('.xml'): continue
        s = open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
        for m in tpat.finditer(s):
            v = m.group(2)
            if '<Text>' in v: v = re.search(r'<Text>(.*?)</Text>', v, re.S).group(1)
            ext_txt.setdefault(m.group(1), html.unescape(v.strip()))
unresolved = []
def name(t):
    if t in NAME_OVERRIDE: return NAME_OVERRIDE[t]
    if t.startswith('TECH_'):
        return TECHS[t]['desc']
    if t.startswith('BUILDING_'):
        if t in HZB: return HZB[t]
        if t in RB and RB[t].get('name'): return RB[t]['name']
        unresolved.append(t); return pretty(t)
    if t.startswith(('BONUS_HZ_', 'UNIT_HZ_')):
        return TXT['TXT_KEY_' + t]
    k = desc_key.get(t)
    if k and k in ext_txt:
        v = ext_txt[k].split(':')[0]
        v = re.sub(r'\[[^\]]*\]', '', v).strip()
        if v: return v
    unresolved.append(t)
    return pretty(t)

# ---------------------------------------------------------------- art manifest
man = json.load(open(os.path.join(DEV, 'art', 'prod', 'manifest.json'), encoding='utf-8'))
ART = {e['type']: e for e in man if e.get('type')}
icon_ids = [e['id'] for e in man if e['icon']]
ICON_IX = {i: n for n, i in enumerate(icon_ids)}

# ---------------------------------------------------------------- buildings
YN = ['food', 'production', 'commerce']
CN = ['gold', 'research', 'culture', 'espionage']
def sg(n, suffix=''):
    return ('+' + format(n, ',') if n > 0 else '−' + format(-n, ',')) + suffix
def arr(e, tag='iYield'):
    return [int(val(c)) for t, c in kids(e)]
def fmt_arr(vals, names, pct=False, div=1):
    out = []
    for v, n in zip(vals, names):
        if v:
            if div != 1:
                x = v / float(div); s = ('+%g' % x) if x > 0 else ('−%g' % -x)
            else: s = sg(v)
            out.append('%s%s %s' % (s, '%' if pct else '', n))
    return ', '.join(out)
def gp_name(u):
    n = name(u)
    return n if n.lower().startswith('great') else 'Great ' + n

SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag ConstructSound Flavors iAsset iPower '
           'fVisibilityPriority iConquestProb iCostSizeModifier iCostCountModifier iCostMaterialsModifier '
           'iCostComplexityModifier GreatPeopleUnitType iMinAreaSize iMaxGlobalInstances iMaxPlayerInstances '
           'PrereqTech iCost ObsoleteTech MapCategoryTypes'.split())

def one_building(b, batch):
    d = collections.OrderedDict(kids(b))
    T = val(d['Type'])
    eff = []; req = []; notes = []
    def many(tag, sub): return [c for t, c in kids(d[tag])] if tag in d else []
    gpu = val(d['GreatPeopleUnitType']) if 'GreatPeopleUnitType' in d else None
    for tag, e in d.items():
        v = val(e)
        if tag in SKIP: continue
        iv = int(v) if re.match(r'^-?\d+$', v) else None
        if tag == 'YieldChanges': eff.append(fmt_arr(arr(e), YN))
        elif tag == 'YieldModifiers': eff.append(fmt_arr(arr(e), YN, True) + ' in this city')
        elif tag == 'GlobalYieldModifiers': eff.append(fmt_arr(arr(e), YN, True) + ' in all cities')
        elif tag == 'CommerceChanges':
            s = fmt_arr(arr(e), CN)
            if s: eff.append(s)
        elif tag == 'CommerceChangeDoubleTimes':
            for x, n in zip(arr(e), CN):
                if x: notes.append('Its %s doubles %s years after it is built' % (n, format(x, ',')))
        elif tag == 'CommerceModifiers': eff.append(fmt_arr(arr(e), CN, True) + ' in this city')
        elif tag == 'GlobalCommerceModifiers': eff.append(fmt_arr(arr(e), CN, True) + ' in all cities')
        elif tag == 'RiverPlotYieldChanges': eff.append(fmt_arr(arr(e), YN) + ' on river plots')
        elif tag == 'iHappiness': eff.append(sg(iv) + ' happiness')
        elif tag == 'iHealth': eff.append(sg(iv) + ' health')
        elif tag == 'iGlobalHappiness': eff.append(sg(iv) + ' happiness in all cities')
        elif tag == 'iGlobalHealth': eff.append(sg(iv) + ' health in all cities')
        elif tag == 'iAreaHappiness': eff.append(sg(iv) + ' happiness in all cities on this continent')
        elif tag == 'iHappinessPercentPerPopulation': eff.append('+1 happiness per %g population' % (100.0 / iv))
        elif tag == 'iHealthPercentPerPopulation': eff.append('+1 health per %g population' % (100.0 / iv))
        elif tag == 'iGreatPeopleRateChange': eff.append('%s %s point%s per turn' % (sg(iv), gp_name(gpu) if gpu else 'Great Person', '' if abs(iv) == 1 else 's'))
        elif tag == 'iGreatPeopleRateModifier': eff.append(sg(iv, '%') + ' Great Person birth rate in this city')
        elif tag == 'iGlobalGreatPeopleRateModifier': eff.append(sg(iv, '%') + ' Great Person birth rate in all cities')
        elif tag == 'SpecialistCounts':
            for c in e:
                x = dict(kids(c)); eff.append('Can turn %s citizens into %s' % (val(x['iSpecialistCount']), name(val(x['SpecialistType'])) + 's'))
        elif tag == 'FreeSpecialistCounts':
            for c in e:
                x = dict(kids(c)); n = int(val(x['iFreeSpecialistCount'])); eff.append('%d free %s%s' % (n, name(val(x['SpecialistType'])), 's' if n > 1 else ''))
        elif tag == 'iTradeRoutes': eff.append(sg(iv) + ' trade route' + ('s' if abs(iv) > 1 else ''))
        elif tag == 'iCoastalTradeRoutes': eff.append(sg(iv) + ' trade route%s in all coastal cities' % ('s' if abs(iv) > 1 else ''))
        elif tag == 'iGlobalTradeRoutes': eff.append(sg(iv) + ' trade route%s in all cities' % ('s' if abs(iv) > 1 else ''))
        elif tag == 'iTradeRouteModifier': eff.append(sg(iv, '%') + ' trade route yield')
        elif tag == 'iForeignTradeRouteModifier': eff.append(sg(iv, '%') + ' foreign trade route yield')
        elif tag == 'iMaintenanceModifier': eff.append(sg(iv, '%') + ' city maintenance')
        elif tag == 'iGlobalMaintenanceModifier': eff.append(sg(iv, '%') + ' maintenance in all cities')
        elif tag == 'iWarWearinessModifier': eff.append(sg(iv, '%') + ' war weariness in this city')
        elif tag == 'iGlobalWarWearinessModifier': eff.append(sg(iv, '%') + ' war weariness in all cities')
        elif tag == 'iDefense': eff.append(sg(iv, '%') + ' city defence')
        elif tag == 'iBombardDefense': eff.append(sg(iv, '%') + ' resistance to bombardment')
        elif tag == 'iEspionageDefense': eff.append(sg(iv, '%') + ' defence against espionage')
        elif tag == 'iAirModifier': eff.append(sg(iv, '%') + ' damage from air attacks')
        elif tag == 'iNukeModifier': eff.append(sg(iv, '%') + ' damage from nuclear strikes')
        elif tag == 'iLineOfSight': eff.append(sg(iv) + ' line of sight from the city')
        elif tag == 'iAirUnitCapacity': eff.append(sg(iv) + ' air unit capacity')
        elif tag == 'iDCMAirbombMission': notes.append('Air-bombing mission target (class %d)' % iv)
        elif tag == 'iInvestigation': eff.append(sg(iv) + ' investigation (catching criminals)')
        elif tag == 'iFoodKept': eff.append('Keeps %d%% of stored food when the city grows' % iv)
        elif tag == 'iWorkerSpeedModifier': eff.append(sg(iv, '%') + ' worker speed')
        elif tag == 'iMilitaryProductionModifier': eff.append(sg(iv, '%') + ' military unit production')
        elif tag == 'iSpaceProductionModifier': eff.append(sg(iv, '%') + ' spaceship part production')
        elif tag == 'iFreeTechs': eff.append('Grants %d free technolog%s on completion' % (iv, 'y' if iv == 1 else 'ies'))
        elif tag == 'iRevIdxNational': eff.append(sg(iv) + ' national revolution index (negative is more stable)')
        elif tag == 'bPower': eff.append('Provides power')
        elif tag == 'bProvidesFreshWater': eff.append('Provides fresh water')
        elif tag == 'Properties':
            for c in e:
                x = dict(kids(c)); eff.append('%s %s (applied once)' % (sg(int(val(x['iPropertyValue']))), name(val(x['PropertyType']))))
        elif tag == 'PropertyManipulators':
            for c in e:
                x = dict(kids(c))
                assert val(x['PropertySourceType']) == 'PROPERTYSOURCE_CONSTANT'
                eff.append('%s %s per turn' % (sg(int(val(x['iAmountPerTurn']))), name(val(x['PropertyType']))))
        elif tag == 'ExtraFreeBonuses':
            for c in e:
                x = dict(kids(c)); eff.append('Provides %s × %s' % (val(x['iNumFreeBonuses']), name(val(x['FreeBonus']))))
        elif tag == 'BonusHealthChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s health with %s' % (sg(int(val(x['iHealthChange']))), name(val(x['BonusType']))))
        elif tag == 'BonusYieldChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s with %s' % (fmt_arr(arr(x['YieldChanges']), YN), name(val(x['BonusType']))))
        elif tag == 'BonusYieldModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s with %s' % (fmt_arr(arr(x['YieldModifiers']), YN, True), name(val(x['BonusType']))))
        elif tag == 'BonusCommercePercentChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s with %s' % (fmt_arr(arr(x['CommercePercents']), CN, div=100), name(val(x['BonusType']))))
        elif tag == 'BonusProductionModifiers':
            for c in e:
                x = dict(kids(c)); notes.append('Built %s%% faster with %s' % (val(x['iProductonModifier']), name(val(x['BonusType']))))
        elif tag == 'TechCommerceChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s once %s is known' % (fmt_arr(arr(x['CommercePercents']), CN, div=100), name(val(x['TechType']))))
        elif tag == 'BuildingHappinessChanges':
            for c in e:
                x = dict(kids(c)); eff.append('%s happiness from every %s in your empire' % (sg(int(val(x['iHappinessChange']))), name(val(x['BuildingType']))))
        elif tag == 'GlobalBuildingExtraCommerces':
            for c in e:
                x = dict(kids(c)); eff.append('%s from every %s in your empire' % (fmt_arr(arr(x['CommerceChanges']), CN), name(val(x['BuildingType']))))
        elif tag == 'GlobalBuildingProductionModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s%% faster construction of %s in all cities' % (sg(int(val(x['iProductionModifier']))), name(val(x['BuildingType']))))
        elif tag == 'FreeBuilding': eff.append('Free %s in every city' % name(v))
        elif tag == 'DomainFreeExperiences':
            for c in e:
                x = dict(kids(c)); eff.append('+%s experience for new %s units' % (val(x['iExperience']), name(val(x['DomainType']))))
        elif tag == 'UnitCombatFreeExperiences':
            for c in e:
                x = dict(kids(c)); eff.append('+%s experience for new %s units' % (val(x['iExperience']), ucname(val(x['UnitCombatType']))))
        elif tag == 'FreePromoTypes':
            for c in e:
                x = dict(kids(c)); eff.append('Free %s promotion for units built here' % name(val(x['PromotionType'])))
        elif tag == 'HealUnitCombatTypes':
            for c in e:
                x = dict(kids(c)); eff.append('%s units heal +%s%% per turn here' % (ucname(val(x['UnitCombatType'])), val(x['iHeal'])))
        elif tag == 'DomainProductionModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s production of %s units' % (sg(int(val(x['iProductionModifier'])), '%'), name(val(x['DomainType']))))
        elif tag == 'UnitCombatProdModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s production of %s units' % (sg(int(val(x['iUnitCombatProdModifier'])), '%'), ucname(val(x['UnitCombatProd']))))
        elif tag == 'UnitProductionModifiers':
            for c in e:
                x = dict(kids(c)); eff.append('%s production of %s' % (sg(int(val(x['iProductionModifier'])), '%'), name(val(x['UnitType']))))
        # ---- requirements
        elif tag == 'Bonus': req.append('Resource: ' + name(v))
        elif tag == 'PrereqBonuses': req.append('One of the resources: ' + ', '.join(name(val(c)) for c in e))
        elif tag == 'PrereqInCityBuildings': req.append('In the city: ' + ', '.join(name(val(c)) for c in e))
        elif tag == 'PrereqOrBuildings': req.append('In the city, one of: ' + ', '.join(name(val(c)) for c in e))
        elif tag == 'PrereqNotInCityBuildings': req.append('Not in a city with: ' + ', '.join(name(val(c)) for c in e))
        elif tag == 'PrereqAmountBuildings':
            ps = []
            for c in e:
                x = dict(kids(c)); n = int(val(x['iNumBuildingNeeded'])); ps.append(('%d × ' % n if n > 1 else '') + name(val(x['BuildingType'])))
            req.append('In your empire: ' + ', '.join(ps))
        elif tag == 'PrereqOrTerrain':
            req.append('Terrain at or beside the city: ' + ' or '.join(name(val(dict(kids(c))['TerrainType'])) for c in e))
        elif tag == 'PrereqOrFeature':
            req.append('Feature near the city: ' + ' or '.join(name(val(dict(kids(c))['FeatureType'])) for c in e))
        elif tag == 'bPrereqPower': req.append('Electric power')
        elif tag == 'bRiver': req.append('City beside a river')
        elif tag == 'bWater': req.append('Coastal city')
        elif tag == 'iPrereqPopulation': req.append('City population %d or more' % iv)
        elif tag == 'iCitiesPrereq': req.append('At least %d cities' % iv)
        elif tag == 'ReplacementBuildings': notes.append('Replaced by: ' + ', '.join(name(val(c)) for c in e))
        elif tag == 'ObsoletesToBuilding': notes.append('Turns into %s when obsolete' % name(v))
        elif tag == 'bNukeImmune': notes.append('Survives nuclear strikes')
        elif tag == 'bNeverCapture': notes.append('Destroyed if the city is captured')
        elif tag == 'bTeamShare': notes.append('Shared with team-mates')
        elif tag == 'iHurryCostModifier':
            if iv > 100: notes.append('Costs about %g× the usual gold to hurry' % (iv / 100.0))
        else:
            raise SystemExit('unhandled tag %s in %s' % (tag, T))
    eff = [x for x in eff if x and not x.startswith(' ')]
    tech = val(d['PrereqTech']); ti = TECHS[tech]
    cls = 'WW' if 'iMaxGlobalInstances' in d and int(val(d['iMaxGlobalInstances'])) > 0 else ('NW' if 'iMaxPlayerInstances' in d and int(val(d['iMaxPlayerInstances'])) > 0 else 'B')
    art = ART.get(T, {})
    aid = art.get('id')
    obs = val(d['ObsoleteTech']) if 'ObsoleteTech' in d else None
    rec = {
        'id': T, 'n': TXT[val(d['Description'])], 'cls': cls, 'batch': batch,
        'era': ERAS.index(ti['era']), 'tech': ti['desc'], 'tx': ti['x'], 'cost': int(val(d['iCost'])),
        'ic': ICON_IX.get(aid, -1) if art.get('icon') else -1, 'sp': aid if art.get('splash') else None,
        'where': [name(val(c)) for c in d['MapCategoryTypes']],
        'eff': eff, 'req': req, 'notes': notes,
        'obs': (TECHS[obs]['desc'] if obs else None),
        'strat': inline(TXT[val(d['Strategy'])]), 'pedia': rich(TXT[val(d['Civilopedia'])]),
    }
    # raw links for sets / trade chains
    rec['_amount'] = [(val(dict(kids(c))['BuildingType']), int(val(dict(kids(c))['iNumBuildingNeeded']))) for c in d['PrereqAmountBuildings']] if 'PrereqAmountBuildings' in d else []
    rec['_gives'] = [val(dict(kids(c))['FreeBonus']) for c in d['ExtraFreeBonuses']] if 'ExtraFreeBonuses' in d else []
    uses = set()
    if 'Bonus' in d: uses.add(val(d['Bonus']))
    if 'PrereqBonuses' in d: uses.update(val(c) for c in d['PrereqBonuses'])
    for tg in ('BonusHealthChanges', 'BonusYieldChanges', 'BonusYieldModifiers', 'BonusCommercePercentChanges', 'BonusProductionModifiers'):
        if tg in d: uses.update(val(dict(kids(c))['BonusType']) for c in d[tg])
    rec['_uses'] = sorted(uses)
    return rec

# names of pack buildings first (needed by name())
HZB = {}
bfiles = sorted(glob.glob(os.path.join(HZ, '*_CIV4BuildingInfos.xml')))
for f in bfiles:
    for b in ET.parse(f).getroot().iter():
        if strip(b.tag) == 'BuildingInfo':
            d = dict(kids(b)); HZB[val(d['Type'])] = TXT[val(d['Description'])]
buildings = []
for f in bfiles:
    batch = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(f)).group(1)
    for b in ET.parse(f).getroot().iter():
        if strip(b.tag) == 'BuildingInfo': buildings.append(one_building(b, batch))
COLL = {'HP': 'history', 'HA': 'history', 'HC': 'history', 'HR': 'history', 'HI': 'history', 'HT': 'history', 'HN': 'history',
        'HL': 'legacy', 'IG': 'ice', 'RS': 'trade'}
for b in buildings: b['coll'] = COLL[b['batch']]
buildings.sort(key=lambda b: (b['era'], b['tx'], b['n']))
BIX = {b['id']: b for b in buildings}

# ---------------------------------------------------------------- legacy sets
sets = []
for b in buildings:
    if b['batch'] != 'HL': continue
    mem = []
    for t, n in b['_amount']:
        m = BIX.get(t)
        mem.append({'id': t, 'n': name(t), 'ic': m['ic'] if m else -1, 'own': bool(m), 'cnt': n,
                    'obs': (m['obs'] if m else None), 'era': (m['era'] if m else None)})
    sets.append({'id': b['id'], 'members': mem})

# ---------------------------------------------------------------- trade goods
bonuses = []
for e in ET.parse(os.path.join(HZ, 'Horizons_RS_CIV4BonusInfos.xml')).getroot().iter():
    if strip(e.tag) != 'BonusInfo': continue
    d = dict(kids(e)); T = val(d['Type']); art = ART.get(T, {})
    bonuses.append({
        'id': T, 'n': TXT[val(d['Description'])], 'ic': ICON_IX.get(art.get('id'), -1),
        'reveal': TECHS[val(d['TechReveal'])]['desc'], 'era': ERAS.index(TECHS[val(d['TechReveal'])]['era']),
        'health': int(val(d['iHealth'])) if 'iHealth' in d else 0, 'happy': int(val(d['iHappiness'])) if 'iHappiness' in d else 0,
        'pedia': rich(TXT[val(d['Civilopedia'])]),
        'makers': [b['id'] for b in buildings if T in b['_gives']],
        'users': [b['id'] for b in buildings if T in b['_uses']],
    })

# ---------------------------------------------------------------- units
units = []
for e in ET.parse(os.path.join(HZ, 'Horizons_UN_CIV4UnitInfos.xml')).getroot().iter():
    if strip(e.tag) != 'UnitInfo': continue
    d = dict(kids(e)); T = val(d['Type']); art = ART.get(T, {})
    g = lambda k, dflt=0: int(val(d[k])) if k in d else dflt
    tech = TECHS[val(d['PrereqTech'])]
    flags = []
    if g('bOnlyDefensive'): flags.append('Can only defend')
    if g('bIgnoreBuildingDefense'): flags.append('Ignores building defences')
    if g('bCanMoveImpassable'): flags.append('Crosses impassable plots')
    if g('bRivalTerritory'): flags.append('May enter rival territory')
    if g('bPillage'): flags.append('Can pillage')
    if g('bNoCapture'): flags.append('Cannot capture cities')
    if g('bMilitaryHappiness'): flags.append('Counts for military happiness')
    stats = []
    if g('iCombat'): stats.append(['Strength', str(g('iCombat'))])
    stats.append(['Moves', str(g('iMoves'))])
    stats.append(['Cost', format(g('iCost'), ',')])
    if g('iCityAttack'): stats.append(['City attack', sg(g('iCityAttack'), '%')])
    if g('iCityDefense'): stats.append(['City defence', sg(g('iCityDefense'), '%')])
    if g('iChanceFirstStrikes'): stats.append(['First-strike chances', str(g('iChanceFirstStrikes'))])
    if g('iCollateralDamage'): stats.append(['Collateral damage', '%d%% (max %d%%, %d units)' % (g('iCollateralDamage'), g('iCollateralDamageLimit'), g('iCollateralDamageMaxUnits'))])
    if g('iWithdrawalProb'): stats.append(['Withdrawal', '%d%%' % g('iWithdrawalProb')])
    if g('iEarlyWithdraw'): stats.append(['Early withdrawal', '%d%%' % g('iEarlyWithdraw')])
    if g('iPursuit'): stats.append(['Pursuit', '%d%%' % g('iPursuit')])
    if g('iCombatLimit') and g('iCombatLimit') != 100: stats.append(['Damage limit', '%d%%' % g('iCombatLimit')])
    if g('iBaseFoodChange'): stats.append(['Delivers', format(g('iBaseFoodChange'), ',') + ' food (scaled by game speed)'])
    if 'UnitCombatMods' in d:
        for c in d['UnitCombatMods']:
            x = dict(kids(c)); stats.append(['vs ' + ucname(val(x['UnitCombatType'])), sg(int(val(x['iUnitCombatMod'])), '%')])
    if 'FreePromotions' in d:
        stats.append(['Starts with', ', '.join(name(val(dict(kids(c))['PromotionType'])) for c in d['FreePromotions'])])
    deliver = None
    if 'Actions' in d:
        for c in d['Actions'].iter():
            if strip(c.tag) == 'Constant': deliver = int(val(c))
        if deliver: stats.append(['Delivers', format(deliver, ',') + ' production (scaled with game costs)'])
    built = []
    if 'PrereqAndBuildings' in d: built.append('needs ' + ', '.join(name(val(c)) for c in d['PrereqAndBuildings']))
    if 'PrereqOrBuildings' in d: built.append('one of ' + ', '.join(name(val(c)) for c in d['PrereqOrBuildings']))
    units.append({
        'id': T, 'n': TXT[val(d['Description'])], 'ic': ICON_IX.get(art.get('id'), -1),
        'tech': tech['desc'], 'era': ERAS.index(tech['era']), 'kind': ucname(val(d['Combat'])),
        'stats': stats, 'flags': flags, 'built': built, 'where': [name(val(c)) for c in d['MapCategoryTypes']],
        'help': rich(TXT[val(d['Help'])]) if 'Help' in d else '',
        'strat': inline(TXT.get('TXT_KEY_' + T + '_STRATEGY', '')), 'pedia': rich(TXT[val(d['Civilopedia'])]),
    })

# ---------------------------------------------------------------- events
EV = {}
for e in ET.parse(os.path.join(HZ, 'Horizons_EV_CIV4EventInfos.xml')).getroot().iter():
    if strip(e.tag) == 'EventInfo': EV[val(dict(kids(e))['Type'])] = e
def ev_effects(e, depth=0):
    d = dict(kids(e)); out = []
    g = lambda k: int(val(d[k])) if k in d else 0
    if g('iGold'):
        a = g('iGold'); r = g('iRandomGold')
        s = (sg(a) if not r else ('%s to %s' % (sg(a), sg(a + r if a > 0 else a - r)))) + ' gold'
        if g('bGameSpeedScale'): s += ' (scaled by game speed)'
        out.append(s)
    if g('iCulture'): out.append(sg(g('iCulture')) + ' culture in the city')
    if g('iHappy'): out.append(sg(g('iHappy')) + ' happiness in the city, permanently')
    if g('iHealth'): out.append(sg(g('iHealth')) + ' health in the city, permanently')
    if g('iHappyTurns'): out.append('+1 happiness in the city for %d turns' % g('iHappyTurns'))
    if g('iHurryAnger'): out.append('%d dose%s of hurry anger in the city' % (g('iHurryAnger'), 's' if g('iHurryAnger') > 1 else ''))
    if g('iPopulationChange'): out.append(sg(g('iPopulationChange')) + ' population')
    if g('iRevoltTurns'): out.append('%d turn%s of disorder in the city' % (g('iRevoltTurns'), 's' if g('iRevoltTurns') > 1 else ''))
    if g('iTechPercent'): out.append('%s%% of the cost of a technology you are able to research' % sg(g('iTechPercent')))
    if g('bGoldenAge'): out.append('Starts a golden age')
    if 'BuildingExtraCommerces' in d:
        for c in d['BuildingExtraCommerces']:
            x = dict(kids(c)); out.append('%s %s from the %s in the city' % (sg(int(val(x['iExtraCommerce']))), val(x['CommerceType']).split('_')[1].lower(), name(val(x['Building']))))
    if 'BuildingExtraYields' in d:
        for c in d['BuildingExtraYields']:
            x = dict(kids(c)); out.append('%s %s from the %s in the city' % (sg(int(val(x['iExtraYield']))), val(x['YieldType']).split('_')[1].lower(), name(val(x['Building']))))
    if 'FreeSpecialistCounts' in d:
        for c in d['FreeSpecialistCounts']:
            x = dict(kids(c)); n = int(val(x['iFreeSpecialistCount'])); out.append('%d free %s%s in the city' % (n, name(val(x['SpecialistType'])), 's' if n > 1 else ''))
    if 'AdditionalEvents' in d and depth == 0:
        for c in d['AdditionalEvents']:
            x = dict(kids(c)); sub = ev_effects(EV[val(x['Event'])], 1)
            out.append('%s%% chance of a follow-up: %s' % (val(x['iEventChance']), '; '.join(sub) if sub else 'no further effect'))
    if 'PrereqTech' in d: out.append('Offered only with ' + name(val(d['PrereqTech'])))
    known = set('Type Description bPickCity Button iAIValue LocalInfoText iGold iRandomGold bGameSpeedScale iCulture iHappy iHealth iHappyTurns iHurryAnger iPopulationChange iRevoltTurns iTechPercent bGoldenAge BuildingExtraCommerces BuildingExtraYields FreeSpecialistCounts AdditionalEvents PrereqTech'.split())
    extra = set(d) - known
    if extra: raise SystemExit('unhandled event tags %s' % extra)
    return out
events = []
for e in ET.parse(os.path.join(HZ, 'Horizons_EV_CIV4EventTriggerInfos.xml')).getroot().iter():
    if strip(e.tag) != 'EventTriggerInfo': continue
    d = dict(kids(e)); T = val(d['Type'])
    g = lambda k: int(val(d[k])) if k in d else 0
    art = os.path.splitext(os.path.basename(val(d['EventArt'])))[0]
    reqb = [val(c) for c in d['BuildingsRequired']]
    text = TXT[val(list(d['TriggerTexts'].iter())[2])] if False else None
    for c in d['TriggerTexts'].iter():
        if strip(c.tag) == 'Text': text = TXT[val(c)]
    news = TXT[val(list(d['WorldNewsTexts'])[0])]
    w = g('iWeight')
    kind = 'chronicle' if w == -1 else ('wonder' if all(('_HZ_' in b or '_FB' in b) for b in reqb) and len(reqb) == 1 and (BIX.get(reqb[0], {}).get('cls') in ('WW', 'NW') or RB.get(reqb[0], {}).get('cls') in ('WW', 'NW')) else 'hazard')
    choices = []
    for c in d['Events']:
        ev = EV[val(c)]; choices.append({'t': inline(TXT[val(dict(kids(ev))['Description'])]), 'eff': ev_effects(ev)})
    events.append({
        'id': T, 'title': T.replace('EVENTTRIGGER_HZ_', '').replace('_', ' ').title().replace('Habitat Ai', 'Habitat AI').replace('Helium3', 'Helium-3'), 'art': art, 'kind': kind,
        'text': inline(text), 'news': inline(news), 'weight': w, 'recurring': bool(g('bRecurring')),
        'minpop': g('iMinPopulation'), 'obs': [name(val(c)) for c in d['ObsoleteTechs']] if 'ObsoleteTechs' in d else [],
        'req': [name(b) for b in reqb], 'choices': choices,
    })

# ---------------------------------------------------------------- pedia pages and hints
pages = []
for fn in ('Horizons_XX_CIV4NewConceptInfos.xml', 'Horizons_PD_CIV4NewConceptInfos.xml'):
    for e in ET.parse(os.path.join(HZ, fn)).getroot().iter():
        if strip(e.tag) != 'NewConceptInfo': continue
        d = dict(kids(e))
        pages.append({'id': val(d['Type']), 'grp': 'XX' if '_XX_' in fn else 'PD', 't': TXT[val(d['Description'])], 'h': rich(TXT[val(d['Civilopedia'])])})
hints = []
for fn in ('Horizons_XX_CIV4Hints.xml', 'Horizons_PD_CIV4Hints.xml'):
    for e in ET.parse(os.path.join(HZ, fn)).getroot().iter():
        if strip(e.tag) == 'Description': hints.append(inline(TXT[val(e)]))

# ---------------------------------------------------------------- FutureBuildings wonders that gained a splash
fb = [{'id': e['id'], 'n': e['name'], 'cls': e['cls']} for e in man if e['kind'] == 'splash_only']

# ---------------------------------------------------------------- the generated Sol map (Standard, seed 1)
rows = [l.rstrip('\n') for l in open(os.path.join(DEV, 'mapfix', 'v2', 'proofs', 'map_standard_seed1.txt'), encoding='utf-8')]
maprows = [l.ljust(152) for l in rows if len(l.rstrip()) > 100 and not l.startswith(('Legend', 'Space', 'Bodies', 'Features', 'Generated', ' '))]
maprows = [l for l in rows[-152:]]
assert len(maprows) == 152 and all(len(l) <= 152 for l in maprows), (len(maprows), max(len(l) for l in maprows))
maprows = [l.ljust(152) for l in maprows]

for b in buildings:
    for k in ('_amount', '_gives', '_uses'): del b[k]

data = {
    'eras': [ERA_NAME[e] for e in ERAS[:11]],
    'buildings': buildings, 'sets': sets, 'bonuses': bonuses, 'units': units, 'events': events,
    'pages': pages, 'hints': hints, 'fb': fb, 'map': maprows,
    'icons': {'cols': 16, 'n': len(icon_ids)},
    'textKeys': len(TXT),
}
json.dump(data, open(os.path.join(HERE, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump({'icons': icon_ids, 'splash': sorted(set([b['sp'] for b in buildings if b['sp']] + [x['id'] for x in fb])),
           'event': sorted(set(e['art'] for e in events))}, open(os.path.join(HERE, 'images.json'), 'w'))
print('buildings', len(buildings), collections.Counter(b['cls'] for b in buildings), collections.Counter(b['coll'] for b in buildings))
print('sets', len(sets), 'bonuses', len(bonuses), 'units', len(units), 'events', len(events), collections.Counter(e['kind'] for e in events))
print('pages', len(pages), 'hints', len(hints), 'fb', len(fb), 'text keys', len(TXT))
print('unresolved names:', sorted(set(unresolved)))
print('size', os.path.getsize(os.path.join(HERE, 'data.json')))
