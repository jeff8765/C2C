# -*- coding: utf-8 -*-
"""Generate batch XX: the in-game catalogue of the Horizons pack ("Horizons 1" ... "Horizons 7" concept pages + hints).

    python gen_xx.py            reads every staged batch, writes staging/XX/...

Everything that can be counted or linked is taken from the staged XML, so the pages cannot drift from the content.
The few hand-written statements about effects are checked against the XML (CHECKS); a mismatch stops the run.
"""
import csv, json, os, re, sys
from xml.sax.saxutils import escape
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
STAGING = os.path.join(S, 'staging')
HISTORY = ['HP', 'HA', 'HC', 'HR', 'HI', 'HT', 'HN']
OUT_M = os.path.join(STAGING, 'XX', 'Modules', 'Horizons')
OUT_T = os.path.join(STAGING, 'XX', 'XML', 'GameText', 'Modules', 'Horizons')

R = json.load(open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
import hz_r7_techs; hz_r7_techs.extend(R)     # round 7: the woven-in TECH_HZ_* (re-homed older buildings name them)
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
ERA_ORDER = list(ERA_NAME)


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kidtxt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def batch_files(batch, suffix):
    d = os.path.join(STAGING, batch, 'Modules', 'Horizons')
    if not os.path.isdir(d):
        return []
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(suffix.lower())]


def load_text():
    out = {}
    for b in sorted(os.listdir(STAGING)):
        d = os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons')
        if b == 'XX' or not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith('.xml'):
                continue
            for t in parse(os.path.join(d, f)):
                if ln(t) != 'TEXT':
                    continue
                out[kidtxt(t, 'Tag')] = kidtxt(t, 'English')
    return out


TEXT = load_text()


def infos(batch, suffix, node):
    res = []
    for p in batch_files(batch, suffix):
        for el in parse(p).iter():
            if ln(el) == node:
                res.append(el)
    return res


def name_of(el):
    key = kidtxt(el, 'Description')
    if key not in TEXT:
        raise SystemExit('no staged text for %s (%s)' % (kidtxt(el, 'Type'), key))
    return TEXT[key]


def bname(btype, staged):
    """display name of any building: staged (this pack) or live."""
    if btype in staged:
        return staged[btype]['name']
    if btype in R['buildings']:
        return R['buildings'][btype]['name']
    raise SystemExit('unknown building ' + btype)


def tech(t):
    if t not in R['techs']:
        raise SystemExit('unknown tech ' + t)
    return R['techs'][t]


def cls_of(el):
    if kidtxt(el, 'iMaxGlobalInstances', '-1') not in ('-1', '0', ''):
        return 'WW'
    if kidtxt(el, 'iMaxPlayerInstances', '-1') not in ('-1', '0', ''):
        return 'NW'
    return 'REG'


def L(target, label):
    return '[LINK=%s]%s[\\LINK]' % (target, label)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


def collect_buildings(batch):
    out = {}
    for el in infos(batch, '_CIV4BuildingInfos.xml', 'BuildingInfo'):
        t = kidtxt(el, 'Type')
        out[t] = dict(type=t, el=el, name=name_of(el), cls=cls_of(el), tech=kidtxt(el, 'PrereqTech'), batch=batch)
    return out


ALL = {}
for b in HISTORY + ['HL', 'IG', 'RS']:
    ALL.update(collect_buildings(b))
HIST = [v for v in ALL.values() if v['batch'] in HISTORY]
LEG = [v for v in ALL.values() if v['batch'] == 'HL']
IG = [v for v in ALL.values() if v['batch'] == 'IG']
RSB = [v for v in ALL.values() if v['batch'] == 'RS']
BONUSES = [(kidtxt(el, 'Type'), name_of(el), kidtxt(el, 'TechReveal')) for el in infos('RS', '_CIV4BonusInfos.xml', 'BonusInfo')]
UNITS = dict((kidtxt(el, 'Type'), name_of(el)) for el in infos('UN', '_CIV4UnitInfos.xml', 'UnitInfo'))
TRIGGERS = infos('EV', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
FB_SPLASH = 0
with open(os.path.join(S, 'content', 'fb_wonders_no_splash.tsv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if os.path.exists(os.path.join(S, 'art', 'prod', 'splash', r['type'].lower().replace('building_', '', 1) + '.png')):
            FB_SPLASH += 1


def by_tech(v):
    return (tech(v['tech'])['x'], v['name'])


LIVE_OBSOLETE = {}
with open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        LIVE_OBSOLETE[r['Type']] = (r.get('ObsoleteTech') or '').strip()


def goes_obsolete(btype):
    """True if the building has an ObsoleteTech (staged XML for this pack's buildings, the survey for live ones)."""
    if btype in ALL:
        return bool(kidtxt(ALL[btype]['el'], 'ObsoleteTech'))
    if btype not in LIVE_OBSOLETE:
        raise SystemExit('no obsolescence data for ' + btype)
    return LIVE_OBSOLETE[btype] not in ('', 'NONE')


# ---------------------------------------------------------------------------------------------------------- pages
def page_wonders(eras, intro):
    parts = [intro]
    for era in eras:
        here = sorted([v for v in HIST if tech(v['tech'])['era'] == era], key=by_tech)
        if not here:
            continue
        ww = [v for v in here if v['cls'] == 'WW']
        reg = [v for v in here if v['cls'] != 'WW']
        s = '[PARAGRAPH:2]' + B('%s era' % ERA_NAME[era])
        for v in ww:
            s += '[NEWLINE][ICON_BULLET]%s - %s' % (L(v['type'], v['name']), tech(v['tech'])['desc'])
        if reg:
            s += '[NEWLINE]Buildings: ' + ', '.join('%s (%s)' % (L(v['type'], v['name']), tech(v['tech'])['desc']) for v in reg) + '.'
        parts.append(s)
    return ''.join(parts)


# signature reward of each legacy set: phrase, and how to confirm it in the XML: (tag, expected text) pairs that must
# all be found inside the entry (tag anywhere below the entry with exactly that text).
LEGACY_REWARD = {
    # the values of the capstone buff (tools/capstone_plan.py, INSTALLED 2026-11-18): CRADLE, ROME, LETTERS, CANALS,
    # COMPUTING, FLIGHT, CONSERVATION, OBSERVATORIES (tools-B 2026-11-29, round-11 sandbox proof)
    'BUILDING_HZ_LEGACY_CRADLE': ('+2 [ICON_HAPPY] in every city', [('iGlobalHappiness', '2')]),
    'BUILDING_HZ_LEGACY_MEGALITHS': ('+2 [ICON_CULTURE] from every Monument and from the buildings that later replace it',
                                     [('BuildingType', 'BUILDING_MONUMENT'), ('BuildingType', 'BUILDING_STELE'),
                                      ('BuildingType', 'BUILDING_FUNERARY_SERVICES'),
                                      ('BuildingType', 'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT')]),
    'BUILDING_HZ_LEGACY_TABLETS': ('maintenance 10 percent lower in every city', [('iGlobalMaintenanceModifier', '-10')]),
    'BUILDING_HZ_LEGACY_ROME': ('workers build 90 percent faster', [('iWorkerSpeedModifier', '90')]),
    'BUILDING_HZ_LEGACY_LETTERS': ('great people are born 45 percent faster in every city', [('iGlobalGreatPeopleRateModifier', '45')]),
    'BUILDING_HZ_LEGACY_IRON': ('every city builds its Foundry and Factory 10 percent faster',
                                [('BuildingType', 'BUILDING_FOUNDRY'), ('BuildingType', 'BUILDING_FACTORY'),
                                 ('GlobalBuildingProductionModifiers', '=10,10')]),
    'BUILDING_HZ_LEGACY_CANALS': ('two more trade routes in every city', [('iGlobalTradeRoutes', '2')]),
    'BUILDING_HZ_LEGACY_COMPUTING': ('+14 percent [ICON_RESEARCH] in every city', [('GlobalCommerceModifiers', '=0,14')]),
    'BUILDING_HZ_LEGACY_FLIGHT': ('+13 percent [ICON_CULTURE] in every city', [('GlobalCommerceModifiers', '=0,0,13')]),
    'BUILDING_HZ_LEGACY_CONSERVATION': ('+3 [ICON_HEALTHY] in every city', [('iGlobalHealth', '3')]),
    'BUILDING_HZ_LEGACY_OBSERVATORIES': ('+75 percent [ICON_RESEARCH] and two free Scientists in its own city', [('CommerceModifiers', '=0,75')]),
    'BUILDING_HZ_LEGACY_PHYSICS': ('one free technology', [('iFreeTechs', '1')]),
}


SET_NOTES = {
    'BUILDING_HZ_LEGACY_TABLETS': 'The Stele is a wonder of the Mesopotamism religion.',
}


def confirm(v, pairs):
    for tag, want in pairs:
        ok = False
        if want is not None and want.startswith('='):
            # every integer below <tag> must match the comma-separated list
            box = kid(v['el'], tag)
            nums = [(e.text or '').strip() for e in box.iter() if not len(e) and (e.text or '').strip().lstrip('-').isdigit()] if box is not None else []
            if ','.join(nums) != want[1:]:
                raise SystemExit('CHECK FAILED: %s <%s> holds %s, expected %s' % (v['type'], tag, nums, want[1:]))
            continue
        for el in v['el'].iter():
            if ln(el) == tag and (want is None or (el.text or '').strip() == want):
                ok = True
                break
        if not ok:
            raise SystemExit('CHECK FAILED: %s lacks <%s>%s' % (v['type'], tag, want or ''))


def members(v):
    out = []
    pab = kid(v['el'], 'PrereqAmountBuildings')
    if pab is None:
        raise SystemExit('legacy set without PrereqAmountBuildings: ' + v['type'])
    for pb in pab:
        if ln(pb) == 'PrereqBuilding':
            out.append(kidtxt(pb, 'BuildingType'))
    return out


def page_legacy():
    staged = ALL
    s = ('A legacy set is a National Wonder that is unlocked by history instead of by size or wealth. To build one, your '
         'civilization must own every World Wonder of its set that is still in use. A member that has gone obsolete for you - you '
         'know the technology that retires it - is no longer asked for, but every set has at least one member that never goes '
         'obsolete, so a legacy wonder can only ever be built by the owner of that wonder. Each civilization can build each '
         'legacy wonder once, and none of them ever goes obsolete. The reward named below is the signature of the set; the wonder '
         'also gives its own city culture and, in most cases, great people points.')
    s += '[PARAGRAPH:2]' + B('The sets')
    for v in sorted(LEG, key=by_tech):
        phrase, pairs = LEGACY_REWARD[v['type']]
        confirm(v, pairs)
        mem = members(v)
        keep = [m for m in mem if not goes_obsolete(m)]
        if not keep:
            raise SystemExit('CHECK FAILED: every member of %s goes obsolete (the set would become free for all)' % v['type'])
        if len(keep) == len(mem):
            lasting = 'Never obsolete: all of them.'
        else:
            lasting = 'Never obsolete: %s.' % ', '.join(bname(m, staged) for m in keep)
        s += '[NEWLINE][ICON_BULLET]%s (%s) - %s. %s Reward: %s.' % (
            L(v['type'], v['name']), tech(v['tech'])['desc'],
            ', '.join(L(m, bname(m, staged)) for m in mem), lasting, phrase)
        if v['type'] in SET_NOTES:
            s += ' ' + SET_NOTES[v['type']]
    missing = set(LEGACY_REWARD) - set(v['type'] for v in LEG)
    if missing:
        raise SystemExit('legacy sets missing from HL: %s' % sorted(missing))
    s += ('[PARAGRAPH:2]' + B('Planning for a set') + '[NEWLINE]World Wonders can be built by only one civilization, so a set is '
          'a race run several times. The members of a set come from neighbouring eras, and several sets include wonders that were in '
          'the game before this pack. If a rival finishes a member first, you can still complete the set by taking that city - or, '
          'for a member that goes obsolete, by outliving it. The member that never goes obsolete is the one you cannot do without.')
    return s


IG_GROUPS = [('TERRAIN_URANUS', 'Uranus'), ('TERRAIN_UMBRIEL', 'The moons of Uranus (on the map: Umbriel)'),
             ('TERRAIN_NEPTUNE', 'Neptune'), ('TERRAIN_TRITON', 'Triton')]


def terrains(v):
    out = []
    for el in v['el'].iter():
        if ln(el) == 'TerrainType':
            out.append((el.text or '').strip())
    return out


def page_ice():
    s = ('Uranus and Neptune are the last planets on the way out, and each has a set of buildings of its own. All of them are built '
         'in deep-space cities: the city needs its %s, and the world named in the heading must lie within the city work radius, on '
         'a plot you own. Found the city with a %s beside the planet or on its moon.'
         % (L('BUILDING_SPACE_COLONY_DEEP_SPACE', 'Deep Space colony core'), L('UNIT_ONEILLSETTLER', 'Deep Space Settler')))
    used = set()
    for terr, label in IG_GROUPS:
        here = sorted([v for v in IG if terr in terrains(v)], key=by_tech)
        if not here:
            raise SystemExit('no ice-giant building gated on ' + terr)
        s += '[PARAGRAPH:2]' + B(label)
        for v in here:
            used.add(v['type'])
            tag = {'WW': ' - World Wonder', 'NW': ' - National Wonder', 'REG': ''}[v['cls']]
            s += '[NEWLINE][ICON_BULLET]%s (%s)%s' % (L(v['type'], v['name']), tech(v['tech'])['desc'], tag)
    left = [v['type'] for v in IG if v['type'] not in used]
    if left:
        raise SystemExit('ice-giant buildings without a known terrain gate: %s' % left)
    s += ('[PARAGRAPH:2]' + B('What they are for') + '[NEWLINE]The planets themselves offer food, research and trade; their moons '
          'offer production, defence and the comforts that let a far colony grow. The map shows one moon for each planet: Umbriel '
          'stands for all the moons of Uranus, and Triton for those of Neptune. A city that reaches both a planet and its moon can '
          'build from both lists. Several of the trade goods in %s are made here too.'
          % L('CONCEPT_HZ_PACK_TRADE_GOODS', 'Horizons 6'))
    return s


def page_trade():
    s = ('Horizons adds %d manufactured resources. None is found on the map: each is made by a building, appears when its '
         'technology is known, and is then on hand in every city your trade network links to the city that makes it. '
         'Where the network does not reach - above all between the worlds of the Solar System - a terminal building can '
         'bring a good in: it needs one producer somewhere in your empire and a spaceport or colony core in its own city.'
         % len(BONUSES))
    s += '[PARAGRAPH:2]' + B('The goods')
    order = sorted(BONUSES, key=lambda b: (tech(b[2])['x'], b[1]))
    for btype, name, reveal in order:
        makers, terminals, needs, helps = [], [], [], []
        for v in sorted(RSB, key=by_tech):
            role = set()
            for el in v['el'].iter():
                if (el.text or '').strip() != btype:
                    continue
                tag = ln(el)
                par = ln(el.getparent())
                if tag == 'FreeBonus':
                    role.add('make')
                elif tag == 'Bonus' or par == 'PrereqBonuses':
                    role.add('need')
                else:
                    role.add('help')
            if 'make' in role:
                # a terminal copies a good made elsewhere: it asks for a producer somewhere in the empire
                (terminals if kid(v['el'], 'PrereqAmountBuildings') is not None else makers).append(v)
            elif 'need' in role:
                needs.append(v)
            elif 'help' in role:
                helps.append(v)
        if not makers:
            raise SystemExit('no producer for ' + btype)
        line = '[NEWLINE][ICON_BULLET]%s (%s) - made by %s' % (L(btype, name), tech(reveal)['desc'],
                                                            ', '.join(L(v['type'], v['name']) for v in makers))
        if terminals:
            line += '; brought in by ' + ', '.join(L(v['type'], v['name']) for v in terminals)
        if needs:
            line += '; required by ' + ', '.join(L(v['type'], v['name']) for v in needs)
        if helps:
            line += '; improves ' + ', '.join(L(v['type'], v['name']) for v in helps)
        s += line + '.'
    s += ('[PARAGRAPH:2]' + B('Good to know') + '[NEWLINE][ICON_BULLET]A building that requires a good stops working if the supply '
          'is lost, so protect the city that makes it.[NEWLINE][ICON_BULLET]A terminal needs power, and each further copy of a '
          'terminal needs one more producer in your empire (the largest maps ask for more).[NEWLINE][ICON_BULLET]The producers in '
          'space, like every space building, cannot realistically be hurried with gold.')
    return s


CHRONICLE = ['FIRST_CISLUNAR_HABITAT', 'FIRST_LUNAR_BASE', 'FIRST_MARS_COLONY', 'FIRST_VENUS_COLONY', 'FIRST_DEEP_SPACE_COLONY',
             'FIRST_TITAN_COLONY', 'FIRST_JUPITER_FACILITY', 'FIRST_TERRAFORMED_WORLD', 'FIRST_SWARM_COLLECTOR',
             'SOLAR_DYSON_SPHERE', 'MATRIOSHKA_BRAIN', 'DYSON_SWARM_COORDINATOR']
FREIGHT = ['UNIT_HZ_CARGO_TUG', 'UNIT_HZ_BULK_FREIGHTER', 'UNIT_HZ_TORCH_FREIGHTER']
TANKER = 'UNIT_HZ_VOLATILES_TANKER'
GUARDS = ['UNIT_HZ_TITAN_INFANTRY', 'UNIT_HZ_ASSAULT_LANDER', 'UNIT_HZ_PATROL_CORVETTE', 'UNIT_HZ_SWARM_GUARDIAN']


def page_events():
    trig = {}
    for t in TRIGGERS:
        ty = kidtxt(t, 'Type')
        req = [(e.text or '').strip() for e in t.iter() if ln(e) == 'Building']
        trig[ty.replace('EVENTTRIGGER_HZ_', '', 1)] = dict(weight=kidtxt(t, 'iWeight'), req=req)
    for c in CHRONICLE:
        if c not in trig or trig[c]['weight'] != '-1':
            raise SystemExit('CHECK FAILED: chronicle trigger %s is not a weight -1 milestone' % c)
    tie = sorted(k for k, v in trig.items() if any(b.startswith('BUILDING_HZ_') for b in v['req']))
    hazards = sorted(k for k in trig if k not in CHRONICLE and k not in tie)
    tie_b = []
    for k in tie:
        for b in trig[k]['req']:
            if b.startswith('BUILDING_HZ_') and b not in tie_b:
                tie_b.append(b)
    for u in FREIGHT + [TANKER] + GUARDS:
        if u not in UNITS:
            raise SystemExit('unit missing: ' + u)
    if len(UNITS) != len(FREIGHT) + 1 + len(GUARDS):
        raise SystemExit('unit list changed: %s' % sorted(UNITS))
    s = ('Horizons adds %d events. All of them need random events to be switched on; a game started with the No Events option '
         'sees none of them.' % len(trig))
    s += ('[PARAGRAPH:2]' + B('The Sol Chronicle') + '[NEWLINE]%d milestones, each of which happens once for every civilization that '
          'reaches it: the first cislunar habitat, the first lunar base, the first colonies on Mars, on Venus, in deep space and on '
          'Titan, the first works in the Jupiter system, the first terraformed world, the first swarm collector, and then the '
          '%s, the %s and the %s. The event arrives in the city that reached the milestone and offers a choice of '
          'rewards.' % (len(CHRONICLE), L('BUILDING_SOLAR_DYSON_SPHERE', 'Solar Dyson Sphere'),
                        L('BUILDING_SOLAR_MATRIOSHKA_BRAIN', 'Solar Matrioshka Brain'),
                        L('BUILDING_DYSON_SWARM_COORDINATOR', 'Dyson Swarm Coordinator')))
    s += ('[PARAGRAPH:2]' + B('Hazards and windfalls') + '[NEWLINE]%d events for space cities - solar storms, breached hulls, crop '
          'blight, dust, quakes, storms and radiation on one side; sample returns, price spikes, captured comets and festivals on '
          'the other. Each strikes a city that owns a particular kind of building, and each offers at least one answer that '
          'needs no gold.' % len(hazards))
    s += ('[PARAGRAPH:2]' + B('Wonder stories') + '[NEWLINE]%d light events for the owners of %s.'
          % (len(tie), ', '.join(L(b, bname(b, ALL)) for b in tie_b[:-1]) + ' and ' + L(tie_b[-1], bname(tie_b[-1], ALL))))
    s += ('[PARAGRAPH:2]' + B('Freighters') + '[NEWLINE]%s carry the output of one space city to another: move the ship into a '
          'space city of yours and unload it to add production to whatever that city is building. The ship is used up. The %s '
          'does the same with food. Freighters are built only in space cities with the right port, and they never go down to '
          'Earth.' % (', '.join(L(u, UNITS[u]) for u in FREIGHT[:-1]) + ' and ' + L(FREIGHT[-1], UNITS[FREIGHT[-1]]),
                      L(TANKER, UNITS[TANKER])))
    s += ('[PARAGRAPH:2]' + B('Defenders') + '[NEWLINE]%s give the colonies soldiers and ships of their own. The %s cannot move: '
          'it is built where it is needed and stays there.'
          % (', '.join(L(u, UNITS[u]) for u in GUARDS[:-1]) + ' and ' + L(GUARDS[-1], UNITS[GUARDS[-1]]),
             L(GUARDS[-1], UNITS[GUARDS[-1]])))
    return s, len(trig)


def page_overview(n_events):
    ww = sum(1 for v in HIST if v['cls'] == 'WW')
    reg = sum(1 for v in HIST if v['cls'] != 'WW')
    s = (B('Horizons') + ' is a content pack for this build of Caveman2Cosmos. It gives every era of history more to race for, '
         'fills in Uranus and Neptune, and gives the space age its own trade goods, events and ships. These pages list everything '
         'in it.')
    s += ('[PARAGRAPH:2]' + B('Wonders of the ages') + '[NEWLINE]%d World Wonders and %d ordinary buildings, from the Prehistoric '
          'era to the Information era, most of them on a technology that had no wonder of its own. Every wonder has a '
          'painted picture that is shown when it is completed. Lists: %s (Prehistoric to Medieval) and %s (Renaissance to '
          'Information).' % (ww, reg, L('CONCEPT_HZ_PACK_WONDERS_EARLY', 'Horizons 2'), L('CONCEPT_HZ_PACK_WONDERS_LATE', 'Horizons 3')))
    s += ('[PARAGRAPH:2]' + B('Legacy sets') + '[NEWLINE]%d National Wonders that are unlocked by history: each can be built only by '
          'a civilization that owns a particular group of World Wonders. See %s.' % (len(LEG), L('CONCEPT_HZ_PACK_LEGACY', 'Horizons 4')))
    s += ('[PARAGRAPH:2]' + B('Uranus and Neptune') + '[NEWLINE]%d buildings and wonders for cities at the two ice giants and their '
          'moons. See %s.' % (len(IG), L('CONCEPT_HZ_PACK_ICE_GIANTS', 'Horizons 5')))
    s += ('[PARAGRAPH:2]' + B('Trade goods of the Solar System') + '[NEWLINE]%d manufactured resources of the space age - water ice, '
          'deuterium, orbital alloys, optical fibre, lightsail film and more - and %d buildings that make them, ship them and use '
          'them. See %s.' % (len(BONUSES), len(RSB), L('CONCEPT_HZ_PACK_TRADE_GOODS', 'Horizons 6')))
    s += ('[PARAGRAPH:2]' + B('Events and ships') + '[NEWLINE]%d events, most of them for space cities, and %d units: freighters '
          'that carry production and food between space cities, and defenders for the colonies. See %s.'
          % (n_events, len(UNITS), L('CONCEPT_HZ_PACK_EVENTS_SHIPS', 'Horizons 7')))
    s += ('[PARAGRAPH:2]' + B('The Sol guide') + '[NEWLINE]Twelve pages on the Solar System endgame, from the first colony to the '
          'Dyson Swarm victory, starting at %s. New loading-screen hints cover the same ground.'
          % L('CONCEPT_HZ_SOL_OVERVIEW', 'Sol 01'))
    s += ('[PARAGRAPH:2]' + B('Also in the pack') + '[NEWLINE][ICON_BULLET]Completion pictures for %d late-era wonders, most of '
          'them in space, that had none.'
          '[NEWLINE][ICON_BULLET]A rebuilt Sol map script (see %s).[NEWLINE][ICON_BULLET]The Solar Dyson Sphere and the Dyson '
          'Swarm Coordinator now ask for the same number of McKendree Cylinders on every world size.'
          % (FB_SPLASH, L('CONCEPT_HZ_SOL_MAP', 'Sol 12')))
    s += ('[PARAGRAPH:2]' + B('The second expansion') + '[NEWLINE]New leaders and civilizations, wonders of the far future, units, '
          'projects and events for every era: see %s.' % L('CONCEPT_HZ_PACK2_OVERVIEW', 'Horizons 8'))
    return s


HINTS = [
    'Legacy sets are National Wonders that can only be built by a civilization that owns a whole group of World Wonders. The Civilopedia page Horizons 4 lists the sets.',
    'A legacy set asks only for members that are still in use: once a member goes obsolete for you, the set no longer requires it. Every set has one member that never goes obsolete.',
    'The pages Horizons 1 to Horizons 7 in the Civilopedia list every wonder, building, resource and ship of the Horizons pack, and describe its events.',
    'Uranus and Neptune have buildings of their own, and so do their moons. A deep-space city can build them when that planet or moon lies within its work radius.',
    'Space-age trade goods such as Deuterium and Orbital Biologics are made by buildings, not found on the map. A terminal building on Earth can bring them down.',
    'A Cargo Tug built in one space city can be unloaded in another to add production to whatever that city is building.',
    'A Volatiles Tanker carries food between space cities: a mature colony can feed a new one.',
    'The Sol Chronicle marks your first colony on each world with an event and a choice of rewards - if random events are switched on.',
]


def text_entry(tag, eng):
    return '\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (tag, escape(eng))


def main():
    events_text, n_events = page_events()
    pages = [
        ('CONCEPT_HZ_PACK_OVERVIEW', 'Horizons 1 - What Is New', page_overview(n_events)),
        ('CONCEPT_HZ_PACK_WONDERS_EARLY', 'Horizons 2 - New Wonders, Prehistoric to Medieval',
         page_wonders(ERA_ORDER[0:4], 'The World Wonders that Horizons adds to the first four eras, each with the technology that '
                                      'unlocks it. Ordinary buildings added in the same era follow each list.')),
        ('CONCEPT_HZ_PACK_WONDERS_LATE', 'Horizons 3 - New Wonders, Renaissance to Information',
         page_wonders(ERA_ORDER[4:9], 'The World Wonders that Horizons adds from the Renaissance to the Information era, each with '
                                      'the technology that unlocks it. Ordinary buildings added in the same era follow each list.')),
        ('CONCEPT_HZ_PACK_LEGACY', 'Horizons 4 - Legacy Sets', page_legacy()),
        ('CONCEPT_HZ_PACK_ICE_GIANTS', 'Horizons 5 - Uranus and Neptune', page_ice()),
        ('CONCEPT_HZ_PACK_TRADE_GOODS', 'Horizons 6 - Trade Goods of the Solar System', page_trade()),
        ('CONCEPT_HZ_PACK_EVENTS_SHIPS', 'Horizons 7 - Events and New Ships', events_text),
    ]
    listed = sum(1 for v in HIST if tech(v['tech'])['era'] in ERA_ORDER[0:9])
    if listed != len(HIST):
        raise SystemExit('history buildings outside the first nine eras: %d of %d listed' % (listed, len(HIST)))
    os.makedirs(OUT_M, exist_ok=True)
    os.makedirs(OUT_T, exist_ok=True)
    c = ['<?xml version="1.0"?>\n',
         '<!-- Horizons module, batch XX: catalogue of the pack (Civilopedia, Concepts). Generated by tools/gen_xx.py -->\n',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n',
         '\t<NewConceptInfos>\n']
    t = ["<?xml version='1.0' encoding='UTF-8'?>\n",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n']
    for ctype, title, body in pages:
        key = 'TXT_KEY_' + ctype
        c.append('\t\t<NewConceptInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>%s</Description>\n\t\t\t<Civilopedia>%s_PEDIA</Civilopedia>\n\t\t</NewConceptInfo>\n'
                 % (ctype, key, key))
        t.append(text_entry(key, title))
        t.append(text_entry(key + '_PEDIA', body))
        print('%-32s %6d chars' % (ctype, len(body)))
    c.append('\t</NewConceptInfos>\n</Civ4NewConceptInfos>\n')
    h = ['<?xml version="1.0"?>\n', '<!-- Horizons module, batch XX: loading-screen hints about the pack. Generated by tools/gen_xx.py -->\n',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">\n', '\t<HintInfos>\n']
    for i, hint in enumerate(HINTS, 1):
        key = 'TXT_KEY_HZ_PACK_HINT_%d' % i
        h.append('\t\t<HintInfo>\n\t\t\t<Description>%s</Description>\n\t\t</HintInfo>\n' % key)
        t.append(text_entry(key, hint))
    h.append('\t</HintInfos>\n</Civ4Hints>\n')
    t.append('</Civ4GameText>\n')
    for path, chunks in ((os.path.join(OUT_M, 'Horizons_XX_CIV4NewConceptInfos.xml'), c),
                         (os.path.join(OUT_M, 'Horizons_XX_CIV4Hints.xml'), h),
                         (os.path.join(OUT_T, 'Horizons_XX_CIV4GameText.xml'), t)):
        data = ''.join(chunks)
        data.encode('ascii')          # the pack's text is ASCII only
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(data)
    print('history: %d WW + %d other; legacy %d; ice giants %d; goods %d (+%d buildings); events %d; units %d; FB splashes %d'
          % (sum(1 for v in HIST if v['cls'] == 'WW'), sum(1 for v in HIST if v['cls'] != 'WW'), len(LEG), len(IG), len(BONUSES),
             len(RSB), n_events, len(UNITS), FB_SPLASH))


if __name__ == '__main__':
    main()
