# -*- coding: ascii -*-
"""Generator for Horizons batch ZU (round 14 "Cavalcade", Part III World Wonders, plan rows W6 = Nanotech and Transhuman eras).

    python gen_zu.py

ONE table (ITEMS, T, A, PLACE below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_ZU_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_ZU_CIV4GameText.xml
  art_ZU.tsv                      (icon + splash per wonder)
  _work\\table_zu.md               (the table of what was made, for notes_ZU.md)
Edit here and re-run; never hand-edit the generated files. notes_ZU.md is written by hand.

Shape: the round-11 wonder batches HZ\\staging\\PA (Earth) and PH (space), _work\\gen_pa.py / gen_ph.py.
Price: content\\r14\\tools\\cost_r14.py (house rule at the technology's cost_col, x6 for a World Wonder).
Strength: tools\\wonder_rebalance.py value() against the era's core median (content\\balance\\era_targets.tsv); the
run prints the ratio; AUTHOR_BRIEF_R14 caps a World Wonder at about 1.6 x the median.
"""
import io
import os
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402  (read-only: prices, tech facts, era targets)
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order; on cost_r14's path)

BATCH = 'ZU'
EARTH = ['MAPCATEGORY_EARTH']
LUNAR = ['MAPCATEGORY_LUNAR']
MARTIAN = ['MAPCATEGORY_MARTIAN']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
DESERT = ['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB']

# ------------------------------------------------------------------ THE TABLE
# key (Type without BUILDING_), name, tech (LIVE), adv, flav,
# effects: commerce (gold, research, culture, espionage)  yields (food, production, commerce)  ymod / cmod: percent
#          ints: plain integer tags (schema order is restored by the writer)  specs: specialist slots
#          gp: (unit, points)  props: PropertySource per turn  ucxp: UnitCombatFreeExperiences
#          river / water: gates  terrain: PrereqOrTerrain list  power: bPower  cats: MapCategoryTypes (default Earth)
#          effect: the one-line effect for the notes
# Space items (cats not Earth) follow PH: iHurryCostModifier 10000, iAsset 20, no food, percent <= 15 local.
ITEMS = [
    dict(key='HZ_GIBRALTAR_TUNNEL', name='Strait of Gibraltar Tunnel (proposal)',
         tech='TECH_AUTOMATED_TRAFFIC', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 9)], water=True,
         commerce=(10, 0, 0, 0),
         ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25), ('iForeignTradeRouteModifier', 50),
               ('iHappiness', 1)],
         effect='rail link between continents (Spanish-Moroccan study since 1979): +2 trade routes, +25 percent '
                'trade, +50 percent foreign trade, gold 10, +1 happy; coast'),
    dict(key='HZ_MOON_VILLAGE', name='Moon Village (concept)',
         tech='TECH_LUNAR_COLONIZATION', adv='ADVISOR_CULTURE', cats=LUNAR,
         flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_SCIENCE', 4)],
         commerce=(0, 10, 10, 0), ints=[('iHappiness', 2)], specs=[('SPECIALIST_HZ_ENVOY', 2)],
         effect='an open lunar settlement of many nations (ESA concept 2015): +2 happy, research 10, culture 10, '
                '2 Envoys; lunar cities'),
    dict(key='HZ_INTERNATIONAL_LUNAR_RESEARCH_STATION', name='International Lunar Research Station (plan)',
         tech='TECH_HZ_IN_SITU_RESOURCES', adv='ADVISOR_SCIENCE', cats=LUNAR,
         flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_PRODUCTION', 4)],
         yields=(0, 8, 0), commerce=(0, 12, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 2),
         effect='a lunar research base living off the Moon (CNSA-Roscosmos plan 2021): research 12, production 8, '
                '2 Scientists, Great Scientist 2; lunar cities'),
    dict(key='HZ_MARS_ICE_HOME', name='Mars Ice Home (study)',
         tech='TECH_PLANETARY_COLONIZATION', adv='ADVISOR_GROWTH', cats=MARTIAN,
         flav=[('FLAVOR_GROWTH', 8)],
         ints=[('iHealth', 3), ('iHappiness', 2)],
         effect='a radiation shield of ice (NASA Langley study 2016): +3 health, +2 happy; Martian cities'),
    dict(key='HZ_NAUTILUS_X', name='Nautilus-X (concept)',
         tech='TECH_HZ_SPIN_GRAVITY', adv='ADVISOR_GROWTH', cats=ORBITAL,
         flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_SCIENCE', 3)],
         commerce=(0, 10, 0, 0), ints=[('iHealth', 3)], specs=[('SPECIALIST_DOCTOR', 2)],
         gp=('UNIT_SCIENTIST', 1),
         effect='a spinning centrifuge ship (NASA concept 2011): +3 health, 2 Doctors, research 10, Great '
                'Scientist 1; orbital cities'),
    dict(key='HZ_TRANS_MEDITERRANEAN_SOLAR', name='Trans-Mediterranean Solar Interconnection (study)',
         tech='TECH_PHOTON_THERMODYNAMICS', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_GOLD', 4)], terrain=DESERT, power=True,
         yields=(0, 12, 0), ymod=(0, 5, 0), commerce=(10, 0, 0, 0),
         gp=('UNIT_GREAT_ENGINEER', 2), props=[('PROPERTY_AIR_POLLUTION', -15)],
         effect='desert sun for two continents (DLR TRANS-CSP study 2006): the city has power, production 12 +5 '
                'percent, gold 10 (exported power), cleaner air, Great Engineer 2; desert vicinity'),
    dict(key='HZ_DRAGONFLY_TITAN_ROTORCRAFT', name='Dragonfly Titan Rotorcraft',
         tech='TECH_HZ_OCEAN_WORLDS', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_PRODUCTION', 3)],
         commerce=(0, 65, 15, 0), cmod=(0, 20, 0, 0),
         ints=[('iSpaceProductionModifier', 20), ('iHappiness', 2)], specs=[('SPECIALIST_ENGINEER', 3)],
         gp=('UNIT_GREAT_ENGINEER', 3),
         effect='a rotorcraft for Titan (NASA mission, launch planned 2028): research 65 +20 percent, culture 15, '
                '+2 happy, 3 Engineers, Great Engineer 3, +20 percent space production'),
    dict(key='HZ_NEPTUNE_ODYSSEY', name='Neptune Odyssey (concept)',
         tech='TECH_KUIPER_BELT_EXPLORATION', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_CULTURE', 3)],
         commerce=(0, 70, 20, 0), cmod=(0, 20, 0, 0), ints=[('iHappiness', 2)],
         specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
         effect='a flagship orbiter for Neptune and Triton (APL concept for NASA): research 70 +20 percent, '
                'culture 20, +2 happy, 2 Scientists, Great Scientist 3'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy)
T = {}
T['HZ_GIBRALTAR_TUNNEL'] = (
    "Only 14 kilometres of sea part Europe from Africa at the Strait of Gibraltar, and car ferries have long carried "
    "the traffic across. In the Declaration of Fez of 16 June 1979 the kings of Spain and Morocco agreed to study a "
    "fixed link; Spain founded its study company SECEGSA in 1981 and Morocco set up its counterpart SNED, and the "
    "two have commissioned surveys of the seabed. The shortest crossing was set aside because the strait there is "
    "900 metres deep. The proposal that remains is a rail tunnel of about 65 kilometres, crossing west of "
    "Tarifa in Spain and east of Tangier and passing up to 475 metres below sea level under the Camarinal Sill; it "
    "would be the longest railway tunnel and the longest undersea tunnel in the world. In this game the proposal is "
    "carried through: trains run between the high-speed lines of two continents.",
    "A rail link between continents: two extra and richer trade routes, much more from foreign trade, gold and "
    "happiness. The city must be on the coast.")
T['HZ_MOON_VILLAGE'] = (
    "In 2015 the European Space Agency endorsed the concept of a Moon Village: not one base owned by one nation but "
    "an open settlement to which space agencies, companies and others would each bring their own part. ESA's "
    "Director General called it in 2017 an understanding rather than a single facility, a first step towards Mars "
    "and a possible successor to the International Space Station. China and NASA showed interest, and a Moon Village "
    "Association was founded in Vienna in November 2017 to bring the partners together. No village has been built. "
    "In this game the concept is realised: a lunar town where many nations live and work side by side.",
    "An open village of many nations on the Moon: happiness, culture, research and Envoy slots for a lunar city.")
T['HZ_INTERNATIONAL_LUNAR_RESEARCH_STATION'] = (
    "The International Lunar Research Station is a lunar base planned by the China National Space Administration "
    "and Roscosmos. The two governments signed a memorandum on 9 March 2021 and presented its road map in St "
    "Petersburg on 16 June 2021. Construction missions are to begin from 2031 on super-heavy rockets still in "
    "development, building on the robotic lunar programmes of both countries, and China's Chang'e 8, planned for "
    "2028, is to test the use of lunar resources for it. The station is meant for long-term, largely autonomous "
    "science on the surface or in orbit and is declared open to all interested countries. In this game the plan is "
    "carried through: a research base that lives off the Moon's own materials.",
    "A lunar research base: research, production, Scientist slots and Great Scientist points for a lunar city.")
T['HZ_MARS_ICE_HOME'] = (
    "In 2016 a team at NASA's Langley Research Center, working with two architecture studios, made a feasibility "
    "study of a home for the first explorers of Mars built from what Mars itself offers. The Mars Ice Home is a "
    "large inflatable shell, light enough to be carried and set up by simple robots before the crew arrives, then "
    "filled with water drawn on Mars that freezes into a thick wall of ice. The ice shields the people inside from "
    "radiation and holds the structure up, and a layer of carbon dioxide taken from the Martian air insulates the "
    "living space. At one cubic metre of water a day it would take some 400 days to fill. Its water could also be "
    "drunk or turned into rocket fuel. In this game the study is built: a home of ice on the red plains.",
    "A shielded home of ice: health and happiness for a Martian city.")
T['HZ_NAUTILUS_X'] = (
    "In January 2011 two engineers of NASA's Technology Applications Assessment Team proposed Nautilus-X, the "
    "Non-Atmospheric Universal Transport Intended for Lengthy United States Exploration: a ship for a crew of six on "
    "journeys of one to 24 months, to wait at a Lagrange point of the Moon or Mars as a stopover on long "
    "missions. Its heart was a rotating centrifuge that would give the crew partial weight and so limit the harm of "
    "long weightlessness, with inflatable modules for stores and living space and tanks of water and slush hydrogen "
    "to screen out part of the cosmic radiation. It was also to serve as an emergency station and hospital. Costed "
    "at 3.7 billion dollars, it never went beyond drawings and was dropped for lack of money. In this game the "
    "concept flies.",
    "A spinning wheel of health: health, Doctor slots, research and Great Scientist points for an orbital city.")
T['HZ_TRANS_MEDITERRANEAN_SOLAR'] = (
    "In 2006 the German Aerospace Center published TRANS-CSP, a study commissioned by the German environment "
    "ministry of how Europe might draw on the sun of the Middle East and North Africa. The idea was older: after the "
    "Chernobyl accident of 1986 a German physicist had reckoned that in six hours the deserts of the world receive "
    "more energy from the sun than humankind uses in a year. The study modelled the electricity of 30 European "
    "countries up to 2050. Concentrating solar power stations in the deserts would send firm power north across the "
    "Mediterranean along high-voltage direct-current lines, starting with 60 terawatt-hours a year between 2020 and "
    "2025 and growing to 700 by 2050, about 15 percent of Europe's demand. The idea was later promoted under other "
    "names, but desert solar power was then too costly to compete; cheaper mirrors and panels later brought pilot "
    "plants such as Noor at Ouarzazate. In this game the interconnection is built.",
    "Desert sunlight for two continents: the city has power, with production, a production bonus, gold from "
    "exported power, cleaner air and Great Engineer points. The city must have desert or scrub nearby.")
T['HZ_DRAGONFLY_TITAN_ROTORCRAFT'] = (
    "Titan, the largest moon of Saturn, has a thick atmosphere, a surface of water ice with liquid hydrocarbons on "
    "it, an ocean beneath, and the only abundant and complex carbon chemistry known beyond the Earth. Dragonfly, "
    "proposed in April 2017 by the Johns Hopkins Applied Physics Laboratory and chosen on 27 June 2019 as the fourth "
    "mission of NASA's New Frontiers programme, is a rotorcraft lander with eight rotors and a radioisotope power "
    "system. It is to launch in July 2028 and arrive in 2034 among the dunes of Ahmakiq Undae, south-west of the "
    "Selk impact structure. Over about three years it is to fly from site to site, landing at 20 to 30 places up to "
    "115 kilometres from the first, to study the chemistry that comes before life. It would be the first aircraft "
    "on Titan.",
    "A flying laboratory for an ocean world: much research, a research bonus, culture, happiness, Engineer slots, "
    "Great Engineer points and faster space production.")
T['HZ_NEPTUNE_ODYSSEY'] = (
    "Only one spacecraft has ever visited Neptune: Voyager 2 flew past on 25 August 1989. Neptune Odyssey is a "
    "concept for a flagship orbiter developed for NASA by a team led by the Applied Physics Laboratory of Johns "
    "Hopkins University. It would launch in 2033 and reach Neptune in 2049, send a probe down into the planet's "
    "atmosphere, and circle in a retrograde orbit so as to study the great moon Triton again and again. Triton is "
    "likely a body captured from the Kuiper belt and may be an ocean world. The concept was weighed in the "
    "2023-2032 Planetary Science Decadal Survey, which chose a Uranus orbiter instead for reasons of cost and "
    "logistics. In this game the concept flies: an orbiter for the farthest giant.",
    "A flagship to the outermost giant: much research, a research bonus, culture, happiness, Scientist slots and "
    "Great Scientist points.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_GIBRALTAR_TUNNEL'] = (
    "A round tunnel mouth with a sleek train emerging, a narrow strait and two coasts behind.",
    "A cutaway of a narrow sea strait between two rocky coasts: far below the waves and ships, a twin-bore rail "
    "tunnel runs through the rock under a seabed ridge; a sleek high-speed train enters a portal on a sunny Spanish "
    "hillside while white Moroccan towns line the far shore.",
    "Sea blue, rock ochre and train silver; bold, linking.")
A['HZ_MOON_VILLAGE'] = (
    "A cluster of white domes of different shapes on grey lunar ground, Earth in a black sky.",
    "A small town of mixed domes, cylinders and inflatable halls of different designs on the grey lunar plain, "
    "joined by covered walkways; people in suits of many colours greet each other; the blue Earth hangs over the "
    "horizon.",
    "Lunar grey, dome white and Earth blue; friendly, open.")
A['HZ_INTERNATIONAL_LUNAR_RESEARCH_STATION'] = (
    "A low base half-buried in regolith beside a tall drill rig and a radio mast on a crater rim.",
    "A research base at a lunar crater rim in long low sunlight: regolith-covered modules, a tall drill rig and "
    "an ore processor, a rover hauling a sample cart, solar towers and a radio dish; deep black shadow in the "
    "crater below.",
    "Regolith tan, shadow black and panel blue; industrious.")
A['HZ_MARS_ICE_HOME'] = (
    "A translucent white ring-shaped dome on red Martian ground.",
    "A large translucent, softly glowing dome of ice on a red Martian plain at dusk, its ring shape lit from inside; "
    "small robots at the base laying hoses; a pale blue Martian sunset and dust on the horizon.",
    "Ice white, Mars red and dusk blue; sheltering.")
A['HZ_NAUTILUS_X'] = (
    "A long spacecraft spine with a large spinning ring near its front.",
    "A long modular spacecraft in high orbit: a slender truss spine with docked capsules, puffy inflatable modules "
    "and solar arrays, and a big rotating ring wheel near the front with lit windows; the Moon in the background.",
    "Hull white, ring silver and space black; elegant.")
A['HZ_TRANS_MEDITERRANEAN_SOLAR'] = (
    "Rows of solar mirrors in the desert with a high-voltage line marching north to the sea.",
    "A vast desert at noon covered by rows of mirrors and panels, a glowing solar tower among them, and a line of "
    "high-voltage pylons marching across dunes to a coast where a cable heads out under a blue sea towards a distant "
    "green shore.",
    "Sand gold, mirror silver and Mediterranean blue; bright.")
A['HZ_DRAGONFLY_TITAN_ROTORCRAFT'] = (
    "A boxy lander with eight rotors in four pairs flying over orange dunes.",
    "A rotorcraft lander with eight rotors in pairs skims over dark orange dunes under a thick hazy amber sky on "
    "Titan; a methane lake glints in the distance and a ringed Saturn is faintly visible through the haze.",
    "Haze amber, dune brown and rotor silver; curious.")
A['HZ_NEPTUNE_ODYSSEY'] = (
    "A spacecraft with a large dish antenna in front of a deep blue planet and a pale moon.",
    "A spacecraft with a large white dish and long booms orbiting a deep blue banded Neptune; a small probe "
    "dropping on a fiery trail into the atmosphere; the pinkish icy moon Triton with dark plume streaks in the "
    "foreground.",
    "Neptune blue, Triton pink and probe orange; remote, majestic.")

PLACE = {
    'HZ_GIBRALTAR_TUNNEL': 'Strait of Gibraltar, Spain and Morocco', 'HZ_MOON_VILLAGE': 'the Moon',
    'HZ_INTERNATIONAL_LUNAR_RESEARCH_STATION': 'lunar crater rim', 'HZ_MARS_ICE_HOME': 'Mars',
    'HZ_NAUTILUS_X': 'high orbit near the Moon', 'HZ_TRANS_MEDITERRANEAN_SOLAR': 'Sahara and the Mediterranean',
    'HZ_DRAGONFLY_TITAN_ROTORCRAFT': 'Titan, moon of Saturn', 'HZ_NEPTUNE_ODYSSEY': 'Neptune and Triton',
}

# plan rows of the batch (wonders_r14.tsv, W6) and what became of each: key or reason
PLAN_ROWS = [
    ('Strait of Gibraltar Tunnel (proposal)', 'HZ_GIBRALTAR_TUNNEL'),
    ('Moon Village (concept)', 'HZ_MOON_VILLAGE'),
    ('International Lunar Research Station (plan)', 'HZ_INTERNATIONAL_LUNAR_RESEARCH_STATION'),
    ('Mars Ice Home (study)', 'HZ_MARS_ICE_HOME'), ('Nautilus-X (concept)', 'HZ_NAUTILUS_X'),
    ('Einstein Telescope (proposal)', 'not written: DECISIONS_R14 10 (two gravitational-wave wonders are live); the '
                                      'reserve Desertec takes its place'),
    ('Dragonfly Titan Rotorcraft', 'HZ_DRAGONFLY_TITAN_ROTORCRAFT'),
    ('Neptune Odyssey (concept)', 'HZ_NEPTUNE_ODYSSEY'),
    ('Desertec (concept)', 'HZ_TRANS_MEDITERRANEAN_SOLAR'),  # renamed by DECISIONS_R14 14
]

# ================================================================== writer (shape of gen_pa.py / gen_ph.py)
ORDER = WR.schema_order()
SPACE = False   # set per item by its MapCategoryTypes


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    return ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in trim(vals)] + ['\t\t\t</%s>' % tag]


def pairs(tag, child, a, b, rows):
    L = ['\t\t\t<%s>' % tag]
    for x, n in rows:
        L += ['\t\t\t\t<%s>' % child, tagline(5, a, x), tagline(5, b, n), '\t\t\t\t</%s>' % child]
    return L + ['\t\t\t</%s>' % tag]


def resolve(b):
    info = C.tech_info(b['tech'])
    assert info is not None, b['tech']
    col, cc, era, src = info
    return b['tech'], col, era, cc


def building_xml(b):
    t = 'BUILDING_' + b['key']
    tech, x, era, cc = resolve(b)
    b['_tech'], b['_x'], b['_era'], b['_cc'] = tech, x, era, cc
    b['cost'] = C.price('WW', tech)
    cats = b.get('cats', EARTH)
    space = 'MAPCATEGORY_EARTH' not in cats
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    one('iMaxGlobalInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tagline(4, 'MapCategoryType', c) for c in cats]
              + ['\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', tech)
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    if b.get('terrain'):
        L = ['\t\t\t<PrereqOrTerrain>']
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        S.append(('PrereqOrTerrain', L + ['\t\t\t</PrereqOrTerrain>']))
    one('iCost', b['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 3) if space else (2, 0, 1, 2)):
        one(nm, v)
    one('iHurryCostModifier', 10000 if space else 100)
    if b.get('power'):
        one('bPower', 1)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('specs'):
        S.append(('SpecialistCounts', pairs('SpecialistCounts', 'SpecialistCount', 'SpecialistType',
                                            'iSpecialistCount', b['specs'])))
    if b.get('ucxp'):
        S.append(('UnitCombatFreeExperiences', pairs('UnitCombatFreeExperiences', 'UnitCombatFreeExperience',
                                                     'UnitCombatType', 'iExperience', b['ucxp'])))
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    one('iAsset', 20 if space else 10)
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    one('iConquestProb', 100)
    one('bNukeImmune', 1)
    if b.get('props'):
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    tags = [s[0] for s in S]
    missing = [g for g in tags if g not in ORDER and g != 'PrereqOrTerrain']
    assert not missing, (b['key'], missing)
    assert len(tags) == len(set(tags)), (b['key'], tags)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    el = ET.fromstring('\n'.join(lines))
    v = WR.value(WR.kids(el), WR.era_index(b['_era']))[0]
    tgt = C.targets().get(b['_era'], 0.0)
    return v, tgt, 1000.0 * v / b['cost']


def check_text(key, s):
    assert all(ord(ch) < 128 for ch in s), (key, s)
    for bad in ('%', '<', '>', '&', '--'):
        assert bad not in s, (key, bad, s)


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    keys = [b['key'] for b in ITEMS]
    assert len(keys) == len(set(keys))
    assert len(set(b['tech'] for b in ITEMS)) == len(ITEMS), 'one wonder per technology'
    for b in ITEMS:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)
        assert ':' not in b['name'], b['key']
    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch %s (round 14 "Cavalcade", Part III): %d World Wonders. Generated by '
            '_work/gen_%s.py - do not edit by hand. -->' % (BATCH, len(ITEMS), BATCH.lower()),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    body = []
    for b in ITEMS:
        lines = building_xml(b)
        body += lines
        b['_value'], b['_target'], b['_per'] = value_of(b, lines)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH),
          head + body + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in ITEMS:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), tx)

    art = ['id\tkind\tsubject\tbrief']
    for b in ITEMS:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        pre = '%s; %s; ' % (b['_era'].replace('C2C_ERA_', '').title(), PLACE[b['key']])
        art.append('\t'.join((i, 'icon', b['name'], pre + icon + ' ' + pal +
                              ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'splash', b['name'], pre + splash + ' ' + pal +
                              ' World Wonder splash; no readable text.')))
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art + [''])

    md = ['| name | Type | technology (live col / cost col) | era | cost | value / 1000 (target) | ratio | effect |',
          '|---|---|---|---|---|---|---|---|']
    for b in ITEMS:
        md.append('| %s | BUILDING_%s | %s (%s / %s) | %s | %d | %.2f (%.2f) | %.2f | %s |' % (
            b['name'], b['key'], b['_tech'], b['_x'], b['_cc'], b['_era'].replace('C2C_ERA_', '').title(),
            b['cost'], b['_per'], b['_target'], b['_per'] / b['_target'], b['effect']))
    md += ['', '| plan row | written as |', '|---|---|'] + ['| %s | %s |' % r for r in PLAN_ROWS]
    write(os.path.join(HERE, 'table_%s.md' % BATCH.lower()), md + [''])

    print('%s: %d World Wonders written' % (BATCH, len(ITEMS)))
    for b in ITEMS:
        r = b['_per'] / b['_target']
        flag = '  BELOW' if r < 1.0 else ('  OVER 1.6' if r > 1.6 else '')
        print('%-32s %-32s x%-4s cc%-3s cost %6d  v/1000 %5.2f (t %4.2f) ratio %4.2f%s  pedia %3d strat %2d' % (
            b['key'], b['_tech'], b['_x'], b['_cc'], b['cost'], b['_per'], b['_target'], r, flag,
            len(T[b['key']][0].split()), len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
