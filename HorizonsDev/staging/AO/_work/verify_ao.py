# -*- coding: utf-8 -*-
"""verify_ao.py - independent post-emit checker for Horizons batch AO (round 6 "Atlas", Outbound part 1).

Reads only the written files (not gen_ao.py's data) plus the live mod, and proves the batch rules that the general
validator (tools/hz_validate.py) cannot know:
  * wonders: World Wonder conventions of space wonders (FutureBuildings / OW house style), cost band, a late enabled
    tech, no Earth category, every gate (in-city building, terrain, feature) live and actually present on the C2C_Sol
    map with a terrain whose map categories match the wonder's, no installed-Horizons Type referenced;
  * triggers: once per player (no bRecurring), weight > 0, iPercentGamesActive 100, bPickCity + exactly one required
    building + iNumBuildings 1 (ENGINE_FACTS D16), a later enabled tech in AndPreReqs, no ObsoleteTechs, three
    choices, EventArt = hz_ao_<name>; the required building is a live or AO wonder with no ObsoleteTech (read in the
    live XML), and buildable on the Sol map;
  * events: schema child order, bPickCity, banned tags (iTechPercent, Tech, iFood, iFoodPercent,
    BuildingExtraHappies / Healths, population, AdditionalEvents), a building bonus only on the trigger's own wonder,
    one choice free of every cost (no gold, culture, tech, anger), free units only great people;
  * text: every key defined and used, ASCII, no percent sign or markup, placeholders, word bands, hard-science bans,
    exoplanets named with "confirmed" or "candidate";
  * art_AO.tsv rows; Type and display-name collisions with the live mod (names_existing_r6.tsv) and every other batch.
Run:  python verify_ao.py      (exit code 1 on any failure)
"""
import os, re, sys, glob, json, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BATCH))
MOD = os.path.dirname(HZ)
MODS = os.path.join(BATCH, 'Modules', 'Horizons')
F_B = os.path.join(MODS, 'Horizons_AO_CIV4BuildingInfos.xml')
F_T = os.path.join(MODS, 'Horizons_AO_CIV4EventTriggerInfos.xml')
F_E = os.path.join(MODS, 'Horizons_AO_CIV4EventInfos.xml')
F_X = os.path.join(BATCH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AO_CIV4GameText.xml')
F_A = os.path.join(BATCH, 'art_AO.tsv')

FAIL = []
NOTE = []


def fail(msg):
    FAIL.append(msg)


def ln(el):
    return el.tag.rsplit('}', 1)[-1]


def kids(el):
    return [c for c in el if isinstance(c.tag, str)]


def child(el, name):
    for c in kids(el):
        if ln(c) == name:
            return c
    return None


def val(el, name, default=None):
    c = child(el, name)
    return c.text.strip() if c is not None and c.text else default


def entries(path, kind):
    raw = open(path, 'rb').read()
    for i, b in enumerate(raw):
        if b > 127:
            fail('%s: non-ASCII byte at offset %d' % (os.path.basename(path), i))
            break
    root = ET.fromstring(raw)
    return [e for e in root.iter() if ln(e) == kind]


# ------------------------------------------------------------------ live references
REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json')))
TECHS, LIVEB = REFS['techs'], REFS['buildings']


def tech_ok(t):
    return t in TECHS and TECHS[t]['enabled']


def tx(t):
    return TECHS[t]['x']


def schema_order(kind):
    s = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s" content="eltOnly">(.*?)</ElementType>' % kind, s, re.S)
    return re.findall(r'<element type="([A-Za-z0-9_]+)"', m.group(1))


def live_building_blocks(types):
    """ObsoleteTech / ReplacementBuildings / MapCategoryTypes of the given Types, read from the live XML (last
    definition wins, as the module loader does; .bak files skipped)."""
    files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*.xml'))
    files += [f for f in glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*CIV4BuildingInfos.xml'), recursive=True)]
    out = {}
    pat = re.compile(r'<BuildingInfo>\s*<Type>(%s)</Type>(.*?)</BuildingInfo>' % '|'.join(types), re.S)
    for f in files:
        try:
            s = open(f, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        for m in pat.finditer(s):
            body = m.group(2)
            ob = re.search(r'<ObsoleteTech>([^<]+)</ObsoleteTech>', body)
            rp = re.search(r'<ReplacementBuildings>(.*?)</ReplacementBuildings>', body, re.S)
            cats = re.findall(r'<MapCategoryType>([^<]+)</MapCategoryType>', body)
            out[m.group(1)] = dict(obsolete=ob.group(1) if ob else None,
                                   repl=re.findall(r'BUILDING_[A-Z0-9_]+', rp.group(1)) if rp else [],
                                   cats=cats, file=os.path.relpath(f, MOD))
    return out


def terrain_cats():
    s = open(os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000', 'P2K_CIV4TerrainInfos.xml'), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    out = {}
    for m in re.finditer(r'<TerrainInfo>\s*<Type>([^<]+)</Type>(.*?)</TerrainInfo>', s, re.S):
        out[m.group(1)] = re.findall(r'<MapCategoryType>([^<]+)</MapCategoryType>', m.group(2))
    return out


SOL = open(os.path.join(MOD, 'PrivateMaps', 'C2C_Sol.py'), encoding='utf-8', errors='replace').read()

# ------------------------------------------------------------------ text
TEXT = {}
for e in entries(F_X, 'TEXT'):
    k, v = val(e, 'Tag'), val(e, 'English', '')
    if k in TEXT:
        fail('text key %s defined twice' % k)
    TEXT[k] = v
USED = set()


def need_text(k, where):
    USED.add(k)
    if k not in TEXT:
        fail('%s: text key %s missing' % (where, k))


# ------------------------------------------------------------------ wonders
BUILD = entries(F_B, 'BuildingInfo')
AO_TYPES = set()
WONDER_TECH = {}
WONDER_CATS = {}
if len(BUILD) != 6:
    fail('expected 6 wonders, found %d' % len(BUILD))
TCATS = terrain_cats()
for b in BUILD:
    t = val(b, 'Type')
    AO_TYPES.add(t)
    key = t[len('BUILDING_'):]
    if not t.startswith('BUILDING_HZ_'):
        fail('%s: Type prefix' % t)
    for tag, want in (('iMaxGlobalInstances', '1'), ('iConquestProb', '100'), ('iHurryCostModifier', '10000'),
                      ('iAsset', '20'), ('ArtDefineTag', 'ART_DEF_' + t), ('MovieDefineTag', 'ART_DEF_MOVIE_' + key),
                      ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
                      ('Strategy', 'TXT_KEY_' + t + '_STRATEGY')):
        if val(b, tag) != want:
            fail('%s: <%s> is %s, want %s' % (t, tag, val(b, tag), want))
    for k in ('Description', 'Civilopedia', 'Strategy'):
        need_text(val(b, k), t)
    if child(b, 'iMaxPlayerInstances') is not None:
        fail('%s: a World Wonder must not carry iMaxPlayerInstances' % t)
    cost = int(val(b, 'iCost', '0'))
    if not (27255 <= cost <= 38255 and cost % 100 == 55):
        fail('%s: iCost %d outside the space World Wonder band 27,255-38,255 ending in 55' % (t, cost))
    tech = val(b, 'PrereqTech')
    if not tech_ok(tech) or tx(tech) < 110:
        fail('%s: tech %s not an enabled Transhuman / Stellar tech' % (t, tech))
    WONDER_TECH[t] = tech
    cats = [c.text for c in child(b, 'MapCategoryTypes')] if child(b, 'MapCategoryTypes') is not None else []
    if not cats or 'MAPCATEGORY_EARTH' in cats:
        fail('%s: map categories %s (space wonder expected)' % (t, cats))
    # every referenced building must be live (no installed-Horizons Types: the batch validator cannot see them)
    for el in b.iter():
        if ln(el) == 'BuildingType' or (ln(el) == 'Building'):
            bt = el.text.strip()
            if bt.startswith('BUILDING_HZ_'):
                fail('%s: references Horizons Type %s' % (t, bt))
            elif bt not in LIVEB or not LIVEB[bt]['live']:
                fail('%s: references unknown or dead building %s' % (t, bt))
    incity = [c.text for c in child(b, 'PrereqInCityBuildings')] if child(b, 'PrereqInCityBuildings') is not None else []
    for bt in incity:
        if not set(LIVEB.get(bt, {}).get('cats', [])) & set(cats):
            fail('%s: in-city prerequisite %s cannot stand in a %s city' % (t, bt, cats))
        bt_tech = LIVEB.get(bt, {}).get('tech')
        if bt_tech and bt_tech in TECHS and tx(bt_tech) > tx(tech):
            fail('%s: in-city prerequisite %s unlocks after the wonder' % (t, bt))
    terr = [val(p, 'TerrainType') for p in child(b, 'PrereqOrTerrain')] if child(b, 'PrereqOrTerrain') is not None else []
    feat = [val(p, 'FeatureType') for p in child(b, 'PrereqOrFeature')] if child(b, 'PrereqOrFeature') is not None else []
    if not terr and not feat and len(incity) < 2:
        NOTE.append('%s: no vicinity gate (in-city buildings only)' % t)
    for tr in terr:
        if tr not in TCATS:
            fail('%s: terrain %s unknown' % (t, tr))
        elif not set(TCATS[tr]) & set(cats):
            fail('%s: terrain %s has categories %s, none of the wonder\'s %s' % (t, tr, TCATS[tr], cats))
        if '"%s"' % tr not in SOL:
            fail('%s: terrain %s is never placed by C2C_Sol.py' % (t, tr))
        if tr in ('TERRAIN_SUN', 'TERRAIN_ORBIT'):
            fail('%s: impassable terrain gate' % t)
    for fe in feat:
        if fe not in REFS['types']:
            fail('%s: feature %s unknown' % (t, fe))
        if '"%s"' % fe not in SOL:
            fail('%s: feature %s is never placed by C2C_Sol.py' % (t, fe))
    # great-person units are MAPCATEGORY_EARTH: a space wonder must not breed them (review B, AO-1)
    if val(b, 'GreatPeopleUnitType') and 'MAPCATEGORY_EARTH' not in cats:
        fail('%s: GreatPeopleUnitType on a space wonder - the units could never leave the city' % t)
    fs = child(b, 'FreeSpecialistCounts')
    if fs is not None:
        for x in fs:
            if not (val(x, 'SpecialistType') or '').startswith('SPECIALIST_'):
                fail('%s: bad FreeSpecialistCount' % t)
    # orbital megacities: a per-citizen share, the round-3 standard (review B, AO-3)
    if set(cats) & {'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_CISLUNAR'} and \
            child(b, 'YieldPerPopChanges') is None and child(b, 'CommercePerPopChanges') is None:
        fail('%s: orbital wonder without a per-citizen yield or commerce' % t)
    WONDER_CATS[t] = cats
    if child(b, 'ObsoleteTech') is not None:
        fail('%s: wonders of this batch never obsolete (events hang on them)' % t)

# ------------------------------------------------------------------ triggers and events
TRIG = entries(F_T, 'EventTriggerInfo')
EVS = {val(e, 'Type'): e for e in entries(F_E, 'EventInfo')}
ORDER_T, ORDER_E = schema_order('EventTriggerInfo'), schema_order('EventInfo')


def check_order(el, order, what):
    idx = [order.index(ln(c)) if ln(c) in order else -1 for c in kids(el)]
    if -1 in idx:
        fail('%s: tag not in schema: %s' % (what, [ln(c) for c, i in zip(kids(el), idx) if i == -1]))
    elif idx != sorted(idx):
        fail('%s: children out of schema order' % what)


required = set()
for t in TRIG:
    required.update(c.text for c in child(t, 'BuildingsRequired'))
LIVEBLOCKS = live_building_blocks(sorted(x for x in required if x not in AO_TYPES))
GREAT = {'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER'}
BANNED_EV = ('iTechPercent', 'Tech', 'TechFlavors', 'iFood', 'iFoodPercent', 'BuildingExtraHappies',
             'BuildingExtraHealths', 'iPopulationChange', 'AdditionalEvents', 'iRevoltTurns', 'Building',
             'PythonCallback', 'PythonCanDo')
used_events = set()
if not 12 <= len(TRIG) <= 16:
    fail('expected about 14 triggers, found %d' % len(TRIG))
TABLE = []
for t in TRIG:
    tt = val(t, 'Type')
    name = tt[len('EVENTTRIGGER_HZ_'):]
    check_order(t, ORDER_T, tt)
    if not tt.startswith('EVENTTRIGGER_HZ_AO_'):
        fail('%s: Type prefix' % tt)
    if val(t, 'iPercentGamesActive') != '100':
        fail('%s: iPercentGamesActive' % tt)
    # paced reports (lead's decision on review B AO-2): -1 weight + the HzAtlas pacer; a -1 trigger re-fires every turn
    # until a choice is applied, so the always-available choice below is mandatory (checked further down)
    if val(t, 'iWeight') != '-1':
        fail('%s: iWeight %s, want -1 (paced report)' % (tt, val(t, 'iWeight')))
    if val(t, 'PythonCanDo') != 'hzAtlasStoryTurn':
        fail('%s: PythonCanDo %s, want the pacer hzAtlasStoryTurn' % (tt, val(t, 'PythonCanDo')))
    for bad in ('PythonCanDoCity', 'PythonCallback'):
        if child(t, bad) is not None:
            fail('%s: unexpected <%s>' % (tt, bad))
    if val(t, 'bRecurring', '0') != '0':
        fail('%s: recurring' % tt)
    if val(t, 'bPickCity') != '1' or val(t, 'iNumBuildings') != '1':
        fail('%s: needs bPickCity 1 and iNumBuildings 1' % tt)
    if val(t, 'bShowPlot') != '0':
        fail('%s: bShowPlot should be 0 (no plot)' % tt)
    if child(t, 'ObsoleteTechs') is not None:
        fail('%s: ObsoleteTechs (not needed: no tech percent in this batch)' % tt)
    for bad in ('iNumBuildingsGlobal', 'iNumPlotsRequired', 'bGlobal', 'OrPreReqs'):
        if child(t, bad) is not None:
            fail('%s: unexpected <%s>' % (tt, bad))
    reqs = [c.text for c in child(t, 'BuildingsRequired')]
    if len(reqs) != 1:
        fail('%s: exactly one required building expected' % tt)
    rb = reqs[0]
    rcats = []
    if rb in AO_TYPES:
        rtech = WONDER_TECH[rb]
        rcats = WONDER_CATS.get(rb, [])
    else:
        lb = LIVEB.get(rb)
        if lb is None or not lb['live'] or lb['cls'] != 'WW':
            fail('%s: %s is not a live World Wonder' % (tt, rb))
            continue
        rtech = lb['tech']
        blk = LIVEBLOCKS.get(rb)
        if blk is None:
            fail('%s: %s not found in the live XML' % (tt, rb))
        else:
            if blk['obsolete']:
                fail('%s: %s obsoletes at %s' % (tt, rb, blk['obsolete']))
            if blk['repl']:
                NOTE.append('%s: %s has ReplacementBuildings %s - the event dies in a city where it is replaced'
                            % (tt, rb, blk['repl']))
            cats = blk['cats'] or lb['cats']
            rcats = cats
            if not set(cats) & {'MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_SOLAR_SYSTEM',
                                'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC'}:
                fail('%s: %s cannot be built on the Sol map (%s)' % (tt, rb, cats))
    pre = [c.text for c in child(t, 'AndPreReqs')] if child(t, 'AndPreReqs') is not None else []
    if len(pre) != 1 or not tech_ok(pre[0]):
        fail('%s: one enabled AndPreReqs tech expected, got %s' % (tt, pre))
    elif rtech in TECHS and tx(pre[0]) < tx(rtech):
        fail('%s: tech %s (x%d) earlier than the wonder\'s %s (x%d)' % (tt, pre[0], tx(pre[0]), rtech, tx(rtech)))
    if val(t, 'EventArt') != 'Art/Event_Images/Horizons/hz_%s.dds' % name.lower():
        fail('%s: EventArt %s' % (tt, val(t, 'EventArt')))
    for c in child(t, 'WorldNewsTexts'):
        need_text(c.text, tt)
    body_key = val(child(child(t, 'TriggerTexts'), 'TriggerText'), 'Text')
    need_text(body_key, tt)
    evs = [c.text for c in child(t, 'Events')]
    if len(evs) != 3:
        fail('%s: %d choices, want 3' % (tt, len(evs)))
    free, kinds = False, []
    for e in evs:
        used_events.add(e)
        ei = EVS.get(e)
        if ei is None:
            fail('%s: event %s missing' % (tt, e))
            continue
        check_order(ei, ORDER_E, e)
        need_text(val(ei, 'Description'), e)
        if val(ei, 'bPickCity') != '1':
            fail('%s: bPickCity missing' % e)
        for bad in BANNED_EV:
            if child(ei, bad) is not None:
                fail('%s: banned tag <%s>' % (e, bad))
        gold = int(val(ei, 'iGold', '0'))
        if gold and val(ei, 'bGameSpeedScale') != '1':
            fail('%s: gold without bGameSpeedScale' % e)
        bxc = child(ei, 'BuildingExtraCommerces')
        kind = []
        if bxc is not None:
            for x in bxc:
                if val(x, 'Building') != rb:
                    fail('%s: building bonus on %s, not on the trigger\'s wonder %s' % (e, val(x, 'Building'), rb))
            kind.append('bonus')
        fu = val(ei, 'FreeUnit')
        if fu:
            if fu not in GREAT:
                fail('%s: free unit %s is not a great person' % (e, fu))
            if rcats != ['MAPCATEGORY_EARTH']:
                fail('%s: great-person unit granted in a %s city - it could never leave (use a great specialist)'
                     % (e, rcats))
            kind.append('person')
        fsc = child(ei, 'FreeSpecialistCounts')
        if fsc is not None:
            for x in fsc:
                if not (val(x, 'SpecialistType') or '').startswith('SPECIALIST_GREAT_'):
                    fail('%s: free specialist is not a great specialist' % e)
            kind.append('person')
        if child(ei, 'iCulture') is not None:
            kind.append('culture')
        if child(ei, 'iHappy') is not None:
            kind.append('happy')
        if child(ei, 'bGoldenAge') is not None:
            kind.append('golden')
        if not kind and child(ei, 'iHappyTurns') is None:
            fail('%s: choice with no effect' % e)
        kinds.append('+'.join(kind) or 'festival')
        if gold >= 0 and child(ei, 'iCulture') is None and child(ei, 'iHurryAnger') is None:
            free = True
    if not free:
        fail('%s: no choice free of every cost (gold, culture, anger)' % tt)
    if len(set(kinds)) < 3:
        fail('%s: choices are not of three different kinds: %s' % (tt, kinds))
    TABLE.append((name, rb, pre[0] if pre else '?', kinds))
for e in EVS:
    if e not in used_events:
        fail('event %s is not offered by any trigger' % e)

# ------------------------------------------------------------------ text rules
PH = re.compile(r'%[sdD]\d+(?:_[a-z_]+)?')
BAN = re.compile(r'(?i)\b(aliens?|extraterrestrials?|warp|faster[ -]than[ -]light|hyperspace|wormholes?|teleport\w*|'
                 r'magic|decoded|first contact|they answered|reply came)\b')
PLANETS = ('Proxima b', 'K2-18 b', 'TRAPPIST-1 e', 'Alpha Centauri')


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,-]*", PH.sub('X', s)))


for k, v in TEXT.items():
    if k not in USED:
        fail('text key %s defined but never used' % k)
    if any(ord(ch) > 127 for ch in v) or any(ch in v for ch in '<>&[]"'):
        fail('%s: forbidden character' % k)
    ph = set(PH.findall(v))
    rest = PH.sub('', v)
    if '%' in rest:
        fail('%s: percent sign in text' % k)
    if k.endswith('_PEDIA'):
        lo, hi, allowed = 90, 160, set()
    elif k.endswith('_STRATEGY'):
        lo, hi, allowed = 10, 50, set()
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_'):
        lo, hi, allowed = 60, 100, {'%s2_city'}
        if '%s2_city' not in ph:
            fail('%s: popup body does not name the city' % k)
        for p in PLANETS:
            if p in v and not re.search(r'\b(confirmed|candidate)\b', v):
                fail('%s: names %s without saying confirmed or candidate' % (k, p))
    elif k.startswith('TXT_KEY_EVENTTRIGGER_'):
        lo, hi, allowed = 8, 30, {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_'):
        lo, hi, allowed = 3, 14, set()
    else:
        lo, hi, allowed = 1, 6, set()
    if ph - allowed:
        fail('%s: placeholders %s not allowed here' % (k, sorted(ph - allowed)))
    n = words(v)
    if not lo <= n <= hi:
        fail('%s: %d words, want %d-%d' % (k, n, lo, hi))
    m = BAN.search(v)
    if m:
        fail('%s: hard-science ban word "%s"' % (k, m.group(0)))

# ------------------------------------------------------------------ art table
rows = [l.rstrip('\n').split('\t') for l in open(F_A, encoding='ascii')]
if rows[0] != ['id', 'kind', 'subject', 'brief']:
    fail('art_AO.tsv header %s' % rows[0])
seen = collections.Counter()
want = set()
for b in BUILD:
    k = val(b, 'Type')[len('BUILDING_'):].lower()
    want.update({(k, 'icon'), (k, 'splash')})
for t in TRIG:
    want.add(('hz_' + val(t, 'Type')[len('EVENTTRIGGER_HZ_'):].lower(), 'event'))
for r in rows[1:]:
    if len(r) != 4 or not all(x.strip() for x in r):
        fail('art row malformed: %s' % r[:2])
        continue
    seen[(r[0], r[1])] += 1
    if r[3].count('. ') < 1:
        fail('art row %s %s: brief too thin' % (r[0], r[1]))
if set(seen) != want or any(n > 1 for n in seen.values()):
    fail('art rows %s missing / %s extra' % (sorted(want - set(seen)), sorted(set(seen) - want)))

# ------------------------------------------------------------------ collisions
names_tsv = os.path.join(HZ, 'content', 'r6', 'names_existing_r6.tsv')
live_types, live_names = set(), collections.defaultdict(set)
for line in open(names_tsv, encoding='utf-8', errors='replace'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 3:
        live_types.add(p[1])
        live_names[p[2].strip().lower()].add(p[1])
mine = AO_TYPES | {val(t, 'Type') for t in TRIG} | set(EVS)
for t in sorted(mine & live_types):
    fail('Type %s already exists in the game' % t)
for b in BUILD:
    nm = TEXT.get(val(b, 'Description'), '').lower()
    if nm in live_names:
        fail('display name "%s" already used by %s' % (nm, sorted(live_names[nm])[:3]))
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', '**', '*.xml'), recursive=True):
    if os.path.abspath(f).startswith(os.path.abspath(BATCH) + os.sep):
        continue
    s = open(f, encoding='utf-8', errors='replace').read()
    for t in re.findall(r'<Type>([^<]+)</Type>', s):
        if t in mine:
            fail('Type %s also defined in %s' % (t, os.path.relpath(f, HZ)))

# ------------------------------------------------------------------ report
for n in NOTE:
    print('note:', n)
for name, rb, tech, kinds in TABLE:
    print('  %-22s %-38s %-30s %s' % (name, rb, tech, ' / '.join(kinds)))
if FAIL:
    print('\n'.join('FAIL: ' + f for f in FAIL))
    print('verify_ao: %d failure(s)' % len(FAIL))
    sys.exit(1)
print('verify_ao: all checks passed (%d wonders, %d triggers, %d events, %d text keys, %d art rows)'
      % (len(BUILD), len(TRIG), len(EVS), len(TEXT), len(rows) - 1))
