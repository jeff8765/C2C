# -*- coding: utf-8 -*-
"""Independent checker of batch AX (worldships) - rules the general validator cannot know.   python verify_ax.py

Reads only the staged XML / TSV and the tool references (hz_refs.json); does NOT import the generator.
Units: world limit, AI exclusion, gates, techs in rising order, costs, hull, art define, action shape.
Yard: national wonder conventions, orbital, one-time population gate, tech.
Halls: event-only (iCost -1, no tech, no obsolete), orbital, never captured, the effects of the design table.
Letters: once per player, a hall in the picked city, art path, three choices, one always available, the event gotchas.
Texts: every key defined, placeholders, word counts, ASCII, numbers in the unit help equal the XML / Python.
Art table: every id the batch needs, with a real brief. Names and Types: unique against every other staged batch.
"""
import io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
AX = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AX))
MODH = os.path.join(AX, 'Modules', 'Horizons')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
BAD = []
N = [0]

# the design, restated: key, tech, cost, citizens, culture burst
DESIGN = [('ALPHA_CENTAURI', 'TECH_NUCLEAR_PULSE_PROPULSION', 16000, 20, 10000),
          ('BARNARDS_STAR', 'TECH_FUSION_SPACECRAFT', 26000, 24, 12000),
          ('EPSILON_ERIDANI', 'TECH_COSMIC_PERSPECTIVE', 36000, 28, 14000),
          ('ROSS_128', 'TECH_ACNP_PROPULSION', 46000, 32, 16000),
          ('TAU_CETI', 'TECH_ANTIMATTER_ROCKETS', 56000, 36, 18000),
          ('TEEGARDENS_STAR', 'TECH_ASTROENGINEERING', 66000, 40, 20000)]
KEEP, FEAST, YARD_POP = 100, 20, 120
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
# letters in voyage order (team-lead decision: iWeight -1 + the pacer hzAtlasStoryTurn, which fires them twelve turns
# apart by file position), with the light-lag each one states (phrase in the text, days)
LETTERS = ['SUN_A_STAR', 'HELIOPAUSE', 'THE_FOCUS', 'FIRST_HARVEST', 'FIRST_CHILD', 'THE_VOTE', 'SILENCE', 'OLD_SONGS']
LAG = {'SUN_A_STAR': ('A little over four hours after it was sent', 0.18), 'HELIOPAUSE': ('a day or so old', 1),
       'THE_FOCUS': ('Three days after it was sent', 3), 'FIRST_HARVEST': ('is four days old', 4),
       'FIRST_CHILD': ('three weeks old', 21), 'THE_VOTE': ('A letter five weeks old', 35),
       'SILENCE': ('a letter seven weeks old', 49), 'OLD_SONGS': ('two months old', 61)}


def check(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
        print('  FAIL  ' + what)


def ln(e):
    return e.tag.split('}')[-1] if isinstance(e.tag, str) else ''


def ch(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def tx(e, name):
    c = ch(e, name)
    return c.text.strip() if c is not None and c.text else None


def lst(e, path):
    parts = path.split('/')
    cur = [e]
    for p in parts:
        cur = [c for x in cur for c in x if ln(c) == p]
    return [c.text.strip() for c in cur if c.text]


def infos(fname, kind):
    root = etree.parse(os.path.join(MODH, fname), etree.XMLParser(remove_comments=True)).getroot()
    return [(tx(e, 'Type'), e) for e in root.iter() if ln(e) == kind]


TEXT = {}
for e in etree.parse(os.path.join(AX, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AX_CIV4GameText.xml')).getroot().iter():
    if ln(e) == 'TEXT':
        TEXT[tx(e, 'Tag')] = tx(e, 'English')

units = infos('Horizons_AX_CIV4UnitInfos.xml', 'UnitInfo')
arts = dict(infos('Horizons_AX_CIV4ArtDefines_Unit.xml', 'UnitArtInfo'))
blds = dict(infos('Horizons_AX_CIV4BuildingInfos.xml', 'BuildingInfo'))
trigs = infos('Horizons_AX_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
evs = dict(infos('Horizons_AX_CIV4EventInfos.xml', 'EventInfo'))
missions = infos('Horizons_AX_CIV4MissionInfos.xml', 'MissionInfo')
outcomes = infos('Horizons_AX_CIV4OutcomeInfos.xml', 'OutcomeInfo')

# ---------------------------------------------------------------- units
print('units')
check([t for t, e in units] == ['UNIT_HZ_WORLDSHIP_' + d[0] for d in DESIGN], 'six worldships in the design order')
lastx = 0
for (t, u), (key, tech, cost, n, cult) in zip(units, DESIGN):
    kids = [ln(c) for c in u]
    check(kids[:2] == ['Type', 'iMaxGlobalInstances'] and tx(u, 'iMaxGlobalInstances') == '1', t + ': iMaxGlobalInstances 1 right after Type')
    check(tx(u, 'iMaxPlayerInstances') is None, t + ': no player limit (the world limit is the one that matters)')
    check(tx(u, 'PrereqTech') == tech and R['techs'][tech]['enabled'], t + ': tech ' + tech + ' enabled')
    x = R['techs'][tech]['x']
    check(x > lastx and R['techs'][tech]['era'] in ('C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC'), t + ': later tech than the previous ship, Transhuman or Stellar (x%d)' % x)
    lastx = x
    check(tx(u, 'iCost') == str(cost), t + ': cost %d' % cost)
    check(tx(u, 'iHurryCostModifier') == '10000' and tx(u, 'iAdvancedStartCost') == '-1' and tx(u, 'bFood') is None,
          t + ': hurry x100, no advanced start, no bFood (review B AX-2: the cost is hammers only and the city keeps regrowing)')
    check(lst(u, 'PrereqOrBuildings/BuildingType') == ['BUILDING_HZ_WORLDSHIP_YARD'] and ch(u, 'PrereqAndBuildings') is None, t + ': built only with the Worldship Yard')
    check(lst(u, 'MapCategoryTypes/MapCategoryType') == ORBITAL and lst(u, 'TerrainImpassableTypes/TerrainType') == ['TERRAIN_SUN'], t + ': orbital hull (cislunar + solar system, Sun impassable)')
    check(tx(u, 'DefaultUnitAI') == 'UNITAI_MERCHANT' and lst(u, 'UnitAIs/UnitAI/UnitAIType') == ['UNITAI_MERCHANT'], t + ': UNITAI_MERCHANT only')
    check(ch(u, 'Capture') is None and tx(u, 'iCombat') is None and tx(u, 'Combat') == 'UNITCOMBAT_SETTLER',
          t + ': civilian, no strength, no Capture (a defeated ship is destroyed, review B AX-5)')
    check('destroyed and lost for ever' in TEXT.get('TXT_KEY_%s_HELP' % t, '') and 'does not grow' not in TEXT.get('TXT_KEY_%s_HELP' % t, ''),
          t + ': help says a defeated ship is destroyed, and no longer claims the city stops growing')
    check(ch(u, 'UnitUpgrades') is None and tx(u, 'ObsoleteTech') is None, t + ': no upgrade, never obsolete')
    art = 'ART_DEF_' + t
    check(lst(u, 'UnitMeshGroups/UnitMeshGroup/EarlyArtDefineTag') == [art] and art in arts, t + ': art define ' + art)
    a = arts.get(art)
    check(a is not None and tx(a, 'Button') == 'Art/Interface/Buttons/Horizons/hz_worldship_%s.dds' % key.lower() and tx(a, 'NIF') == 'Art/Units/Seedship/ColonyShip.nif',
          t + ': own button, live Seedship model')
    acts = [x for x in u.iter() if ln(x) == 'Action']
    oc = [x for x in u.iter() if ln(x) == 'Outcome']
    check(len(acts) == 1 and tx(acts[0], 'MissionType') == 'MISSION_HZ_DEPART' and len(oc) == 1 and tx(oc[0], 'OutcomeType') == 'OUTCOME_HZ_WORLDSHIP_DEPART'
          and tx(oc[0], 'iChance') == '100' and tx(oc[0], 'PythonName'), t + ': one Depart action, one outcome, Python')
    py = tx(oc[0], 'Python') or ''
    check(('city.changePopulation(-%d)' % n) in py and ('- %d >= %d' % (n, KEEP)) in py and ('BUILDING_HZ_DEPARTURE_' + key) in py, t + ': Python takes %d, keeps %d, grants its own hall' % (n, KEEP))
    c = [x for x in oc[0].iter() if ln(x) == 'Constant']
    check([x.text for x in c] == [str(cult)], t + ': culture burst %d (Adapt)' % cult)
    h = TEXT.get('TXT_KEY_%s_HELP' % t, '')
    want = ['at least %d citizens' % (n + KEEP), '%d citizens leave' % n, '%d [ICON_CULTURE] at once' % cult, 'for %d turns' % FEAST,
            'only one ' + TEXT.get('TXT_KEY_' + t, '?') + ' can ever be built', 'Worldship Yard', 'keeps at least %d citizens' % KEEP]
    miss = [x for x in want if x not in h]
    check(not miss, t + ': help text states the numbers: missing ' + ', '.join(miss))
    p = TEXT.get('TXT_KEY_%s_PEDIA' % t, '')
    check(90 <= len(p.split()) <= 165, t + ': pedia %d words' % len(p.split()))
check(len(missions) == 1 and missions[0][0] == 'MISSION_HZ_DEPART' and tx(missions[0][1], 'EntityEventType') == 'NONE', 'MISSION_HZ_DEPART, no animation')
o = outcomes[0][1] if outcomes else None
check(o is not None and outcomes[0][0] == 'OUTCOME_HZ_WORLDSHIP_DEPART' and tx(o, 'bFriendlyTerritory') == '1' and tx(o, 'bNeutralTerritory') == '0'
      and tx(o, 'bHostileTerritory') == '0' and tx(o, 'bCity') == '1' and tx(o, 'Message'), 'outcome: own territory, city only, message')

# ---------------------------------------------------------------- yard
print('yard')
y = blds.get('BUILDING_HZ_WORLDSHIP_YARD')
check(y is not None, 'yard exists')
if y is not None:
    check(tx(y, 'iMaxPlayerInstances') == '1' and tx(y, 'iMaxGlobalInstances') is None and tx(y, 'bNeverCapture') == '1', 'yard: national wonder, never captured')
    check(tx(y, 'iCostCountModifier') == '0' and tx(y, 'iCostMaterialsModifier') == '0' and tx(y, 'iHurryCostModifier') == '10000', 'yard: NW cost modifiers, hurry x100')
    check(20255 <= int(tx(y, 'iCost')) <= 26255 and tx(y, 'iCost').endswith('55'), 'yard: cost in the national-wonder band, ends in 55')
    check(lst(y, 'MapCategoryTypes/MapCategoryType') == ORBITAL, 'yard: orbital only')
    check(lst(y, 'ConstructCondition/Greater/AttributeType') == ['ATTRIBUTE_POPULATION'] and lst(y, 'ConstructCondition/Greater/Constant') == [str(YARD_POP)]
          and tx(y, 'iPrereqPopulation') is None, 'yard: one-time gate more than %d citizens, no continuous gate' % YARD_POP)
    check(tx(y, 'PrereqTech') == DESIGN[0][1], 'yard: same tech as the first worldship')
    check(tx(y, 'MovieDefineTag') == 'ART_DEF_MOVIE_HZ_WORLDSHIP_YARD', 'yard: splash')
    check(('more than %d citizens' % YARD_POP) in TEXT.get('TXT_KEY_BUILDING_HZ_WORLDSHIP_YARD_STRATEGY', ''), 'yard: strategy names the gate')

# ---------------------------------------------------------------- halls
print('halls')
halls = ['BUILDING_HZ_DEPARTURE_' + d[0] for d in DESIGN]
for t, (key, tech, cost, n, cult) in zip(halls, DESIGN):
    b = blds.get(t)
    check(b is not None, t + ' exists')
    if b is None:
        continue
    check(tx(b, 'iCost') == '-1' and tx(b, 'PrereqTech') is None and tx(b, 'ObsoleteTech') is None, t + ': event-only (iCost -1, no tech), never obsolete')
    check(tx(b, 'bNeverCapture') == '1' and tx(b, 'iMaxGlobalInstances') is None and tx(b, 'iMaxPlayerInstances') is None, t + ': destroyed on capture, no instance limit (the ship is unique)')
    check(lst(b, 'MapCategoryTypes/MapCategoryType') == ORBITAL, t + ': orbital categories (active in the yard city)')
    cc = [int(x) for x in lst(b, 'CommerceChanges/iCommerce')]
    gm = [int(x) for x in lst(b, 'GlobalCommerceModifiers/iCommerce')]
    check(tx(b, 'iHappiness') == str(n // 4) and cc == [0, 8 * n, 8 * n, 0] and gm == [0, 2, 0, 0] and tx(b, 'iGlobalHappiness') == '1'
          and tx(b, 'GreatPeopleUnitType') == 'UNIT_SCIENTIST' and tx(b, 'iGreatPeopleRateChange') == '3',
          t + ': effects = design (happy %d, research and culture %d, 3 Great Scientist points; empire +1 happy, +2 percent research)' % (n // 4, 8 * n))
    for bad in ('ReplacementBuildings', 'iPrereqPopulation', 'PrereqBonuses', 'Bonus', 'bPower', 'PrereqInCityBuildings'):
        check(ch(b, bad) is None, t + ': no continuous requirement ' + bad)

# ---------------------------------------------------------------- letters
print('letters')
check([t for t, e in trigs] == ['EVENTTRIGGER_HZ_AX_' + k for k in LETTERS],
      'eight letters in voyage order in the FILE (the pacer ranks them by file position): ' + ', '.join(t[len('EVENTTRIGGER_HZ_AX_'):] for t, e in trigs))
lags = [LAG[k][1] for k in LETTERS]
check(lags == sorted(lags) and len(set(lags)) == len(lags), 'the light-lags stated by the letters rise strictly along the file order: ' + ', '.join('%s %g d' % (k, LAG[k][1]) for k in LETTERS))
for (t, e), key in zip(trigs, LETTERS):
    check(tx(e, 'bRecurring') in (None, '0') and tx(e, 'iWeight') == '-1' and tx(e, 'iPercentGamesActive') == '100',
          t + ': once per player, iWeight -1 (tested every turn, outside the random roll), always active')
    check(tx(e, 'PythonCanDo') == 'hzAtlasStoryTurn' and tx(e, 'PythonCanDoCity') is None and tx(e, 'PythonCallback') is None,
          t + ': paced by PythonCanDo hzAtlasStoryTurn (batch AY) and nothing else in Python')
    check(LAG[key][0] in TEXT.get('TXT_KEY_EVENT_TRIGGER_HZ_AX_%s_1' % key, ''), t + ': the body states its light-lag "%s"' % LAG[key][0])
    check(tx(e, 'bPickCity') == '1' and lst(e, 'BuildingsRequired/Building') == halls and tx(e, 'iNumBuildings') == '1', t + ': picks a city with one of the six halls')
    check(tx(e, 'EventArt') == 'Art/Event_Images/Horizons/hz_ax_%s.dds' % key.lower(), t + ': event art path')
    check(ch(e, 'OrPreReqs') is None and ch(e, 'AndPreReqs') is None and ch(e, 'ObsoleteTechs') is None and ch(e, 'PrereqEvents') is None,
          t + ': no tech or event gate (the hall is the gate)')
    body = TEXT.get('TXT_KEY_EVENT_TRIGGER_HZ_AX_%s_1' % key, '')
    check('%s5_building' in body and '%s2_city' in body and 65 <= len(body.split()) <= 105, t + ': body names hall and city, %d words' % len(body.split()))
    news = TEXT.get('TXT_KEY_' + t, '')
    check('%s1_civ_adjective' in news, t + ': world news uses the own-civ adjective')
    names = lst(e, 'Events/Event')
    check(names == ['EVENT_HZ_AX_%s_%d' % (key, i) for i in (1, 2, 3)], t + ': three choices')
    free = 0
    for nme in names:
        v = evs.get(nme)
        check(v is not None and tx(v, 'bPickCity') == '1', nme + ': exists, city effect')
        if v is None:
            continue
        g = tx(v, 'iGold')
        if g:
            check(int(g) < 0 and tx(v, 'bGameSpeedScale') == '1', nme + ': gold is a cost and scales with speed')
        for banned in ('iTechPercent', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths', 'BuildingExtraCommerces',
                       'BuildingExtraYields', 'iPopulationChange', 'iRevoltTurns', 'AdditionalEvents', 'Tech', 'FreeUnit', 'iNumFreeUnits'):
            check(ch(v, banned) is None, nme + ': no ' + banned + ' (review B: great-person UNITS are Earth-only and would be stranded in a space city)')
        sp = lst(v, 'FreeSpecialistCounts/FreeSpecialistCount/SpecialistType')
        if sp:
            check(len(sp) == 1 and sp[0] in ('SPECIALIST_GREAT_SCIENTIST', 'SPECIALIST_GREAT_ARTIST', 'SPECIALIST_GREAT_ENGINEER')
                  and lst(v, 'FreeSpecialistCounts/FreeSpecialistCount/iFreeSpecialistCount') == ['2'] and g == '-15000'
                  and 'settle' in TEXT.get('TXT_KEY_' + nme, ''),
                  nme + ': two settled great specialists of one kind for 15,000 gold, and the label says they settle')
        if not g and not tx(v, 'iCulture'):
            free += 1
        hp = tx(v, 'iHappy')
        if hp:
            check(3 <= int(hp) <= 6, nme + ': permanent happiness on the megacity scale (3-6)')
        lab = TEXT.get('TXT_KEY_' + nme, '')
        check(0 < len(lab.split()) <= 12, nme + ': label of %d words' % len(lab.split()))
    check(free >= 1, t + ': at least one choice without gold or culture (always available)')

# ---------------------------------------------------------------- texts
print('texts')
for tag, eng in TEXT.items():
    check(eng and '<' not in eng and '>' not in eng and '&' not in eng, tag + ': no markup characters')
    check('%' not in re.sub(r'%[sd]\d+_[a-z_]+', '', eng), tag + ': no bare percent sign')
    try:
        eng.encode('ascii')
    except UnicodeError:
        check(False, tag + ': ASCII')
news = TEXT.get('TXT_KEY_HZ_AX_DEPARTURE_NEWS', '')
check(all(('%%%s%d_' % (c, i)) in news for c, i in (('s', 1), ('s', 2), ('s', 3), ('d', 4), ('s', 5), ('s', 6), ('d', 7))),
      'news text has the seven placeholders the Depart Python fills (civ, ship, city, citizens, star, distance, years)')
used = set()
for f in os.listdir(MODH):
    used.update(re.findall(r'TXT_KEY_[A-Z0-9_]+', io.open(os.path.join(MODH, f), encoding='ascii').read()))
check(used <= set(TEXT) | set(R['text_keys']), 'every referenced key is defined: missing ' + ', '.join(sorted(used - set(TEXT) - set(R['text_keys']))))
check(set(TEXT) <= used, 'every defined key is referenced: unused ' + ', '.join(sorted(set(TEXT) - used)))

# ---------------------------------------------------------------- art table
print('art')
rows = [r.split('\t') for r in io.open(os.path.join(AX, 'art_AX.tsv'), encoding='ascii').read().strip().split('\n')]
check(rows[0] == ['id', 'kind', 'subject', 'brief'] and all(len(r) == 4 for r in rows), 'art_AX.tsv: four columns, guide header')
got = set((r[0], r[1]) for r in rows[1:])
need = set([('hz_worldship_yard', 'icon'), ('hz_worldship_yard', 'splash'), ('hz_depart', 'icon')])
need |= set(('hz_worldship_' + d[0].lower(), 'icon') for d in DESIGN) | set(('hz_departure_' + d[0].lower(), 'icon') for d in DESIGN)
need |= set(('hz_ax_' + k.lower(), 'event') for k in LETTERS)
check(got == need, 'art rows: missing %s, extra %s' % (sorted(need - got), sorted(got - need)))
check(all(len(r[3].split()) >= 25 for r in rows[1:]), 'every brief has at least 25 words')

# ---------------------------------------------------------------- collisions with other staged batches
print('collisions')
mine = set(t for t, e in units) | set(blds) | set(t for t, e in trigs) | set(evs) | set(arts) | {'MISSION_HZ_DEPART', 'OUTCOME_HZ_WORLDSHIP_DEPART'}
names_mine = dict((TEXT['TXT_KEY_' + t].lower(), t) for t in list(blds) + [t for t, e in units])
staging = os.path.dirname(AX)
for b in os.listdir(staging):
    p = os.path.join(staging, b)
    if b == 'AX' or not os.path.isdir(p):
        continue
    for r_, d_, fs in os.walk(p):
        for f in fs:
            if not f.lower().endswith('.xml'):
                continue
            t = io.open(os.path.join(r_, f), encoding='latin-1').read()
            for ty in re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', t):
                check(ty not in mine, '%s also defined in staging/%s/%s' % (ty, b, f))
            if 'GameText' in r_:
                for eng in re.findall(r'<English>([^<]*)</English>', t):
                    if eng.strip().lower() in names_mine and len(eng) < 60:
                        check(False, 'display name "%s" also used in staging/%s' % (eng.strip(), b))
check(not (mine & set(R['types'])), 'no Type already in the mod: ' + ', '.join(sorted(mine & set(R['types']))))

print('verify_ax: %d checks, %s' % (N[0], 'all passed' if not BAD else '%d FAILED' % len(BAD)))
sys.exit(1 if BAD else 0)
