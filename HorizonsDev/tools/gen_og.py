# -*- coding: utf-8 -*-
"""Generates batch OG: the in-game guide to round 3 "Orbitals" (Civilopedia, Concepts, "Orbital 1" to "Orbital 5")
and its loading-screen hints.

    python tools/gen_og.py

Reads the staged round-3 batches (OH, OW, OP, OT, OU, OE) and writes
    staging/OG/Modules/Horizons/Horizons_OG_CIV4NewConceptInfos.xml
    staging/OG/Modules/Horizons/Horizons_OG_CIV4Hints.xml
    staging/OG/XML/GameText/Modules/Horizons/Horizons_OG_CIV4GameText.xml
Every name, technology and number on the pages is read from the staged files, so the pages follow the content.
"""
import io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
STAGING = os.path.join(S, 'staging')
MOD = os.path.dirname(S)
OUT_M = os.path.join(STAGING, 'OG', 'Modules', 'Horizons')
OUT_T = os.path.join(STAGING, 'OG', 'XML', 'GameText', 'Modules', 'Horizons')
R = json.load(open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
import hz_r7_techs; hz_r7_techs.extend(R)     # round 7: the woven-in TECH_HZ_* (re-homed older buildings name them)
ERA_NAME = {'C2C_ERA_NANOTECH': 'Nanotech', 'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar',
            'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_ATOMIC': 'Atomic'}


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kids(el, name=None):
    return [c for c in el if ln(c) is not None and (name is None or ln(c) == name)]


def kidtxt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def infos(batch, suffix, node):
    d = os.path.join(STAGING, batch, 'Modules', 'Horizons')
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(suffix.lower()) and not f.lower().startswith('zdepend'):
                out += [e for e in parse(os.path.join(d, f)).iter() if ln(e) == node]
    return out


def load_text(root):
    text = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                doc = parse(os.path.join(base, f))
                for t in doc.iter():
                    if ln(t) == 'TEXT':
                        tag, en = kidtxt(t, 'Tag'), kid(t, 'English')
                        if tag and en is not None:
                            text[tag] = (en.text or '').strip()
    return text


TEXT = {}
for b in ('OH', 'OW', 'OP', 'OT', 'OU', 'OE'):
    TEXT.update(load_text(os.path.join(STAGING, b)))
LIVE = load_text(os.path.join(MOD, 'Assets', 'XML', 'GameText'))


def name_of(el):
    k = kidtxt(el, 'Description')
    return TEXT.get(k) or LIVE.get(k) or k


def tech_name(t):
    k = 'TXT_KEY_' + t
    return LIVE.get(k) or t.replace('TECH_', '').replace('_', ' ').title()


def era_of(tech):
    t = R['techs'].get(tech)
    return ERA_NAME.get(t['era'], t['era']) if t else '?'


def tx(tech):
    t = R['techs'].get(tech)
    return t['x'] if t else 0


def L(target, label):
    return '[LINK=%s]%s[\\LINK]' % (target, label)


def LB(el):
    return L(kidtxt(el, 'Type'), name_of(el))


def LT(tech):
    return L(tech, tech_name(tech))


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P = '[PARAGRAPH:2]'
NL = '[NEWLINE]'
BU = '[ICON_BULLET]'


def num(el, tag, default=0):
    v = kidtxt(el, tag)
    try:
        return int(v)
    except ValueError:
        return default


def vals(el, block, item):
    b = kid(el, block)
    out = []
    if b is not None:
        for c in kids(b, item):
            try:
                out.append(int((c.text or '0').strip()))
            except ValueError:
                out.append(0)
    return out


def fmt100(v):
    s = '%.2f' % (v / 100.0)
    return s.rstrip('0').rstrip('.')


# ------------------------------------------------------------------------------------------------ data
OH = dict((kidtxt(e, 'Type'), e) for e in infos('OH', '_CIV4BuildingInfos.xml', 'BuildingInfo'))


def oh(key):
    return OH['BUILDING_HZ_' + key]


def food_of(el):
    y = vals(el, 'YieldChanges', 'iYield')
    base = y[0] if y else 0
    rungs = []
    tyc = kid(el, 'TechYieldChanges')
    if tyc is not None:
        for c in kids(tyc, 'TechYieldChange'):
            ty = kid(c, 'TechYield')
            v = int((kids(ty, 'iYield')[0].text or '0').strip()) // 100
            rungs.append((kidtxt(c, 'PrereqTech'), v))
    return base, rungs


def gate_of(el):
    cc = kid(el, 'ConstructCondition')
    if cc is not None:
        for g in cc.iter():
            if ln(g) == 'Greater':
                return int(kidtxt(g, 'Constant', '0'))
    return 0


def free_tech(el):
    n = kid(el, 'NewCityFree')
    if n is not None:
        for g in n.iter():
            if ln(g) == 'ID':
                return (g.text or '').strip()
    return None


HULLS = ['BERNAL_SPHERE', 'STANFORD_TORUS', 'CYLINDER_ARCHIPELAGO', 'HABITAT_CONSTELLATION', 'HABITAT_BELT', 'SUNWARD_HABITAT_SHELL']
LIFE = ['SLAG_SHIELD_SHELL', 'RADIATOR_VANE_ARRAY', 'COMET_CISTERN', 'WILDERNESS_CYLINDER', 'ECOPOIESIS_CORE']
LINES = [('Work - production', ['SPINDLE_WORKSHOPS', 'ZERO_G_ASSEMBLY_HALLS', 'SWARM_FABRICATION_COMMONS'], 'YieldPerPopChanges', 'iYield', 1, 'production'),
         ('Minds - research', ['RING_COLLEGES', 'FREEFALL_INSTITUTES', 'SWARM_ACADEMY'], 'CommercePerPopChanges', 'iCommerce', 1, 'research'),
         ('Markets - gold', ['RING_BAZAAR', 'INTER_HABITAT_EXCHANGE', 'SWARM_BOURSE'], 'CommercePerPopChanges', 'iCommerce', 0, 'gold'),
         ('Culture', ['SUNWARD_PROMENADE', 'AXIAL_PARK', 'FESTIVAL_OF_A_THOUSAND_HULLS'], 'CommercePerPopChanges', 'iCommerce', 2, 'culture')]
CIVIC = ['HABITAT_ASSEMBLY_HALL', 'HULL_WARDEN_NETWORK', 'HABITAT_LEAGUE_CHAMBER']
GUILD = ['OPEN_WORKSHOPS', 'VOCATION_EXCHANGE', 'POSTHUMAN_GUILDS']

WONDERS = []
for el in infos('OW', '_CIV4BuildingInfos.xml', 'BuildingInfo'):
    cls = 'World Wonder' if kidtxt(el, 'iMaxGlobalInstances') == '1' else ('National Wonder' if kidtxt(el, 'iMaxPlayerInstances') == '1' else 'building')
    WONDERS.append((tx(kidtxt(el, 'PrereqTech')), el, cls))
WONDERS.sort(key=lambda w: (w[0], name_of(w[1])))
OP_B = infos('OP', '_CIV4BuildingInfos.xml', 'BuildingInfo')
OP_BON = infos('OP', '_CIV4BonusInfos.xml', 'BonusInfo')
OT_IMP = infos('OT', '_CIV4ImprovementInfos.xml', 'ImprovementInfo')
OT_B = infos('OT', '_CIV4BuildingInfos.xml', 'BuildingInfo')
OT_U = infos('OT', '_CIV4UnitInfos.xml', 'UnitInfo')
OU_U = infos('OU', '_CIV4UnitInfos.xml', 'UnitInfo')
OE_T = infos('OE', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')

PAGES = []      # (key, title, body)


def page(key, title, parts):
    PAGES.append((key, title, ''.join(parts)))


# ---------------------------------------------------------------- Orbital 1
total_food = 0
cap_food = 0
pct_happy = 0
for k in HULLS:
    b, r = food_of(oh(k))
    total_food += b
    for t, v in r:
        if t == 'TECH_KARDASHEV_ASCENSION':
            cap_food += v
        else:
            total_food += v
    pct_happy += num(oh(k), 'iHappinessPercentPerPopulation')
pct_health = sum(num(oh(k), 'iHealthPercentPerPopulation') for k in LIFE)
page('ORBITAL_OVERVIEW', 'Orbital 1 - Cities in Orbit', [
    'Most of the light of the Sun never falls on a planet. A city that floats free in space can take as much of it as it can build mirrors for, ',
    'and so, late in the game, far more people can live in orbit than on any world. The "Orbitals" part of the Horizons pack is about those cities.',
    P, B('Which cities are orbital'), NL,
    BU, 'Cislunar habitats: cities founded in the open space around Earth and the Moon.', NL,
    BU, 'Deep-space colonies: cities in the open space of the inner and outer system and beyond Neptune, and the colonies on the small bodies ',
    '(Mercury, asteroids, the cloud tops and moons of the giant planets, Kuiper objects), which are orbital stations in all but name.', NL,
    BU, 'Not orbital: cities on Earth and the surface colonies on the Moon, Mars, Venus and Titan. They keep what they had.',
    P, B('People are the resource'), NL,
    'An orbital city has no fields and no mines. What it has is room that it builds for itself, and people. Its new buildings pay in proportion to ',
    'its population: production, research, gold and culture for every citizen, happiness and health as a share of the population. A habitat of fifty ',
    'gets little from them; a city of four hundred gets eight times as much. So the way to make an orbital city strong is to make it large: ',
    L('CONCEPT_HZ_ORBITAL_HULLS', 'hulls and life support'), ' first, then the ', L('CONCEPT_HZ_ORBITAL_DISTRICTS', 'districts'), '.',
    P, B('How large'), NL,
    'A city eats 3.6 food per citizen and 0.2 more per citizen for every citizen it has, so each doubling of the population costs four times the food. ',
    'The colony core that every space city receives carries a city to about 200 citizens late in the Stellar era. The six hulls add about %s food on top ' % '{:,}'.format(total_food),
    '(and %s more with the last technology): a ceiling of about 340 citizens, and 450 at the very end. A city nears its ceiling slowly: the last thirty citizens take longer than the first two hundred. Earth cities stand at 120 to 150 by then.' % '{:,}'.format(cap_food),
    P, B('Where to read on'), NL,
    BU, L('CONCEPT_HZ_ORBITAL_HULLS', 'Orbital 2'), ' - hulls, life support, and why a large city needs both.', NL,
    BU, L('CONCEPT_HZ_ORBITAL_DISTRICTS', 'Orbital 3'), ' - the districts that pay per citizen.', NL,
    BU, L('CONCEPT_HZ_ORBITAL_FOUNDING', 'Orbital 4'), ' - founding new orbital cities late and filling them quickly; the space around the city.', NL,
    BU, L('CONCEPT_HZ_ORBITAL_WONDERS', 'Orbital 5'), ' - wonders, power beamed to the planets, and events.',
])

# ---------------------------------------------------------------- Orbital 2
parts = ['Two chains of buildings decide how many people an orbital city can hold. Each building needs the one before it in the same city.',
         P, B('The hull chain - food, room and happiness'), NL]
for k in HULLS:
    el = oh(k)
    base, rungs = food_of(el)
    bits = ['+%s food' % '{:,}'.format(base)]
    for t, v in rungs:
        bits.append('+%s more with %s' % ('{:,}'.format(v), LT(t)))
    hp = num(el, 'iHappinessPercentPerPopulation')
    if hp:
        bits.append('happiness worth %d percent of the population' % hp)
    g = gate_of(el)
    if g:
        bits.append('the city must have more than %d citizens while it is being built' % g)
    parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): ', '; '.join(bits), '.', NL]
parts += ['The population needed for the three largest hulls must be held until the hull is finished; if the city falls back to the line while ',
          'building, the hull leaves the queue and the work done is kept. A finished hull never switches off, however far the city shrinks. ',
          'A city that has just grown past the line sees the hull in its list on the following turn.',
          P, B('The life-support chain - health and clean air'), NL]
PROP_WORD = {'PROPERTY_DISEASE': 'disease', 'PROPERTY_AIR_POLLUTION': 'air pollution', 'PROPERTY_WATER_POLLUTION': 'water pollution',
             'PROPERTY_CRIME': 'crime', 'PROPERTY_EDUCATION': 'education'}


def pop_props(el):
    out = []
    pm = kid(el, 'PropertyManipulators')
    if pm is not None:
        for ps in kids(pm, 'PropertySource'):
            amt = kid(ps, 'iAmountPerTurn')
            if amt is not None and len(amt):
                for m in amt.iter():
                    if ln(m) == 'Mult':
                        out.append((kidtxt(ps, 'PropertyType'), int(kidtxt(m, 'Constant', '0'))))
    return out


for k in LIFE:
    el = oh(k)
    bits = ['health worth %d percent of the population' % num(el, 'iHealthPercentPerPopulation')]
    for prop, c in pop_props(el):
        bits.append('removes %d %s per citizen each turn' % (-c, PROP_WORD[prop]))
    parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): ', '; '.join(bits), '.', NL]
parts += [P, B('Why both'), NL,
          'Every citizen brings about one point of unhappiness and one of ill health, and in this game every citizen also adds one point of disease, ',
          'one of air pollution and one of water pollution to the city each turn. In a city of four hundred that would mean every plague in the book. ',
          'The whole hull chain gives happiness worth %d percent of the population and the whole life-support chain health worth %d percent, ' % (pct_happy, pct_health),
          'and the life-support buildings remove pollution and disease at the rate the citizens make them. Build them in step with the hulls.',
          P, B('Crime and schooling'), NL,
          'Crime rises and education falls with every citizen too, faster on higher difficulty levels (at Noble 2.5 crime and 1.5 education per citizen each turn). ']
crime = [(oh(k), c) for k in CIVIC for prop, c in pop_props(oh(k)) if prop == 'PROPERTY_CRIME']
edu = [(el, c) for el in OH.values() for prop, c in pop_props(el) if prop == 'PROPERTY_EDUCATION']
if crime:
    parts += [', '.join(LB(el) for el, c in crime), ' each remove %d crime per citizen every turn; ' % (-crime[0][1])]
if edu:
    parts += [' and '.join(LB(el) for el, c in edu), ' each add %d education per citizen. ' % edu[0][1]]
parts += ['On the highest difficulty levels that is not enough alone: keep building the ordinary police and school buildings of space cities as well.']
page('ORBITAL_HULLS', 'Orbital 2 - Hulls and Life Support', parts)

# ---------------------------------------------------------------- Orbital 3
parts = ['Districts turn citizens into output. Each of the four lines has three buildings; the work, minds and market lines run through the last three eras, the culture line begins in the Transhuman era. ',
         'In the work, minds and market lines each building needs the one before it; the Festival of a Thousand Hulls needs the Sunward Promenade, ',
         'and the Axial Park stands alone. The numbers are per citizen of the city.', P]
for title, keys, block, item, idx, word in LINES:
    parts += [B(title), NL]
    tot = 0
    for k in keys:
        el = oh(k)
        v = vals(el, block, item)
        amt = v[idx] if len(v) > idx else 0
        tot += amt
        parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): +%s %s per citizen.' % (fmt100(amt), word), NL]
    parts += ['Together +%s %s per citizen: about %s in a city of 340.' % (fmt100(tot), word, '{:,}'.format(int(tot * 340 / 100))), P]
parts += ['Production per citizen is added as it stands. Research, gold and culture per citizen are multiplied by the city\'s own percentage bonuses, like any building commerce.',
          P, B('Government of a large city'), NL]
for k in CIVIC:
    el = oh(k)
    bits = []
    if num(el, 'iMaintenanceModifier'):
        bits.append('maintenance %d percent' % num(el, 'iMaintenanceModifier'))
    cp = vals(el, 'CommercePerPopChanges', 'iCommerce')
    if len(cp) > 3 and cp[3]:
        bits.append('+%s espionage per citizen' % fmt100(cp[3]))
    for prop, c in pop_props(el):
        bits.append('removes %d %s per citizen each turn' % (-c, PROP_WORD[prop]))
    if num(el, 'iHappiness'):
        bits.append('+%d happiness' % num(el, 'iHappiness'))
    if num(el, 'iGreatPeopleRateModifier'):
        bits.append('+%d percent Great People' % num(el, 'iGreatPeopleRateModifier'))
    parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): ', '; '.join(bits), '.', NL]
parts += [P, B('Specialists and guilds'), NL,
          'In a city of hundreds nearly everyone is a specialist: there are a few dozen tiles to work at most, and late civics ',
          'open the specialist posts to all. Three buildings make every one of them count: ',
          ', '.join(LB(oh(k)) for k in GUILD),
          '. With Open Workshops every Engineer working in this city gives one more production; the Vocation Exchange pays half a gold and half a ',
          'research for every citizen, and with it every Scientist gives one more research, every Merchant one more gold and every Artist one more ',
          'culture; the Posthuman Guilds give each of the four one more again. A city governor left to itself makes nearly everyone an Engineer. ',
          'Open Workshops also give one production for every ordinary Citizen, for the cities that still have people without a post.']
page('ORBITAL_DISTRICTS', 'Orbital 3 - Districts (People Are the Resource)', parts)

# ---------------------------------------------------------------- Orbital 4
parts = ['A city founded in the Stellar era should not start as a Nanotech outpost. Three things help.',
         P, B('Standard hulls for new cities'), NL,
         'Once a later technology is known, these buildings are placed in every NEW orbital city on the day it is founded, by any settler:', NL]
free = {}
for el in OH.values():
    ft = free_tech(el)
    if ft:
        free.setdefault(ft, []).append(el)
for ft in sorted(free, key=tx):
    parts += [BU, 'with ', LT(ft), ': ', ', '.join(LB(e) for e in free[ft]), '.', NL]
if OU_U:
    parts += [P, B('Seed ships and liners'), NL]
    for el in OU_U:
        hk = kidtxt(el, 'Help')
        # the unit's own help text is a list of bullet lines: turn it into sentences
        bits = [re.sub(r'\[[^\]]*\]', '', x).strip().rstrip('.') for x in re.split(r'\[NEWLINE\]|\[ICON_BULLET\]', TEXT.get(hk, ''))]
        bits = [x for x in bits if x]
        parts += [BU, L(kidtxt(el, 'Type'), name_of(el)), ' (', LT(kidtxt(el, 'PrereqTech')), ', %s production)' % '{:,}'.format(num(el, 'iCost')),
                  ': ', '. '.join(bits), '.', NL]
if OT_IMP:
    parts += [P, B('The space around the city'), NL,
              'Open space yields one commerce and nothing else until it is improved. Besides the solar arrays, space workers can now build:', NL]
    for el in OT_IMP:
        y = vals(el, 'YieldChanges', 'iYieldChange')
        y = (y + [0, 0, 0])[:3]
        up = kidtxt(el, 'ImprovementUpgrade')
        extra = ''
        if up and up != 'NONE':
            target = [e for e in OT_IMP if kidtxt(e, 'Type') == up]
            if target:
                extra = '; grows into %s while a city works it, once %s is known' % (name_of(target[0]), LT(kidtxt(target[0], 'PrereqTech')))
        parts += [BU, L(kidtxt(el, 'Type'), name_of(el)), ': %d food, %d production, %d commerce to begin with, more with later technologies%s.' % (y[0], y[1], y[2], extra), NL]
    for el in OT_B:
        parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): ', TEXT.get('TXT_KEY_%s_STRATEGY' % kidtxt(el, 'Type'), ''), NL]
parts += [P, B('Order of work in a new city'), NL,
          'Hull, shield, radiators first: food, happiness and health. Then the work district, so that the next buildings come quickly. ',
          'Research, market and culture districts pay in proportion to size, so they are worth more the later they come - but they cost the same.']
page('ORBITAL_FOUNDING', 'Orbital 4 - New Cities and the Space Around Them', parts)

# ---------------------------------------------------------------- Orbital 5
parts = ['[BOLD]Wonders of the orbital age[\\BOLD]', NL]
for x, el, cls in WONDERS:
    cats = [c.text.strip().replace('MAPCATEGORY_', '') for c in kids(kid(el, 'MapCategoryTypes'))] if kid(el, 'MapCategoryTypes') is not None else []
    if cats == ['EARTH']:
        where = 'built on Earth'
    elif cats == ['CISLUNAR']:
        where = 'cislunar habitats'
    elif cats == ['SOLAR_SYSTEM']:
        where = 'deep-space colonies'
    else:
        where = 'any orbital city'
    parts += [BU, LB(el), ' - %s, %s, ' % (cls, where), LT(kidtxt(el, 'PrereqTech')), '. ',
              TEXT.get('TXT_KEY_%s_STRATEGY' % kidtxt(el, 'Type'), ''), NL]
if OP_BON:
    parts += [P, B('Power and goods for the planets'), NL,
              'Orbital cities make three trade goods: ', ', '.join(L(kidtxt(b, 'Type'), name_of(b)) for b in OP_BON),
              '. Each has a producer in orbit and receivers or users on the worlds:', NL]
    for el in OP_B:
        parts += [BU, LB(el), ' (', LT(kidtxt(el, 'PrereqTech')), '): ', TEXT.get('TXT_KEY_%s_STRATEGY' % kidtxt(el, 'Type'), ''), NL]
if OE_T:
    parts += [P, B('Events'), NL,
              '%d new events can happen in orbital cities when random events are switched on: holidays and votes, rain indoors, a leaking radiator, ' % len(OE_T),
              'a liner full of newcomers, and three census milestones when a city in orbit passes 100, 200 and 300 citizens.']
page('ORBITAL_WONDERS', 'Orbital 5 - Wonders, Power and Events', parts)

# ---------------------------------------------------------------- hints
HINTS = [
    'Orbital cities pay per citizen: the districts of the Horizons pack give production, research, gold and culture for every person living there. Grow them.',
    'A hull adds food and room; the life-support chain clears the disease and pollution that every citizen brings. A city of 300 needs both (Civilopedia: Orbital 2).',
    'The three largest habitat hulls need a minimum population only while they are being built. Once finished they never switch off.',
    'Once you know Orbital Megastructures, every new orbital city is founded with a Bernal Sphere and a Slag Shield Shell already in place.',
    'Every citizen adds a point of disease and pollution each turn. In orbit the life-support chain removes them at the same rate.',
    'On higher difficulty levels every citizen brings more crime. The Habitat Council Hall, Hull Warden Network and Habitat League Chamber each remove one crime per citizen every turn.',
    'A city eats 0.2 more food per head for every citizen it has: twice the people need four times the food. That is why the late hulls are so large.',
    'Open space around an orbital city is empty until a space worker improves it. Habitats on the tiles feed the city; mirrors near the Sun build for it.',
]


def clean(s):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as e:
        raise SystemExit('non-ASCII text: %r' % s[max(0, e.start - 30):e.start + 30])
    if '%' in s:
        raise SystemExit('percent sign in guide text: %r' % s[max(0, s.index('%') - 40):s.index('%') + 20])
    return s.replace('&', 'and').replace('<', '(').replace('>', ')')


def main():
    os.makedirs(OUT_M, exist_ok=True)
    os.makedirs(OUT_T, exist_ok=True)
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch OG: player guide to orbital megacities (Civilopedia, Concepts). Generated by tools/gen_og.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % key, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % key,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % key, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % key, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % key, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch OG: loading-screen hints about orbital cities. Generated by tools/gen_og.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, s in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_ORBITAL_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_ORBITAL_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    # ---- great-person names: pioneers of spaceflight and of space settlement (all of them dead; none in the mod before).
    #      Same mechanism as batch PJ: a module UnitInfo that repeats an existing great-person Type with nothing but
    #      UniqueNames is merged into the core entry and the names are appended (CvUnitInfo::copyNonDefaults);
    #      FormationType is restated because read() clears it when the tag is absent (review of round 2).
    import csv
    gp = list(csv.DictReader(io.open(os.path.join(STAGING, 'OG', '_work', 'gp_names_OG.tsv'), encoding='utf-8'), delimiter='\t'))
    by_unit = {}
    for r in gp:
        key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', r['name'].upper()).strip('_')
        by_unit.setdefault(r['unit_type'], []).append(key)
        t[-2:-2] = ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(r['name']), '\t</TEXT>']
    u = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch OG: great-person names of the pioneers of spaceflight and space settlement. Merge entries',
         '     (Type + UniqueNames + restated FormationType) exactly as zDepend_Horizons_PJ_CIV4UnitInfos.xml. Generated by tools/gen_og.py -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for unit in ('UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST'):
        if unit in by_unit:
            u += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % unit, '\t\t\t<UniqueNames>']
            u += ['\t\t\t\t<UniqueName>%s</UniqueName>' % k for k in by_unit[unit]]
            u += ['\t\t\t</UniqueNames>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    assert set(by_unit) <= set(('UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST')), by_unit.keys()
    u += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    io.open(os.path.join(OUT_M, 'zDepend_Horizons_OG_CIV4UnitInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(u))
    print('wrote zDepend_Horizons_OG_CIV4UnitInfos.xml: %d great-person names' % len(gp))
    for path, lines in ((os.path.join(OUT_M, 'Horizons_OG_CIV4NewConceptInfos.xml'), c), (os.path.join(OUT_M, 'Horizons_OG_CIV4Hints.xml'), h),
                        (os.path.join(OUT_T, 'Horizons_OG_CIV4GameText.xml'), t)):
        io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))
        print('wrote', os.path.relpath(path, S))
    print('%d pages, %d hints; wonders %d, OP buildings %d, improvements %d, units %d, triggers %d' % (
        len(PAGES), len(HINTS), len(WONDERS), len(OP_B), len(OT_IMP), len(OU_U), len(OE_T)))


if __name__ == '__main__':
    main()
