# -*- coding: ascii -*-
"""Generator for Horizons batch PG (round 11 "Grandeur"): World and National Wonders of the Americas and Oceania
(ROUND11_GUIDE 5): 20 World Wonders + 4 National Wonders, Classical to Information era.

    python gen_pg.py

ONE table (B = items, T = texts, A = art) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_PG_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_PG_CIV4GameText.xml
  art_PG.tsv                      (icon + splash per wonder)
  _work\\table_pg.md               (the table of what was made, for notes_PG.md)
Edit here and re-run; never hand-edit the generated files. notes_PG.md is written by hand.

Prices (ROUND11_GUIDE 4.2): read at EVERY run. A technology's cost_col comes from content\\r7\\cost_columns.tsv (live
core and round-7 techs), else from its own row of content\\r11\\TECH_PLAN_R11.tsv (round-8 rows, and round-11 rows
once the weave exists). A round-11 draft technology that the plan lacks yet is NOT used: the item falls back to its
live technology (`fallback`) and the generator prints `FALLBACK: <item> <draft tech> -> <live tech>`. Price = house
rule at cost_col (content\\r8\\cost_levels_r8.tsv: rule_WW for World Wonders, rule_NW for National Wonders).
"""
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
R11 = os.path.join(HZ, 'content', 'r11')
COST_COLUMNS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
COST_LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
LIVE = os.path.join(R11, 'research', 'save_techs.tsv')     # live grid: Type iGridX era enabled
CUTOFF = 24


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def _num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def load_techs():
    """Type -> {x, era, enabled, cost_col, src}"""
    out = {}
    for r in read_tsv(LIVE):
        out[r['Type']] = {'x': int(r['iGridX']), 'era': r['era'], 'enabled': r['enabled'] == '1',
                          'cost_col': None, 'src': 'live'}
    for r in read_tsv(COST_COLUMNS):
        t = r.get('type')
        if t in out and _num(r.get('cost_col')) is not None:
            out[t]['cost_col'] = int(_num(r['cost_col']))
    plan11 = {}
    for r in read_tsv(PLAN):
        t = r.get('type', '')
        cc = _num(r.get('cost_col'))
        if r.get('round') == '11':
            plan11[t] = r
            out[t] = {'x': int(_num(r.get('x_new')) or 0), 'era': 'C2C_ERA_' + r.get('era', '').upper(),
                      'enabled': True, 'cost_col': int(cc) if cc is not None else None, 'src': 'plan'}
        elif t in out and out[t]['cost_col'] is None and cc is not None:
            out[t]['cost_col'] = int(cc)
    return out, plan11


TECHS, PLAN11 = load_techs()


def load_cost_levels():
    out = {}
    for r in read_tsv(COST_LEVELS):
        if _num(r.get('cost_col')) is None or _num(r.get('rule_WW')) is None:
            continue
        cc = int(_num(r['cost_col']))
        if cc not in out:
            out[cc] = {'REG': int(r['rule_REG']), 'NW': int(r['rule_NW']), 'WW': int(r['rule_WW'])}
    return out


COSTS = load_cost_levels()

EARTH = ['MAPCATEGORY_EARTH']
COAST = dict(water=True)
HILL = ['TERRAIN_HILL']
PEAK = ['TERRAIN_PEAK']
DESERT = ['TERRAIN_DESERT']

# Each entry: key (Type without BUILDING_), name, cls ('WW' | 'NW'), tech (+ fallback for a draft tech), adv, sound,
# flav, then effects:
#   commerce (gold, research, culture, espionage)   yields (food, production, commerce)
#   cmod / ymod: percent modifiers                   ints: plain integer tags (schema order is kept by INT_ORDER)
#   specs: specialist slots                          gp: (great-people unit, points)
#   props: PropertySource per turn                   gates: terrain (PrereqOrTerrain), feature (PrereqOrFeature),
#   water (coastal: bWater + iMinAreaSize 10), river (bRiver), bonus (Bonus), power (bPower: the wonder powers its city)
B = [
    # ------------------------------------------------------------------ Classical
    dict(key='HZ_MONTE_ALBAN', name='Monte Alban', cls='WW', tech='TECH_CITY_PLANNING',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_PYRAMID', terrain=HILL,
         flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GOLD', 3)],
         commerce=(0, 0, 8, 0), ints=[('iMaintenanceModifier', -15), ('iHappiness', 2)],
         gp=('UNIT_GREAT_STATESMAN', 2), props=[('PROPERTY_TOURISM', 5)],
         effect='culture 8, +2 happy, -15 percent maintenance, Great Statesman 2, tourism; hills near'),
    dict(key='HZ_NEWARK_EARTHWORKS', name='Newark Earthworks', cls='WW', tech='TECH_CALENDAR',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_STONEHENGE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 5)],
         commerce=(0, 6, 4, 0), ints=[('iHappiness', 1)], gp=('UNIT_SCIENTIST', 2),
         effect='research 6, culture 4, +1 happy, Great Scientist 2'),
    dict(key='HZ_PUQUIOS_OF_NASCA', name='Puquios of Nasca', cls='WW', tech='TECH_HZ_QANATS',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', terrain=DESERT,
         flav=[('FLAVOR_GROWTH', 9)],
         yields=(5, 0, 0), commerce=(2, 0, 0, 0), ints=[('iHealth', 3), ('iHappiness', 1)],
         effect='food 5, +3 health, +1 happy, gold 2; desert near'),
    # ------------------------------------------------------------------ Medieval
    dict(key='HZ_NAN_MADOL', name='Nan Madol', cls='WW', tech='TECH_ENGINEERING',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_PYRAMID', water=True,
         flav=[('FLAVOR_PRODUCTION', 6), ('FLAVOR_CULTURE', 6)],
         yields=(0, 5, 0), commerce=(0, 0, 6, 0), ints=[('iDefense', 25)], gp=('UNIT_GREAT_ENGINEER', 2),
         effect='production 5, culture 6, +25 percent defence, Great Engineer 2; coastal'),
    dict(key='HZ_PUEBLO_BONITO', name='Great House of Pueblo Bonito', cls='WW', tech='TECH_ARCHITECTURE',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_ANDEAN',
         flav=[('FLAVOR_GOLD', 7), ('FLAVOR_CULTURE', 6)],
         commerce=(3, 0, 6, 0), ints=[('iHappiness', 1), ('iTradeRoutes', 2)], props=[('PROPERTY_TOURISM', 10)],
         effect='+2 trade routes, culture 6, gold 3, +1 happy, tourism'),
    dict(key='HZ_CHAN_CHAN', name='Palaces of Chan Chan', cls='WW', tech='TECH_GUILDS',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_ANDEAN',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 5)],
         ymod=(0, 10, 0), commerce=(6, 0, 4, 0), specs=[('SPECIALIST_ARTIST', 2)], gp=('UNIT_ARTIST', 2),
         effect='gold 6, culture 4, +10 percent production, 2 Artist slots, Great Artist 2'),
    # ------------------------------------------------------------------ Renaissance
    dict(key='HZ_GUARANI_MISSIONS', name='Jesuit Missions of the Guarani', cls='WW', tech='TECH_HZ_REFORMATION',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_CULTURE', 6)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2)], specs=[('SPECIALIST_PRIEST', 1)], gp=('UNIT_PROPHET', 2),
         effect='culture 8, +2 happy, 1 Priest slot, Great Prophet 2'),
    dict(key='HZ_ERIE_CANAL', name='Erie Canal', cls='WW', tech='TECH_HZ_CANAL_LOCKS',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_AQUEDUCT', river=True,
         flav=[('FLAVOR_GOLD', 9), ('FLAVOR_PRODUCTION', 3)],
         commerce=(6, 0, 0, 0), ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25)], gp=('UNIT_MERCHANT', 2),
         effect='+2 trade routes, +25 percent trade route yield, gold 6, Great Merchant 2; river'),
    dict(key='HZ_CITADELLE_LAFERRIERE', name='Citadelle Laferriere', cls='WW', tech='TECH_NATIONALISM',
         adv='ADVISOR_MILITARY', sound='AS2D_BUILD_WALLS', terrain=HILL + PEAK,
         flav=[('FLAVOR_MILITARY', 8), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 0, 6, 0), ints=[('iExperience', 4), ('iHappiness', 1), ('iDefense', 50)],
         gp=('UNIT_GREAT_GENERAL', 2),
         effect='+50 percent defence, units trained here +4 experience, culture 6, +1 happy, Great General 2; hills or peaks near'),
    # ------------------------------------------------------------------ Industrial
    dict(key='HZ_CENTRAL_ANDEAN_RAILWAY', name='Central Andean Railway', cls='WW', tech='TECH_RAILROAD',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', terrain=PEAK,
         flav=[('FLAVOR_PRODUCTION', 9), ('FLAVOR_GOLD', 4)],
         yields=(0, 6, 0), ymod=(0, 15, 0), ints=[('iTradeRoutes', 1)], gp=('UNIT_GREAT_ENGINEER', 2),
         effect='production 6 +15 percent, +1 trade route, Great Engineer 2; peaks near'),
    dict(key='HZ_GOLDFIELDS_PIPELINE', name='Goldfields Water Supply Scheme', cls='WW', tech='TECH_MODERN_SANITATION',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT',
         flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_GOLD', 4)],
         yields=(4, 0, 0), commerce=(8, 0, 0, 0), ints=[('iHealth', 4), ('iHappiness', 1)],
         effect='+4 health, food 4, gold 8, +1 happy'),
    dict(key='HZ_LAS_LAJAS_SANCTUARY', name='Las Lajas Sanctuary', cls='WW', tech='TECH_CIVIL_ENGINEERING',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 10), ('FLAVOR_CULTURE', 5)],
         commerce=(0, 0, 10, 0), ints=[('iHappiness', 3)], gp=('UNIT_PROPHET', 2), props=[('PROPERTY_TOURISM', 20)],
         effect='+3 happy, culture 10, Great Prophet 2, pilgrims (tourism)'),
    # ------------------------------------------------------------------ Atomic
    dict(key='HZ_BRASILIA_CATHEDRAL', name='Cathedral of Brasilia', cls='WW', tech='TECH_MODERN_ART',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 10), ('FLAVOR_CULTURE', 7)],
         commerce=(0, 0, 15, 0), ints=[('iHappiness', 3)], gp=('UNIT_PROPHET', 2), props=[('PROPERTY_TOURISM', 20)],
         effect='+3 happy, culture 15, Great Prophet 2, tourism'),
    dict(key='HZ_SNOWY_MOUNTAINS_SCHEME', name='Snowy Mountains Scheme', cls='WW', tech='TECH_GLOBALIZATION',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_FACTORY', river=True, power=True,
         flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_GROWTH', 7)],
         yields=(8, 0, 0), ymod=(0, 15, 0), ints=[('iHealth', 2)], specs=[('SPECIALIST_ENGINEER', 2)],
         gp=('UNIT_GREAT_ENGINEER', 2),
         effect='power, food 8, +15 percent production, +2 health, 2 Engineer slots, Great Engineer 2; river'),
    dict(key='HZ_VOSTOK_STATION', name='Vostok Station', cls='WW', tech='TECH_LONG_RANGE_FORECASTING',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY', feature=['FEATURE_ICE'],
         flav=[('FLAVOR_SCIENCE', 10)],
         commerce=(0, 25, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
         props=[('PROPERTY_EDUCATION', 20)],
         effect='research 25 +10 percent, 2 Scientist slots, Great Scientist 3, education; ice near'),
    # ------------------------------------------------------------------ Information
    dict(key='HZ_ROTHKO_CHAPEL', name='Rothko Chapel', cls='WW', tech='TECH_INFORMATION_LIFESTYLE',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_THEATRE',
         flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_CULTURE', 8)],
         commerce=(0, 0, 15, 0), ints=[('iHappiness', 3)], gp=('UNIT_ARTIST', 2), props=[('PROPERTY_CRIME', -20)],
         effect='+3 happy, culture 15, less crime, Great Artist 2'),
    dict(key='HZ_POTATO_PARK', name='Potato Park', cls='WW', tech='TECH_HZ_CONSERVATION_BIOLOGY',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_GRANARY', bonus='BONUS_POTATOES',
         flav=[('FLAVOR_GROWTH', 10)],
         yields=(14, 0, 0), ints=[('iFoodKept', 10), ('iHealth', 3), ('iHappiness', 2)],
         effect='food 14, keeps 10 percent food on growth, +3 health, +2 happy; needs Potatoes'),
    dict(key='HZ_ITAIPU_DAM', name='Itaipu Dam', cls='WW', tech='TECH_RENEWABLE_ENERGY',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', river=True, power=True,
         flav=[('FLAVOR_PRODUCTION', 10)],
         yields=(0, 10, 0), ymod=(0, 20, 0), props=[('PROPERTY_AIR_POLLUTION', -20)],
         effect='power, production 10 +20 percent, cleaner air; river'),
    dict(key='HZ_ALMA_OBSERVATORY', name='Atacama Large Millimeter Array', cls='WW', tech='TECH_EXOPLANET_DISCOVERY',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY', terrain=DESERT,
         flav=[('FLAVOR_SCIENCE', 10)],
         commerce=(0, 25, 0, 0), cmod=(0, 10, 0, 0), gp=('UNIT_SCIENTIST', 3),
         effect='research 25 +10 percent, Great Scientist 3; desert near'),
    dict(key='HZ_GUIANA_SPACE_CENTRE', name='Guiana Space Centre', cls='WW', tech='TECH_COMMERCIAL_SPACEFLIGHT',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_SPACEWAY', water=True,
         flav=[('FLAVOR_PRODUCTION', 7), ('FLAVOR_SCIENCE', 7)],
         ymod=(0, 15, 0), commerce=(14, 15, 0, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         effect='+15 percent production, research 15, gold 14, Great Engineer 2; coastal'),
    # ------------------------------------------------------------------ National Wonders
    dict(key='HZ_HAUDENOSAUNEE_GRAND_COUNCIL', name='Great Law of Peace', cls='NW',
         tech='TECH_HZ_THING_ASSEMBLIES', fallback='TECH_PARLIAMENTS',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE',
         flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_GROWTH', 4)],
         commerce=(0, 0, 4, 0), ints=[('iWarWearinessModifier', -25), ('iHappiness', 2)],
         gp=('UNIT_GREAT_STATESMAN', 2),
         effect='+2 happy, -25 percent war weariness, culture 4, Great Statesman 2'),
    dict(key='HZ_PUUHONUA_O_HONAUNAU', name="Pu'uhonua o Honaunau", cls='NW', tech='TECH_JURISPRUDENCE',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_TOTEM', water=True,
         flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 0, 3, 0), ints=[('iHealth', 2), ('iHappiness', 1)], props=[('PROPERTY_CRIME', -15)],
         effect='less crime, +2 health, +1 happy, culture 3; coastal'),
    dict(key='HZ_BOTANICAL_EXPEDITION', name='Royal Botanical Expedition', cls='NW', tech='TECH_BOTANY',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY',
         flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_GROWTH', 3)],
         commerce=(0, 6, 2, 0), ints=[('iHealth', 1)], gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_EDUCATION', 10)],
         effect='research 6, culture 2, +1 health, Great Scientist 2, education'),
    dict(key='HZ_AERIAL_MEDICAL_SERVICE', name='Aerial Medical Service', cls='NW', tech='TECH_AVIATION',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 8)],
         ints=[('iHealth', 2), ('iGlobalHealth', 1)], specs=[('SPECIALIST_DOCTOR', 2)], gp=('UNIT_DOCTOR', 2),
         effect='+1 health in every city, +2 health here, 2 Doctor slots, Great Doctor 2'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy); sources in notes_PG.md 4
T = {}
T['HZ_MONTE_ALBAN'] = (
    "About 500 BC the Zapotec people of the Valley of Oaxaca, in southern Mexico, began to level the top of a ridge "
    "that rises some 400 metres above the valley floor, where the three arms of the valley meet. On the flattened "
    "summit they raised a city of plazas, temples, palaces and a ball court, the first capital of the valley. Among "
    "its oldest monuments are some three hundred carved slabs known as the Danzantes, figures once taken for dancers "
    "and now usually read as captives or slain enemies. Building J, shaped like an arrowhead, stands askew to the "
    "rest of the great plaza, perhaps to watch the sky. Monte Alban ruled the valley for more than a thousand years, "
    "until its decline in the centuries after AD 700. Later the Mixtecs reused its tombs: in Tomb 7 the archaeologist "
    "Alfonso Caso found a treasure of gold and carved bone in 1932. It became a World Heritage Site in 1987.",
    "A mountaintop capital: culture, happiness, cheaper administration and Great Statesman points. It must be built "
    "in a city with hills nearby.")
T['HZ_NEWARK_EARTHWORKS'] = (
    "Between about 100 BC and AD 500 the people whom archaeologists call the Hopewell culture raised ceremonial "
    "earthworks across the Ohio valley, and the greatest of them stood at what is now Newark, Ohio: walls of earth "
    "spread over several square kilometres, with avenues, mounds, a Great Circle and an Octagon joined by a short "
    "passage to a perfect circle. In 1982 the scholars Ray Hively and Robert Horn showed that the walls and gateways "
    "of the Octagon point to the risings and settings of the Moon over its cycle of 18.6 years, an alignment that "
    "its builders could only have fixed by watching the sky across generations. From 1910 the Octagon was leased to "
    "a golf club. On 19 September 2023 the Newark works and seven other Hopewell sites were inscribed together as "
    "the Hopewell Ceremonial Earthworks, the first World Heritage Site in Ohio.",
    "An observatory built of earth: research, culture, happiness and Great Scientist points. A good early start for "
    "a city of learning.")
T['HZ_PUQUIOS_OF_NASCA'] = (
    "The Nasca valleys on the south coast of Peru lie in one of the driest deserts on Earth; their rivers run above "
    "ground for only a few weeks of the year. Their farmers found the water underneath. The puquios are channels "
    "lined with stones and roofed with slabs and timber that tap the water beneath the riverbeds and lead it out to "
    "reservoirs and fields. Along them open spiral wells, the ojos or eyes, through which people climb down to clean "
    "the channels, and which, a recent study suggests, let the wind help push the water along. Many archaeologists "
    "date the first puquios to the Nasca period, around AD 500, though their age is still argued over, because "
    "stone cannot be dated directly. Dozens of them still work: at Cantalloc and elsewhere near the town of Nasca, "
    "farmers keep them clean and water their fields from them today.",
    "Water under the desert: food, health and a little happiness and gold. It must be built in a city with desert "
    "nearby.")
T['HZ_NAN_MADOL'] = (
    "Off the south-east coast of Pohnpei, in the Caroline Islands of Micronesia, lie the ruins of Nan Madol: nearly "
    "a hundred artificial islets raised on the coral reef and divided by tidal canals, which gave the place its "
    "name, the spaces between. Their walls are built of long columns of basalt from the island's volcanic rock, laid "
    "crosswise in alternating courses like the walls of a log cabin and rising in places more than seven metres. "
    "Megalithic building began around AD 1180 to 1200, and Nan Madol became the seat of the Saudeleur dynasty, which "
    "ruled all of Pohnpei. The islets of Madol Powe held the tombs of the rulers, the greatest walled enclosure being "
    "Nandauwas; those of Madol Pah held the houses of chiefs and priests. Pohnpeian tradition tells that the hero "
    "Isokelekel overthrew the last Saudeleur around 1628. Nan Madol became a World Heritage Site in 2016.",
    "A royal city of stone on the reef: production, culture, stronger defences and Great Engineer points. It must be "
    "built in a coastal city.")
T['HZ_PUEBLO_BONITO'] = (
    "In Chaco Canyon, in the high desert of north-western New Mexico, the Ancestral Pueblo people began in the later "
    "800s to build great houses of shaped sandstone, and the greatest of them was Pueblo Bonito. Enlarged in stages "
    "over some three centuries, it grew into a D-shaped building of four and five storeys around two plazas, with "
    "more than 600 rooms and some 40 kivas, the round ceremonial chambers. Roads up to nine metres wide ran straight "
    "across the mesas from Chaco to great houses all over the region. Turquoise was worked here; scarlet macaws were "
    "brought from Mexico, and traces of cacao have been found in tall cylinder jars, carried at least 1,900 "
    "kilometres. Pueblo and Navajo peoples today hold Chaco as a sacred ancestral place. Chaco Culture became a "
    "World Heritage Site in 1987.",
    "A great house on a web of roads: extra trade routes, culture, gold, happiness and visitors. Build it early in a "
    "city at the centre of your road network.")
T['HZ_CHAN_CHAN'] = (
    "Chan Chan, at the mouth of the Moche valley beside the modern city of Trujillo on the north coast of Peru, was "
    "the capital of the Chimu kingdom and the largest city of earthen architecture in the Americas before Columbus. "
    "Its heart is a group of great walled compounds, the ciudadelas, each believed to have been the palace, "
    "storehouse and at last the tomb of a ruler, their adobe walls covered with friezes of fish, seabirds, waves and "
    "nets. Around them lived tens of thousands of people, many of them craftsmen: weavers, potters and above all "
    "metalworkers, whose work in gold and silver was famed across the Andes. The city flourished from the ninth "
    "century until the Inca conquered the Chimu around 1470 and took their smiths away to Cusco. Chan Chan became a "
    "World Heritage Site in 1986.",
    "A city of craftsmen: gold, culture, a production bonus, Artist slots and Great Artist points. Build it in a "
    "productive city that can use the extra hands.")
T['HZ_GUARANI_MISSIONS'] = (
    "From 1609 the Jesuits founded mission towns, called reductions, among the Guarani peoples of the upper Parana "
    "and Uruguay rivers, in lands now shared by Paraguay, Argentina and Brazil. At their height thirty towns held "
    "more than 140,000 people. Each was laid out around a great square with a church of stone, workshops, schools and "
    "houses, and in them Guarani carvers, painters, builders and musicians made a baroque art of their own, sung and "
    "written in their own language. The missions armed themselves against slave raiders from Sao Paulo, and in 1641 "
    "a Guarani force defeated a great raid at Mborore on the Uruguay river. In 1767 the Spanish crown expelled the "
    "Jesuits from its lands, and most of the towns fell into ruin. Their remains, among them San Ignacio Mini, "
    "Trinidad, Jesus and Sao Miguel das Missoes, are World Heritage Sites, and Guarani is still spoken by most "
    "people in Paraguay.",
    "Mission towns of faith and music: culture, happiness, a Priest slot and Great Prophet points. A strong choice "
    "for a city that spreads its religion.")
T['HZ_ERIE_CANAL'] = (
    "On 4 July 1817 ground was broken at Rome, New York, for a canal that many called a folly: 363 miles of channel, "
    "40 feet wide and four feet deep, from the Hudson River at Albany to Lake Erie at Buffalo, climbing and "
    "descending through 83 locks. Governor DeWitt Clinton pushed it through against those who mocked it as Clinton's "
    "Ditch. Farmers and immigrant labourers dug it largely by hand, and it cost about seven million dollars. It "
    "opened on 26 October 1825, and at the end of the first voyage Clinton poured a keg of Lake Erie water into the "
    "Atlantic, the Wedding of the Waters. Freight from Buffalo to New York, which had cost about 100 dollars a ton by "
    "road, now went for about ten. The canal made New York the busiest port of the United States and opened the "
    "lands around the Great Lakes to settlement and trade.",
    "The canal that opened a continent: extra trade routes, richer routes, gold and Great Merchant points. It must "
    "be built in a city on a river.")
T['HZ_CITADELLE_LAFERRIERE'] = (
    "Haiti won its independence from France in 1804, after the only slave revolt in history that founded a state. "
    "Fearing that the French would return, Henri Christophe, one of the generals of the revolution and from 1811 "
    "King Henry I of the northern kingdom, built a fortress near Milot on the mountain called Bonnet a l'Eveque, "
    "some 900 metres high. Raised between 1805 and 1820 by tens of thousands of workers, many of them formerly "
    "enslaved, the Citadelle has walls of immense thickness, batteries of cannon on every side, and stores and "
    "cisterns for a long siege; tens of thousands of iron cannonballs are still stacked in its courts. The French "
    "never came back, and the fortress was never attacked. With the ruined palace of Sans-Souci below it and the "
    "buildings of Ramiers, it forms the National History Park, a World Heritage Site since 1982 and the proudest "
    "symbol of Haitian freedom.",
    "A mountain fortress of independence: much stronger defences, experienced units, culture, happiness and Great "
    "General points. It must be built in a city with hills or peaks nearby.")
T['HZ_CENTRAL_ANDEAN_RAILWAY'] = (
    "Around 1870 the American contractor Henry Meiggs began for the government of Peru a railway from the port of Callao "
    "and Lima up into the Andes, to the mines and valleys of the central highlands; its chief engineer was the Polish "
    "exile Ernest Malinowski. The line climbs from the coast to more than 4,700 metres by zigzags on which the trains "
    "reverse up the slope, through dozens of tunnels and over bridges across the gorges. Many of its "
    "workers, among them men from Chile and China, died of accidents and of a fever that struck them in the first "
    "years and is still called Oroya fever after the line. Work stopped in the financial crisis of the 1870s and Meiggs died in 1877, but the railway "
    "reached the Galera tunnel, under the pass at about 4,780 metres, in 1890 and La Oroya in 1893. For more than a "
    "century it was the highest railway in the world.",
    "A railway over the Andes: production, a production bonus, a trade route and Great Engineer points. It must be "
    "built in a city with peaks nearby.")
T['HZ_GOLDFIELDS_PIPELINE'] = (
    "Gold was found at Coolgardie in 1892 and at Kalgoorlie in 1893, in the dry heart of Western Australia, and tens "
    "of thousands of prospectors rushed into a land with almost no fresh water; condensed salt water sold at high "
    "prices, and typhoid killed many. In the mid-1890s the colony's engineer-in-chief, Charles Yelverton O'Connor, "
    "proposed to dam the Helena River in the hills east of Perth and to pump its water some 560 kilometres inland, "
    "uphill, through a steel pipe 760 millimetres across, driven by eight steam pumping stations. Critics in "
    "parliament and the press called it folly. O'Connor took his own life in March 1902, less than a year before the "
    "work was done; the water reached Kalgoorlie and the scheme was opened on 24 January 1903. It was the longest "
    "freshwater pipeline in the world when it was built, and it still serves the goldfields and the farming towns "
    "along its route.",
    "Water for a desert city: health, food, gold and happiness. Build it where health is short and the land is dry.")
T['HZ_LAS_LAJAS_SANCTUARY'] = (
    "Deep in the canyon of the Guaitara River near Ipiales, in the south of Colombia close to the border with "
    "Ecuador, a church rises from the gorge on the arch of a bridge. By tradition, in 1754 Maria Mueses de Quinones, "
    "an indigenous woman, sheltered from a storm in the canyon with her deaf and mute daughter Rosa, and the girl "
    "cried out that a lady was calling her; on the rock face they found an image of the Virgin of the Rosary. "
    "Pilgrims came to the rock for generations and built chapels over it, and in 1802 the first bridge across the "
    "gorge. The present sanctuary, in the Gothic Revival style, was begun on 1 January 1916 and took more than thirty "
    "years to build, set against the cliff itself, so that the painted rock forms the back of its high altar. It was made a minor "
    "basilica in 1954, and pilgrims still come from Colombia and Ecuador alike.",
    "A church on a bridge and a goal of pilgrims: happiness, culture, visitors and Great Prophet points. Fine for "
    "any city, best in one that already draws tourists.")
T['HZ_BRASILIA_CATHEDRAL'] = (
    "Brasilia, the capital that Brazil built on its high central plateau and inaugurated in 1960, needed a "
    "cathedral, and the architect Oscar Niemeyer gave it one unlike any before. Sixteen curved concrete columns rise "
    "from a circle, lean inward, touch and open again, like hands raised to the sky or a crown of thorns; between "
    "them glass fills the whole wall, so that the nave is bathed in light. Visitors enter down a dark passage beneath "
    "the plaza and come up into that brightness. The cornerstone was laid on 12 September 1958, and the Metropolitan "
    "Cathedral of Our Lady of Aparecida was dedicated on 31 May 1970. Four bronze evangelists stand at its entrance "
    "and angels hang on cables above the nave; in 1990 the artist Marianne Peretti filled the glass with great "
    "sweeps of blue, green, white and brown.",
    "A cathedral of light: happiness, much culture, visitors and Great Prophet points. Best in a large city that "
    "already makes culture.")
T['HZ_SNOWY_MOUNTAINS_SCHEME'] = (
    "On 17 October 1949, at Adaminaby in the Snowy Mountains of New South Wales, the Governor-General William McKell "
    "fired the first blast of the largest engineering work ever undertaken in Australia. Over the next twenty-five "
    "years the Snowy Mountains Hydro-electric Authority, led by the engineer William Hudson, built sixteen major "
    "dams, power stations, some of them deep inside the mountains, and some 225 kilometres of tunnels, pipelines and "
    "aqueducts. They turned snow-fed rivers that had run east to the sea back through the Great Dividing Range into "
    "the Murray and the Murrumbidgee, to light the cities and water the farms of the inland. More than 100,000 men "
    "and women from more than 30 countries worked on it, many of them refugees and migrants from a Europe just out "
    "of the war, and 121 died. Completed in 1974, the Scheme is remembered as a birthplace of the many-peopled "
    "Australia of today.",
    "Power and water from the mountains: the city gets power, food, a production bonus, health, Engineer slots and "
    "Great Engineer points. It must be built in a city on a river.")
T['HZ_VOSTOK_STATION'] = (
    "On 16 December 1957, during the International Geophysical Year, a Soviet expedition set up Vostok Station high "
    "on the East Antarctic ice sheet, near the south geomagnetic pole and some 3,500 metres above the sea. It is one "
    "of the coldest places on Earth: in July 1983 its thermometers read minus 89.2 degrees Celsius, the lowest air "
    "temperature ever measured at the ground. Beneath it lie almost four kilometres of ice, laid down snowfall by "
    "snowfall, with bubbles of ancient air sealed in every layer. Soviet, Russian, French and American scientists "
    "drilled down through it, and by 1998 their core reached more than 3,600 metres. Published in 1999, it gave a "
    "record of temperature and carbon dioxide over some 420,000 years, through four ice ages, rising and falling "
    "together. In February 2012 the drill broke into Lake Vostok, liquid water sealed beneath the ice for millions "
    "of years.",
    "The ice remembers the climate: much research, a research bonus, Scientist slots, education and Great Scientist "
    "points. It must be built in a city with ice nearby.")
T['HZ_ROTHKO_CHAPEL'] = (
    "In 1964 the collectors John and Dominique de Menil asked the painter Mark Rothko to make a place of meditation "
    "in Houston, Texas, open to people of every faith and of none. Rothko worked for years on fourteen great "
    "canvases in near-black purples and maroons and shaped the eight-sided room that would hold them, lit softly "
    "from above; the building was designed with Philip Johnson and completed by Howard Barnstone and Eugene Aubry. "
    "Rothko died in February 1970 and never saw it finished. The chapel opened in February 1971, with Barnett "
    "Newman's sculpture Broken Obelisk standing in the pool outside, dedicated to the memory of Martin Luther King "
    "Jr. Since then the Rothko Chapel has been a meeting place for people of many religions and a forum for human "
    "rights, honouring those who defend them, and visitors come from all over the world to sit in silence before the "
    "paintings.",
    "A room of silence for every faith: happiness, much culture, less crime and Great Artist points. Build it in a "
    "large and restless city.")
T['HZ_POTATO_PARK'] = (
    "The potato was first domesticated in the Andes of southern Peru and north-western Bolivia, thousands of years "
    "ago, and the farmers of the high valleys still grow hundreds of kinds: yellow, purple and red, long and knobbly, "
    "each with its own name and use. Near Pisac in the Sacred Valley of the Incas, Quechua communities joined their "
    "communal lands, more than 9,000 hectares of terraces, fields and high grassland, into the Potato Park, the "
    "Parque de la Papa, founded around 2000 with the help of a Peruvian association, ANDES. Under their own "
    "customary rules its farmers keep some 1,300 varieties growing in their fields. By an agreement with the "
    "International Potato Center in Lima, hundreds of varieties that had vanished from the valleys were brought home "
    "from its gene bank and planted again. The Park is a living gene bank: seed kept where it was born, by the people "
    "who made it.",
    "A living seed bank of the Andes: much food, health, happiness, and part of the food kept when the city grows. "
    "The city needs Potatoes.")
T['HZ_ITAIPU_DAM'] = (
    "On 26 April 1973 Brazil and Paraguay signed a treaty to share the power of the Parana River where it forms their "
    "border, and in 1975 work began on what would long be the largest power station on Earth. Tens of thousands of "
    "workers built a concrete dam 196 metres high and several kilometres of embankments, and in 1982 the river was "
    "closed; the rising reservoir drowned the Guaira Falls, the Sete Quedas, among the greatest waterfalls in the "
    "world. The first generator turned in May 1984. Itaipu's twenty turbines of 700 megawatts each give 14,000 "
    "megawatts, and in 2016 the station produced more than 103 terawatt-hours, a world record at the time. It "
    "supplies most of the electricity used in Paraguay and a large share of Brazil's.",
    "Clean power on a vast scale: the city gets power, production, a large production bonus and cleaner air. It "
    "must be built in a city on a river.")
T['HZ_ALMA_OBSERVATORY'] = (
    "The Chajnantor plateau in the Atacama Desert of northern Chile lies some 5,000 metres above the sea, so high "
    "and dry that the faint millimetre waves from cold gas and dust in space reach the ground almost undimmed. There "
    "Europe, North America and East Asia, together with Chile, built the Atacama Large Millimeter/submillimeter "
    "Array: 66 dish antennas, most of them twelve metres across, which giant transporters can move over distances of "
    "up to sixteen kilometres and which a supercomputer joins into a single telescope. ALMA was inaugurated on 13 "
    "March 2013. In 2014 it showed the young star HL Tauri, some 450 light-years away, ringed by a disc of dust with "
    "dark gaps where planets are forming, and in 2019 it was part of the Event Horizon Telescope that made the first "
    "image of a black hole.",
    "A telescope of many dishes: much research, a research bonus and Great Scientist points. It must be built in a "
    "city with desert nearby.")
T['HZ_GUIANA_SPACE_CENTRE'] = (
    "In 1964 France chose Kourou, on the coast of French Guiana in South America, for its new launch site, as its "
    "range in the Algerian Sahara had to be given up. The place had every advantage: it lies only about five degrees "
    "north of the equator, where the spinning Earth gives a rocket a free push eastward and the way to geostationary "
    "orbit is shortest, and to the east and north there is only open ocean, where spent stages can fall safely. The "
    "first rocket, a Veronique sounding rocket, rose on 9 April 1968. On 24 December 1979 the first Ariane rocket "
    "flew from Kourou, the beginning of Europe's own access to space and soon of a large share of the world's "
    "commercial launches. From here, on 25 December 2021, an Ariane 5 sent the James Webb Space Telescope on its way.",
    "An equatorial launch site: a production bonus, research, gold and Great Engineer points. It must be built in a "
    "coastal city.")
T['HZ_HAUDENOSAUNEE_GRAND_COUNCIL'] = (
    "The Haudenosaunee, the People of the Longhouse, tell that in a time of endless war among their nations a "
    "messenger of peace, the Peacemaker, came across the water. With Hiawatha, a grieving Mohawk, and Jigonsaseh, "
    "honoured as the Mother of Nations, he carried the words of peace to the Mohawk, Oneida, Onondaga, Cayuga and "
    "Seneca, and at last to the fearsome Onondaga chief Tadodaho, whose name became the title of the council's "
    "speaker. The five nations buried their weapons beneath a great white pine, the Tree of Peace, and bound "
    "themselves by the Great Law of Peace, under which fifty chiefs, chosen and if need be removed by the clan "
    "mothers, meet in council at the fire kept by the Onondaga. The Tuscarora joined in the eighteenth century, "
    "making six nations. Scholars place the founding between the twelfth and the fifteenth centuries; the Grand "
    "Council still meets today.",
    "A league of peace: happiness, much less war weariness, culture and Great Statesman points. Build it in your "
    "capital before a long war.")
T['HZ_PUUHONUA_O_HONAUNAU'] = (
    "On the Kona coast of Hawaii Island, beside the royal grounds of Honaunau, a wall of fitted lava stone nearly 300 "
    "metres long, laid without mortar more than four centuries ago, encloses a pu'uhonua, a place of refuge. Under "
    "the ancient kapu, the sacred laws, a person who broke a kapu could be put to death; but one who reached the "
    "pu'uhonua, often by swimming across the bay, could be absolved there by the priests and go home in peace. In "
    "times of war, defeated warriors and those who could not fight found safety within its walls. The temple Hale o "
    "Keawe, built around 1650, held the bones of twenty-three chiefs, whose mana protected the refuge. The kapu "
    "system was ended in 1819, and the refuge fell out of use. Its walls and temple have been restored, and it is "
    "now a National Historical Park.",
    "A place of refuge and forgiveness: less crime, health, happiness and culture. It must be built in a coastal "
    "city.")
T['HZ_BOTANICAL_EXPEDITION'] = (
    "In 1783 King Charles III of Spain approved a Royal Botanical Expedition to the New Kingdom of Granada, the lands "
    "of present-day Colombia and its neighbours, and put at its head Jose Celestino Mutis, a physician from Cadiz who "
    "had lived in the colony for more than twenty years. From Mariquita and later from Bogota, Mutis and his "
    "collectors gathered many thousands of plants, studied the cinchona trees whose bark gave quinine against "
    "malaria, and trained a school of painters, most of them born in New Granada, who made thousands of plates of "
    "its flora in glowing colour. Among his pupils was the scientist Francisco Jose de Caldas. Mutis died in 1808. "
    "When Spanish troops retook Bogota in 1816, Caldas was shot as a patriot, and the expedition's drawings and papers "
    "were shipped to the Royal Botanical Garden in Madrid, where they are kept today.",
    "A survey of a whole flora: research, health, education and Great Scientist points. Build it in a city of "
    "learning.")
T['HZ_AERIAL_MEDICAL_SERVICE'] = (
    "In the 1920s a sick or injured person in the Australian outback might be weeks of travel from a doctor. The "
    "Presbyterian minister John Flynn, head of the Australian Inland Mission, dreamed of a mantle of safety over the "
    "inland: doctors who would come by air, called by radio. In May 1928 his mission opened the Aerial Medical "
    "Service at Cloncurry in Queensland, and on 17 May its leased de Havilland biplane, named Victory, flew Dr Kenyon "
    "St Vincent Welch and the pilot Arthur Affleck on its first call, to Julia Creek. From 1929 the engineer Alfred "
    "Traeger gave the lonely stations a radio worked by pedals with which to call it. The service became the Flying "
    "Doctor Service in 1942 and was made Royal in 1955, and Flynn's portrait is on the Australian twenty-dollar "
    "note.",
    "Doctors who come by air: a little more health in every city, health here, Doctor slots and Great Doctor points. "
    "Build it early in a wide, thinly settled empire.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_MONTE_ALBAN'] = (
    "A wide stepped stone platform on a flat mountaintop, a plaza with pale temple bases.",
    "The levelled summit of a mountain above a green valley: a vast grassy plaza framed by stepped stone platforms "
    "and temple bases, an arrow-shaped building set askew in the middle, carved slabs of human figures along a "
    "wall; three valleys open below in afternoon haze.",
    "Pale limestone, grass green and hazy blue; calm, ancient.")
A['HZ_NEWARK_EARTHWORKS'] = (
    "A grass-covered octagon of earthen walls joined to a circle, a pale full moon rising over one gateway.",
    "Seen from above at dusk, long grassy embankments form a great octagon joined by a short avenue to a perfect "
    "circle on a wooded plain; the full Moon rises exactly over one gateway of the octagon, and small figures stand "
    "on the walls watching it.",
    "Soft greens, dusk violet and silver moonlight; quiet, exact.")
A['HZ_PUQUIOS_OF_NASCA'] = (
    "A spiral stone well descending into dry ground, a glint of water at the bottom.",
    "A row of spiral stone-lined wells winding down into a dry brown desert valley, each a funnel of stacked "
    "rounded stones; at the bottom of the nearest one clear water flows in a dark channel; green fields beyond, "
    "bare mountains behind.",
    "Desert ochre, stone grey and one line of bright water; dry, ingenious.")
A['HZ_NAN_MADOL'] = (
    "A wall of stacked black basalt columns on a small island in turquoise water.",
    "Islets of a ruined city on a tropical reef: high walls of black basalt columns stacked crosswise like logs rise "
    "from shallow turquoise channels; palms and mangroves grow among them; an outrigger canoe glides along a canal "
    "toward the largest enclosure.",
    "Black basalt, turquoise water and deep green; mysterious, monumental.")
A['HZ_PUEBLO_BONITO'] = (
    "A D-shaped multi-storey stone building with round kivas in its courtyard, seen from above.",
    "Seen from the canyon rim, a huge D-shaped great house of fine banded sandstone rises four and five storeys "
    "around plazas dotted with round kivas; straight roads lead away across the mesa; people on the roofs, a golden "
    "cliff behind.",
    "Golden sandstone, turquoise accents and sky blue; ordered, grand.")
A['HZ_CHAN_CHAN'] = (
    "A section of adobe wall with a lattice frieze of fish and seabirds.",
    "Inside a vast adobe city on a coastal desert: high mud-brick walls carved with lattice friezes of fish, "
    "pelicans and waves; a courtyard where metalworkers hammer gold and silver; more walled compounds stretch to the "
    "sea on the horizon.",
    "Earth brown, sand and glints of gold; busy, rich.")
A['HZ_GUARANI_MISSIONS'] = (
    "A red sandstone baroque church facade with an arched doorway among green trees.",
    "A mission town in subtropical forest: a great square of grass before a red sandstone baroque church with carved "
    "angels on its facade; Guarani musicians with violins and harps play on its steps while a procession crosses the "
    "square; houses with arcades along the sides.",
    "Red sandstone, forest green and warm gold; devout, musical.")
A['HZ_ERIE_CANAL'] = (
    "A stone canal lock with open wooden gates and a narrow boat towed by a mule.",
    "A flight of stone locks lifting a long canal up a wooded ridge in early nineteenth-century America: narrow "
    "canal boats laden with grain and barrels, mules on the towpath, a crowd and a cannon on the bank firing a "
    "salute; a small town with white church spires beyond.",
    "Stone grey, autumn reds and canal green; lively, hopeful.")
A['HZ_CITADELLE_LAFERRIERE'] = (
    "A massive stone fortress shaped like a ship's prow on a green mountain peak.",
    "A colossal stone fortress crowns a forested mountain, its sharp prow-shaped bastion pointing over the clouds; "
    "cannon look out from tiers of embrasures; far below, the ruins of a palace and a green plain reaching to the "
    "sea.",
    "Weathered stone, jungle green and sea blue; proud, defiant.")
A['HZ_CENTRAL_ANDEAN_RAILWAY'] = (
    "A small steam locomotive crossing a steel trestle bridge between steep mountains.",
    "A steam train climbs through the high Andes: a slender steel bridge spans a deep gorge between snow-streaked "
    "peaks, the track zigzags up the slope above it into a tunnel mouth, and a plume of smoke trails in the thin "
    "bright air.",
    "Slate grey, rust red and snow white; daring, vertical.")
A['HZ_GOLDFIELDS_PIPELINE'] = (
    "A long silver pipeline running straight across red desert to the horizon.",
    "A long steel pipeline, raised on low supports, runs straight across red Australian scrubland toward a mining "
    "town with headframes on the horizon; beside it a brick pumping station with a tall chimney; a team of men watches "
    "water gush into a tank.",
    "Red earth, silver steel and hard blue sky; heroic, dry.")
A['HZ_LAS_LAJAS_SANCTUARY'] = (
    "A grey stone Gothic church with spires standing on a bridge over a deep gorge.",
    "A grey and white Gothic Revival church with slender spires rises from the depths of a green river canyon, "
    "standing on the arches of a stone bridge; a waterfall streams down the cliff behind; pilgrims cross the bridge "
    "in soft mountain light.",
    "Grey stone, white, deep green and mist; reverent, astonishing.")
A['HZ_BRASILIA_CATHEDRAL'] = (
    "A crown of sixteen white curved concrete ribs with blue glass between them.",
    "A modernist cathedral on a wide plaza under a huge blue sky: sixteen white curved concrete ribs rise from a "
    "circle and splay open like raised hands, the spaces between them filled with blue and green glass; bronze "
    "figures stand before it and a reflecting pool surrounds it.",
    "Brilliant white, sky blue and glass green; luminous, modern.")
A['HZ_SNOWY_MOUNTAINS_SCHEME'] = (
    "A curved concrete dam between snowy mountains, water spilling from it.",
    "A tall curved concrete dam holding a blue lake in snow-capped Australian mountains, with gum trees on the "
    "slopes; power lines march away over the ridge; at the foot of the dam a group of workers in helmets from many "
    "lands poses beside a tunnel portal.",
    "Concrete grey, snow white, eucalyptus green and lake blue; vast, proud.")
A['HZ_VOSTOK_STATION'] = (
    "A long cylinder of ice core held up in gloved hands, a small polar station behind.",
    "A small polar research station of low huts and masts on an endless white ice plateau under a dark blue polar "
    "sky; in the foreground a scientist in heavy furs holds up a long glassy ice core with faint layered bands; frost "
    "glitters in the air.",
    "White, ice blue and dark polar blue with one orange hut; cold, patient.")
A['HZ_ROTHKO_CHAPEL'] = (
    "A plain brick octagonal chapel beside a pool with a tall broken obelisk sculpture.",
    "A plain windowless brick octagon on a quiet lawn among trees; in a still reflecting pool before it stands a tall "
    "steel sculpture of an inverted obelisk balanced on a pyramid; inside, glimpsed through the door, dark purple "
    "canvases in soft light.",
    "Warm brick, deep purple, black and still water; meditative, sober.")
A['HZ_POTATO_PARK'] = (
    "A basket of many-coloured potatoes, purple, yellow and red, on a green terrace.",
    "High Andean fields on terraced slopes under snowy peaks; Quechua farmers in bright woven ponchos and hats "
    "harvest potatoes in dozens of colours and shapes, laying them out on woven cloths; a stone storehouse and a "
    "flock of llamas nearby.",
    "Vivid woven reds, potato purples and yellows, mountain green; joyful, earthy.")
A['HZ_ITAIPU_DAM'] = (
    "A huge concrete dam with many tall spillway arches and white water pouring out.",
    "A colossal concrete dam spans a broad tropical river, its wall of giant buttresses stretching to the horizon; "
    "the spillway thunders white water down a long chute; tall power pylons carry lines away across green land on "
    "both banks.",
    "Concrete pale grey, white spray, tropical green and river brown; immense, powerful.")
A['HZ_ALMA_OBSERVATORY'] = (
    "A group of white dish antennas on a red high desert plateau under stars.",
    "On a barren red plateau high in the Andes, dozens of white dish antennas point together at a sky crowded with "
    "stars and the band of the Milky Way; a huge transporter vehicle carries one dish to a new pad; snowy volcano "
    "cones on the horizon.",
    "Rust red, white dishes and deep starry blue; still, precise.")
A['HZ_GUIANA_SPACE_CENTRE'] = (
    "A tall white rocket rising on a bright flame from a coastal launch pad.",
    "A tall white rocket lifts off from a launch pad on a tropical coast, its flame lighting the clouds of steam; "
    "green rainforest all around, the blue Atlantic beyond, and a flock of scarlet ibis wheeling away over the "
    "mangroves.",
    "White, flame orange, rainforest green and ocean blue; thrilling, bright.")
A['HZ_HAUDENOSAUNEE_GRAND_COUNCIL'] = (
    "A tall white pine tree with an eagle at its top and roots spreading in four directions.",
    "A council beside a lake in an eastern woodland: chiefs and clan mothers sit in a circle around a fire before a "
    "great white pine with an eagle perched at its crown; a wampum belt is held up in the firelight; longhouses among "
    "the trees.",
    "Pine green, wampum purple and white, firelight orange; solemn, peaceful.")
A['HZ_PUUHONUA_O_HONAUNAU'] = (
    "A thatched temple house behind a wall of black lava stone, carved wooden figures before it.",
    "A sheltered bay on a tropical volcanic coast: a long wall of black fitted lava stone encloses a sacred ground "
    "with a thatched temple house guarded by tall carved wooden figures; palms lean over the water, and a swimmer "
    "reaches the shore.",
    "Black lava, palm green, ocean turquoise and thatch gold; sacred, sheltering.")
A['HZ_BOTANICAL_EXPEDITION'] = (
    "An open portfolio with a brilliantly coloured painting of a flowering plant.",
    "A study in a colonial house in the Andes: painters at long tables copy flowering plants in brilliant colours "
    "onto large sheets, a botanist in an eighteenth-century coat holds up a cinchona branch, and specimen cases and "
    "a window open on green mountains.",
    "Botanical greens, flower reds and parchment cream; studious, glowing.")
A['HZ_AERIAL_MEDICAL_SERVICE'] = (
    "A small single-engine biplane over red outback earth with a red cross on its side.",
    "A small biplane lands on a dusty outback airstrip by a corrugated-iron homestead; a doctor with a bag climbs "
    "down while a family hurries out to meet him; in the house window a man works a pedal radio; red earth and a "
    "huge blue sky.",
    "Red earth, silver plane and big blue sky; urgent, hopeful.")


# ------------------------------------------------------------------ technology and price
def tech_of(b):
    """the technology the item uses at this run: a draft round-11 tech only once the plan has it"""
    t = b['tech']
    if t in TECHS and TECHS[t]['enabled'] and TECHS[t]['cost_col'] is not None:
        return t
    fb = b.get('fallback')
    assert fb and fb in TECHS, (b['key'], t)
    print('FALLBACK: %s %s -> %s (not in TECH_PLAN_R11.tsv round 11 yet)' % (b['key'], t, fb))
    return fb


def cost_of(b, tech):
    cc = TECHS[tech]['cost_col']
    return COSTS[cc]['WW' if b['cls'] == 'WW' else 'NW']


# ------------------------------------------------------------------ writers
INT_ORDER = ['iExperience', 'iFoodKept', 'iMaintenanceModifier', 'iWarWearinessModifier', 'iHealth', 'iGlobalHealth',
             'iHappiness', 'iTradeRoutes', 'iTradeRouteModifier', 'iDefense']


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    out = ['\t\t\t<%s>' % tag]
    for v in trim(vals):
        out.append(tagline(4, child, v))
    out.append('\t\t\t</%s>' % tag)
    return out


def building_xml(b):
    t = 'BUILDING_' + b['key']
    tech = b['use_tech'] = tech_of(b)
    b['cost'] = cost_of(b, tech)
    ww = b['cls'] == 'WW'
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t),
         tagline(3, 'iMaxGlobalInstances' if ww else 'iMaxPlayerInstances', 1), '\t\t\t<MapCategoryTypes>']
    for c in EARTH:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    if b.get('feature'):
        L.append('\t\t\t<PrereqOrFeature>')
        for fe in b['feature']:
            L += ['\t\t\t\t<PrereqFeature>', tagline(5, 'FeatureType', fe), tagline(5, 'bPrereqFeature', 1),
                  '\t\t\t\t</PrereqFeature>']
        L.append('\t\t\t</PrereqOrFeature>')
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tagline(3, 'fVisibilityPriority', 1), tagline(3, 'PrereqTech', tech)]
    if b.get('bonus'):
        L.append(tagline(3, 'Bonus', b['bonus']))
    if b.get('water'):
        L.append(tagline(3, 'bWater', 1))
    if b.get('river'):
        L.append(tagline(3, 'bRiver', 1))
    if b.get('power'):
        L.append(tagline(3, 'bPower', 1))
    L.append(tagline(3, 'iCost', b['cost']))
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     (3, 1, 2, 3) if ww else (1, 0, 0, 1)):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 100))
    if b.get('water'):
        L.append(tagline(3, 'iMinAreaSize', 10))
    ints = dict(b.get('ints', []))
    assert set(ints) <= set(INT_ORDER), (b['key'], ints)
    for nm in INT_ORDER:
        if nm in ints:
            L.append(tagline(3, nm, ints[nm]))
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('ymod'):
        L += vec('YieldModifiers', 'iYield', b['ymod'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('cmod'):
        L += vec('CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    L.append(tagline(3, 'ConstructSound', b['sound']))
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    L.append(tagline(3, 'iAsset', 10 if ww else 6))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if ww:
        L.append(tagline(3, 'iConquestProb', 100))
        L.append(tagline(3, 'bNukeImmune', 1))
    else:
        L.append(tagline(3, 'bNeverCapture', 1))
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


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
    keys = [b['key'] for b in B]
    assert len(keys) == len(set(keys))
    for b in B:
        assert b['key'] in T and b['key'] in A, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)
        assert not any(ch.isdigit() for ch in T[b['key']][1]), b['key']

    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch PG (round 11 "Grandeur"): wonders of the Americas and Oceania, %d World '
          'Wonders and %d National Wonders. Generated by _work/gen_pg.py - do not edit by hand. -->'
          % (sum(1 for b in B if b['cls'] == 'WW'), sum(1 for b in B if b['cls'] == 'NW')),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PG_CIV4BuildingInfos.xml'), bx)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PG_CIV4GameText.xml'), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in B:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
        rows.append('\t'.join((i, 'icon', b['name'], icon + ' ' + pal +
                               ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'], splash + ' ' + pal + ' ' + kind + ' splash; no readable text.')))
    write(os.path.join(OUT, 'art_PG.tsv'), rows + [''])

    md = ['| name | Type | class | technology (live col / cost col) | era | cost | effect |',
          '|---|---|---|---|---|---|---|']
    for b in B:
        d = TECHS[b['use_tech']]
        md.append('| %s | BUILDING_%s | %s | %s (%s / %s) | %s | %d | %s |' % (
            b['name'], b['key'], b['cls'], b['use_tech'], d['x'], d['cost_col'], d['era'].replace('C2C_ERA_', ''),
            b['cost'], b['effect']))
    write(os.path.join(HERE, 'table_pg.md'), md + [''])

    print('PG: %d buildings written' % len(B))
    for b in B:
        d = TECHS[b['use_tech']]
        assert d['x'] > CUTOFF, (b['key'], d)
        print('%-34s %-2s %-30s x%-4s cc%-3s cost %6d  pedia %3d words  strat %2d words' % (
            b['key'], b['cls'], b['use_tech'], d['x'], d['cost_col'], b['cost'], len(T[b['key']][0].split()),
            len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
