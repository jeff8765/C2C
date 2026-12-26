# -*- coding: ascii -*-
"""Generator for Horizons batch RO (round 11 "Grandeur"): the thread "the Harbor" - ports and coastal works.

    python gen_ro.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RO_CIV4BuildingInfos.xml       8 ordinary buildings (2 space), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RO_CIV4UnitInfos.xml           2 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RO_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RO_CIV4GameText.xml   buildings, units, the four texts of the 7 technologies
  techs_RO.tsv, art_RO.tsv, rehome_RO.tsv, gp_names_RO.tsv, hints_RO.json, _work\\items_RO.tsv (summary for verify_ro.py),
  _work\\diff_RO.txt (every tag a unit changes against its clone)
Edit here and re-run; never hand-edit the generated files. notes_RO.md is written by hand.
Pattern: round 11 batch RC (gen_rc.py; buildings, texts and units code taken over, units with per-unit edit lists).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RO) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RO = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RO))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
LUNAR = ['MAPCATEGORY_LUNAR']                                    # named-world building (DECISIONS_R11 10, PH ruling)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_HARBOR)
THREAD = 'RO'


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == THREAD)
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD)
FINAL = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must' and (t in PLAN_ROWS or not FINAL)]
LEVEL = {}
UNIT_MEDIAN = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    cc = int(d['cost_col'])
    LEVEL.setdefault(cc, d)
    if d.get('median_unit'):
        UNIT_MEDIAN.setdefault(cc, []).append(int(float(d['median_unit'])))


def live_cost_cols():
    out = {}
    for ln_ in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln_.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()
PROVISIONAL = []


def era_middle(era):
    """middle cost_col of the enabled live technologies of a draft era (ROUND11_GUIDE 4.2)"""
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == 'C2C_ERA_' + era and t in LIVE_COLS)
    return vals[len(vals) // 2]


def cost_col(tech):
    if tech in PLAN_ROWS:
        return int(PLAN_ROWS[tech]['cost_col'])
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


# ------------------------------------------------------------------ XML value helpers (CL / RC pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def unit_prod(units, n):
    return ('raw', [('UnitProductionModifier', [('UnitType', u), ('iProductionModifier', n)]) for u in units])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', c), ('iHeal', n)]) for c, n in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


COAST = [('bWater', 1)]       # construction-only coast rule, as every live harbour building (PRIMER 4.1)
# space units whose production the launch buildings speed (the live list of BUILDING_HZ_BOOSTER_LANDING_ZONE, batch CV)
SPACE_UNITS = ['UNIT_SATELLITE', 'UNIT_SPACE_SHUTTLE', 'UNIT_PLANET_PROBE', 'UNIT_HEAVY_ROCKET', 'UNIT_CISLUNARSETTLER',
               'UNIT_LUNARSETTLER']

# review r11-rev-t3: TECH_HZ_STEAM_DREDGING was dropped by the final plan (DECISIONS_R11 18); its texts went, its
# Dredge Yard and Steam Tug moved to Free Ports (Industrial, column 95, the thread's technology of that era)
AH, FP, ED, CE, OL, LL = ('TECH_HZ_ARTIFICIAL_HARBORS', 'TECH_HZ_FREE_PORTS', 'TECH_HZ_ENCLOSED_DOCKS',
                          'TECH_HZ_COASTAL_ENGINEERING', 'TECH_HZ_OCEAN_LAUNCH_PLATFORMS', 'TECH_HZ_LUNAR_LANDING_FIELDS')
ORDER = (AH, ED, FP, CE, OL, LL)          # plan order

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[AH] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', '',
    'Suetonius, The Lives of the Caesars, Claudius 20 (J. C. Rolfe translation, Loeb 1914)',
    "Where nature gave no shelter, ancient engineers built it. At Alexandria a causeway seven stadia long, the "
    "Heptastadion, joined the island of Pharos to the city and divided the sea in front of it into two harbours. "
    "Carthage dug its harbours out of the land: a rectangular basin for merchant ships and behind it a circular naval "
    "harbour lined with ship sheds. Herod the Great went further and between about 22 and 10 BC built the harbour of "
    "Caesarea on an open coast, sinking wooden forms into the sea and filling them with concrete made with volcanic "
    "ash from Italy, which sets under water. Rome itself lived on grain shipped from Egypt and Africa, and the shallow "
    "mouth of the Tiber could not take the great grain ships; Claudius began a new harbour, Portus, just north of "
    "Ostia, and Trajan later added a hexagonal inner basin. Breakwaters, moles and lighthouses made safe landings "
    "possible on coasts that had none.",
    '"He constructed the harbour at Ostia by building curving breakwaters on the right and left, while before the '
    'entrance he placed a mole in deep water." - Suetonius',
    "Artificial Harbors bring the Harbor Mole and the Cothon of Carthage",
    'A curved stone breakwater sheltering a small round harbour with a lighthouse at its tip. Sandstone, sea blue and '
    'white foam.')
TECHS[FP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_CULTURE:2;FLAVOR_GROWTH:1', '',
    'Ferdinando I de Medici, the Livornina of 10 June 1593, its address, in the Italian as it.wikipedia "Leggi livornine" '
    'prints it (read by the reviewer 2026-11-28; it replaces an English translation by the batch author)',
    "A free port is a harbour where merchants may land, store and ship on their goods without paying the usual "
    "duties. The idea made the fortune of Livorno, a small fortified town that the Medici grand dukes of Tuscany "
    "turned into their gateway to the sea after the harbour of Pisa had silted up. In 1591 and 1593 Grand Duke Ferdinando "
    "I issued the laws known as the Livornine, which invited merchants of every nation to settle in the town, "
    "promised them protection and trading rights, and gave Jews freedom of worship. Livorno grew into one of the "
    "busiest ports of the Mediterranean. In the nineteenth century Singapore was founded as a free port and Hong "
    "Kong became one, and both grew into great cities. Free ports were working models of the free trade that the "
    "economists of the age argued for, and they showed that tolerance could pay. Their trade needed ever deeper "
    "water: steam dredgers, turning endless chains of iron buckets, kept the channels open for larger ships, and "
    "steam tugs towed sailing ships in and out against wind and tide.",
    '"A tutti Voi Mercanti di qualsivoglia Nazione, Levantini, Ponentini, Spagnuoli, Portughesi, Grechi, Tedeschi, '
    'Italiani, Ebrei, Turchi, Mori, Armeni, Persiani." - Ferdinando I de Medici, the Livornina, 1593',
    "Free Ports bring the Bonded Warehouse, the Porto Mediceo, the Dredge Yard and the Steam Tug",
    'An open harbour gate with a key hanging in it and merchant ships of different rigs sailing through. Gold, '
    'terracotta and sea blue.')
TECHS[ED] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', '',
    'Patrick Colquhoun, title of his book of 1800 (honest epigraph from a title page; no passage of the book verified)',
    "On a coast with a large tide, ships lying in a river or an open harbour settle into the mud twice a day and "
    "strain their hulls. A wet dock solves this with a walled basin and lock gates: the gates are opened around high "
    "water and closed as the tide falls, so that the ships inside stay afloat. The Howland Great Wet Dock at "
    "Rotherhithe on the Thames, dug in the late 1690s, served as a refitting base for East India ships; Liverpool's Old Dock, opened in "
    "1715 to the design of Thomas Steers, was the first commercial wet dock and made the town's fortune. In London the "
    "river was so crowded, and its cargoes so plundered, that the merchants trading with the West Indies paid for a "
    "Marine Police in 1798 and then for docks of their own, closed by high walls, which opened in 1802. Walled docks "
    "with their own warehouses, guards and customs officers became the pattern of the great ports of the age of steam.",
    '"A Treatise on the Commerce and Police of the River Thames." - Patrick Colquhoun, title of his book (1800)',
    "Enclosed Docks bring the Wet Dock, the West India Docks and the Revenue Cutter",
    'A square stone dock basin with closed lock gates, tall-masted ships afloat inside it. Brown brick, grey stone and '
    'dark water.')
TECHS[CE] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:1', '',
    'Inscription on the bronze relief by Hildo Krop in the Vlieter monument on the Afsluitdijk, as nl.wikipedia '
    '"Afsluitdijk" prints it (read by the reviewer 2026-11-28); the English in brackets is a gloss',
    "Coastal engineering turned the struggle with the sea from experience into calculation. When the Netherlands "
    "decided in the Zuiderzee Act of 1918 to close off the inland sea, nobody knew how much higher the tides and storm "
    "surges would rise along the remaining coast once the dam stood. A state committee under the physicist Hendrik "
    "Lorentz worked from 1918 to 1926 to compute it, in one of the first great mathematical models of the tides, and "
    "its figures guided the design of the Afsluitdijk, closed in 1932. On the night of 31 January 1953 a storm surge "
    "broke through the dikes of the south-western Netherlands and drowned more than eighteen hundred people there and "
    "over three hundred in England; the Dutch answered with the Delta Works and London with the Thames Barrier. The "
    "same engineering builds land in the sea: Kansai International Airport opened in 1994 on an island made in Osaka "
    "Bay.",
    '"Een volk dat leeft bouwt aan zijn toekomst." - Inscription on the Vlieter monument, Afsluitdijk (a people that '
    'lives builds its future)',
    "Coastal Engineering brings the Storm Surge Barrier and the Afsluitdijk",
    'A long straight dike across open water with waves breaking on one side and a calm lake on the other. Grass green, '
    'grey stone and two blues.')
TECHS[OL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:2;FLAVOR_GOLD:1', '',
    'Honest epigraph: the name of the satellite launched from the San Marco platform on 12 December 1970, Swahili for '
    'freedom (Wikipedia "Uhuru (satellite)")',
    "A launch site near the equator gives a rocket the full speed of the Earth's rotation and puts satellites into "
    "equatorial orbits without costly turns, but most of the equator is sea. Italy, working with the United States, "
    "answered this in the 1960s with the San Marco platform, a former oil platform standing in the shallow sea off "
    "the coast of Kenya, from which a team under Luigi Broglio of the University of Rome launched a satellite in "
    "April 1967; in "
    "December 1970 the platform launched Uhuru, the first satellite built to survey the whole sky in X-rays. From 1999 "
    "rockets were launched from a converted drilling platform towed to the equator in the middle of the Pacific, and "
    "on 8 April 2016 a rocket booster came down upright on an uncrewed barge in the Atlantic, the first of many "
    "recovered at sea. Ocean platforms became a way to launch, land and fly rockets again far from towns and farms.",
    '"Uhuru: freedom." - Name of the first X-ray survey satellite, launched from the San Marco platform in 1970',
    "Ocean Launch Platforms bring the Offshore Launch Pad and the San Marco Platform",
    'A slender white rocket rising from a small square sea platform on steel legs, spray and smoke around it. White, '
    'orange flame and deep blue.')
TECHS[LL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:3;FLAVOR_GOLD:3;FLAVOR_PRODUCTION:2', '',
    'Pete Conrad, Apollo 12, mission time 110:29:20, on sighting the Surveyor crater during the descent (Apollo Lunar '
    'Surface Journal, apollojournals.org/alsj/a12/a12.landing.html, read by the reviewer 2026-11-28; as printed)',
    "Every rocket that lands on the Moon blasts dust and stones outward at high speed, and on an airless world nothing "
    "slows them down. Apollo 12 proved it: on 19 November 1969 its lunar module set down a few hundred feet from the "
    "robot probe Surveyor 3, which had landed in April 1967, and when the astronauts walked over and brought back its "
    "camera and other parts, scientists found that the lander's exhaust had sandblasted the probe. A Moon base that "
    "expects regular traffic needs prepared landing fields: pads of fused or paved regolith, berms that catch the "
    "spray, lights and beacons, and distance between the pad and anything fragile. Engineers have since tested pads "
    "paved with blocks of volcanic rock like the lunar soil, and tiles of soil simulant fused by heat. Regular traffic to settle the "
    "Moon, and passenger flights to it, need a harbour on the surface.",
    '"Hey, there it is! There it is! Son-of-a-Gun! Right down the middle of the road!!!" - Pete Conrad',
    "Lunar Landing Fields bring the Sintered Landing Pad for Moon cities and the Lander Berth for orbital cities",
    'A flat round grey pad with a ring of small blue lights on the cratered Moon, a lander settling onto it. Grey, '
    'black sky and blue lights.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Artificial Harbors (Classical)
B(key='HZ_HARBOR_MOLE', kind='REG', name='Harbor Mole', tech=AH, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)]))],
  props=[], flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='coastal; +1 gold, +10 percent trade-route yield, +10 percent sea-unit production',
  pedia="A mole is a massive wall of stone or concrete built out into the sea to break the waves and shelter the water "
        "behind it; ships moor along its inner side as at a quay. Greek cities built their moles of heaped rubble, but "
        "the Romans learned to build them of concrete that hardens under water, mixing lime with the volcanic ash of "
        "Puteoli on the Bay of Naples, as the architect Vitruvius described in the first century BC. With wooden forms "
        "sunk to the sea floor and filled with this concrete they could build harbours on open, straight coasts where "
        "there had been none. Roman moles survive at Caesarea, at Portus and in many small ports of the Mediterranean, "
        "and their concrete has held together in seawater for two thousand years.",
  strategy="A sheltering breakwater makes a coastal city's trade routes and shipyards more productive. The Cothon of "
           "Carthage needs one in its city, the West India Docks two in your empire.",
  icon='A long curved stone breakwater reaching into blue water, a small moored ship behind it. Sandstone, sea blue '
       'and white foam.',
  splash=None)

B(key='HZ_COTHON_OF_CARTHAGE', kind='WW', name='Cothon of Carthage', tech=AH, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HARBOR_MOLE']))],
  eff=[('CommerceChanges', commerce(6, 0, 3)), ('iTradeRoutes', 1), ('iHappiness', 1),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 50)])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 4)]))],
  gp=('UNIT_MERCHANT', 3), props=[('TOURISM', 3)], flav=[('MILITARY', 3), ('GOLD', 3), ('PRODUCTION', 2)], nuke=True,
  summary='coastal; +50 percent sea-unit production, +4 experience for ships, +1 trade route, +6 gold, +3 culture, '
          '+1 happy, Great Merchant points, tourism 3; needs pop 5 and a Harbor Mole',
  pedia="Carthage, the great sea power of the western Mediterranean, kept its fleet in a harbour dug out of the land. "
        "A channel from the sea led into a rectangular basin for merchant ships and from there into a circular naval "
        "harbour, the cothon. According to the historian Appian its quays were lined with sheds for 220 warships, each "
        "framed by two Ionic columns, and on an island in the middle stood the admiral's headquarters, from which he "
        "could watch the sea while no one outside could see into the harbour. When Scipio Aemilianus blocked the "
        "harbour mouth with a mole in 147 BC, the Carthaginians cut a new channel to the sea and sailed out a newly "
        "built fleet, but the city fell in 146 BC. Excavations of the 1970s confirmed that the circular basin was the "
        "naval harbour and dated both basins to the second century BC; its round outline can still be seen in the suburbs of Tunis.",
  strategy="The round war harbour of Carthage builds ships fast and sends them out experienced, and it brings a trade "
           "route and Great Merchants. It needs a Harbor Mole.",
  icon='A circular harbour basin seen from above with ship sheds all round its rim and a round island in the middle. '
       'Ochre stone, deep blue water and white columns.',
  splash='Carthage in the second century BC: a vast round harbour ringed by columned ship sheds, the bows of dozens '
         'of warships pointing out of them, and on a round island in the centre a tall tower where an admiral watches '
         'the sea; merchant ships crowd a square basin beyond. Bright Mediterranean light; ochre, white and deep blue.')

# ------------------------------------------------------------------ Free Ports (Industrial in the final plan)
B(key='HZ_BONDED_WAREHOUSE', kind='REG', name='Bonded Warehouse', tech=FP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('CommerceChanges', commerce(3)), ('iForeignTradeRouteModifier', 15),
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 1)]))],
  props=[], flav=[('GOLD', 4)],
  summary='coastal; +3 gold, +15 percent foreign trade-route yield, 1 Merchant slot',
  pedia="Customs duties were a heavy burden on merchants who landed goods only to ship them on again, and paying the "
        "duty on arrival tied up money in cargoes that might wait months for a buyer. A bonded warehouse lets the "
        "merchant store the goods under the lock of the customs service and pay the duty only when they are taken out "
        "for sale at home, while goods shipped abroad again pay nothing. Robert Walpole proposed such "
        "warehouses in his excise scheme of 1733, which was defeated, and Britain adopted the system only in 1803. Bonded stores turned "
        "ports into markets where wine, tobacco, sugar and spirits waited for the best price, and whisky is still "
        "matured in bond today.",
  strategy="Goods stored free of duty bring foreign trade, gold and a merchant. The Porto Mediceo needs a Bonded "
           "Warehouse in its city.",
  icon='A brick warehouse door with a heavy padlock and a red wax customs seal, barrels and sacks stacked beside it. '
       'Brick red, oak brown and sealing-wax red.',
  splash=None)

B(key='HZ_PORTO_MEDICEO', kind='WW', name='Porto Mediceo', tech=FP, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BONDED_WAREHOUSE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(8, 0, 4))] + culture_doubling(1) +
      [('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 50)],
  gp=('UNIT_MERCHANT', 3), props=[('TOURISM', 4)], flav=[('GOLD', 6), ('CULTURE', 3)], nuke=True,
  summary='coastal; +1 trade route, +50 percent foreign trade-route yield, +8 gold, +4 culture (doubles), +2 happy, '
          'Great Merchant points, tourism 4; needs pop 6 and a Bonded Warehouse',
  pedia="Cosimo I de' Medici made the small town of Livorno the port of Tuscany long after the harbour of Pisa had "
        "silted up, and his sons Francesco and Ferdinando built it into a fortified city of canals and quays around the old "
        "Medici harbour, the Porto Mediceo, guarded by the Fortezza Vecchia. To fill the new "
        "city with merchants, Ferdinando I issued the Livornine of 1591 and 1593, which welcomed traders of every "
        "nation and faith; Jews, many of them refugees from Spain and Portugal, received freedom of worship, and "
        "Livorno's Jewish community grew large and governed itself through its own council. Beside the harbour stands "
        "Ferdinando's marble statue by Giovanni Bandini, to which Pietro Tacca later added four chained captives in "
        "bronze. Livorno kept its status as a free port until after the unification of Italy.",
  strategy="The harbour of the Livornine draws merchants of every nation: a trade route, much foreign trade, gold, "
           "culture and Great Merchants. It needs a Bonded Warehouse.",
  icon='A stone harbour with a square fortress and a tall old lighthouse, a bronze statue on a pedestal on the quay. '
       'Terracotta, grey stone and sea blue.',
  splash='Livorno around 1600: a busy harbour behind a long mole, ships of many nations with Dutch, English, Ottoman '
         'and Venetian rigs at anchor, and on the quay merchants in turbans, black hats and doublets bargaining beside '
         'bales and barrels under a brick fortress and an old stone lighthouse. Warm afternoon light; terracotta, gold '
         'and blue.')

# ------------------------------------------------------------------ Enclosed Docks (Renaissance)
B(key='HZ_WET_DOCK', kind='REG', name='Wet Dock', tech=ED, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('CommerceChanges', commerce(2)), ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 15)])),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_NAVAL', 5)]))],
  props=[('CRIME', -10)], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='coastal; +2 gold, +15 percent sea-unit production, ships heal 5 more per turn, crime -10',
  pedia="A wet dock is a basin closed by lock gates, in which ships stay afloat whatever the state of the tide. The "
        "gates are opened around high water to let ships in and out, then shut, so that the water inside stays high "
        "while the tide outside falls. On rivers and coasts with a large tidal range this saved ships from grounding "
        "in the mud twice a day and let them load and unload at a quay at any hour, under the eyes of the dock's own "
        "watchmen. The Howland Great Wet Dock at Rotherhithe was dug in the late 1690s, and Liverpool's Old Dock, designed by "
        "Thomas Steers and opened in 1715, was the first commercial wet dock. It was later filled in and built over, "
        "and its walls were uncovered again by archaeologists and opened to visitors in 2010.",
  strategy="A basin that keeps ships afloat at every tide builds and repairs them faster and keeps thieves away. The "
           "West India Docks need two Wet Docks in your empire.",
  icon='A rectangular stone dock basin with a pair of closed wooden lock gates, a ship afloat inside. Grey stone, '
       'dark wood and green water.',
  splash=None)

B(key='HZ_CAPSTONE_HARBOR', kind='NW', name='West India Docks', tech=ED, adv='ADVISOR_ECONOMY', capstone='HARBOR',
  sizes=(1, 0, 0, 2),
  # review r11-rev-t3: the final plan puts Free Ports (Bonded Warehouse) 20 columns AFTER Enclosed Docks, so the
  # prerequisites are now 2 Wet Docks + 2 Harbor Moles (both on earlier technologies, neither obsoletes); trimmed to the
  # capstone rule exactly; bForceNoPrereqScaling as the installed round-8 capstone of the Bell (CU)
  gates=COAST + [('PrereqAmountBuildings', amount([('BUILDING_HZ_WET_DOCK', 2), ('BUILDING_HZ_HARBOR_MOLE', 2)])),
                 ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_WET_DOCK', (1,)),
                                               ('BUILDING_HZ_HARBOR_MOLE', (1,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('CRIME', -10)], flav=[('GOLD', 6), ('PRODUCTION', 2)], nuke=False,
  summary='capstone: every Wet Dock and Harbor Mole +1 gold; +3 gold, crime -10, Great Merchant points, Tradition of '
          'the Harbor for ships trained here; needs 2 Wet Docks and 2 Harbor Moles (not scaled by map size)',
  pedia="By the 1790s the Thames below London Bridge held more ships than its quays could serve, and cargoes waited "
        "for weeks in open lighters, where gangs of thieves stole sugar, rum and coffee on a vast scale. The West India "
        "merchants, led by Robert Milligan, obtained an Act of Parliament in 1799 and built their own docks across the "
        "Isle of Dogs to the design of William Jessop: an import dock and an export dock lined with long brick "
        "warehouses and closed off by a brick wall twenty feet high, with their own guards. They opened in 1802, and for twenty-one years "
        "all ships of the West India trade using the port of London had to unload there. Rival companies built more "
        "enclosed docks downstream through the nineteenth century. The docks closed to shipping at the start "
        "of the 1980s, and one of their warehouses now holds a museum of London's docklands.",
  strategy="The capstone of the Harbor makes every Wet Dock and Harbor Mole you own earn more gold and gives ships "
           "built in its city the Tradition of the Harbor. It needs two of each in your empire.",
  icon='A long five-storey brick warehouse behind a high dock wall, tall ships moored in the basin in front of it. '
       'Brown brick, black iron and grey water.',
  splash='London in 1802: a wide new dock basin crowded with tall West Indiamen, behind them a long row of brown brick '
         'warehouses, cranes swinging hogsheads of sugar ashore, and along the high outer wall uniformed watchmen with '
         'lanterns. Grey morning light; brick brown, white sails and dark water.')

# ------------------------------------------------------------------ Free Ports, continued (from the dropped Steam Dredging)
B(key='HZ_DREDGE_YARD', kind='REG', name='Dredge Yard', tech=FP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('YieldChanges', yields(0, 2)), ('iTradeRouteModifier', 10),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)]))],
  props=[('WATER_POLLUTION', 3)], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='coastal; +2 production, +10 percent trade-route yield, +10 percent sea-unit production, water pollution 3',
  pedia="A dredge yard is the base of a port's dredging fleet: the berths and workshops of the dredgers, the hopper "
        "barges that carry the spoil out to sea, and the survey boats that sound the channel and decide where to dig "
        "next. Steam made it possible, for a steam engine could turn a chain of iron buckets day and night, and from "
        "the early nineteenth century bucket dredgers worked in every great harbour. Ports came to depend on them, "
        "since silt returns as fast as it is taken away and ships grew larger every decade. The Bertha, a chain "
        "dredger built in 1844 to a design by Isambard Kingdom Brunel, was still at work in the twenty-first century. "
        "The soundings and charts of the dredging plan "
        "are still the first thing a harbour engineer reads.",
  strategy="Dredgers keep the channel deep for larger ships: more production and trade, faster shipbuilding.",
  icon='A black bucket dredger with a tall ladder of iron buckets moored beside a mud-laden hopper barge. Black iron, '
       'rust red and brown water.',
  splash=None)

# ------------------------------------------------------------------ Coastal Engineering (Atomic)
B(key='HZ_STORM_SURGE_BARRIER', kind='REG', name='Storm Surge Barrier', tech=CE, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('iHealth', 2), ('iHappiness', 1), ('YieldChanges', yields(0, 1))],
  props=[], flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='coastal; +2 health, +1 happy, +1 production',
  pedia="A storm surge barrier is a row of movable gates across an estuary or harbour mouth. In ordinary weather the "
        "gates stand open, so that ships, tides and fish pass freely; when a storm drives the sea up against the coast "
        "they close. The type was the engineers' answer to the North Sea flood of 1953. The Dutch Delta Works included "
        "the Eastern Scheldt barrier, finished in 1986, whose steel gates close only in severe storms; London's Thames "
        "Barrier, in service from 1982, turns its gates up from the river bed; and near Rotterdam the Maeslantkering, "
        "completed in 1997, floats two huge gates on steel arms across the waterway to the port. As the sea rises, such "
        "barriers are closed more and more often.",
  strategy="Gates that shut out the storm keep a coastal city healthier and calmer. The Afsluitdijk needs a Storm Surge "
           "Barrier in its city.",
  icon='A row of huge curved steel gates standing in an estuary between concrete piers, storm clouds behind. Steel '
       'grey, concrete white and storm blue.',
  splash=None)

B(key='HZ_AFSLUITDIJK', kind='WW', name='Afsluitdijk', tech=CE, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_STORM_SURGE_BARRIER']))],
  eff=[('iHealth', 3), ('iHappiness', 2), ('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(0, 0, 4))] +
      culture_doubling(1) + [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_STORM_SURGE_BARRIER', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('TOURISM', 4)], flav=[('GROWTH', 5), ('PRODUCTION', 3)], nuke=True,
  summary='coastal; +3 health, +2 happy, +4 production, +4 culture (doubles), every Storm Surge Barrier +1 happy, '
          'Great Engineer points, tourism 4; needs pop 10 and a Storm Surge Barrier',
  pedia="The Afsluitdijk is a dam about thirty-two kilometres long that closed off the Zuiderzee, a shallow arm of the "
        "North Sea in the heart of the Netherlands that had drowned its shores in storm after storm. It was the core of "
        "the plan of the engineer Cornelis Lely, adopted in the Zuiderzee Act of 1918 after a great flood in 1916, and "
        "its design rested on the tidal calculations of Hendrik Lorentz's state committee. Built of boulder clay, sand "
        "and stone from 1927, it was closed on 28 May 1932 and opened to traffic in 1933. Behind it the salt sea became "
        "the IJsselmeer, which turned into a freshwater lake, and new land was won from the old sea in the polders of "
        "the Wieringermeer, the Noordoostpolder and Flevoland. A monument by the architect Willem Dudok stands where the last gap was closed.",
  strategy="The dam that turned a sea into a lake makes its city healthy, productive and content, adds culture and "
           "Great Engineers, and steadies every Storm Surge Barrier you own. It needs a Storm Surge Barrier.",
  icon='A dead-straight dike with a road on top running to the horizon between grey sea and a calm lake, a small '
       'stone tower on it. Green, grey and two blues.',
  splash='The Zuiderzee, 28 May 1932: on a long new dike of clay and stone reaching across open water, crowds in '
         'caps and coats cheer as a crane drops the last load of boulder clay into the final gap and the sea on one '
         'side falls still. Wide grey-blue sky; green grass, dark clay and flags.')

# ------------------------------------------------------------------ Ocean Launch Platforms (Atomic in the final plan)
B(key='HZ_OFFSHORE_LAUNCH_PAD', kind='REG', name='Offshore Launch Pad', tech=OL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('CommerceChanges', commerce(2, 4)), ('UnitProductionModifiers', unit_prod(SPACE_UNITS, 15))],
  props=[], flav=[('SCIENCE', 4), ('PRODUCTION', 2)],
  summary='coastal; space units +15 percent production, +2 gold, +4 research',
  pedia="An offshore launch pad moves the dangerous part of a spaceport out to sea. A rocket fired from a platform or "
        "a barge several kilometres off the coast drops its spent stages, and any failure, into empty water instead of "
        "onto towns and farms, and the pad can be placed where the orbit demands, close to the equator or far from "
        "shipping lanes. The platform carries the launch mount, the fuel lines and a deluge of seawater to cool the "
        "exhaust, and its crew withdraws to a ship before the countdown ends. Italy's San Marco platform off Kenya "
        "proved the idea in the 1960s, and later launch platforms and booster landing barges followed it to sea.",
  strategy="A launch pad at sea lets a coastal city build satellites, rockets and space settlers faster, and adds "
           "research. The San Marco Platform needs an Offshore Launch Pad in its city.",
  icon='A square steel platform on four legs at sea with a launch tower on it, a ship waiting at a distance. Steel '
       'grey, safety orange and deep blue.',
  splash=None)

B(key='HZ_SAN_MARCO_PLATFORM', kind='WW', name='San Marco Platform', tech=OL, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_OFFSHORE_LAUNCH_PAD']))],
  # review r11-rev-t3: Ocean Launch Platforms is ATOMIC in the final plan (median 5.24, not Information 3.49): research
  # 20 -> 30 lifts the wonder from 0.88 to 1.07 x the era median at its final price (10,110)
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 30, 4)), ('UnitProductionModifiers', unit_prod(SPACE_UNITS, 40))],
  gp=('UNIT_SCIENTIST', 3), props=[('TOURISM', 3)], flav=[('SCIENCE', 6), ('PRODUCTION', 2)], nuke=True,
  summary='coastal; space units +40 percent production, +30 research, +4 culture, +2 happy, Great Scientist points, '
          'tourism 3; needs pop 10 and an Offshore Launch Pad',
  pedia="In the early 1960s Italy decided to build its own satellites and to launch them from the equator. Luigi "
        "Broglio, an aeronautical engineer of the University of Rome, obtained Scout rockets from NASA and a site from "
        "Kenya, and his team set former oil platforms in the shallow sea near Malindi: San Marco, from which the "
        "rockets were fired, and Santa Rita, from which the launches were controlled. On 26 April 1967 a Scout rocket "
        "carried the San Marco 2 satellite up from the sea, and on 12 December 1970, the anniversary of Kenya's independence, the "
        "platform launched the American satellite Uhuru, named with the Swahili word for freedom, which made the first "
        "survey of the whole sky in X-rays. The last satellite left the platform in March 1988.",
  strategy="Italy's equatorial launch platform makes its city a great builder of rockets and satellites and adds "
           "research and Great Scientists. It needs an Offshore Launch Pad.",
  icon='A low square platform on stilts in a turquoise bay with a slim rocket on its launcher, palm-lined coast '
       'behind. White, turquoise and green.',
  splash='The sea off Malindi, Kenya, 12 December 1970: a slim four-stage rocket rises on a white plume from a squat steel '
         'platform standing on legs in turquoise water, while on a second platform nearby engineers in short sleeves '
         'watch through binoculars and a palm-fringed coast lies behind. Bright equatorial sun; white, turquoise and '
         'orange.')

# ------------------------------------------------------------------ Lunar Landing Fields (Nanotech; space)
B(key='HZ_SINTERED_LANDING_PAD', kind='REG', name='Sintered Landing Pad', tech=LL, adv='ADVISOR_ECONOMY', cats=LUNAR,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(12)), ('iHealth', 1)],
  props=[], flav=[('GOLD', 3), ('PRODUCTION', 3)],
  summary='Moon cities: +4 production, +12 gold, +1 health',
  pedia="A landing pad on the Moon is a circle of regolith fused into a hard crust by heat from lasers, microwaves or "
        "concentrated sunlight, or paved with sintered tiles, and ringed by a low berm that catches the stones thrown by "
        "a landing engine. It keeps the dust and gravel of every arrival and departure from sandblasting the city's "
        "domes, solar arrays and instruments, as Apollo 12's exhaust once scoured the Surveyor 3 probe, and it lets "
        "heavy cargo landers set down beside the warehouses instead of kilometres away. Lights and radio beacons round "
        "the rim guide crews and robot pilots onto the pad.",
  strategy="A paved pad brings cargo landers to the city's door: production and gold for a Moon city, and less "
           "harmful dust.",
  icon='A round grey pad of fused regolith with a ring of small blue lights and a low berm on a cratered plain. Grey, '
       'black sky and blue lights.',
  splash=None)

B(key='HZ_LANDER_BERTH', kind='REG', name='Lander Berth', tech=LL, adv='ADVISOR_ECONOMY', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(14, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 1)]))],
  props=[], flav=[('GOLD', 4), ('PRODUCTION', 2)],
  summary='orbital cities: +3 production, +14 gold, +4 research, 1 Merchant slot',
  pedia="A lander berth is a docking port and hangar on an orbital habitat where reusable landers are refuelled, "
        "inspected and loaded between trips to the surface of a moon or a small world. A lander that never has to "
        "climb out of the Earth's deep gravity well can be light and simple, so recent plans for the Moon keep their "
        "landers in space and refill them from depots in orbit. A habitat with a berth becomes the harbour of the worlds below it: passengers change ships there, cargo is broken down into "
        "loads a lander can carry, and the pilots' office keeps the schedule of every descent.",
  strategy="Landers that turn around at the habitat make an orbital city a hub of surface trade: gold, research, "
           "production and a merchant.",
  icon='A squat four-legged lander nestled in an open hangar ring on the side of a space station, fuel lines '
       'attached. White, silver and amber lights on black.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours.
# 'drop' = child elements removed (all of that name); 'subs_drop' = SubCombatTypes removed; 'heal' = HealUnitCombatTypes
# replaced; 'ais' = UnitAIs replaced (and DefaultUnitAI set to the first); 'upgrades' [] = no UnitUpgrades element.
UNIT_SPEC = [
    dict(type='UNIT_HZ_REVENUE_CUTTER', name='Revenue Cutter', clone='UNIT_FRIGATE', tech=ED, and_techs=[],
         art='ART_DEF_UNIT_FRIGATE', upgrades=['UNIT_CG_CUTTER'], obsolete=None,
         set=dict(iCost=470, iCombat=16, iMoves=6),
         drop=[], subs_drop=[], heal=None, ais=None,
         neighbours='Frigate x64 (350 hammers, strength 18, 5 moves) -> Coast Guard Cutter x99 (1200, 43, 6)',
         pedia="Governments that lived on customs duties needed ships to catch smugglers. Britain's customs service kept "
               "fast cutter-rigged vessels along its coasts in the eighteenth century, and they fought running battles "
               "with the smugglers' luggers in the Channel. In the United States the first Congress, at the urging of "
               "Alexander Hamilton, the Secretary of the Treasury, authorised on 4 August 1790 the building of ten "
               "cutters to enforce the tariff, the beginning of the Revenue-Marine. Revenue cutters boarded ships at "
               "the harbour mouth to check their papers and cargo, chased pirates and slave ships, helped ships in "
               "distress, and in wartime sailed with the navy. In 1915 the Revenue Cutter Service was joined with the "
               "Life-Saving Service to form the United States Coast Guard.",
         help="A fast customs patrol ship for the harbour approaches: quicker but weaker than the frigate. It needs a "
              "Shipwright, iron wares and sulphur, and upgrades to the coast guard cutter.",
         brief='A small, fast single-masted cutter with a huge gaff sail and a long bowsprit, a red ensign and two small '
               'guns. White sail, black hull, red ensign.'),
    dict(type='UNIT_HZ_STEAM_TUG', name='Steam Tug', clone='UNIT_HOSPITAL_SHIP', tech=FP, and_techs=[],
         art='ART_DEF_UNIT_HOSPITAL_SHIP', upgrades=[], obsolete=None,
         set=dict(iCost=600, iCombat=8, iMoves=4, DefaultUnitAI='UNITAI_HEALER_SEA'),
         drop=['PrereqOrBuildings', 'PropertyManipulators', 'TrainCondition', 'DomainCargo', 'UnitUpgrades'],
         subs_drop=['UNITCOMBAT_HEALS_PEOPLE', 'UNITCOMBAT_HEALTH_CARE'],
         heal=[('UNITCOMBAT_HEALS_AS_NAVAL', 10, 3)], ais=['UNITAI_HEALER_SEA'],
         neighbours='no upgrade line (the live Hospital Ship x87, 830 hammers, heals ships and people; UR Destroyer '
                    'Tender x101 heals ships)',
         pedia="Towing was one of the first useful tasks found for the steamboat. In March 1803 the Charlotte Dundas, a small paddle steamer "
               "with an engine of William Symington's design, towed two barges of seventy tons each along the Forth "
               "and Clyde Canal for about nineteen miles in nine and a quarter hours against a strong head wind, but the canal's owners feared that her "
               "wash would wear away the banks and laid her up. On rivers and harbour approaches, though, sailing ships "
               "soon paid steam tugs to tow them in and out against wind and tide, and by the middle of the nineteenth "
               "century paddle tugs crowded every great port. Tugs berthed ships, broke ice and fought fires, and they "
               "went out in storms to take damaged and drifting ships in tow, a salvage trade that could make a "
               "tugmaster rich.",
         help="A harbour tug that tows damaged ships to safety: it repairs ships in its own and neighbouring tiles. It "
              "needs coal and iron or steel wares, carries no troops and does not upgrade.",
         brief='A stubby black paddle tug with a tall smoking funnel towing a dismasted sailing ship by a heavy rope. '
               'Black hull, red funnel band, grey sea.'),
]

# ---------------------------------------------------------------- re-home proposals (manual verdicts; see notes_RO.md 5)
REHOME = [
    # review r11-rev-t3, rehome_check_r11 on the final plan (d on the new grid):
    #   BUILDING_FREE_PORT Economics 71 -> Free Ports 95: SAFE-LATER but d = +24 for an ordinary building - refused
    #   BUILDING_HZ_SUEZ_CANAL: its target Steam Dredging was dropped; to Free Ports it is RISKY (strands
    #   BUILDING_HZ_LEGACY_CANALS) - refused
    ('BUILDING_HZ_DELTA_WORKS', 'building', 'TECH_HZ_CIVIL_DEFENSE', CE,
     'the Delta Works are the work of Coastal Engineering (pedia); rehome_check_r11 on the final plan: SAFE-LATER, '
     'nothing stranded; d = +5 (Civil Defense new 111 -> Coastal Engineering new 116), a World Wonder within the +9 '
     'limit (pack CU wonder: its staged line is changed in place)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'Thomas Steers', 'English dock engineer, c. 1672-1750; Liverpool Old Dock (1715)'),
    ('UNIT_GREAT_ENGINEER', 'William Jessop', 'English civil engineer, 1745-1814; the West India Docks (1802)'),
    ('UNIT_GREAT_ENGINEER', 'John Golborne', 'English engineer, c. 1724-1783; deepened the Clyde with jetties'),
    ('UNIT_GREAT_ENGINEER', 'William Symington', 'Scottish engineer, 1764-1831; the steam tug Charlotte Dundas (1803)'),
    ('UNIT_GREAT_ENGINEER', 'Cornelis Lely', 'Dutch engineer and minister, 1854-1929; the Zuiderzee Works'),
    ('UNIT_SCIENTIST', 'Hendrik Lorentz', 'Dutch physicist, 1853-1928; chaired the Zuiderzee tide committee 1918-1926'),
    ('UNIT_SCIENTIST', 'Luigi Broglio', 'Italian aerospace engineer, 1911-2001; the San Marco programme'),
    ('UNIT_MERCHANT', 'Robert Milligan', 'Scottish merchant, 1746-1809; promoter of the West India Docks'),
    ('UNIT_GREAT_STATESMAN', "Ferdinando I de' Medici", 'Grand Duke of Tuscany, 1549-1609; the Livornine (1591-1593)'),
    ('UNIT_GREAT_DETECTIVE', 'John Harriott', 'English magistrate, 1745-1817; co-founder of the Thames Marine Police (1798)'),
]

HINTS = [
    "The West India Docks, the capstone of the Harbor, need two Wet Docks and two Harbor Moles in your empire, "
    "and then make every one of them earn more gold.",
    "Almost every building of the Harbor needs a coastal city; the Sintered Landing Pad is built on the Moon and the "
    "Lander Berth in orbital cities.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:      # schema: immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (e['kind'] == 'WW' and is_space(e)) else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    if e.get('power'):
        L.append(('iPower', e['power']))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return list(ORDER)


def strategy_text(t):
    # THREAD_NOTES_R11 3: no "leads to <technology>" sentence (it goes stale when the plan moves)
    return TECHS[t][6] + '.'


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for u in UNIT_SPEC:
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


# ====================================================================================== EMIT: units (RC / UR pattern)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, wanted):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        path = os.path.join(MOD, rel)
        if not os.path.isfile(path):
            continue
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in wanted and tt[0].text.strip() not in out:
                    out[tt[0].text.strip()] = (e, rel)
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop_all(el, tag):
    for c in [c for c in el if ln(c) == tag]:
        el.remove(c)


def lst(outer, inner, items):
    return etree.fromstring('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def build_units():
    live_u = load_live('UnitInfo', set(u['clone'] for u in UNIT_SPEC))
    live_a = load_live('UnitArtInfo', set(u['art'] for u in UNIT_SPEC))
    units, arts, diffs = [], [], []
    for u in UNIT_SPEC:
        src, rel = live_u[u['clone']]
        el = strip_ns(copy.deepcopy(src))
        put(el, 'Type', u['type'])
        put(el, 'Description', 'TXT_KEY_%s' % u['type'])
        put(el, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % u['type'])
        put(el, 'Help', 'TXT_KEY_%s_HELP' % u['type'], after='Civilopedia')
        if child(el, 'Strategy') is not None:
            el.remove(child(el, 'Strategy'))
        put(el, 'PrereqTech', u['tech'])
        if u['and_techs']:
            put(el, 'TechTypes', lst('TechTypes', 'PrereqTech', u['and_techs']), after='PrereqTech')
        if u['obsolete']:
            put(el, 'ObsoleteTech', u['obsolete'], after='PrereqTech')
        for tag in u['drop']:
            drop_all(el, tag)
        if u['upgrades']:
            put(el, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', u['upgrades']))
        if u['subs_drop']:
            sc = child(el, 'SubCombatTypes')
            for c in [c for c in sc if ln(c) and (c.text or '').strip() in u['subs_drop']]:
                sc.remove(c)
        if u['heal']:
            put(el, 'HealUnitCombatTypes', etree.fromstring('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
                '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal>'
                '</HealUnitCombatType>' % p for p in u['heal'])))
        if u['ais']:
            put(el, 'UnitAIs', etree.fromstring('<UnitAIs>%s</UnitAIs>' % ''.join(
                '<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a for a in u['ais'])))
        for k, v in u['set'].items():
            if v is not None:
                put(el, k, v)
        if child(el, 'Capture') is not None and (child(el, 'Capture').text or '').strip() == u['clone']:
            put(el, 'Capture', u['type'])
        mg = child(el, 'UnitMeshGroups')
        g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
        put(g0, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
        for g in [c for c in mg if ln(c) == 'UnitMeshGroup'][1:]:
            if child(g, 'EarlyArtDefineTag') is not None:
                put(g, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
            for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
                if child(g, tg) is not None:
                    g.remove(child(g, tg))
        for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
            if child(g0, tg) is not None:
                g0.remove(child(g0, tg))
        units.append((u, el, rel))
        a, arel = live_a[u['art']]
        a = strip_ns(copy.deepcopy(a))
        put(a, 'Type', 'ART_DEF_' + u['type'])
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % u['type'][len('UNIT_'):].lower())
        arts.append((u, a))
        diffs.append(unit_diff(strip_ns(copy.deepcopy(src)), el))
    return units, arts, diffs


def flat(el, prefix=''):
    out = {}
    for c in el:
        if not ln(c):
            continue
        k = prefix + ln(c)
        kids_ = [x for x in c if ln(x)]
        if kids_:
            out[k] = ' '.join(sorted(etree.tostring(x, encoding='unicode').replace('\n', '').replace('\t', '')
                                     for x in kids_))
        else:
            out[k] = (c.text or '').strip()
    return out


def unit_diff(a, b):
    fa, fb = flat(a), flat(b)
    lines = []
    for k in sorted(set(fa) | set(fb)):
        if fa.get(k) != fb.get(k):
            va, vb = fa.get(k, '-'), fb.get(k, '-')
            lines.append('  %-22s %s  ->  %s' % (k, va[:90], vb[:90]))
    return lines


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in TECHS if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    dropped = [t for t in TECHS if PLAN_ROWS and t not in PLAN_ROWS]
    if dropped:
        print('NOTE: the round-11 plan holds RO rows but not yet these (placing in progress, or dropped - then move '
              'their content): %s' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RO (round 11 "Grandeur", thread "the Harbor"): ports and coastal works - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_ro.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RO, 'Modules', 'Horizons', 'Horizons_RO_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RO: two harbour craft. Every unit is a copy of a live unit of the '
           'same role with a short list of edits (staging/RO/notes_RO.md) and reuses a live model; generated by '
           '_work/gen_ro.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RO, 'Modules', 'Horizons', 'Horizons_RO_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RO: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RO, 'Modules', 'Horizons', 'Horizons_RO_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    dl = []
    for u, d in zip(UNIT_SPEC, diffs):
        dl.append('%s (clone %s):' % (u['type'], u['clone']))
        dl += d
    write(os.path.join(HERE, 'diff_RO.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RO, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RO_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RO, 'techs_RO.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for u in UNIT_SPEC:
        art.append('\t'.join((u['type'][len('UNIT_'):].lower(), 'icon', u['name'] + ' (unit)',
                              u['brief'] + ' Unit button; one figure or vehicle, readable at 64 px; no text.')))
    write(os.path.join(RO, 'art_RO.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RO, 'rehome_RO.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RO, 'gp_names_RO.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RO, 'hints_RO.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), 'MAPCATEGORY_EARTH', u['neighbours'])))
    write(os.path.join(HERE, 'items_RO.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-36s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        med = sorted(UNIT_MEDIAN.get(cc, [0]))
        print('  UNIT %-28s %-36s %6d  cc%d (column median unit cost %s)' % (u['type'], u['tech'], u['set']['iCost'], cc,
                                                                            med[len(med) // 2]))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
