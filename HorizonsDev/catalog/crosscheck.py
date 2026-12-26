# Cross-check of the round-3 ("Orbitals"), round-4 ("Curiosities") and round-5 ("Epics") parts of the catalogue:
#   python crosscheck.py <mod root> [TYPE ...]
# For every round-3, round-4 and round-5 building it reads the installed XML once more, on its own (it shares no code
# with build_data.py), and compares three things: the XML, the game's own help text (help_dump.tsv) and the lines the
# page shows (data.json). A fact that is in the XML but not in the game text, or shown differently on the page, is printed
# as a DISAGREEMENT; tags this script does not model are listed per building, so that nothing passes unseen.
# Round 4 adds four checks of its own: the memorials against the events that grant them, the troupes' Perform numbers
# (outcome XML, the units' help text, the guide page "Curiosities 3" and the page), every round-4 event choice (XML
# against the page), and the counts, kinds, technologies and eras that the guide pages "Curiosities 1, 2 and 4" state.
# Round 5 adds: the trophies, relics and crowns against the race or chapter choices that grant them; every world race and
# saga chapter - its goal in the XML against the quest line the player reads (numbers, technologies, buildings, terrains),
# the quest line against the page and against the guide pages "Epics 1-4", and every choice's effects (XML against the
# page, worded by where the engine applies them: the city or the whole civilization). Facts the quest line leaves out
# but the XML accepts are listed as NOTES, not as disagreements; so are text slips found on the way.
# With TYPEs it prints the three sources side by side for those entries (buildings, units, improvements) for reading.
import os, re, sys, io, json, glob, html, collections
import xml.etree.ElementTree as ET
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1]; SHOW = [a for a in sys.argv[2:] if not a.startswith('--')]
# --staging=AN,AS,...: the round-6 part reads these staged batches too (as build_data.py --staging); rounds 3-5 read the installed files
STAGED6 = [x for a in sys.argv[2:] if a.startswith('--staging=') for x in a.split('=', 1)[1].split(',') if x]
HZ = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')
TX = os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')
R3 = ('OH', 'OW', 'OP', 'OT', 'OU', 'OE', 'OG')
R4 = ('QF', 'QC', 'QP', 'QA', 'QH', 'QZ', 'QG')
R5 = ('SR', 'SA', 'SB', 'SG')
# names and technologies of the mod outside the pack, from the validator's reference file (tools\build_refs.py)
REFS = json.load(io.open(os.path.join(os.path.dirname(HERE), 'tools', 'hz_refs.json'), encoding='utf-8'))
def strip(t): return t.split('}')[-1]
def val(e): return (e.text or '').strip()
def kids(e): return [(strip(c.tag), c) for c in e]

TXT = {}
for f in glob.glob(os.path.join(TX, '*.xml')):
    for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', io.open(f, encoding='utf-8').read(), re.S):
        TXT[k] = html.unescape(v.strip())
# round 7: the pack's own technologies are not in the reference file (it was written before they were installed): their
# names and eras come from the installed technology file of batch TX and the game text
sys.path.insert(0, HERE)
import crosscheck_r7
crosscheck_r7.add_r7_techs(REFS, HZ, TXT)
# round 7: the accepted re-homes (Type -> (old technology, new technology)); notes on guide pages of earlier rounds that
# still name the old technology
R7_REHOME = {}
_rh = os.path.join(os.path.dirname(HERE), 'content', 'r7', 'rehome_accepted.tsv')
if os.path.exists(_rh):
    _lines = [l.split('\t') for l in io.open(_rh, encoding='utf-8-sig').read().splitlines() if l.strip()]
    _head = _lines[0]
    for _l in _lines[1:]:
        _r = dict(zip(_head, _l))
        if _r.get('kind') in ('building', 'unit'): R7_REHOME[_r['type']] = (_r['old_tech'], _r['new_tech'])
STALE_GUIDE = []
D = json.load(io.open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
PAGE = {}
for key in ('buildings', 'units', 'improvements', 'bonuses'):
    for x in D[key]: PAGE[x['id']] = x

# ---- the game's text: glyphs become {NAME}, links and colours become plain text
LEG = collections.defaultdict(list); DUMP = {}
for line in io.open(os.path.join(HERE, 'help_dump.tsv'), encoding='utf-8'):
    f = line.rstrip('\r\n').split('\t')
    if f[0] == 'symbol' and len(f) == 3: LEG[chr(int(f[1]))].append(f[2])
    elif len(f) >= 4: DUMP[f[1]] = '\t'.join(f[3:])
def glyph(ch):
    ns = LEG.get(ch)
    if not ns: return ch
    plain = [n for n in ns if not n.startswith(('BONUS_', 'RELIGION_', 'CORPORATION_'))]
    return '{%s}' % (plain[0] if plain else 'BONUS')
def game_lines(T):
    t = DUMP.get(T, '')
    t = re.sub(r"<link=[^>]*>", '', t).replace('</link>', '')
    t = re.sub(r'<color=[^>]*>', '', t).replace('</color>', '')
    t = ''.join(glyph(c) for c in t)
    return [l.replace('{BULLET_CHAR}', '').strip() for l in t.split('\\n') if l.strip()]

YN = ['YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE']; CN = ['COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE']
WORD = {'YIELD_FOOD': 'food', 'YIELD_PRODUCTION': 'production', 'YIELD_COMMERCE': 'commerce', 'COMMERCE_GOLD': 'gold',
        'COMMERCE_RESEARCH': 'research', 'COMMERCE_CULTURE': 'culture', 'COMMERCE_ESPIONAGE': 'espionage'}
PROPWORD = {'PROPERTY_AIR_POLLUTION': 'air pollution', 'PROPERTY_WATER_POLLUTION': 'water pollution', 'PROPERTY_CRIME': 'crime',
            'PROPERTY_DISEASE': 'disease', 'PROPERTY_EDUCATION': 'education', 'PROPERTY_FLAMMABILITY': 'flammability', 'PROPERTY_TOURISM': 'tourism'}
def ints(e): return [int(val(c)) for c in e]
def num(x):
    x = float(x); return ('%d' % x) if x == int(x) else ('%g' % x)
def signed(x):
    x = float(x); s = num(abs(x)); return ('+' if x > 0 else '−') + (format(int(abs(x)), ',') if abs(x) == int(abs(x)) else s)

# tags whose facts are compared below, and tags that carry nothing a player reads as an effect
MODELLED = set('YieldChanges CommerceChanges iHappiness iHealth YieldPerPopChanges CommercePerPopChanges iHappinessPercentPerPopulation '
               'iHealthPercentPerPopulation PropertyManipulators ConstructCondition TechYieldChanges NewCityFree PrereqInCityBuildings '
               'iGlobalHappiness iGlobalHealth SpecialistCounts LocalSpecialistYieldChanges LocalSpecialistCommerceChanges '
               'GlobalBuildingExtraCommerces BuildingProductionModifiers GlobalBuildingProductionModifiers ImprovementFreeSpecialists '
               'PrereqOrImprovement PrereqAmountBuildings bForceNoPrereqScaling iPopulationgrowthratepercentage iGlobalPopulationChange '
               'UnitProductionModifiers ExtraFreeBonuses Bonus iTradeRoutes iGlobalTradeRoutes iTradeRouteModifier iMaintenanceModifier '
               'iGreatPeopleRateModifier iGreatPeopleRateChange BonusHealthChanges BonusHappinessChanges YieldModifiers bPower '
               'FreeSpecialistCounts iLineOfSight PrereqOrBuildings PrereqOrTerrain PrereqOrFeature bPrereqPower iRevIdxLocal '
               # round 4
               'BonusCommercePercentChanges BonusProductionModifiers BuildingHappinessChanges CommerceChangeDoubleTimes FreeBuilding '
               'iEspionageDefense iPrereqPopulation iWorkerSpeedModifier ObsoleteTech PrereqBonuses SpecialistCommerceChanges '
               'UnitCombatFreeExperiences bFreshWater bRiver bWater bNukeImmune bNeverCapture iHurryCostModifier MapCategoryTypes '
               'PrereqTech iCost '
               # round 5
               'CommerceModifiers GlobalCommerceModifiers DomainFreeExperiences iGlobalGreatPeopleRateModifier '
               'iForeignTradeRouteModifier iFreeSpecialist iConquestProb'.split())
QUIET = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag ConstructSound Flavors iAsset iPower fVisibilityPriority '
            'iConquestProb iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier GreatPeopleUnitType '
            'iMaxGlobalInstances iMaxPlayerInstances PrereqTech iCost MapCategoryTypes iHurryCostModifier bNeverCapture'.split())
NAMES = {}
for f in glob.glob(os.path.join(HZ, '*.xml')):
    if 'ArtDefines' in f: continue
    for e in ET.parse(f).getroot().iter():
        d = dict(kids(e))
        if 'Type' in d and 'Description' in d and val(d['Description']) in TXT: NAMES[val(d['Type'])] = re.sub(r'\[[^\]]*\]', '', TXT[val(d['Description'])])
def nm(t):
    # a building outside the pack is named from the reference file; any other Type outside the pack gives None, and its
    # name is then not compared
    return NAMES.get(t) or (REFS['buildings'].get(t) or {}).get('name')
def tech_name(t): return (REFS['techs'].get(t) or {}).get('desc')
MAPWORD = {'MAPCATEGORY_EARTH': 'Earth', 'MAPCATEGORY_SOLAR_SYSTEM': 'Solar System', 'MAPCATEGORY_CISLUNAR': 'Cislunar',
           # round 5: the crowns and the space trophies list every map category (the game writes one line per category)
           'MAPCATEGORY_LUNAR': 'Lunar', 'MAPCATEGORY_MARTIAN': 'Martian', 'MAPCATEGORY_VENUSIAN': 'Venusian',
           'MAPCATEGORY_JOVIAN': 'Jovian', 'MAPCATEGORY_TITANIC': 'Titanic'}
DOMAINWORD = {'DOMAIN_SEA': ('Water', 'sea'), 'DOMAIN_LAND': ('Land', 'land'), 'DOMAIN_AIR': ('Air', 'air')}   # (game, page)

problems = []; unmodelled = collections.defaultdict(list); checked = collections.Counter()
def bad(T, what): problems.append((T, what))
def has(lines, pattern):
    return any(re.search(pattern, l) for l in lines)

def check_building(b, f):
    d = dict(kids(b)); T = val(d['Type'])
    G = game_lines(T); P = PAGE[T]; eff = P['eff']; req = P['req']
    for tag in d:
        if tag not in MODELLED and tag not in QUIET: unmodelled[tag].append(T)
    def in_page(text, where=eff, what='From the files'):
        if not any(text in l for l in where): bad(T, 'page (%s) lacks "%s"; it has %s' % (what, text, where))
    def in_game(pattern, fact):
        checked[fact.split(':')[0]] += 1
        if not has(G, pattern): bad(T, 'XML has %s, but the game text has no matching line. Game text: %s' % (fact, ' | '.join(G)))
    if 'YieldPerPopChanges' in d:
        for v, y in zip(ints(d['YieldPerPopChanges']), YN):
            if not v: continue
            shown = ('%d' % (v // 100)) if v % 100 == 0 else ('%.2f' % (v / 100.0))
            in_game(r'\+%s\{%s\}\(Per Population\)' % (re.escape(shown), y), 'YieldPerPopChanges: %s %s per citizen' % (num(v / 100.0), WORD[y]))
            in_page('%s %s per citizen of this city' % (signed(v / 100.0), WORD[y]))
    if 'CommercePerPopChanges' in d:
        for v, c in zip(ints(d['CommercePerPopChanges']), CN):
            if not v: continue
            shown = ('%d' % (v // 100)) if v % 100 == 0 else ('%.2f' % (v / 100.0))
            in_game(r'Per population: (.*, )?%s\{%s\}' % (re.escape(shown), c), 'CommercePerPopChanges: %s %s per citizen' % (num(v / 100.0), WORD[c]))
            in_page('%s %s per citizen of this city' % (signed(v / 100.0), WORD[c]))
    for tag, g, w in (('iHappinessPercentPerPopulation', 'HAPPY_CHAR', 'happiness'), ('iHealthPercentPerPopulation', 'HEALTHY_CHAR', 'health')):
        if tag in d:
            v = int(val(d[tag]))
            shown = ('%d' % (v // 100)) if v % 100 == 0 else (('%.1f' % (v * 0.01)) if v % 10 == 0 else ('%.2f' % (v * 0.01)))
            in_game(r'\+%s\{%s\} ?Per Citizen' % (re.escape(shown), g), '%s: %d per 100 citizens' % (tag, v))
            in_page('%s %s per 100 citizens of this city' % (signed(v), w))
    if 'PropertyManipulators' in d:
        for c in d['PropertyManipulators']:
            x = dict(kids(c)); p = val(x['PropertyType']); a = x['iAmountPerTurn']
            if len(a):
                m = dict(kids(list(a)[0])); k = int(val(m['Constant']))
                if strip(list(a)[0].tag) != 'Mult' or val(m['AttributeType']) != 'ATTRIBUTE_POPULATION': bad(T, 'unknown amount expression'); continue
                in_game(r'\{CITIZEN_CHAR\} \* %s \{%s\} / Turn' % (re.escape('%+d' % k), p), 'PropertyManipulators: %+d %s per citizen per turn' % (k, PROPWORD[p]))
                in_page('%s %s per citizen per turn' % (signed(k), PROPWORD[p]))
            else:
                k = int(val(a))
                in_game(r'(?<!\* )%s \{%s\} / Turn' % (re.escape('%+d' % k), p), 'PropertyManipulators: %+d %s per turn' % (k, PROPWORD[p]))
                in_page('%s %s per turn' % (signed(k), PROPWORD[p]))
    if 'ConstructCondition' in d:
        gt = list(d['ConstructCondition'])[0]; m = dict(kids(gt)); k = int(val(m['Constant']))
        in_game(r'Requires \{CITIZEN_CHAR\} > \+%d$' % k, 'ConstructCondition: population > %d' % k)
        in_page('More than %d citizens in the city (at least %d)' % (k, k + 1), req, 'Also requires')
    if 'TechYieldChanges' in d:
        for c in d['TechYieldChanges']:
            x = dict(kids(c)); ys = ints(x['TechYield'])
            for v, y in zip(ys, YN):
                if v: in_game(r'With .*: (.*, )?%s\{%s\}' % (num(v / 100.0), y), 'TechYieldChanges: +%s %s with %s' % (num(v / 100.0), WORD[y], val(x['PrereqTech'])))
            in_page(', '.join('%s %s' % (signed(v / 100.0), WORD[y]) for v, y in zip(ys, YN) if v) + ' once ')
    if 'NewCityFree' in d:
        checked['NewCityFree'] += 1
        if has(G, r'(?i)new cit|newly founded|founded with'): bad(T, 'the game text now mentions the free building; the page lists it under "Also, from the game files" as unmentioned')
        if not P.get('extra'): bad(T, 'page has no "Also, from the game files" line for NewCityFree')
    if 'PrereqInCityBuildings' in d:
        for c in d['PrereqInCityBuildings']:
            n = nm(val(c))
            if n: in_game(r'Requires %s$' % re.escape(n), 'PrereqInCityBuildings: %s' % n)
    for tag, g in (('iGlobalHappiness', 'HAPPY_CHAR'), ('iGlobalHealth', 'HEALTHY_CHAR')):
        if tag in d: in_game(r'\+%d\{%s\} in All Cities' % (int(val(d[tag])), g), '%s: %s' % (tag, val(d[tag])))
    if 'SpecialistCounts' in d:
        for c in d['SpecialistCounts']:
            x = dict(kids(c)); in_game(r'Can turn %s Citizens? into ' % val(x['iSpecialistCount']), 'SpecialistCounts: %s %s' % (val(x['iSpecialistCount']), val(x['SpecialistType'])))
    for tag, sub, names in (('LocalSpecialistYieldChanges', 'YieldChanges', YN), ('LocalSpecialistCommerceChanges', 'CommerceChanges', CN)):
        if tag in d:
            for c in d[tag]:
                x = dict(kids(c)); sp = val(x['SpecialistType']).replace('SPECIALIST_', '').title()
                part = ', '.join('+%d{%s}' % (v, y) for v, y in zip(ints(x[sub]), names) if v)
                in_game(re.escape(part) + r' from Local ' + sp, '%s: %s for every %s' % (tag, part, sp))
                in_page(', '.join('+%d %s' % (v, WORD[y]) for v, y in zip(ints(x[sub]), names) if v) + ' from every ' + sp)
    if 'GlobalBuildingExtraCommerces' in d:
        for c in d['GlobalBuildingExtraCommerces']:
            x = dict(kids(c))
            for v, y in zip(ints(x['CommerceChanges']), CN):
                if v: in_game(r'\+%d \{%s\} from ' % (v, y), 'GlobalBuildingExtraCommerces: +%d %s per %s' % (v, WORD[y], val(x['BuildingType'])))
    for tag, where in (('BuildingProductionModifiers', ''), ('GlobalBuildingProductionModifiers', ' in all cities')):
        if tag in d:
            for c in d[tag]:
                x = dict(kids(c)); n = nm(val(x['BuildingType']))
                in_game(r'%s%% Faster Construction of .*%s' % (val(x['iProductionModifier']), re.escape(n or '')), '%s: %s%% %s' % (tag, val(x['iProductionModifier']), val(x['BuildingType'])))
    if 'UnitProductionModifiers' in d:
        for c in d['UnitProductionModifiers']:
            x = dict(kids(c)); n = nm(val(x['UnitType']))
            in_game(r'%s%% Faster Training of .*%s' % (val(x['iProductionModifier']), re.escape(n or '')), 'UnitProductionModifiers: %s%% %s' % (val(x['iProductionModifier']), val(x['UnitType'])))
    if 'ImprovementFreeSpecialists' in d:
        for c in d['ImprovementFreeSpecialists']:
            x = dict(kids(c)); in_game(r'\+%s Free Specialist per %s' % (val(x['iFreeSpecialistCount']), re.escape(nm(val(x['ImprovementType'])) or '')), 'ImprovementFreeSpecialists')
    if 'PrereqOrImprovement' in d:
        for c in d['PrereqOrImprovement']: in_game(r'Requires .*%s.* In City Vicinity' % re.escape(nm(val(c)) or ''), 'PrereqOrImprovement: %s' % val(c))
    if 'PrereqAmountBuildings' in d:
        fixed = 'bForceNoPrereqScaling' in d and val(d['bForceNoPrereqScaling']) == '1'
        for c in d['PrereqAmountBuildings']:
            x = dict(kids(c)); k = int(val(x['iNumBuildingNeeded']))
            if fixed: in_game(r'\(0/%d Total\) in any city' % k, 'PrereqAmountBuildings (fixed): %d x %s' % (k, val(x['BuildingType'])))
            else:
                checked['PrereqAmountBuildings (scaled by map size: number not comparable)'] += 1
                n = nm(val(x['BuildingType']))
                if n: in_game(r'^Requires %s \(\d+/\d+ Total\) in any city$' % re.escape(n), 'PrereqAmountBuildings (the building is named): %s' % n)
        if fixed: in_page('a fixed number', req, 'Also requires')
        else: in_page('In your empire: ', req, 'Also requires')
    if 'iPopulationgrowthratepercentage' in d:
        v = int(val(d['iPopulationgrowthratepercentage'])); in_game(r'City Require %d%% %s \{YIELD_FOOD\} to Grow' % (abs(v), 'Less' if v < 0 else 'More'), 'iPopulationgrowthratepercentage: %d' % v)
    if 'iGlobalPopulationChange' in d: in_game(r'\+%s Population in All Cities' % val(d['iGlobalPopulationChange']), 'iGlobalPopulationChange')
    if 'ExtraFreeBonuses' in d:
        for c in d['ExtraFreeBonuses']:
            x = dict(kids(c)); in_game(r'Provides %s %s' % (val(x['iNumFreeBonuses']), re.escape(nm(val(x['FreeBonus'])) or '')), 'ExtraFreeBonuses: %s' % val(x['FreeBonus']))
    for tag, pat in (('iTradeRoutes', r'\+N Trade Route'), ('iGlobalTradeRoutes', r'\+N Trade Route.* in All Cities'), ('iTradeRouteModifier', r'\+N% Trade Route'),
                     ('iMaintenanceModifier', r'N% .*Maintenance'), ('iGreatPeopleRateModifier', r'\+N% .*Birth Rate')):
        if tag in d:
            v = val(d[tag]); in_game(pat.replace('N', re.escape(v)), '%s: %s' % (tag, v))
    # ---- the remaining tags of round 3
    if 'Bonus' in d:   # the game's help text never states the resource a building needs; the page must
        checked['Bonus (page only)'] += 1
        # a resource outside the pack has no name in the reference file (nm gives None): then only the line is looked for
        if nm(val(d['Bonus'])): in_page('Resource: %s' % nm(val(d['Bonus'])), req, 'Also requires')
        else: in_page('Resource: ', req, 'Also requires')
    for tag, sub, g in (('BonusHealthChanges', 'iHealthChange', 'HEALTHY_CHAR'), ('BonusHappinessChanges', 'iHappinessChange', 'HAPPY_CHAR')):
        if tag in d:
            for c in d[tag]:
                x = dict(kids(c)); n = nm(val(x['BonusType']))
                in_game(r'\+%s\{%s\} from %s' % (val(x[sub]), g, re.escape(n or '')), '%s: +%s with %s' % (tag, val(x[sub]), val(x['BonusType'])))
    if 'YieldModifiers' in d:
        for v, y in zip(ints(d['YieldModifiers']), YN):
            if v: in_game(r'\+%d%%\{%s\}' % (v, y), 'YieldModifiers: +%d%% %s' % (v, WORD[y]))
    if 'bPower' in d and val(d['bPower']) == '1': in_game(r'Provides Power', 'bPower')
    if 'bPrereqPower' in d and val(d['bPrereqPower']) == '1': in_game(r'Requires Access to Power', 'bPrereqPower')
    if 'iLineOfSight' in d: in_game(r'Increases City Line-Of-Sight', 'iLineOfSight (the game gives no number)')
    if 'iRevIdxLocal' in d:
        v = int(val(d['iRevIdxLocal'])); in_game(r'^%d local stability %s' % (abs(v), 'bonus' if v < 0 else 'penalty'), 'iRevIdxLocal: %d' % v)
    if 'iGreatPeopleRateChange' in d: in_game(r'City more likely to generate Great ', 'iGreatPeopleRateChange (the game gives no number)')
    if 'PrereqOrBuildings' in d:
        ns = [nm(val(c)) for c in d['PrereqOrBuildings']]
        if all(ns): in_game(r'Requires ' + r' or '.join(re.escape(n) for n in ns), 'PrereqOrBuildings: one of %s' % ', '.join(ns))
        else:   # counted, not a nested regex (see PrereqOrFeature below)
            checked['PrereqOrBuildings'] += 1
            if not any(l.startswith('Requires ') and l.count(' or ') >= len(ns) - 1 for l in G):
                bad(T, 'XML has PrereqOrBuildings with %d buildings, but the game text has no "Requires A or B ..." line with that many' % len(ns))
    for tag in ('PrereqOrTerrain', 'PrereqOrFeature'):
        # counted, not matched with a regex: "Requires .+( or .+){n}" backtracks exponentially on the 50-wonder lists of
        # the round-6 landmarks (it ran for hours on one line)
        if tag in d:
            n_alt = len(list(d[tag])); checked['%s: alternatives in the city vicinity' % tag] += 1
            if not any(l.startswith('Requires ') and l.rstrip().endswith('In City Vicinity') and l.count(' or ') >= n_alt - 1 for l in G):
                bad(T, 'XML has %s with %d alternatives, but the game text has no "Requires A or B ... In City Vicinity" line with that many. Game text: %s' % (tag, n_alt, ' | '.join(G)))
    # ---- tags of round 4 (patterns taken from the game's own lines in help_dump.tsv)
    if 'FreeSpecialistCounts' in d:
        for c in d['FreeSpecialistCounts']:
            x = dict(kids(c)); k = int(val(x['iFreeSpecialistCount']))
            in_game(r'^\+%d Free [A-Z][A-Za-z ]+$' % k, 'FreeSpecialistCounts: %d %s' % (k, val(x['SpecialistType'])))
            in_page('%d free ' % k)
    if 'BonusCommercePercentChanges' in d:   # one game line "With <resource>: N<commerce>" per resource
        want = collections.Counter()
        for c in d['BonusCommercePercentChanges']:
            x = dict(kids(c))
            for v, cm in zip(ints(x['CommercePercents']), CN):
                if v: want[(v, cm)] += 1
        for (v, cm), k in want.items():
            shown = num(v / 100.0); checked['BonusCommercePercentChanges'] += 1
            # round 7: one resource can give two kinds of commerce; the game puts both on its line ("1{research}, 1{culture}")
            got = sum(1 for l in G if re.match(r'^With [^:]+: (?:[\d.]+\{[A-Z_]+\}, )*%s\{%s\}(?:, [\d.]+\{[A-Z_]+\})*$' % (re.escape(shown), cm), l))
            if got != k: bad(T, 'XML has %d resources that give %s %s, the game text %d such lines' % (k, shown, WORD[cm], got))
            pg = sum(1 for l in eff if re.match(r'^(?:[+−][\d.,]+ [a-z]+, )*%s %s(?:, [+−][\d.,]+ [a-z]+)* with ' % (re.escape(signed(v / 100.0)), WORD[cm]), l))
            if pg != k: bad(T, 'page has %d lines "%s %s with ..." for %d resources in the XML' % (pg, signed(v / 100.0), WORD[cm], k))
    if 'BonusProductionModifiers' in d:
        for c in d['BonusProductionModifiers']:
            x = dict(kids(c)); p = val(x['iProductonModifier'])
            in_game(r'^Builds %s%% faster with ' % p, 'BonusProductionModifiers: %s%% with %s' % (p, val(x['BonusType'])))
            in_page('Built %s%% faster with ' % p, P['notes'], 'Notes')
    if 'BuildingHappinessChanges' in d:
        by = collections.OrderedDict()
        for c in d['BuildingHappinessChanges']:
            x = dict(kids(c)); by.setdefault(int(val(x['iHappinessChange'])), []).append(val(x['BuildingType']))
        for v, bs in by.items():
            ns = [nm(b) for b in bs]
            in_game(r'^%s\{HAPPY_CHAR\} from all %s$' % (re.escape('%+d' % v), ', '.join(re.escape(n) if n else '.+' for n in ns)), 'BuildingHappinessChanges: %+d from %s' % (v, ', '.join(bs)))
            for n in ns:
                if n: in_page('%s happiness from every %s in your empire' % (signed(v), n))
    if 'CommerceChangeDoubleTimes' in d:   # the game's help text never states it; the page must
        for v, cm in zip(ints(d['CommerceChangeDoubleTimes']), CN):
            if v:
                checked['CommerceChangeDoubleTimes (page only)'] += 1
                in_page('Its %s doubles %s years after it is built' % (WORD[cm], format(v, ',')), P['notes'], 'Notes')
    if 'FreeBuilding' in d:
        n = nm(val(d['FreeBuilding']))
        in_game(r'^Free %s in Every City$' % (re.escape(n) if n else '.+'), 'FreeBuilding: %s' % val(d['FreeBuilding']))
        in_page('Free %s in every city' % (n or ''))
    if 'iEspionageDefense' in d:
        v = int(val(d['iEspionageDefense'])); in_game(r'^\+%d%% Defense against Espionage$' % v, 'iEspionageDefense: %d' % v)
        in_page('%s%% defence against espionage' % signed(v))
    if 'iPrereqPopulation' in d:
        v = int(val(d['iPrereqPopulation'])); in_game(r'^Requires City Size of at least %d$' % v, 'iPrereqPopulation: %d' % v)
    if 'iWorkerSpeedModifier' in d:
        v = int(val(d['iWorkerSpeedModifier'])); in_game(r'^Workers Build Improvements \+%d%% Faster$' % v, 'iWorkerSpeedModifier: %d' % v)
        in_page('%s%% worker speed' % signed(v))
    if 'ObsoleteTech' in d:
        n = tech_name(val(d['ObsoleteTech']))
        # round 7: a building with ObsoletesToBuilding: the game adds "(Turns into <building>)"
        in_game(r'^Obsolete with %s(?: \(Turns into [^)]+\))?$' % re.escape(n or ''), 'ObsoleteTech: %s' % val(d['ObsoleteTech']))
        checked['ObsoleteTech (page)'] += 1
        if P['obs'] != n: bad(T, 'page says obsolete with %s, the XML %s' % (P['obs'], n))
    elif P['obs']: bad(T, 'page says obsolete with %s; the XML has no ObsoleteTech' % P['obs'])
    if 'PrereqBonuses' in d:   # Civilopedia-mode help text never states it (CvGameTextMgr); the page must
        checked['PrereqBonuses (page only)'] += 1
        hit = [l for l in req if l.startswith('One of the resources: ')]
        if len(hit) != 1 or len(hit[0].split(': ', 1)[1].split(', ')) != len(list(d['PrereqBonuses'])):
            bad(T, 'page does not list the %d resources of PrereqBonuses under Also requires: %s' % (len(list(d['PrereqBonuses'])), req))
    if 'SpecialistCommerceChanges' in d:
        k = 0
        for c in d['SpecialistCommerceChanges']:
            x = dict(kids(c))
            for v, cm in zip(ints(x['CommerceChanges']), CN):
                if v:
                    k += 1; in_page('%s %s from every ' % (signed(v), WORD[cm]))
        got = sum(len(re.findall(r'\+\d+\{COMMERCE_[A-Z]+\} from [A-Za-z ]+ in All Cities', l)) for l in G)
        checked['SpecialistCommerceChanges'] += 1
        if got != k: bad(T, 'XML has %d specialist commerce changes, the game text %d "from ... in All Cities" parts' % (k, got))
    if 'UnitCombatFreeExperiences' in d:
        for c in d['UnitCombatFreeExperiences']:
            x = dict(kids(c)); v = int(val(x['iExperience']))
            in_game(r'^New .+ Receive \+%d Experience Points$' % v, 'UnitCombatFreeExperiences: +%d for %s' % (v, val(x['UnitCombatType'])))
            in_page('+%d experience for new ' % v)
    if 'bFreshWater' in d and val(d['bFreshWater']) == '1': in_game(r'^Requires Fresh water$', 'bFreshWater')
    rv = 'bRiver' in d and val(d['bRiver']) == '1'; wt = 'bWater' in d and val(d['bWater']) == '1'
    if rv and wt: in_game(r'^Requires River or Coastal Access$', 'bRiver + bWater (either is enough)')
    elif rv: in_game(r'^Requires River', 'bRiver')
    elif wt: in_game(r'^Requires Coast', 'bWater')
    if 'bNukeImmune' in d and val(d['bNukeImmune']) == '1':
        checked['bNukeImmune (page only)'] += 1; in_page('Survives nuclear strikes', P['notes'], 'Notes')
    batch = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(f)).group(1)
    never = 'bNeverCapture' in d and val(d['bNeverCapture']) == '1'
    if never:   # round 5 words the whole rule (CvPlayer::acquireCity: on every change of owner), rounds 3-4 kept their note
        checked['bNeverCapture (page only)'] += 1
        in_page('Lost whenever its city changes hands' if batch in R5 else 'Destroyed if the city is captured', P['notes'], 'Notes')
    if batch in R5 and not never:   # trophies and relics: iConquestProb 100 (the engine's default is 50)
        checked['iConquestProb (page only)'] += 1
        cp = int(val(d['iConquestProb'])) if 'iConquestProb' in d else 50
        if cp != 100: bad(T, 'iConquestProb %d: a captured city keeps it only by chance, the page has no words for that' % cp)
        else: in_page('Passes to the new owner whenever its city changes hands', P['notes'], 'Notes')
    # ---- tags of round 5 (patterns taken from the game's own lines in help_dump.tsv)
    for tag, glob_ in (('CommerceModifiers', False), ('GlobalCommerceModifiers', True)):
        if tag in d:
            for v, cm in zip(ints(d[tag]), CN):
                if not v: continue
                checked[tag] += 1
                hit = [l for l in G if re.search(r'(^|, )\+%d%%\{%s\}(,|$| All Cities$)' % (v, cm), l) and l.endswith('All Cities') == glob_]
                if not hit: bad(T, 'XML has %s +%d%% %s, but the game text has no matching line. Game text: %s' % (tag, v, WORD[cm], ' | '.join(G)))
                in_page('%s%% %s' % (signed(v), WORD[cm]), [l for l in eff if l.endswith(' in all cities' if glob_ else ' in this city')], 'From the files, %s' % ('all cities' if glob_ else 'this city'))
    if 'DomainFreeExperiences' in d:
        for c in d['DomainFreeExperiences']:
            x = dict(kids(c)); dom = val(x['DomainType']); v = int(val(x['iExperience']))
            gw, pw = DOMAINWORD.get(dom, (None, None))
            if not gw: bad(T, 'unknown domain %s' % dom); continue
            in_game(r'^New %s Units Receive \+%d Experience Points$' % (gw, v), 'DomainFreeExperiences: +%d for %s' % (v, dom))
            in_page('+%d experience for new %s units' % (v, pw))
    if 'iGlobalGreatPeopleRateModifier' in d:
        v = int(val(d['iGlobalGreatPeopleRateModifier']))
        in_game(r'^\+%d%% \{GREAT_PEOPLE_CHAR\} Birth Rate in All Cities$' % v, 'iGlobalGreatPeopleRateModifier: %d' % v)
        in_page('%s%% Great Person birth rate in all cities' % signed(v))
    if 'iGreatPeopleRateModifier' in d and batch in R5:
        in_page('%s%% Great Person birth rate in this city' % signed(int(val(d['iGreatPeopleRateModifier']))))
    if 'iForeignTradeRouteModifier' in d:
        v = int(val(d['iForeignTradeRouteModifier']))
        in_game(r'^\+%d%% Foreign Trade Route Yield$' % v, 'iForeignTradeRouteModifier: %d' % v)
        in_page('%s%% foreign trade route yield' % signed(v))
    if 'iFreeSpecialist' in d:
        v = int(val(d['iFreeSpecialist']))
        in_game(r'^\+%d Free Specialists$' % v, 'iFreeSpecialist: %d' % v)
        in_page('%s free specialist' % signed(v))
    if 'iGreatPeopleRateChange' in d and 'GreatPeopleUnitType' in d and batch in R5:
        # the great person the city is more likely to produce: the game's name against the page's Stats row
        checked['GreatPeopleUnitType (game text against page)'] += 1
        m = [re.match(r'^City more likely to generate (.+)$', l) for l in G]; m = [x.group(1) for x in m if x]
        base = ' '.join(re.sub(r'<[^>]+>', '', x) for x in P.get('base', []))
        v = int(val(d['iGreatPeopleRateChange']))
        if len(m) != 1 or ('%s %s point' % (signed(v), m[0])) not in base:
            bad(T, 'the game says the city produces %s; the Stats row shows "%s" for %+d points' % (m, base, v))
    if 'iHurryCostModifier' in d and int(val(d['iHurryCostModifier'])) > 100:
        checked['iHurryCostModifier (page only)'] += 1; in_page('Costs about %g× the usual gold to hurry' % (int(val(d['iHurryCostModifier'])) / 100.0), P['notes'], 'Notes')
    for c in d['MapCategoryTypes']:
        w = MAPWORD.get(val(c))
        if w: in_game(r'^May only exist on a %s Plot\.$' % w, 'MapCategoryTypes: %s' % val(c))
    checked['MapCategoryTypes (page)'] += 1
    if len(P['where']) != len(list(d['MapCategoryTypes'])): bad(T, 'page names %d places, the XML %d map categories' % (len(P['where']), len(list(d['MapCategoryTypes']))))
    if 'PrereqTech' in d:
        checked['PrereqTech (page)'] += 1
        if P['tech'] != tech_name(val(d['PrereqTech'])): bad(T, 'page technology %s, the XML %s' % (P['tech'], val(d['PrereqTech'])))
    elif P['tech'] is not None or P['cost'] != -1 or not P.get('grant'): bad(T, 'no PrereqTech in the XML, but the page shows it as buildable (tech %s, cost %s, no grant)' % (P['tech'], P['cost']))
    # the Stats row of the page against the flat tags the game text leaves out
    base = ' '.join(re.sub(r'<[^>]+>', '', x) for x in P.get('base', []))
    if 'YieldChanges' in d:
        for v, y in zip(ints(d['YieldChanges']), YN):
            if v and ('%s %s' % (signed(v), WORD[y])) not in base: bad(T, 'Stats row lacks %s %s (it shows: %s)' % (signed(v), WORD[y], base))
    if 'CommerceChanges' in d:
        for v, y in zip(ints(d['CommerceChanges']), CN):
            if v and ('%s %s' % (signed(v), WORD[y])) not in base: bad(T, 'Stats row lacks %s %s (it shows: %s)' % (signed(v), WORD[y], base))
    for tag, w in (('iHappiness', 'happiness'), ('iHealth', 'health')):
        if tag in d and int(val(d[tag])) and ('%s %s' % (signed(int(val(d[tag]))), w)) not in base: bad(T, 'Stats row lacks %s %s (it shows: %s)' % (signed(int(val(d[tag]))), w, base))
    # header facts of the card
    if P['cost'] != int(val(d['iCost'])): bad(T, 'cost on the page %s, in the XML %s' % (P['cost'], val(d['iCost'])))
    return T

def show(T):
    print('\n' + '=' * 110 + '\n' + T)
    for f in sorted(glob.glob(os.path.join(HZ, '*.xml'))):
        if 'ArtDefines' in f: continue
        for e in ET.parse(f).getroot().iter():
            d = dict(kids(e))
            if 'Type' in d and val(d['Type']) == T and len(d) > 3:
                print('-- XML (%s), tags with content a player meets:' % os.path.basename(f))
                def comp(x, ind):
                    t = strip(x.tag); ch = list(x)
                    if ind == 1 and t in QUIET - {'PrereqTech', 'iCost', 'MapCategoryTypes', 'iMaxGlobalInstances', 'iMaxPlayerInstances'}: return
                    if t in ('UnitMeshGroups', 'SubCombatTypes', 'UnitAIs', 'Flavors'): return
                    if not ch: print('   ' + '  ' * ind + '%s = %s' % (t, val(x)[:300].replace('\n', ' ; '))); return
                    if all(len(list(k)) == 0 for k in ch) and len(set(strip(k.tag) for k in ch)) == 1:
                        print('   ' + '  ' * ind + '%s: [%s]' % (t, ', '.join(val(k) for k in ch))); return
                    print('   ' + '  ' * ind + t + ':')
                    for k in ch: comp(k, ind + 1)
                for k in e: comp(k, 1)
                for key in ('Strategy', 'Help'):
                    if key in d and val(d[key]) in TXT: print('-- the pack\'s own text (%s): %s' % (key, TXT[val(d[key])]))
    if T in PEV:   # an event trigger: its choices as the XML has them, then as the page shows them
        evx = all_xml('CIV4EventInfos')
        for f in sorted(glob.glob(os.path.join(HZ, '*_CIV4EventTriggerInfos.xml'))):
            for e in ET.parse(f).getroot().iter():
                d = dict(kids(e))
                if strip(e.tag) == 'EventTriggerInfo' and val(d['Type']) == T:
                    print('-- the pack\'s own text (trigger): %s' % TXT.get(val(list(d['TriggerTexts'].iter())[2]), '')[:600])
                    for c in d['Events']:
                        ed = dict(kids(evx[val(c)][1]))
                        print('   choice %s: "%s"  XML: %s' % (val(c)[-1], TXT[val(ed['Description'])], ', '.join('%s=%s' % (k, val(v) if not len(v) else ' '.join(val(z) for z in v.iter() if not len(z))) for k, v in ed.items() if k not in ('Type', 'Description', 'Button', 'bPickCity', 'iAIValue'))))
        E = PEV[T]
        print('-- page: %s, %s era, weight %s, %s' % (E['kind'], D['eras'][E['era']] if E['era'] is not None else None, E['weight'], 'recurring' if E['recurring'] else 'once'))
        print('     needs: %s; stops with %s' % (E['cond'], E['obs']))
        for k, ch in enumerate(E['choices']):
            print('     %d. %s -> %s%s%s%s' % (k + 1, plain(ch['t']), ch['eff'], ('; grants %s' % ch['grant']) if ch.get('grant') else '',
                                            ('; follow-up message: %s' % [plain(f['msg']) for f in ch['fu']]) if ch.get('fu') else '', ('; other civ told: %s' % plain(ch['other'])) if ch.get('other') else ''))
        return
    print('-- game text:'); [print('     ' + l) for l in game_lines(T)] or print('     (none: the game writes no help text for this kind of entry)')
    P = PAGE.get(T)
    if P:
        print('-- page:')
        for k in ('base', 'eff', 'extra', 'req', 'notes', 'grant', 'stats', 'mission', 'built', 'where', 'y', 'full', 'rungs', 'terr', 'out', 'up', 'down', 'builds', 'users', 'cost', 'tech', 'obs'):
            if k in P and P[k] not in ([], None, ''): print('     %s: %s' % (k, re.sub(r'<[^>]+>', '', json.dumps(P[k], ensure_ascii=False))))

# ---------------------------------------------------------------- round 4: memorials, troupes, events, guide pages
def all_xml(kind):
    """Every entry of one file kind of the module: Type -> (batch, element), in file order."""
    out = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(HZ, 'Horizons_*_%s.xml' % kind))):
        b = re.search(r'Horizons_([A-Z]{2})_', f).group(1)
        for e in ET.parse(f).getroot().iter():
            d = dict(kids(e))
            if strip(e.tag).endswith('Info') and 'Type' in d: out[val(d['Type'])] = (b, e)
    return out
def plain(h): return html.unescape(re.sub(r'<[^>]+>', '', h or '')).strip()
ICONWORD = {'GOLD': 'gold', 'CULTURE': 'culture', 'HAPPY': 'happiness', 'HEALTHY': 'health', 'RESEARCH': 'research', 'FOOD': 'food', 'PRODUCTION': 'production', 'COMMERCE': 'commerce', 'ESPIONAGE': 'espionage'}
def textplain(t):
    """A text of the pack as the page shows it: symbols as words, the city and civilization placeholders as the page words them."""
    t = re.sub(r'\[ICON_([A-Z]+)\]', lambda m: ICONWORD.get(m.group(1), m.group(1).lower()), t or '')
    t = re.sub(r'\[[^\]]*\]', '', t)
    for a, b_ in (('%s2_city', 'the city'), ('%s1_civ_adjective', '(your)'), ('%s4_civ_adjective', '(foreign)'), ('%s5_building', 'the building')): t = t.replace(a, b_)
    return t.strip()
PEV = {e['id']: e for e in D['events']}

def check_memorials():
    """A building without PrereqTech must be granted by exactly one event choice, and the page must say which."""
    BU, EVI, TRG = all_xml('CIV4BuildingInfos'), all_xml('CIV4EventInfos'), all_xml('CIV4EventTriggerInfos')
    trig_of = {}
    for t, (b, e) in TRG.items():
        for c in dict(kids(e))['Events']: trig_of[val(c)] = t
    n = 0
    for T, (b, e) in BU.items():
        d = dict(kids(e))
        if b not in R4 or 'PrereqTech' in d: continue
        n += 1; P = PAGE[T]; checked['memorial: granting event'] += 1
        if val(d['iCost']) != '-1': bad(T, 'no PrereqTech but iCost %s' % val(d['iCost']))
        gr = [k for k, (bb, ev) in EVI.items() if any(strip(x.tag) == 'Building' and val(x) == T for x in ev)]
        if len(gr) != 1: bad(T, '%d events grant it: %s' % (len(gr), gr)); continue
        ev = dict(kids(EVI[gr[0]][1])); trig = trig_of.get(gr[0])
        if val(ev.get('iBuildingChange')) != '1': bad(T, 'the event %s does not give it once (iBuildingChange %s)' % (gr[0], val(ev.get('iBuildingChange'))))
        g = P.get('grant') or {}
        if g.get('ev') != trig: bad(T, 'page names the event %s, the XML %s' % (g.get('ev'), trig)); continue
        if plain(g.get('c')) != textplain(TXT[val(ev['Description'])]): bad(T, 'page quotes the choice "%s", the text is "%s"' % (plain(g.get('c')), TXT[val(ev['Description'])]))
        k = [val(c) for c in dict(kids(TRG[trig][1]))['Events']].index(gr[0])
        if T not in (PEV[trig]['choices'][k].get('grant') or []): bad(T, 'the event card %s does not link choice %d to it' % (trig, k + 1))
        if PEV[trig]['era'] != P['era']: bad(T, 'page era %s differs from its event\'s era %s' % (P['era'], PEV[trig]['era']))
    return n

def specword(t): return t.replace('SPECIALIST_', '').replace('_', ' ').title()
def check_troupes():
    """The Perform numbers four ways: outcome XML, the unit's help text, the guide page Curiosities 3, the page."""
    UN = all_xml('CIV4UnitInfos'); guide = TXT.get('TXT_KEY_CONCEPT_HZ_CURIOSITIES_PLAYERS_PEDIA', '')
    n = 0
    for T, (b, e) in UN.items():
        if b != 'QP': continue
        n += 1; d = dict(kids(e)); P = PAGE[T]; m = P.get('mission') or {}; helptext = TXT.get(val(d.get('Help')), '')
        x = {}
        for o in e.iter():
            if strip(o.tag) != 'Outcome': continue
            od = dict(kids(o)); kind = 'home' if val(od['OutcomeType']).endswith('_HOME') else 'tour'
            amounts = [(i, int([val(z) for z in c.iter() if strip(z.tag) == 'Constant'][0])) for i, c in enumerate(od['Commerces']) if len(c)]
            code = od['Python'].text or ''
            r = {'commerce': amounts, 'turns': int(re.search(r'iTurns = (\d+) \*', code).group(1))}
            mm = re.search(r"getInfoTypeForString\('(SPECIALIST_[A-Z_]+)'\)\s*\n\s*if iSpecialist != -1 and (\d+) > residents", code)
            if mm: r['spec'], r['cap'] = specword(mm.group(1)), int(mm.group(2))
            mm = re.search(r'return (\d+) \* gc\.getGameSpeedInfo', code)
            if mm: r['host'] = int(mm.group(1))
            mm = re.search(r'AI_changeAttitudeExtra\(iGuest, (\d+)\)', code)
            if mm: r['att'] = int(mm.group(1))
            mm = re.search(r"for t in \[([^\]]*)\]\]", code)
            if mm: r['terr'] = re.findall(r"'([A-Z_]+)'", mm.group(1))
            x[kind] = r
        h, t = x.get('home', {}), x.get('tour', {})
        def cmp(what, a, b_):
            checked['troupe: ' + what.split(' (')[0]] += 1
            if a != b_: bad(T, '%s: %s against %s' % (what, a, b_))
        cmp('home culture (outcome XML against page)', h.get('commerce'), [(2, (m.get('home') or {}).get('amount'))])
        cmp('ticket gold (outcome XML against page)', t.get('commerce'), [(0, (m.get('tour') or {}).get('amount'))])
        cmp('host culture (Python against page)', t.get('host'), (m.get('tour') or {}).get('host'))
        cmp('festival turns (Python against page)', (h.get('turns'), t.get('turns')), ((m.get('home') or {}).get('turns'), (m.get('tour') or {}).get('turns')))
        cmp('resident (Python against page)', (h.get('spec'), h.get('cap')), ((m.get('home') or {}).get('spec'), (m.get('home') or {}).get('cap')))
        cmp('attitude step (Python against page)', t.get('att'), (m.get('tour') or {}).get('att'))
        hm = re.search(r'own (?:orbital )?cities[^:]*: (\d+) \[ICON_CULTURE\]', helptext); tm = re.search(r'(\d+) \[ICON_GOLD\] in ticket money', helptext)
        cmp('home culture (outcome XML against help text)', h.get('commerce', [(0, 0)])[0][1], int(hm.group(1)) if hm else None)
        cmp('ticket gold (outcome XML against help text)', t.get('commerce', [(0, 0)])[0][1], int(tm.group(1)) if tm else None)
        hc = re.search(r'(\d+) \[ICON_CULTURE\] and \+\d+ \[ICON_HAPPY\] for (\d+) turns for the host city', helptext)
        cmp('host culture and turns (Python against help text)', (t.get('host'), t.get('turns')), (int(hc.group(1)), int(hc.group(2))) if hc else None)
        rs = re.search(r'free resident (\w+) \(at most (\w+) resident', helptext)
        words = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
        cmp('resident (Python against help text)', (h.get('spec'), h.get('cap')), (rs.group(1), words.get(rs.group(2))) if rs else (None, None))
        gm = re.search(r'\[LINK=%s\][^\[]*\[\\LINK\] \(\[LINK=(TECH_[A-Z_]+)\][^\[]*\[\\LINK\]\): a show at home brings (\d+) culture, a show on tour (\d+) gold in ticket money; trained with (.*?)\.\[NEWLINE\]' % T, guide)
        if not gm: bad(T, 'the guide page Curiosities 3 has no line for it in the usual form'); continue
        # round 7 moved some troupes onto its new technologies (content\r7\rehome_accepted.tsv) and did not rewrite the
        # round-4 guide page: a difference that exactly matches an accepted re-home is a NOTE about that page, not an error
        rh7 = R7_REHOME.get(T)
        if rh7 and val(d['PrereqTech']) == rh7[1] and gm.group(1) == rh7[0]:
            checked['technology (XML against guide page)'] += 1
            STALE_GUIDE.append('%s: the round-4 guide page Curiosities 3 still names %s; round 7 moved the troupe onto %s' % (T, gm.group(1), val(d['PrereqTech'])))
        else: cmp('technology (XML against guide page)', val(d['PrereqTech']), gm.group(1))
        cmp('home culture and ticket gold (outcome XML against guide page)', (h.get('commerce', [(0, 0)])[0][1], t.get('commerce', [(0, 0)])[0][1]), (int(gm.group(2)), int(gm.group(3))))
        cmp('training buildings (XML against guide page)', [val(c) for c in d['PrereqOrBuildings']], re.findall(r'\[LINK=(BUILDING_[A-Z0-9_]+)\]', gm.group(4)))
    return n

def gold_words(a, r):
    s = (signed(a) if not r else '%s to %s' % (signed(a), signed(a + r))) + ' gold'
    return s
def check_events():
    """Every effect of every round-4 event choice (and of its follow-up) must show on the page as the builder words it."""
    EVI, TRG = all_xml('CIV4EventInfos'), all_xml('CIV4EventTriggerInfos')
    n = 0
    def effects(T, d, lines, where):
        g = lambda k: int(val(d[k])) if k in d else 0
        def need(s, what):
            checked['event: ' + what] += 1
            if not any(s in l for l in lines): bad(T, '%s: XML has %s, the page shows %s' % (where, s, lines))
        if g('iGold'): need(gold_words(g('iGold'), g('iRandomGold')), 'gold')
        if g('bGoldToPlayer'): need('paid to the other civilization' if g('iGold') < 0 else 'paid by the other civilization', 'gold to the other civilization')
        if g('iCulture'): need('%s culture in the city' % signed(g('iCulture')), 'culture')
        if g('iHappy'): need('%s happiness in the city, permanently' % signed(g('iHappy')), 'happiness')
        if g('iHealth'): need('%s health in the city, permanently' % signed(g('iHealth')), 'health')
        if g('iHappyTurns'): need('happiness in the city for %d turns' % g('iHappyTurns'), 'happy turns')
        if g('iHurryAnger'): need('%d dose' % g('iHurryAnger'), 'hurry anger')
        if g('iRevoltTurns'): need('%d turn' % g('iRevoltTurns'), 'disorder')
        if g('iPopulationChange'): need('%s population' % signed(g('iPopulationChange')), 'population')
        if g('iTechPercent'): need('%s%% of the cost of %s' % (signed(g('iTechPercent')), tech_name(val(d['Tech'])) if 'Tech' in d else 'the technology you are researching'), 'technology')
        if 'FreeUnit' in d: need('free ', 'free unit')
        if 'BonusType' in d: need('appears on the plot the event picked', 'resource on the plot')
        if 'PlotExtraYields' in d:
            for c in d['PlotExtraYields']:
                x = dict(kids(c)); need('%s %s on the plot the event picked' % (signed(int(val(x['iExtraYield']))), WORD[val(x['YieldType'])]), 'plot yield')
        if 'FreeSpecialistCounts' in d: need(' free ', 'free specialist')
        if 'UnitCombatPromotions' in d: need('All your ', 'promotion')
        for tg, k in (('BuildingExtraCommerces', 'iExtraCommerce'), ('BuildingExtraYields', 'iExtraYield')):
            for c in (d[tg] if tg in d else []):
                need('%s ' % signed(int(val(dict(kids(c))[k]))), 'building yield or commerce')
        if g('iAttitudeModifier') or g('iOurAttitudeModifier'): need('the other civilization', 'attitude')
        if 'PrereqTech' in d: need('Offered only with %s' % tech_name(val(d['PrereqTech'])), 'choice technology')
    for t, (b, e) in TRG.items():
        if b not in R4: continue
        n += 1; P = PEV.get(t)
        if not P: bad(t, 'not on the page'); continue
        evs = [val(c) for c in dict(kids(e))['Events']]
        checked['event: number of choices'] += 1
        if len(evs) != len(P['choices']): bad(t, '%d choices in the XML, %d on the page' % (len(evs), len(P['choices']))); continue
        for k, (ev, ch) in enumerate(zip(evs, P['choices'])):
            d = dict(kids(EVI[ev][1])); where = 'choice %d' % (k + 1)
            checked['event: choice text'] += 1
            if plain(ch['t']) != textplain(TXT[val(d['Description'])]): bad(t, '%s: page "%s", text "%s"' % (where, plain(ch['t']), TXT[val(d['Description'])]))
            effects(t, d, ch['eff'], where)
            if 'Building' in d:
                checked['event: building granted'] += 1
                if val(d['Building']) not in (ch.get('grant') or []): bad(t, '%s grants %s, the page does not link it' % (where, val(d['Building'])))
            if 'OtherPlayerPopup' in d:
                checked['event: message to the other civilization'] += 1
                if plain(ch.get('other')) != textplain(TXT[val(d['OtherPlayerPopup'])]): bad(t, '%s: the other civilization\'s message differs on the page' % where)
            for c in (d['AdditionalEvents'] if 'AdditionalEvents' in d else []):
                x = dict(kids(c)); fd = dict(kids(EVI[val(x['Event'])][1])); p = int(val(x['iEventChance']))
                fl = [l for l in ch['eff'] if l.startswith('%d%% chance of a follow-up' % p)]
                checked['event: follow-up'] += 1
                if len(fl) != 1: bad(t, '%s: no line for the %d%% follow-up' % (where, p)); continue
                effects(t, fd, fl, where + ' follow-up')
                if 'LocalInfoText' in fd:
                    checked['event: follow-up message'] += 1
                    if not any(f['p'] == p and plain(f['msg']) == textplain(TXT[val(fd['LocalInfoText'])]) for f in ch.get('fu', [])):
                        bad(t, '%s: the follow-up message is not quoted on the page' % where)
    return n

def check_guides():
    """What the guide pages Curiosities 1, 2 and 4 state, against the XML and the page."""
    BU, UN, TRG = all_xml('CIV4BuildingInfos'), all_xml('CIV4UnitInfos'), all_xml('CIV4EventTriggerInfos')
    def cmp(what, a, b_):
        checked['guide: ' + re.sub(r' of [A-Z0-9_]+$', '', what.split(' (')[0])] += 1
        if a != b_: bad('guide page', '%s: the page says %s, the XML has %s' % (what, a, b_))
    g1 = TXT.get('TXT_KEY_CONCEPT_HZ_CURIOSITIES_OVERVIEW_PEDIA', '')
    nb = lambda batch: sum(1 for b, e in BU.values() if b == batch)
    m = re.search(r'Follies: (\d+) wonders', g1); cmp('Curiosities 1, follies', int(m.group(1)) if m else None, nb('QF'))
    m = re.search(r'Cabinets of curiosity: (\d+) ', g1); cmp('Curiosities 1, cabinets', int(m.group(1)) if m else None, nb('QC'))
    m = re.search(r'Travelling players: (\d+) touring troupes', g1); cmp('Curiosities 1, troupes', int(m.group(1)) if m else None, sum(1 for b, e in UN.values() if b == 'QP'))
    m = re.search(r'(\d+) true stories', g1); cmp('Curiosities 1, stories', int(m.group(1)) if m else None, sum(1 for b, e in TRG.values() if b in ('QA', 'QH', 'QZ')))
    g2 = TXT.get('TXT_KEY_CONCEPT_HZ_CURIOSITIES_FOLLIES_PEDIA', '')
    KIND = {'World Wonder': 'WW', 'National Wonder': 'NW', 'building': 'B'}
    seen = []
    for T, nm_, kind, tech in re.findall(r'\[LINK=(BUILDING_HZ_[A-Z0-9_]+)\]([^\[]*)\[\\LINK\] \(([A-Za-z ]+), \[LINK=(TECH_[A-Z0-9_]+)\]', g2):
        seen.append(T)
        if T not in BU: bad('guide page', 'Curiosities 2 names %s, which the module does not have' % T); continue
        d = dict(kids(BU[T][1])); cls = 'WW' if 'iMaxGlobalInstances' in d else ('NW' if 'iMaxPlayerInstances' in d else 'B')
        cmp('Curiosities 2, kind of %s' % T, KIND.get(kind), cls)
        cmp('Curiosities 2, technology of %s' % T, tech, val(d['PrereqTech']) if 'PrereqTech' in d else None)
        cmp('Curiosities 2, name of %s' % T, nm_, TXT[val(d['Description'])])
    want = [T for T, (b, e) in BU.items() if b in ('QF', 'QC')]
    cmp('Curiosities 2, buildings listed (each once)', sorted(seen), sorted(want))
    g4 = TXT.get('TXT_KEY_CONCEPT_HZ_CURIOSITIES_STORIES_PEDIA', '')
    for batch, head in (('QA', 'Happy accidents'), ('QH', 'Hoaxes, manias and bloodless wars'), ('QZ', 'Famous animals')):
        m = re.search(r'\[BOLD\]%s\[\\BOLD\] \((\d+), by era: ([^)]*)\)' % re.escape(head), g4)
        if not m: bad('guide page', 'Curiosities 4 has no count line for %s' % head); continue
        said = collections.Counter({k.strip(): int(v) for k, v in (p.strip().rsplit(' ', 1) for p in m.group(2).split(','))})
        page = collections.Counter(D['eras'][e['era']] for e in D['events'] if e['batch'] == batch)
        cmp('Curiosities 4, number of %s' % head, int(m.group(1)), sum(1 for b, e in TRG.values() if b == batch))
        cmp('Curiosities 4, eras of %s (against the eras the catalogue computes)' % head, dict(said), dict(page))
    mem = re.findall(r'\[LINK=(BUILDING_HZ_[A-Z0-9_]+)\]', g4)
    cmp('Curiosities 4, memorials named', sorted(mem), sorted(T for T, (b, e) in BU.items() if b == 'QZ'))

# ---------------------------------------------------------------- round 5: trophies, relics, crowns, races, sagas, guide pages
notes5 = []   # facts the quest line leaves out but the XML accepts, and text slips: listed, not counted as disagreements
def note5(T, what): notes5.append((T, what))
_GN = {}
def load_game_names(types):
    """Names of Types outside the pack (terrains, features, units, specialists, promotions, unit combats) as the game shows
    them: the entry's own Description in the XML (never past the next <Type>), looked up in the game's text files."""
    want = sorted(set(t for t in types if t not in _GN and t not in NAMES))
    if not want: return
    keys = {}
    rx = re.compile(r'<Type>(' + '|'.join(want) + r')</Type>')
    for root in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')):
        for dp, dn, fn in os.walk(root):
            if 'GameText' in dp or os.path.basename(dp) == 'Horizons': continue
            for n in fn:
                if not n.lower().endswith('.xml') or 'info' not in n.lower(): continue
                s = io.open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
                for m in rx.finditer(s):
                    nd, nt = s.find('<Description>', m.end()), s.find('<Type>', m.end())
                    if nd < 0 or 0 <= nt < nd: continue
                    k = re.match(r'<Description>(TXT_KEY_\w+)</Description>', s[nd:nd + 200])
                    if k: keys.setdefault(m.group(1), k.group(1))
    if not keys: return
    krx = re.compile(r'<Tag>(' + '|'.join(sorted(set(keys.values()))) + r')</Tag>\s*<English>(.*?)</English>', re.S)
    texts = {}
    for dp, dn, fn in os.walk(os.path.join(MOD, 'Assets', 'XML', 'GameText')):
        for n in fn:
            if not n.lower().endswith('.xml'): continue
            for m in krx.finditer(io.open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()):
                v = m.group(2)
                if '<Text>' in v: v = re.search(r'<Text>(.*?)</Text>', v, re.S).group(1)
                texts.setdefault(m.group(1), html.unescape(v.strip()))
    for t, k in keys.items():
        if k in texts: _GN[t] = re.sub(r'\[[^\]]*\]', '', texts[k].split(':')[0]).strip()
def gname(t):
    return NAMES.get(t) or _GN.get(t) or (REFS['buildings'].get(t) or {}).get('name') or tech_name(t)
NUMW = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
def says_number(text, n): return bool(re.search(r'(?<![\d,.])(%d|%s)(?![\d,])' % (n, NUMW.get(n, '#')), text, re.I))
ERAS5 = REFS['eras']
def era_of(t): return ERAS5.index(REFS['techs'][t]['era'])
def lst(d, k): return [val(c) for c in d[k]] if k in d else []
def chances(ed, tag): return [(val(dict(kids(c))['Event']), int(val(dict(kids(c))['iEventChance']))) for c in (ed[tag] if tag in ed else [])]
def popup_text(d):
    """The popup text of a trigger (its one TriggerText)."""
    ts = [val(c) for c in d['TriggerTexts'].iter() if strip(c.tag) == 'Text']
    return TXT[ts[0]] if len(ts) == 1 else None
BUILDING_NAMES = None
MINOR = {'of', 'the', 'and', 'de', 'du', 'la', 'le', 'des', 'for', 'in', 'on'}
def name_rx(n):
    """A building name as a quest line may write it: a leading "The" optional, small words in any case ("School Of
    Scribes" = "School of Scribes"), and a plural (-s, -es, -y -> -ies)."""
    tail = ''
    m = re.match(r'^(.*\S) (\([^()]*\))$', n)   # "Factory (Pharmaceuticals)": the plural is "Factories (Pharmaceuticals)"
    if m: n, tail = m.group(1), ' ' + re.escape(m.group(2))
    words = n.split(' ')
    lead = ''
    if len(words) > 1 and words[0] == 'The': words = words[1:]; lead = r'(?:[Tt]he )?'
    parts = [('(?i:%s)' % re.escape(w)) if w.lower() in MINOR else re.escape(w) for w in words]
    last = words[-1]
    if last.endswith('y') and last.lower() not in MINOR: parts[-1] = re.escape(last[:-1]) + r'(?:y|ies)'
    else: parts[-1] += r'(?:s|es)?'
    return re.compile(r'(?<![\w-])' + lead + ' '.join(parts) + tail + r'(?![\w-])')
def names_in(text):
    """Names of buildings (of the mod and of the pack) that a text names; a name inside a longer one found at the same
    place does not count ("Library" in "Great Library")."""
    global BUILDING_NAMES
    if BUILDING_NAMES is None:
        BUILDING_NAMES = {}
        for t, r in REFS['buildings'].items():
            if r.get('name') and r.get('live', True) and len(r['name']) >= 4: BUILDING_NAMES[r['name']] = None
        for t, n in NAMES.items():
            if t.startswith('BUILDING_') and len(n) >= 4: BUILDING_NAMES[n] = None
    found = []
    for n in sorted(BUILDING_NAMES, key=len, reverse=True):
        if BUILDING_NAMES[n] is None: BUILDING_NAMES[n] = name_rx(n)
        for m in BUILDING_NAMES[n].finditer(text):
            if any(a <= m.start() and m.end() <= b for a, b, x in found): continue
            found.append((m.start(), m.end(), n))
    return [n for a, b, n in sorted(found)]
def squash(s): return re.sub(r'[^a-z0-9]', '', s.lower())
def goal_vs_xml(T, d, goal, where):
    """The XML conditions of a done or chapter trigger against the goal of its quest line (the text the player reads)."""
    def need(ok, what, fact):
        checked['goal: ' + fact] += 1
        if not ok: bad(T, '%s: the XML has %s, the quest line does not say so: "%s"' % (where, what, goal))
    g = lambda k: int(val(d[k])) if k in d else 0
    for t in lst(d, 'AndPreReqs'): need(tech_name(t) in goal, 'the technology %s' % tech_name(t), 'technology')
    if g('iMinPopulation'): need(says_number(goal, g('iMinPopulation')) and 'citizen' in goal, 'a city of at least %d citizens' % g('iMinPopulation'), 'population')
    if g('iNumReligions'): need(says_number(goal, g('iNumReligions')) and 'religion' in goal, 'at least %d religions' % g('iNumReligions'), 'religions')
    if g('iAngry'): need(says_number(goal, -g('iAngry')) and 'happy' in goal, '%d more happy than unhappy' % -g('iAngry'), 'happiness margin')
    if g('iUnhealthy'): need(says_number(goal, -g('iUnhealthy')) and 'health' in goal, '%d more healthy than unhealthy' % -g('iUnhealthy'), 'health margin')
    if g('iNumBuildings') > 1: need(says_number(goal, g('iNumBuildings')), '%d of the listed buildings' % g('iNumBuildings'), 'number of buildings')
    if 'iPlotType' in d: need({0: 'Peak', 1: 'hill', 2: 'flat', 3: 'water'}[g('iPlotType')].lower() in goal.lower(), 'plot type %d' % g('iPlotType'), 'plot type')
    blds = lst(d, 'BuildingsRequired')
    if blds:
        said = names_in(goal); listed = set(gname(b) for b in blds)
        # a building the quest line names must count; one the XML counts but the line does not name is a note (lists hold
        # replacement chains the line sums up), except a World Wonder: only one civilization can own it
        checked['goal: buildings named in the quest line'] += 1
        extra = [n for n in said if n not in listed and n not in [tech_name(t) for t in lst(d, 'AndPreReqs')]]
        if extra: bad(T, '%s: the quest line names %s, which the XML does not count (it counts %s)' % (where, extra, sorted(listed)))
        unnamed = [b for b in blds if gname(b) not in said]
        ww = [gname(b) for b in unnamed if (REFS['buildings'].get(b) or {}).get('cls') == 'WW']
        if ww: bad(T, '%s: the World Wonders %s count but the quest line does not name them' % (where, ww))
        rest = [gname(b) for b in unnamed if gname(b) not in ww]
        if rest: note5(T, '%s: also counts, not named in the quest line: %s' % (where, ', '.join(rest)))
    for tag in ('TerrainsRequired', 'FeaturesRequired'):
        ns = [gname(t) for t in lst(d, tag)]
        miss = [n for n in ns if squash(n) not in squash(goal)]   # "Transneptunian Space" = "trans-Neptunian space"
        checked['goal: ' + tag] += len(ns)
        if ns and len(miss) == len(ns): bad(T, '%s: the quest line names none of %s' % (where, ns))
        elif miss: note5(T, '%s: also counts, not named in the quest line: %s' % (where, ', '.join(miss)))
    if 'UnitsRequired' in d: note5(T, '%s: %d unit types count; the quest line describes them in words' % (where, len(lst(d, 'UnitsRequired'))))
def effects5(T, ed, lines, where):
    """The effects of one choice of a race or chapter (or of its crown follow-up) against the page's lines."""
    g = lambda k: int(val(ed[k])) if k in ed else 0
    city = g('bPickCity') == 1
    place = 'in the city' if city else 'in every city'
    def need(s, what):
        checked['choice: ' + what] += 1
        if not any(s in l for l in lines): bad(T, '%s: XML has %s, the page shows %s' % (where, s, lines))
    if 'FreeUnit' in ed:   # a great person as a unit: in the city of the trigger, or in the capital when the event has no city
        n = g('iNumFreeUnits') or 1; u = gname(val(ed['FreeUnit']))
        need(('A free %s unit' % u if n == 1 else '%d free %s units' % (n, u)) + (' in the city' if city else ', in your capital'), 'free great person')
    if g('bGoldenAge'): need('Starts a golden age', 'golden age')
    if g('iHappy'): need('%s happiness %s, permanently' % (signed(g('iHappy')), place), 'happiness')
    if g('iHealth'): need('%s health %s, permanently' % (signed(g('iHealth')), place), 'health')
    if g('iHappyTurns'): need('happiness %s for %d turns' % (place, g('iHappyTurns')), 'happy turns')
    if g('iCulture'): need('%s culture in the city' % signed(g('iCulture')), 'culture')
    for c in (ed['FreeSpecialistCounts'] if 'FreeSpecialistCounts' in ed else []):   # settled in the city (CvCity::applyEvent)
        x = dict(kids(c)); n = int(val(x['iFreeSpecialistCount'])); sn = gname(val(x['SpecialistType']))
        need(('%d %s%s settled in the city' % (n, sn, 's' if n > 1 else '')) if sn.startswith('Great ') else ('%d free %s' % (n, sn)), 'free specialist')
    for tag, k, w in (('BuildingExtraHappies', 'iHappy', 'happiness'), ('BuildingExtraHealths', 'iHealth', 'health')):
        for c in (ed[tag] if tag in ed else []):
            x = dict(kids(c)); s = '%s %s from every ' % (signed(int(val(x[k]))), w)
            checked['choice: ' + tag] += 1
            if not any(s in l and gname(val(x['Building'])) in l for l in lines): bad(T, '%s: XML has %s%s, the page shows %s' % (where, s, gname(val(x['Building'])), lines))
    for c in (ed['BuildingExtraCommerces'] if 'BuildingExtraCommerces' in ed else []):
        x = dict(kids(c)); s = '%s %s from every ' % (signed(int(val(x['iExtraCommerce']))), WORD[val(x['CommerceType'])])
        checked['choice: BuildingExtraCommerces'] += 1
        if not any(s in l and gname(val(x['Building'])) in l and 'in the cities you own now' in l for l in lines): bad(T, '%s: XML has %s%s, the page shows %s' % (where, s, gname(val(x['Building'])), lines))
    for c in (ed['UnitCombatPromotions'] if 'UnitCombatPromotions' in ed else []):
        x = dict(kids(c)); need('get %s, also those built later' % gname(val(x['Promotion'])), 'promotion')
def check_r5():
    """Races and sagas: XML against the quest lines, the page (data.json epics) and the guide pages Epics 1-4."""
    BU, EVI, TRG = all_xml('CIV4BuildingInfos'), all_xml('CIV4EventInfos'), all_xml('CIV4EventTriggerInfos')
    T5 = collections.OrderedDict((t, (b, dict(kids(e)))) for t, (b, e) in TRG.items() if b in R5)
    EVD = {t: dict(kids(e)) for t, (b, e) in EVI.items()}
    need_names = set()
    for t, (b, d) in T5.items():
        for k in ('TerrainsRequired', 'FeaturesRequired'): need_names.update(lst(d, k))
    for t, d in EVD.items():
        if EVI[t][0] not in R5: continue
        if 'FreeUnit' in d: need_names.add(val(d['FreeUnit']))
        for c in (d['FreeSpecialistCounts'] if 'FreeSpecialistCounts' in d else []): need_names.add(val(dict(kids(c))['SpecialistType']))
        for c in (d['UnitCombatPromotions'] if 'UnitCombatPromotions' in d else []): need_names.add(val(dict(kids(c))['Promotion']))
    load_game_names(need_names)
    E = D.get('epics') or {'races': [], 'sagas': []}
    PR = {r['id']: r for r in E['races']}; PS = {s['id']: s for s in E['sagas']}
    by_pre = {}
    for t, (b, d) in T5.items():
        for q in lst(d, 'PrereqEvents'): by_pre[q] = t
    def quest(Q):
        line = TXT[val(EVD[Q]['Description'])]; parts = line.split('[PARAGRAPH:1]')
        return parts[0].strip(), (parts[1].strip() if len(parts) > 1 else ''), TXT.get(val(EVD[Q]['QuestFailText']), '')
    def choices(trig, Pch, where, grants_out):
        evs = lst(T5[trig][1], 'Events')
        checked['choice: number'] += 1
        if len(evs) != len(Pch): bad(trig, '%s: %d choices in the XML, %d on the page' % (where, len(evs), len(Pch))); return
        for k, (ev, ch) in enumerate(zip(evs, Pch)):
            ed = EVD[ev]; w = '%s, choice %d' % (where, k + 1)
            checked['choice: text'] += 1
            if plain(ch['t']) != textplain(TXT[val(ed['Description'])]): bad(trig, '%s: page "%s", text "%s"' % (w, plain(ch['t']), TXT[val(ed['Description'])]))
            effects5(trig, ed, ch['eff'], w)
            gr = [val(ed['Building'])] if 'Building' in ed else []
            for f, p in chances(ed, 'AdditionalEvents'):   # a crown follow-up (batch SB) that grants a building
                if 'bQuest' not in EVD[f] and 'Building' in EVD[f]:
                    gr.append(val(EVD[f]['Building']))
                    if 'LocalInfoText' in EVD[f]:
                        checked['choice: crown message'] += 1
                        if plain(ch.get('via')) != textplain(TXT[val(EVD[f]['LocalInfoText'])]): bad(trig, '%s: the crown message differs on the page' % w)
            checked['choice: building granted'] += 1
            if sorted(gr) != sorted(ch.get('grant') or []): bad(trig, '%s: the XML grants %s, the page links %s' % (w, gr, ch.get('grant')))
            for x in gr: grants_out.setdefault(x, []).append((trig, k))
    grants = {}
    n_r = n_c = 0
    # ---- races (batch SR)
    for t, (b, d) in T5.items():
        if b != 'SR' or 'PrereqEvents' in d: continue
        n_r += 1; P = PR.get(t)
        if not P: bad(t, 'the race is not on the page'); continue
        tech = lst(d, 'AndPreReqs')[0]
        Q = chances(EVD[lst(d, 'Events')[0]], 'AdditionalEvents')[0][0]
        title, goal, fail = quest(Q); done = by_pre.get(Q)
        if not done: bad(t, 'no done trigger needs %s' % Q); continue
        dd = T5[done][1]
        def cmp(what, a, b_):
            checked['race: ' + what] += 1
            if a != b_: bad(t, '%s: page %r, XML/text %r' % (what, a, b_))
        cmp('title', plain(P['title']), textplain(title)); cmp('goal (quest line)', plain(P['goal']), textplain(goal)); cmp('fail text', plain(P['fail']), textplain(fail))
        cmp('joining technology', P['tech'], tech_name(tech)); cmp('era', P['era'], era_of(tech)); cmp('done trigger', P['done'], done)
        cmp('era it is won in', P['won'], max([era_of(tech)] + [era_of(x) for x in lst(dd, 'AndPreReqs')]))
        cmp('joining conditions', len(P['join']), len(lst(d, 'BuildingsRequired')))
        for bq in lst(d, 'BuildingsRequired'):   # the space races: the colony core must be named in the quest line
            checked['goal: building needed to join'] += 1
            if gname(bq) not in goal: bad(t, 'the race opens only with %s, the quest line does not name it' % gname(bq))
        cmp('story', plain(P['story']), textplain(popup_text(d)))
        cmp('popup of the winner', plain(P['doneText']), textplain(popup_text(dd)))
        goal_vs_xml(done, dd, goal, 'race goal')
        choices(done, P['choices'], 'race', grants)
        cmp('number of unit types', P['nunits'], len(lst(dd, 'UnitsRequired')))
    # ---- sagas (batches SA, SB)
    for t, (b, d) in T5.items():
        if b == 'SR' or 'PrereqEvents' in d: continue
        P = PS.get(t)
        if not P: bad(t, 'the saga is not on the page'); continue
        Q = lst(d, 'Events')[0]; k = 0; techs_so_far = [lst(d, 'AndPreReqs')[0]]
        if P['tech'] != tech_name(techs_so_far[0]): bad(t, 'opening technology: page %s, XML %s' % (P['tech'], techs_so_far[0]))
        while Q:
            k += 1; n_c += 1
            C = by_pre.get(Q); title, goal, fail = quest(Q)
            if not C: bad(t, 'no chapter trigger needs %s' % Q); break
            cd = T5[C][1]
            ch = P['chapters'][k - 1] if k <= len(P['chapters']) else None
            if not ch or ch['id'] != C: bad(C, 'chapter %d of %s is not where the page has it' % (k, t)); break
            m = re.match(r'^(.+?) \((\d+) of (\d+)\): (.+)$', title)
            def cmp(what, a, b_):
                checked['chapter: ' + what] += 1
                if a != b_: bad(C, '%s: page %r, XML/text %r' % (what, a, b_))
            cmp('title', plain(ch['title']), textplain(m.group(4)) if m else title)
            cmp('saga name in the quest line', P['name'], m.group(1) if m else None)
            cmp('goal (quest line)', plain(ch['goal']), textplain(goal))
            cmp('technologies', ch['techs'], [tech_name(x) for x in lst(cd, 'AndPreReqs')])
            techs_so_far += lst(cd, 'AndPreReqs')
            cmp('era', ch['era'], max(era_of(x) for x in techs_so_far))
            cmp('picks a city', bool(ch['city']), val(cd['bPickCity']) == '1' if 'bPickCity' in cd else False)
            cmp('popup', plain(ch['text']), textplain(popup_text(cd)))
            if ch['canFail']: cmp('fail text', plain(ch['fail']), textplain(fail))
            goal_vs_xml(C, cd, goal, 'chapter %d goal' % k)
            choices(C, ch['choices'], 'chapter %d' % k, grants)
            nxt = set(f for e_ in lst(cd, 'Events') for f, p in chances(EVD[e_], 'AdditionalEvents') if 'bQuest' in EVD[f])
            Q = list(nxt)[0] if len(nxt) == 1 else None
            if len(nxt) > 1: bad(C, 'the choices open different chapters: %s' % nxt)
        checked['saga: number of chapters'] += 1
        if k != len(P['chapters']): bad(t, '%d chapters in the XML, %d on the page' % (k, len(P['chapters'])))
    # ---- trophies, relics and crowns: the XML grants against the cards and the Epics tab
    for T, (b, e) in BU.items():
        if b not in R5: continue
        P = PAGE[T]; g = P.get('grant') or {}; gr = grants.get(T, [])
        checked['grant: granting choices'] += 1
        trigs = sorted(set(x[0] for x in gr))
        if len(trigs) != 1: bad(T, 'granted by %s' % gr); continue
        how = 'race' if T5[trigs[0]][0] == 'SR' else ('crown' if len(gr) > 1 else 'relic')
        if how == 'race': want_ev = [r['id'] for r in E['races'] if r['done'] == trigs[0]]
        else: want_ev = trigs
        if g.get('how') != how or [g.get('ev')] != want_ev: bad(T, 'the card says %s %s, the XML %s %s' % (g.get('how'), g.get('ev'), how, want_ev))
        if how == 'crown' and len(gr) != len(lst(T5[trigs[0]][1], 'Events')): bad(T, 'a crown granted by %d of %d choices' % (len(gr), len(lst(T5[trigs[0]][1], 'Events'))))
    return n_r, n_c
def check_r5_guides():
    """What the guide pages Epics 1-4 state, against the XML and the page."""
    TRG, EVI, BU = all_xml('CIV4EventTriggerInfos'), all_xml('CIV4EventInfos'), all_xml('CIV4BuildingInfos')
    T5 = collections.OrderedDict((t, dict(kids(e))) for t, (b, e) in TRG.items() if b in R5)
    def cmp(what, a, b_):
        checked['guide: ' + re.sub(r' of [A-Z0-9_]+$', '', what.split(' (')[0])] += 1
        if a != b_: bad('guide page', '%s: the guide says %s, the XML has %s' % (what, a, b_))
    EVD = {t: dict(kids(e)) for t, (b, e) in EVI.items()}
    by_pre = {q: t for t, d in T5.items() for q in lst(d, 'PrereqEvents')}
    races = []   # (opener, tech, quest line goal raw, trophy)
    for t, d in T5.items():
        if TRG[t][0] != 'SR' or 'PrereqEvents' in d: continue
        Q = chances(EVD[lst(d, 'Events')[0]], 'AdditionalEvents')[0][0]
        done = by_pre[Q]; troph = [val(EVD[e_]['Building']) for e_ in lst(T5[done], 'Events') if 'Building' in EVD[e_]]
        title, goal = TXT[val(EVD[Q]['Description'])].split('[PARAGRAPH:1]')
        races.append((t, lst(d, 'AndPreReqs')[0], title.strip(), goal.strip(), troph, bool(lst(d, 'BuildingsRequired'))))
    g2 = TXT.get('TXT_KEY_CONCEPT_HZ_EPICS_RACES_PEDIA', '')
    seen = []
    for m in re.finditer(r'\[ICON_BULLET\]\[BOLD\](.*?)\[\\BOLD\] \(([A-Za-z]+); join with \[LINK=(TECH_[A-Z0-9_]+)\][^\[]*\[\\LINK\]\)\. (.*?) Trophy: \[LINK=(BUILDING_[A-Z0-9_]+)\]', g2):
        r = [x for x in races if x[2] == m.group(1)]
        if not r: bad('guide page', 'Epics 2 names a race "%s" that the XML does not have' % m.group(1)); continue
        t, tech, title, goal, troph, space = r[0]; seen.append(t)
        cmp('Epics 2, joining technology of %s' % t, m.group(3), tech)
        cmp('Epics 2, era of %s' % t, m.group(2), D['eras'][era_of(tech)])
        cmp('Epics 2, quest line of %s (word for word)' % t, m.group(4), goal)
        cmp('Epics 2, trophy of %s' % t, [m.group(5)], troph)
    cmp('Epics 2, races listed (each once)', sorted(seen), sorted(x[0] for x in races))
    g1 = TXT.get('TXT_KEY_CONCEPT_HZ_EPICS_OVERVIEW_PEDIA', '')
    m = re.search(r'(\d+) "firsts"', g1); cmp('Epics 1, number of races', int(m.group(1)) if m else None, len(races))
    m = re.search(r'(\d+) real firsts of history and (\d+) still to come', g1)
    cmp('Epics 1, races still to come (those that need a colony in space)', int(m.group(2)) if m else None, sum(1 for x in races if x[5]))
    sagas = [t for t, d in T5.items() if TRG[t][0] != 'SR' and 'PrereqEvents' not in d]
    m = re.search(r'(\d+) storylines', g1); cmp('Epics 1, number of sagas', int(m.group(1)) if m else None, len(sagas))
    nch = 0; chap = {}
    for s in sagas:
        Q = lst(T5[s], 'Events')[0]; k = 0; rows = []
        while Q in by_pre:
            k += 1; C = by_pre[Q]; title = TXT[val(EVD[Q]['Description'])].split('[PARAGRAPH:1]')[0]
            gr = sorted(set([val(EVD[e_]['Building']) for e_ in lst(T5[C], 'Events') if 'Building' in EVD[e_]] +
                            [val(EVD[f]['Building']) for e_ in lst(T5[C], 'Events') for f, p in chances(EVD[e_], 'AdditionalEvents') if 'bQuest' not in EVD[f] and 'Building' in EVD[f]]))
            rows.append((re.sub(r'^.+? \(\d+ of \d+\): ', '', title).strip(), lst(T5[C], 'AndPreReqs'), gr))
            nxt = [f for e_ in lst(T5[C], 'Events') for f, p in chances(EVD[e_], 'AdditionalEvents') if 'bQuest' in EVD[f]]
            Q = nxt[0] if nxt else None
        chap[s] = (lst(T5[s], 'AndPreReqs')[0], rows); nch += k
    m = re.search(r'\((\d+) in all\)', g1); cmp('Epics 1, number of chapters', int(m.group(1)) if m else None, nch)
    for key in ('TXT_KEY_CONCEPT_HZ_EPICS_SAGAS_SKY_PEDIA', 'TXT_KEY_CONCEPT_HZ_EPICS_SAGAS_WORLD_PEDIA'):
        g = TXT.get(key, ''); page = 'Epics 3' if 'SKY' in key else 'Epics 4'
        for part in g.split('[PARAGRAPH:2]')[1:]:
            m = re.match(r'\[BOLD\](.*?)\[\\BOLD\] \(opens with \[LINK=(TECH_[A-Z0-9_]+)\]', part)
            if not m: bad('guide page', '%s: a saga paragraph in an unknown form: %s' % (page, part[:80])); continue
            s = [x for x in sagas if chap[x][0] == m.group(2) and TXT[val(EVD[lst(T5[x], 'Events')[0]]['Description'])].startswith(m.group(1) + ' (')]
            if len(s) != 1: bad('guide page', '%s: the saga "%s" opening with %s is not in the XML' % (page, m.group(1), m.group(2))); continue
            rows = re.findall(r'\[ICON_BULLET\]Chapter (\d+): (.*?) \(((?:\[LINK=TECH_[A-Z0-9_]+\][^\[]*\[\\LINK\](?:, )?)+)\)(?: - \[LINK=(BUILDING_[A-Z0-9_]+)\])?', part)
            want = chap[s[0]][1]
            cmp('%s, number of chapters of %s' % (page, m.group(1)), len(rows), len(want))
            for (k, title, techs, bld), (wt, wtech, wgr) in zip(rows, want):
                cmp('%s, title of %s chapter %s' % (page, m.group(1), k), title, wt)
                cmp('%s, technologies of %s chapter %s' % (page, m.group(1), k), re.findall(r'\[LINK=(TECH_[A-Z0-9_]+)\]', techs), wtech)
                cmp('%s, relic or crown of %s chapter %s' % (page, m.group(1), k), [bld] if bld else [], wgr)
def check_r5_texts():
    """Text slips worth a look: an adjective placeholder used as a noun ("The %s1_civ_adjective have ...")."""
    for k, v in TXT.items():
        if '_HZ_S' not in k: continue
        for m in re.finditer(r'%s1_civ_adjective (have|has|are|is|were|was)\b', v):
            note5(k, 'the civilization adjective stands where a noun is needed: "...%s..." (the game shows e.g. "The Roman %s ...")' % (v[max(0, m.start() - 20):m.end() + 20], m.group(1)))

if SHOW:
    for T in SHOW: show(T)
    sys.exit(0)
def report(label, n_what):
    print('\n' + label)
    for what, n in n_what: print('  %s: %d' % (what, n))
    print('  facts compared, by kind:', dict(sorted(checked.items())))
    if unmodelled: print('  tags present but not compared by this script (read them by hand):', {k: len(v) for k, v in sorted(unmodelled.items())})
    print('  DISAGREEMENTS:', len(problems))
    for T, what in problems: print('    %s: %s' % (T, what))
    if notes5:
        print('  NOTES (not disagreements: what the XML accepts beyond the words of a quest line, and text slips):', len(notes5))
        for T, what in notes5: print('    %s: %s' % (T, what))
total = 0
# round 6: its buildings (installed files only) go through the same building check; the rest is in crosscheck_r6.py
R6B = ('AB', 'AA', 'AO', 'AX')
# round 7: the buildings, wonders and capstones of the 19 threads and the buildings of the map resources (TR)
R7B = ('TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE', 'TO', 'TD', 'TR')
for label, rnd_batches in (('ROUND 3 ("Orbitals")', R3), ('ROUND 4 ("Curiosities")', R4), ('ROUND 5 ("Epics")', R5), ('ROUND 6 ("Atlas") buildings', R6B), ('ROUND 7 ("Tapestry") buildings', R7B)):
    problems = []; unmodelled = collections.defaultdict(list); checked = collections.Counter(); notes5 = []
    n = 0
    for f in sorted(glob.glob(os.path.join(HZ, 'Horizons_*_CIV4BuildingInfos.xml'))):
        if re.search(r'Horizons_([A-Z]{2})_', f).group(1) not in rnd_batches: continue
        for b in ET.parse(f).getroot().iter():
            if strip(b.tag) == 'BuildingInfo': check_building(b, f); n += 1
    counts = [('buildings compared (XML against game text against page)', n)]
    if rnd_batches == R4:
        counts += [('memorials compared with the event that grants them', check_memorials()),
                   ('troupes compared (outcome XML, help text, guide page, page)', check_troupes()),
                   ('event triggers compared (XML against page, choice by choice)', check_events())]
        check_guides(); counts.append(('guide pages Curiosities 1, 2 and 4 compared', 3))
    if rnd_batches == R5:
        n_r, n_c = check_r5()
        counts += [('world races compared (XML goal against quest line, page and guide page; every choice)', n_r),
                   ('saga chapters compared (XML goal against quest line, page and guide pages; every choice)', n_c)]
        check_r5_guides(); check_r5_texts(); counts.append(('guide pages Epics 1-4 compared', 4))
    report(label, counts)
    total += len(problems)
# round 6 ("Atlas"): its own script, crosscheck_r6.py (natural wonders, survey, spirits, outbound, peoples, pictures)
if D.get('atlas'):
    sys.path.insert(0, HERE)
    import crosscheck_r6
    total += crosscheck_r6.run(MOD, STAGED6)
# round 7 ("Tapestry"): technologies, threads, civics, map resources, re-homes and stories (crosscheck_r7.py)
if D.get('tapestry'):
    total += crosscheck_r7.run(MOD)
# round 8 ("Crescendo"): every round-8 item of the installed XML on the page once, with its numbers (crosscheck_r8.py)
if D.get('crescendo'):
    import crosscheck_r8
    total += crosscheck_r8.run(MOD)
if STALE_GUIDE:
    print('\nNOTES on guide pages of earlier rounds (round 7 moved these entries onto new technologies; not disagreements of the page):', len(STALE_GUIDE))
    for x in STALE_GUIDE: print('  ' + x)
print('\nDISAGREEMENTS IN ALL:', total)
