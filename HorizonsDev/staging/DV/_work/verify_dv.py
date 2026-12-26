# -*- coding: ascii -*-
"""Checker of batch DV (round 8, destiny "the Voyage").   python verify_dv.py

Reads the GENERATED files (never the generator's tables) and checks the rules of this batch that the general
validator cannot know. The design is restated here on purpose.

 1. stations: fixed Types and names (guide 5.2), thresholds, marker / National Wonder / finale rules, no VictoryPrereq
 2. the seedships are batch AX's worldships with other names and numbers only: every UnitInfo, the outcome, the art
    defines and every embedded Python block are compared element by element with AX's staged files
 3. the six Departure Halls: the Type form batch DA's data generator expects (BUILDING_HZ_DEPARTURE_<STAR>), AX's hall
    rule and AX's effect formula
 4. costs at the cost table (cost_col of TECH_PLAN_R8.tsv), space buildings unbuyable, projects x8
 5. the chronicle events and the Epilogue (guide 5.1 / 5.3, the event gotchas of rounds 1-5)
 6. the megaproject chain (template 8d)
 7. texts (every key referenced exists, ASCII, no percent sign), techs_DV.tsv against the plan, art rows
Exit code 1 on any failure.
"""
import csv, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
DV = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DV))
AXD = os.path.join(HZ, 'staging', 'AX')
MODH = os.path.join(DV, 'Modules', 'Horizons')
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())

N = [0]
BAD = []


def check(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
        print('  FAIL  ' + what)


def ln(e):
    return e.tag.split('}')[-1] if isinstance(e.tag, str) else ''


def kid(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def txt(e, name):
    c = kid(e, name)
    return c.text.strip() if c is not None and c.text else None


def vals(e, name):
    c = kid(e, name)
    return [x.text.strip() for x in c if isinstance(x.tag, str)] if c is not None else []


def load(path, entry):
    root = etree.parse(path).getroot()
    return [x for x in root.iter() if ln(x) == entry]


# ------------------------------------------------------------------------------------------------ the design
VICTORY = 'VICTORY_HZ_VOYAGE'
STATIONS = [('BUILDING_HZ_VOYAGE_CARTOGRAPHY', 'Institute of Stellar Cartography', 'NW'),
            ('BUILDING_HZ_VOYAGE_PRECURSORS', 'Precursor Probe Program', 'NW'),
            ('BUILDING_HZ_VOYAGE_FLEET_AWAY', 'The Fleet Is Away', 'MARKER'),
            ('BUILDING_HZ_VOYAGE_LANDFALL', 'Word of Landfall', 'MARKER'),
            ('BUILDING_HZ_VOYAGE_FINALE', 'Beacon of the Daughter Worlds', 'FINALE')]
REWARD = 'BUILDING_HZ_VOYAGE_LONG_CONVERSATION'
SOL_ALL = {'MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
           'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC'}
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
# AX ship i -> DV ship i: (AX key, n, star, ly, years) -> (DV key, n, star, ly, years, tech, cost, culture, python name)
AX_SHIPS = [('ALPHA_CENTAURI', 20, 'Alpha Centauri', '4.37', 250), ('BARNARDS_STAR', 24, "Barnard's Star", '5.96', 300),
            ('EPSILON_ERIDANI', 28, 'Epsilon Eridani', '10.5', 420), ('ROSS_128', 32, 'Ross 128', '11.0', 440),
            ('TAU_CETI', 36, 'Tau Ceti', '11.9', 400), ('TEEGARDENS_STAR', 40, "Teegarden's Star", '12.5', 420)]
DV_SHIPS = [('LALANDE_21185', 10, 'Lalande 21185', '8.3', 200, 'TECH_HZ_EMBRYO_COLONIZATION', 12000, 6000, 'HzDvDepartLalande21185'),
            ('GLIESE_1061', 12, 'Gliese 1061', '12.0', 280, 'TECH_HZ_INTERSTELLAR_DECELERATION', 14000, 7000, 'HzDvDepartGliese1061'),
            ('LUYTENS_STAR', 12, "Luyten's Star", '12.3', 290, 'TECH_ECOSYNTHESIS', 17000, 8000, 'HzDvDepartLuytensStar'),
            ('WOLF_1061', 14, 'Wolf 1061', '14.1', 340, 'TECH_PLANET_ENGINEERING', 19000, 9000, 'HzDvDepartWolf1061'),
            ('GLIESE_1002', 16, 'Gliese 1002', '15.8', 380, 'TECH_ARTIFICIAL_PLANETS', 20000, 10000, 'HzDvDepartGliese1002'),
            ('TRAPPIST_1', 18, 'TRAPPIST-1', '40.7', 970, 'TECH_STELLAR_COMPUTING', 21000, 11000, 'HzDvDepartTrappist1')]
AX_NEWS = 'TXT_KEY_HZ_AX_DEPARTURE_NEWS'
DV_NEWS = 'TXT_KEY_HZ_DV_DEPARTURE_NEWS'

plan = {}
with io.open(PLAN, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        plan[r['type']] = r
DV_TECHS = [t for t, r in plan.items() if r.get('thread') == 'DV']


def cost_of(tech, mult):
    return COST_BASE[int(plan[tech]['cost_col'])] * mult


# ------------------------------------------------------------------------------------------------ texts
gt = etree.parse(os.path.join(DV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DV_CIV4GameText.xml')).getroot()
TEXT = {}
for t in gt:
    if ln(t) == 'TEXT':
        TEXT[txt(t, 'Tag')] = kid(t, 'English').text or ''
print('== texts: %d keys' % len(TEXT))
for k, v in TEXT.items():
    check(re.sub(r'%[sd]\d+_[a-z_]+', '', v).find('%') < 0, '%s: no bare percent sign' % k)
    try:
        v.encode('ascii')
        ok = True
    except UnicodeError:
        ok = False
    check(ok, '%s: ASCII only' % k)

# ------------------------------------------------------------------------------------------------ 1. stations
print('== 1. stations')
blds = load(os.path.join(MODH, 'Horizons_DV_CIV4BuildingInfos.xml'), 'BuildingInfo')
B = dict((txt(b, 'Type'), b) for b in blds)
for t, name, kind in STATIONS:
    b = B.get(t)
    check(b is not None, '%s staged' % t)
    if b is None:
        continue
    check(TEXT.get(txt(b, 'Description')) == name, '%s: display name "%s" (guide 5.2)' % (t, name))
    th = kid(b, 'VictoryThresholds')
    rows = [(txt(x, 'VictoryType'), txt(x, 'iThreshold')) for x in th] if th is not None else []
    check(rows == [(VICTORY, '1')], '%s: VictoryThreshold %s 1 and nothing else' % (t, VICTORY))
    check(kid(b, 'VictoryPrereq') is None, '%s: no VictoryPrereq' % t)
    cats = set(vals(b, 'MapCategoryTypes'))
    if kind == 'MARKER':
        check(txt(b, 'iCost') == '-1' and kid(b, 'PrereqTech') is None and txt(b, 'bNeverCapture') == '1'
              and txt(b, 'bNukeImmune') == '1' and txt(b, 'Help') is not None and cats == SOL_ALL
              and kid(b, 'iMaxGlobalInstances') is None,
              '%s: marker - iCost -1, no PrereqTech, bNeverCapture, bNukeImmune, Help, every Sol category, no world limit' % t)
        check(len(TEXT.get(txt(b, 'Help'), '')) > 80, '%s: the help text states the condition' % t)
    if kind == 'NW':
        check(txt(b, 'iMaxPlayerInstances') == '1' and txt(b, 'bNeverCapture') == '1' and txt(b, 'bForceNoPrereqScaling') == '1'
              and txt(b, 'iHurryCostModifier') == '10000', '%s: National Wonder, bNeverCapture, no prerequisite scaling, unbuyable' % t)
    if kind == 'FINALE':
        c = int(txt(b, 'iCost'))
        check(txt(b, 'iMaxGlobalInstances') == '1' and 100000 <= c <= 200000 and txt(b, 'iHurryCostModifier') == '10000'
              and txt(b, 'MovieDefineTag') and txt(b, 'bForceNoPrereqScaling') == '1',
              '%s: World Wonder of %d, iHurryCostModifier 10000, splash, no prerequisite scaling' % (t, c))
pab = lambda b: [(txt(x, 'BuildingType'), txt(x, 'iNumBuildingNeeded')) for x in kid(b, 'PrereqAmountBuildings')] \
    if kid(b, 'PrereqAmountBuildings') is not None else []
check(pab(B['BUILDING_HZ_VOYAGE_CARTOGRAPHY']) == [('BUILDING_HZ_CAPSTONE_LENS', '1'), ('BUILDING_HZ_CAPSTONE_WING', '1')],
      'station 1 needs the capstones of the Lens and the Wing, one each')
check(txt(B['BUILDING_HZ_VOYAGE_CARTOGRAPHY'], 'PrereqTech') == 'TECH_HZ_EXO_EARTH_IMAGING', 'station 1 on Exo-Earth Imaging')
check(pab(B['BUILDING_HZ_VOYAGE_PRECURSORS']) == [('BUILDING_HZ_VOYAGE_CARTOGRAPHY', '1')], 'station 2 needs station 1')
check(txt(B['BUILDING_HZ_VOYAGE_PRECURSORS'], 'PrereqTech') == 'TECH_HZ_INTERSTELLAR_PRECURSORS', 'station 2 on Interstellar Precursors')
check(sorted(pab(B['BUILDING_HZ_VOYAGE_FINALE'])) == sorted((s[0], '1') for s in STATIONS[:4]), 'the finale needs stations 1-4, one each')
for t, b in B.items():
    if t not in [s[0] for s in STATIONS]:
        check(kid(b, 'VictoryThresholds') is None and kid(b, 'VictoryPrereq') is None, '%s: no threshold, no VictoryPrereq' % t)
r = B.get(REWARD)
check(r is not None and txt(r, 'iCost') == '-1' and kid(r, 'PrereqTech') is None and txt(r, 'bNeverCapture') == '1'
      and kid(r, 'iMaxGlobalInstances') is None, 'the Epilogue reward is event-only (iCost -1, no technology), not a World Wonder')
check(r is not None and kid(r, 'iTechPercent') is None and 'iFreeTechs' not in [ln(x) for x in r], 'the reward gives no free technology')

# ------------------------------------------------------------------------------------------------ 2. seedships = AX pattern
print('== 2. seedships against batch AX')
ax_units = load(os.path.join(AXD, 'Modules', 'Horizons', 'Horizons_AX_CIV4UnitInfos.xml'), 'UnitInfo')
dv_units = load(os.path.join(MODH, 'Horizons_DV_CIV4UnitInfos.xml'), 'UnitInfo')
check(len(ax_units) == 6 and len(dv_units) == 6, 'six worldships in AX, six seedships in DV')


def flat(e, path=''):
    out = []
    for c in e:
        if not isinstance(c.tag, str):
            continue
        p = path + '/' + ln(c)
        if len(c):
            out += flat(c, p)
        else:
            out.append((p, (c.text or '').strip() if ln(c) != 'Python' else c.text))
    return out


def ax_to_dv_python(code, a, d):
    akey, an, astar, aly, ayears = a
    dkey, dn, dstar, dly, dyears = d[:5]
    reps = [(AX_NEWS, DV_NEWS),
            ("tr.getText('TXT_KEY_UNIT_HZ_WORLDSHIP_%s', ()), city.getName(), %d, u\"%s\", u\"%s\", %d))" % (akey, an, astar, aly, ayears),
             "tr.getText('TXT_KEY_UNIT_HZ_SEEDSHIP_%s', ()), city.getName(), %d, u\"%s\", u\"%s\", %d))" % (dkey, dn, dstar, dly, dyears)),
            ('return city.getPopulation() - %d >= 100' % an, 'return city.getPopulation() - %d >= 100' % dn),
            ('if 100 > city.getPopulation() - %d:' % an, 'if 100 > city.getPopulation() - %d:' % dn),
            ('city.changePopulation(-%d)' % an, 'city.changePopulation(-%d)' % dn),
            ("getInfoTypeForString('BUILDING_HZ_DEPARTURE_%s')" % akey, "getInfoTypeForString('BUILDING_HZ_DEPARTURE_%s')" % dkey),
            ('return u"%d citizens leave for %s for good (100 must stay); the %s Departure Hall rises here' % (an, astar, astar),
             'return u"%d citizens leave for %s for good (100 must stay); the %s Departure Hall rises here' % (dn, dstar, dstar)),
            ('return u"%d citizens leave for %s for good"' % (an, astar), 'return u"%d citizens leave for %s for good"' % (dn, dstar))]
    for x, y in reps:
        if code.count(x) != 1:
            return None
        code = code.replace(x, y)
    return code


for a, d, ua, ud in zip(AX_SHIPS, DV_SHIPS, ax_units, dv_units):
    dkey = d[0]
    fa, fd = flat(ua), flat(ud)
    check([p for p, v in fa] == [p for p, v in fd], '%s: the same elements in the same order as AX\'s %s' % (dkey, a[0]))
    allowed = {'/Type': ('UNIT_HZ_WORLDSHIP_' + a[0], 'UNIT_HZ_SEEDSHIP_' + dkey),
               '/Description': ('TXT_KEY_UNIT_HZ_WORLDSHIP_' + a[0], 'TXT_KEY_UNIT_HZ_SEEDSHIP_' + dkey),
               '/Help': ('TXT_KEY_UNIT_HZ_WORLDSHIP_%s_HELP' % a[0], 'TXT_KEY_UNIT_HZ_SEEDSHIP_%s_HELP' % dkey),
               '/Civilopedia': ('TXT_KEY_UNIT_HZ_WORLDSHIP_%s_PEDIA' % a[0], 'TXT_KEY_UNIT_HZ_SEEDSHIP_%s_PEDIA' % dkey),
               '/UnitMeshGroups/UnitMeshGroup/EarlyArtDefineTag': ('ART_DEF_UNIT_HZ_WORLDSHIP_' + a[0], 'ART_DEF_UNIT_HZ_SEEDSHIP_' + dkey),
               '/Actions/Action/ActionOutcomes/Outcome/OutcomeType': ('OUTCOME_HZ_WORLDSHIP_DEPART', 'OUTCOME_HZ_SEEDSHIP_DEPART')}
    diffs = []
    for (p, va), (p2, vd) in zip(fa, fd):
        if p in allowed:
            if (va, vd) != allowed[p]:
                diffs.append('%s %s -> %s' % (p, va, vd))
        elif p == '/PrereqTech':
            if vd != d[5]:
                diffs.append('PrereqTech %s' % vd)
        elif p == '/iCost':
            if vd != str(d[6]) or int(vd) >= int(va):
                diffs.append('iCost %s (AX %s)' % (vd, va))
        elif p.endswith('/Adapt/Constant'):
            if vd != str(d[7]):
                diffs.append('culture %s' % vd)
        elif p.endswith('/PythonName'):
            if vd != d[8]:
                diffs.append('PythonName %s' % vd)
        elif p.endswith('/Python'):
            if ax_to_dv_python(va, a, d) != vd:
                diffs.append('Python block differs from AX\'s beyond names and numbers')
        elif va != vd:
            diffs.append('%s: AX %s, DV %s' % (p, va, vd))
    check(not diffs, '%s: identical to AX\'s %s except names, technology, cost (lower), culture and the Python constants%s'
          % (dkey, a[0], (': ' + '; '.join(diffs)) if diffs else ''))
    check(ln(ud[1]) == 'iMaxGlobalInstances' and txt(ud, 'iMaxGlobalInstances') == '1', '%s: world limit right after Type' % dkey)
    check(TEXT.get('TXT_KEY_UNIT_HZ_SEEDSHIP_' + dkey) == 'Seedship ' + d[2], '%s: display name Seedship %s' % (dkey, d[2]))
ao = load(os.path.join(AXD, 'Modules', 'Horizons', 'Horizons_AX_CIV4OutcomeInfos.xml'), 'OutcomeInfo')[0]
do = load(os.path.join(MODH, 'Horizons_DV_CIV4OutcomeInfos.xml'), 'OutcomeInfo')
check(len(do) == 1 and [p for p, v in flat(ao)] == [p for p, v in flat(do[0])]
      and [v for p, v in flat(ao)][3:] == [v for p, v in flat(do[0])][3:]
      and txt(do[0], 'Type') == 'OUTCOME_HZ_SEEDSHIP_DEPART', 'the outcome has exactly the tags and territory flags of AX\'s')
aa = load(os.path.join(AXD, 'Modules', 'Horizons', 'Horizons_AX_CIV4ArtDefines_Unit.xml'), 'UnitArtInfo')
da = load(os.path.join(MODH, 'Horizons_DV_CIV4ArtDefines_Unit.xml'), 'UnitArtInfo')
for x, y, d in zip(aa, da, DV_SHIPS):
    fx, fy = flat(x), flat(y)
    dif = [p for (p, a1), (p2, b1) in zip(fx, fy) if a1 != b1 and p not in ('/Type', '/Button', '/fScale')]
    check(len(fx) == len(fy) and not dif and txt(y, 'Type') == 'ART_DEF_UNIT_HZ_SEEDSHIP_' + d[0] and txt(y, 'fScale') == '0.65',
          '%s: art define = AX\'s with its own button and the core Seedship scale 0.65' % d[0])
check(not os.path.exists(os.path.join(MODH, 'Horizons_DV_CIV4MissionInfos.xml')), 'no new mission: the seedships use AX\'s MISSION_HZ_DEPART')
for d in DV_SHIPS:
    p = os.path.join(DV, 'py_check', d[8] + '.py')
    check(os.path.exists(p), 'py_check/%s.py written' % d[8])

# ------------------------------------------------------------------------------------------------ 3. halls
print('== 3. Departure Halls')
halls = sorted(t for t in B if t.startswith('BUILDING_HZ_DEPARTURE_'))
check(halls == sorted('BUILDING_HZ_DEPARTURE_' + d[0] for d in DV_SHIPS), 'six halls BUILDING_HZ_DEPARTURE_<STAR>, one per seedship (DA expects six)')
for d in DV_SHIPS:
    h = B.get('BUILDING_HZ_DEPARTURE_' + d[0])
    if h is None:
        continue
    n = d[1]
    com = vals(h, 'CommerceChanges')
    check(txt(h, 'iCost') == '-1' and kid(h, 'PrereqTech') is None and txt(h, 'bNeverCapture') == '1' and txt(h, 'bNukeImmune') == '1'
          and kid(h, 'iMaxGlobalInstances') is None and vals(h, 'MapCategoryTypes') == ORBITAL,
          '%s hall: event-only memorial (AX rule): iCost -1, no technology, bNeverCapture, not a world wonder, orbital' % d[0])
    check(txt(h, 'iHappiness') == str(n // 4) and com[:3] == ['0', str(8 * n), str(8 * n)] and txt(h, 'iGlobalHappiness') == '1'
          and vals(h, 'GlobalCommerceModifiers')[:2] == ['0', '2'] and txt(h, 'GreatPeopleUnitType') == 'UNIT_SCIENTIST'
          and txt(h, 'iGreatPeopleRateChange') == '3', '%s hall: AX\'s formula for %d citizens' % (d[0], n))
    check(TEXT.get(txt(h, 'Description')) == d[2] + ' Departure Hall', '%s hall: display name' % d[0])
    check(kid(h, 'VictoryThresholds') is None, '%s hall: no threshold (HzCrescendo counts the halls)' % d[0])

# ------------------------------------------------------------------------------------------------ 4. costs
print('== 4. costs')
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
for t, b in B.items():
    c = int(txt(b, 'iCost'))
    if c == -1 or t == 'BUILDING_HZ_VOYAGE_FINALE':
        continue
    kind = 'WW' if txt(b, 'iMaxGlobalInstances') == '1' else ('NW' if txt(b, 'iMaxPlayerInstances') == '1' else 'REG')
    pt = txt(b, 'PrereqTech')
    check(pt in plan and c == cost_of(pt, MULT[kind]), '%s: iCost %d = cost table at cost_col %s x%d' % (t, c, plan.get(pt, {}).get('cost_col'), MULT[kind]))
    cats = vals(b, 'MapCategoryTypes')
    if cats != ['MAPCATEGORY_EARTH']:
        check(txt(b, 'iHurryCostModifier') == '10000', '%s: space building, iHurryCostModifier 10000' % t)
    check(pt in DV_TECHS or t == 'BUILDING_HZ_VOYAGE_CARTOGRAPHY', '%s: on a technology of the Voyage' % t)
techs_used = set(txt(b, 'PrereqTech') for b in B.values() if txt(b, 'PrereqTech'))
check(all(t in techs_used for t in DV_TECHS), 'every technology of the thread unlocks a building')
reg = [t for t, b in B.items() if txt(b, 'iCost') not in ('-1',) and txt(b, 'iMaxGlobalInstances') != '1' and txt(b, 'iMaxPlayerInstances') != '1']
ww = [t for t, b in B.items() if txt(b, 'iMaxGlobalInstances') == '1' and t != 'BUILDING_HZ_VOYAGE_FINALE']
check(6 <= len(reg) <= 8 and 3 <= len(ww) <= 4, 'quota: %d ordinary buildings (6-8), %d World Wonders (3-4)' % (len(reg), len(ww)))
for t in DV_TECHS:
    check(any(txt(B[x], 'PrereqTech') == t for x in reg), '%s has at least one ordinary building' % t)

# ------------------------------------------------------------------------------------------------ 5. events
print('== 5. chronicle events and the Epilogue')
trig = load(os.path.join(MODH, 'Horizons_DV_CIV4EventTriggerInfos.xml'), 'EventTriggerInfo')
evs = dict((txt(e, 'Type'), e) for e in load(os.path.join(MODH, 'Horizons_DV_CIV4EventInfos.xml'), 'EventInfo'))
check(len(trig) == 7, 'six chronicle events and the Epilogue')
types = [txt(t, 'Type') for t in trig]
check(types[-1] == 'EVENTTRIGGER_HZ_DV_EPILOGUE', 'EVENTTRIGGER_HZ_DV_EPILOGUE exists')
stations_hit = set()
for t in trig:
    ty = txt(t, 'Type')
    req = vals(t, 'BuildingsRequired')
    stations_hit.update(x for x in req if x in [s[0] for s in STATIONS])
    check(txt(t, 'iWeight') == '-1' and kid(t, 'bRecurring') is None and txt(t, 'iPercentGamesActive') == '100'
          and txt(t, 'bPickCity') == '1' and txt(t, 'iNumBuildings') == '1' and req and kid(t, 'PythonCanDo') is None,
          '%s: iWeight -1, not recurring, every game, bPickCity + BuildingsRequired + iNumBuildings 1, not paced' % ty)
    check(vals(t, 'WorldNewsTexts') and TEXT.get(vals(t, 'WorldNewsTexts')[0]), '%s: a world-news line (rivals hear of it)' % ty)
    names = vals(t, 'Events')
    free = 0
    for nme in names:
        e = evs.get(nme)
        check(e is not None, '%s: choice %s exists' % (ty, nme))
        if e is None:
            continue
        tags = [ln(x) for x in e]
        check('iTechPercent' not in tags and 'iFood' not in tags and 'iFoodPercent' not in tags and 'Tech' not in tags
              and 'BuildingExtraHappies' not in tags and 'AdditionalEvents' not in tags,
              '%s: no iTechPercent, no food effects, no tech, no chains' % nme)
        if 'iGold' not in tags and 'iCulture' not in tags:
            free += 1
        bec = [txt(x, 'Building') for x in e.iter() if ln(x) == 'BuildingExtraCommerce']
        check(all(b in req for b in bec) and (not bec or len(req) == 1), '%s: a building bonus only on the one required building' % nme)
        check(TEXT.get('TXT_KEY_' + nme) is not None, '%s: label text' % nme)
    check(free >= 1, '%s: at least one choice free of gold and culture (the popup can always open)' % ty)
    body = TEXT.get('TXT_KEY_EVENT_TRIGGER_HZ_DV_%s_1' % ty[len('EVENTTRIGGER_HZ_DV_'):], '')
    check('%s2_city' in body and '%s1' not in body, '%s: the body names the city and never the other player\'s %%s1' % ty)
ep = trig[-1]
check(vals(ep, 'BuildingsRequired') == ['BUILDING_HZ_VOYAGE_FINALE'], 'the Epilogue fires in the city of the finale')
for nme in vals(ep, 'Events'):
    e = evs[nme]
    check(txt(e, 'Building') == REWARD and txt(e, 'iBuildingChange') == '1', '%s grants %s' % (nme, REWARD))
check(stations_hit == set(s[0] for s in STATIONS), 'one event for each station (the finale\'s is the Epilogue)')

# ------------------------------------------------------------------------------------------------ 6. projects
print('== 6. megaproject chain')
pj = load(os.path.join(MODH, 'Horizons_DV_CIV4ProjectInfo.xml'), 'ProjectInfo')
check(len(pj) == 3, 'three projects')
prev = None
EFF = ('iGlobalHappiness', 'iGlobalHealth', 'iWorldHappiness', 'iWorldHealth', 'iWorldTradeRoutes', 'CommerceModifiers',
       'iGlobalMaintenanceModifier', 'iInflationModifier')
for p in pj:
    t = txt(p, 'Type')
    tags = [ln(x) for x in p]
    tp = txt(p, 'TechPrereq')
    check(t.startswith('PROJECT_HZ_DV_') and txt(p, 'iMaxTeamInstances') == '1' and tp in DV_TECHS, '%s: team project on a Voyage technology' % t)
    check(int(txt(p, 'iCost')) == cost_of(tp, 8), '%s: iCost = cost table x8' % t)
    pre = [txt(x, 'ProjectType') for x in kid(p, 'PrereqProjects')] if kid(p, 'PrereqProjects') is not None else []
    check(pre == ([prev] if prev else []), '%s: requires exactly the project before it' % t)
    check(len([x for x in tags if x in EFF]) == 1, '%s: one empire-wide effect' % t)
    check(not [x for x in tags if x in ('VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds', 'bSpaceship')],
          '%s: no victory tags, no bSpaceship' % t)
    check(vals(p, 'MapCategoryTypes') and txt(p, 'Button') and txt(p, 'MovieDefineTag'), '%s: map categories, button, splash' % t)
    prev = t
order = [int(plan[txt(p, 'TechPrereq')]['cost_col']) for p in pj]
check(order == sorted(order), 'the chain follows its technologies through the tree (cost columns %s)' % order)

# ------------------------------------------------------------------------------------------------ 7. keys, techs, art
print('== 7. text keys, technologies, art')
refs = set()
for f in os.listdir(MODH):
    s = io.open(os.path.join(MODH, f), encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    refs.update(re.findall(r'>(TXT_KEY_[A-Z0-9_]+)<', s))
missing = sorted(k for k in refs if k not in TEXT)
check(not missing, 'every text key the XML names exists: ' + ', '.join(missing[:5]))
for t in DV_TECHS:
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        check(('TXT_KEY_' + t + suf) in TEXT, '%s%s text' % (t, suf))
    check(TEXT.get('TXT_KEY_' + t) == plan[t]['name'], '%s: name as in the plan' % t)
    q = TEXT.get('TXT_KEY_%s_QUOTE' % t, '')
    check(len(q) <= 220 and re.match(r'^"[^"]+" - [A-Z]', q) is not None, '%s: quotation in the live format, %d characters' % (t, len(q)))
with io.open(os.path.join(DV, 'techs_DV.tsv'), encoding='utf-8') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
check(sorted(r['type'] for r in rows) == sorted(DV_TECHS) and all(r['advisor'].startswith('ADVISOR_') and r['quote_source'] for r in rows),
      'techs_DV.tsv: one row per technology of the plan, advisor and quote source')
with io.open(os.path.join(DV, 'art_DV.tsv'), encoding='utf-8') as f:
    art = list(csv.DictReader(f, delimiter='\t'))
have = set((r['id'], r['kind']) for r in art)
need = set(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') for t in DV_TECHS)
for t, b in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    need.add((i, 'icon'))
    if txt(b, 'MovieDefineTag'):
        need.add((i, 'splash'))
for d in DV_SHIPS:
    need.add(('hz_seedship_' + d[0].lower(), 'icon'))
for p in pj:
    i = os.path.basename(txt(p, 'Button'))[:-4]
    need |= set([(i, 'icon'), (i, 'splash')])
for t in trig:
    need.add((os.path.basename(txt(t, 'EventArt'))[:-4], 'event'))
check(not (need - have), 'art_DV.tsv has every picture: missing %s' % sorted(need - have)[:6])
check(all(len(r['brief'].split()) >= 15 for r in art), 'every art brief is two or three sentences')

print('verify_dv: %d checks, %s' % (N[0], 'all passed' if not BAD else '%d FAILED' % len(BAD)))
sys.exit(1 if BAD else 0)
