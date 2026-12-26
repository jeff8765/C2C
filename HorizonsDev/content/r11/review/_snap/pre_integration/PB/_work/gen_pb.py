# -*- coding: ascii -*-
"""Generator for Horizons batch PB (round 11 "Grandeur"): wonders of South and Southeast Asia - 20 World Wonders and
4 National Wonders, Classical to Information era (ROUND11_GUIDE 5).

    python gen_pb.py

ONE table (B, T, A below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_PB_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_PB_CIV4GameText.xml
  art_PB.tsv                      (icon + splash per wonder)
  _work\\table_pb.md               (the table of what was made, copied into notes_PB.md section 5)
Edit here and re-run; never hand-edit the generated files. notes_PB.md is written by hand.

Prices (ROUND11_GUIDE 4.2): the house rule at the technology's cost_col, read at EVERY run:
  - a round-11 technology: its cost_col in content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, tools\\hz_r11.py);
  - a live technology: its cost_col in the validator's base of the installed game (tools\\hz_refs_r11_installed.json,
    field x = the frozen pre-round-7 column, as content\\r7\\cost_columns.tsv / the r7-r8 plans);
  - a round-11 draft technology that is not in the plan yet: the FALLBACK live technology named in the table
    (key 'fallback'), printed as one line "PROVISIONAL: <type>".
World Wonder = rule_WW, National Wonder = rule_NW of content\\r8\\cost_levels_r8.tsv at that cost_col.
Every main technology of this batch is a live technology at column 25 or later today, so nothing is provisional.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(HZ, 'tools'))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r11  # noqa: E402  (read-only tables of round 11)
import hz_r9   # noqa: E402  (cost levels)

COSTS = hz_r9.load_cost_levels()
REFS = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
PLAN, PLAN_SRC = hz_r11.load_tech_plan()
EARTH = ['MAPCATEGORY_EARTH']


def tech_info(tech, fallback=None):
    """(tech used, live column, cost_col, era, provisional?)"""
    if PLAN_SRC == 'plan' and tech in PLAN and PLAN[tech].get('cost_col'):
        p = PLAN[tech]
        return tech, p['x'], p['cost_col'], hz_r11.era_type(p['era']), False
    t = REFS['techs'].get(tech)
    if t and t.get('enabled'):
        return tech, t['gx'], t['x'], t['era'], False
    if fallback:
        f = REFS['techs'][fallback]
        return fallback, f['gx'], f['x'], f['era'], True
    raise SystemExit('unknown technology %s' % tech)


def cost_of(b):
    tech, gx, cc, era, prov = tech_info(b['tech'], b.get('fallback'))
    rule = COSTS[int(cc)]['WW' if b['cls'] == 'WW' else 'NW']
    return rule, tech, gx, cc, era, prov


# Each entry: key (Type without BUILDING_), name, cls 'WW' | 'NW', tech, adv, sound, flav, then effects:
#   yields (food, production, commerce)      commerce (gold, research, culture, espionage)
#   ymod / cmod: percent modifiers           ints: plain integer tags (schema names)
#   river: food on river plots (RiverPlotYieldChanges)   gp: (great-person unit, points)
#   specs: specialist slots                  props: PropertySource per turn
#   gates: river=True (bRiver), coast=True (bWater), pop=N (one-time ConstructCondition "more than N citizens")
# 'effect' is the one-line summary for the tables.
B = [
    # ------------------------------------------------------------------ Classical
    dict(key='HZ_IRON_PILLAR_OF_DELHI', name='Iron Pillar of Delhi', cls='WW', tech='TECH_IRON_WORKING',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FORGE', flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_CULTURE', 3)],
         yields=(0, 5, 0), ymod=(0, 10, 0), commerce=(0, 0, 2, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         effect='production 5 +10 percent, culture 2, Great Engineer 2'),
    dict(key='HZ_AJANTA_CAVES', name='Ajanta Caves', cls='WW', tech='TECH_AESTHETICS',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_CULTURE', 9), ('FLAVOR_RELIGION', 3)],
         commerce=(0, 0, 9, 0), cmod=(0, 0, 15, 0), ints=[('iHappiness', 1)], gp=('UNIT_ARTIST', 3),
         props=[('PROPERTY_TOURISM', 3)],
         effect='culture 9 +15 percent, +1 happy, Great Artist 3, tourism'),
    dict(key='HZ_GRAND_ANICUT', name='Grand Anicut', cls='WW', tech='TECH_CANAL_SYSTEMS', river=True,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_PRODUCTION', 2)],
         yields=(3, 0, 0), ymod=(15, 0, 0), riverfood=1, ints=[('iHealth', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
         effect='+1 food on river plots, food 3 +15 percent, +2 health, Great Engineer 2 (river city)'),
    # ------------------------------------------------------------------ Medieval
    dict(key='HZ_KAILASA_TEMPLE', name='Kailasa Temple', cls='WW', tech='TECH_ARCHITECTURE',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_HINDU', flav=[('FLAVOR_CULTURE', 9), ('FLAVOR_PRODUCTION', 3)],
         # review r11-rev-w1: +1 happy -> production 3 so that the seven religious monuments differ (the carvers' wonder)
         yields=(0, 3, 0), commerce=(0, 0, 10, 0), gp=('UNIT_GREAT_ENGINEER', 3),
         props=[('PROPERTY_TOURISM', 4)],
         effect='culture 10, production 3, Great Engineer 3, tourism'),
    dict(key='HZ_RANI_KI_VAV', name='Rani ki Vav', cls='WW', tech='TECH_ENGINEERING',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 0, 4, 0), ints=[('iHealth', 3), ('iHappiness', 2)], props=[('PROPERTY_TOURISM', 3)],
         effect='+3 health +2 happy, culture 4, tourism'),
    dict(key='HZ_PARAKRAMA_SAMUDRA', name='Parakrama Samudra', cls='WW', tech='TECH_AGRICULTURAL_TOOLS',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_GRANARY', flav=[('FLAVOR_GROWTH', 10)],
         yields=(8, 0, 0), ymod=(10, 0, 0), ints=[('iFoodKept', 10), ('iHealth', 2)],
         effect='food 8 +10 percent, keeps 10 percent food on growth, +2 health'),
    dict(key='HZ_ANANDA_TEMPLE', name='Ananda Temple', cls='WW', tech='TECH_THEOLOGY',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 5)],
         # review r11-rev-w1: + 2 Priest slots (the monks of Bagan) so that the religious monuments differ
         commerce=(0, 0, 6, 0), ints=[('iHappiness', 2)], gp=('UNIT_PROPHET', 3),
         specs=[('SPECIALIST_PRIEST', 2)],
         effect='culture 6, +2 happy, 2 Priests, Great Prophet 3'),
    dict(key='HZ_TEMPLE_OF_LITERATURE', name='Temple of Literature', cls='WW', tech='TECH_CIVIL_SERVICE',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY', flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 5, 2, 0), cmod=(0, 10, 0, 0), gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_EDUCATION', 10)],
         effect='research 5 +10 percent, culture 2, Great Scientist 2, education'),
    # ------------------------------------------------------------------ Renaissance
    dict(key='HZ_SHALIMAR_GARDENS', name='Shalimar Gardens', cls='WW', tech='TECH_HZ_LANDSCAPE_GARDENS',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_CULTURE', 6)],
         commerce=(0, 0, 4, 0), ints=[('iHealth', 2), ('iHappiness', 2)], props=[('PROPERTY_TOURISM', 6)],
         effect='+2 happy +2 health, culture 4, tourism'),
    dict(key='HZ_PUNAKHA_DZONG', name='Punakha Dzong', cls='WW', tech='TECH_JURISPRUDENCE',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_RELIGION', 6), ('FLAVOR_GOLD', 4),
                                                                     ('FLAVOR_MILITARY', 2)],
         commerce=(0, 0, 5, 0), ints=[('iMaintenanceModifier', -20), ('iHappiness', 1), ('iDefense', 25)],
         gp=('UNIT_PROPHET', 2),
         effect='-20 percent maintenance, +25 percent defence, culture 5, +1 happy, Great Prophet 2'),
    dict(key='HZ_AYUTTHAYA', name='Port of Ayutthaya', cls='WW', tech='TECH_HZ_RESIDENT_EMBASSIES',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_MARKETPLACE', flav=[('FLAVOR_GOLD', 9), ('FLAVOR_CULTURE', 2)],
         commerce=(6, 0, 0, 0), ints=[('iTradeRoutes', 2), ('iForeignTradeRouteModifier', 25)],
         gp=('UNIT_MERCHANT', 1),
         effect='+2 trade routes, +25 percent foreign trade, gold 6, Great Merchant 1'),
    # ------------------------------------------------------------------ Industrial
    dict(key='HZ_GANGES_CANAL', name='Ganges Canal', cls='WW', tech='TECH_CIVIL_ENGINEERING', river=True,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', flav=[('FLAVOR_GROWTH', 10)],
         yields=(10, 0, 0), ymod=(15, 0, 0), riverfood=1, ints=[('iHealth', 2)], gp=('UNIT_GREAT_ENGINEER', 1),
         effect='+1 food on river plots, food 10 +15 percent, +2 health, Great Engineer 1 (river city)'),
    dict(key='HZ_CHHATRAPATI_SHIVAJI_TERMINUS', name='Chhatrapati Shivaji Terminus', cls='WW', tech='TECH_RAILROAD',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 4)],
         yields=(0, 4, 0), commerce=(8, 0, 0, 0), ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25)],
         gp=('UNIT_MERCHANT', 1),
         effect='+2 trade routes, +25 percent trade route yield, gold 8, production 4, Great Merchant 1'),
    dict(key='HZ_KUTHODAW_PAGODA', name='Kuthodaw Pagoda', cls='WW', tech='TECH_HZ_COMPARATIVE_RELIGION',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_SCIENCE', 3)],
         commerce=(0, 6, 12, 0), ints=[('iHappiness', 1)], gp=('UNIT_PROPHET', 4),
         props=[('PROPERTY_EDUCATION', 10)],
         effect='culture 12, research 6, +1 happy, Great Prophet 4, education'),
    # ------------------------------------------------------------------ Atomic
    dict(key='HZ_THUMBA_ROCKET_STATION', name='Thumba Rocket Station', cls='WW', tech='TECH_ROCKETRY', coast=True,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY', flav=[('FLAVOR_SCIENCE', 10)],
         commerce=(0, 15, 0, 0), cmod=(0, 10, 0, 0), gp=('UNIT_SCIENTIST', 3), specs=[('SPECIALIST_ENGINEER', 2)],
         effect='research 15 +10 percent, Great Scientist 3, 2 Engineers (coastal city)'),
    dict(key='HZ_ISTIQLAL_MOSQUE', name='Istiqlal Mosque', cls='WW', tech='TECH_HZ_HUMAN_RIGHTS',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_ISLAMIC', flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 0, 15, 0), ints=[('iHappiness', 3)], gp=('UNIT_PROPHET', 3), props=[('PROPERTY_TOURISM', 10)],
         effect='+3 happy, culture 15, Great Prophet 3, tourism'),
    # ------------------------------------------------------------------ Information
    dict(key='HZ_JATIYA_SANGSAD_BHABAN', name='Jatiya Sangsad Bhaban', cls='WW', tech='TECH_INFORMATION_LIFESTYLE',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE', flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GOLD', 3)],
         commerce=(0, 0, 20, 0), cmod=(0, 0, 10, 0), ints=[('iHappiness', 1), ('iWarWearinessModifier', -20)],
         gp=('UNIT_GREAT_STATESMAN', 3), props=[('PROPERTY_TOURISM', 8)],
         effect='culture 20 +10 percent, +1 happy, -20 percent war weariness, Great Statesman 3, tourism'),
    dict(key='HZ_GLOBAL_VIPASSANA_PAGODA', name='Global Vipassana Pagoda', cls='WW', tech='TECH_PERSONALIZED_HEALTH',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_GROWTH', 5)],
         # review r11-rev-w1: was the Istiqlal Mosque's effect plus 2 health; now a calm city (health, less crime)
         commerce=(0, 0, 10, 0), ints=[('iHealth', 3), ('iHappiness', 2)], gp=('UNIT_PROPHET', 3),
         props=[('PROPERTY_CRIME', -15), ('PROPERTY_TOURISM', 6)],
         effect='+3 health +2 happy, less crime, culture 10, Great Prophet 3, tourism'),
    dict(key='HZ_DELHI_METRO', name='Delhi Metro', cls='WW', tech='TECH_MEGACITIES', pop=20,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_GOLD', 5)],
         commerce=(18, 0, 0, 0), ints=[('iHealth', 1), ('iHappiness', 2), ('iTradeRoutes', 2)],
         props=[('PROPERTY_AIR_POLLUTION', -30)],
         effect='+2 happy +1 health, much cleaner air, gold 18, +2 trade routes (city of 21+)'),
    dict(key='HZ_MARINA_BARRAGE', name='Marina Barrage', cls='WW', tech='TECH_ECOLOGICAL_ENGINEERING', coast=True,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_CULTURE', 2)],
         yields=(12, 0, 0), ints=[('iHealth', 3), ('iHappiness', 1)],
         props=[('PROPERTY_WATER_POLLUTION', -20), ('PROPERTY_HZ_PREPAREDNESS', 10), ('PROPERTY_TOURISM', 8)],
         effect='food 12, +3 health +1 happy, cleaner water, preparedness, tourism (coastal city)'),
    # ------------------------------------------------------------------ National Wonders
    dict(key='HZ_HOSPITALS_OF_JAYAVARMAN', name='Hospitals of Jayavarman', cls='NW', tech='TECH_HZ_INFIRMARIES',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL', flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_RELIGION', 2)],
         ints=[('iHealth', 3), ('iGlobalHealth', 1)], gp=('UNIT_DOCTOR', 2), props=[('PROPERTY_DISEASE', -15)],
         effect='+3 health here, +1 health in all cities, less disease, Great Doctor 2'),
    dict(key='HZ_AIN_I_AKBARI', name='Ain-i-Akbari', cls='NW', tech='TECH_POLITICAL_PHILOSOPHY',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COURTHOUSE', flav=[('FLAVOR_GOLD', 8)],
         commerce=(4, 0, 0, 0), cmod=(10, 0, 0, 0), ints=[('iMaintenanceModifier', -10)],
         gp=('UNIT_GREAT_STATESMAN', 2),
         effect='gold 4 +10 percent, -10 percent maintenance, Great Statesman 2'),
    dict(key='HZ_PLANNING_COMMISSION', name='Planning Commission of India', cls='NW', tech='TECH_APPLIED_ECONOMICS',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COURTHOUSE', flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_GOLD', 3)],
         commerce=(0, 4, 0, 0), ymod=(0, 15, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         effect='production +15 percent, research 4, Great Engineer 2'),
    # review r11-rev-w1: display name was 'Gross National Happiness Commission' - a body that may still exist
    # (no source for its dissolution): named for the idea, not the office (rule 9); Type kept
    dict(key='HZ_GROSS_NATIONAL_HAPPINESS', name='Gross National Happiness', cls='NW',
         tech='TECH_COMPUTATIONAL_SOCIOLOGY', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE',
         flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_CULTURE', 5)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2), ('iGlobalHappiness', 1)],
         effect='+2 happy here, +1 happy in all cities, culture 8'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy); sources in notes_PB.md 4
T = {}
T['HZ_IRON_PILLAR_OF_DELHI'] = (
    "In the courtyard of the Quwwat ul-Islam mosque at Mehrauli, in the south of Delhi, stands an iron column a "
    "little over seven metres tall, forged around 400 AD. A Sanskrit inscription in the Gupta script on its shaft "
    "says that it was raised as a standard of the god Vishnu on a hill called Vishnupada by a king named Chandra, "
    "who is usually taken to be Chandragupta II of the Gupta dynasty (reigned about 375 to 415); centuries later "
    "it was brought to Delhi. The smiths built it up by forge-welding pieces of wrought iron, and in sixteen hundred "
    "years of monsoons it has hardly rusted. Metallurgists who studied it found the reason in the iron itself: it is "
    "rich in phosphorus, and a thin, even film of iron hydrogen phosphate formed on its surface and sealed it.",
    "A masterpiece of the smith's art: production, a production bonus, some culture and Great Engineer points. "
    "Build it in your workshop city.")
T['HZ_AJANTA_CAVES'] = (
    "In a horseshoe bend of the Waghora river in the hills of Maharashtra, Buddhist monks and their patrons cut "
    "about thirty halls and monasteries into the cliff. The first were made in the second and first centuries BC; "
    "the second and richer phase came in the late fifth century AD, under the Vakataka king Harishena, and ended "
    "soon after his death. Their walls and ceilings were painted with the life of the Buddha and the Jataka tales of "
    "his former births, crowded with princes, dancers, merchants, elephants and court ladies: the finest painting to "
    "survive from ancient India. Abandoned, the caves lay forgotten under the jungle until 28 April 1819, when a "
    "British cavalry officer, John Smith, out hunting a tiger, was led to them by a local herd boy and scratched his "
    "name and the date on a pillar of Cave 10.",
    "Painted sanctuaries in the rock: much culture, a culture bonus, happiness, visitors and Great Artist points.")
T['HZ_GRAND_ANICUT'] = (
    "Where the Kaveri river divides near Tiruchirappalli in Tamil Nadu, a wall of unhewn stone about 329 metres "
    "long lies across its main stream. Tamil tradition credits it to the Chola king Karikala, of about the second "
    "century AD, and it is counted among the oldest works in the world that still divert a river's water. The weir "
    "does not stop the river: it holds it back and turns part of its flow into channels that feed the delta, and "
    "the Thanjavur country became the rice bowl of the south. British engineers of the nineteenth century, who "
    "named it the Grand Anicut, studied how a structure of loose stone could stand so long on a sandy riverbed, "
    "and Arthur Cotton modelled his own weir on the Kollidam on it. In Tamil it is the Kallanai, the stone dam.",
    "Irrigation from the river: more food from every river plot the city works, a food bonus, better health and "
    "Great Engineer points. The city must stand on a river.")
T['HZ_KAILASA_TEMPLE'] = (
    "Cave 16 at Ellora, in Maharashtra, is not a cave at all but a whole temple carved out of the living rock. Its "
    "makers cut deep trenches into a basalt hillside on three sides and then worked downward from the top, freeing a "
    "block about 90 metres long and more than 50 wide and shaping it into a shrine of Shiva on his mountain "
    "Kailasa, with courtyards, galleries, pillared halls and life-size elephants, all of a single piece of stone. "
    "It is usually credited to the Rashtrakuta king Krishna I (reigned about 756 to 773). A copper-plate grant of "
    "about 812 describes a temple of Shiva at Elapura, taken to be Ellora, and says that even its architect was "
    "astonished at his own work: such a thing, he said, could never be done again, and he wondered how it had been "
    "achieved by him.",
    "A temple cut from one rock: much culture, production, visitors and Great Engineer points.")
T['HZ_RANI_KI_VAV'] = (
    "At Patan in Gujarat, the capital of the Chaulukya kings, Queen Udayamati built a stepwell in memory of her "
    "husband, Bhima I, in the second half of the eleventh century; the year usually given is 1063. It was made as "
    "an inverted temple honouring the sacredness of water. Seven levels of stairs and pillared pavilions lead some "
    "23 metres down to a tank, beyond which a round well shaft goes deeper still, and its walls carry more than "
    "five hundred principal sculptures, most of them of Vishnu and his avatars, among over a thousand smaller ones. "
    "Floods of the Saraswati river later filled it with silt, which kept the carvings sharp until the Archaeological "
    "Survey of India dug it out from the 1940s and restored it in the 1980s. It has been a World Heritage Site "
    "since 2014.",
    "Water and shade in the dry season: health, happiness, culture and visitors.")
T['HZ_PARAKRAMA_SAMUDRA'] = (
    "Parakramabahu I, who ruled Sri Lanka from his capital Polonnaruwa from 1153 to 1186, was the greatest builder "
    "of waterworks among the island's kings. His chronicle, the Culavamsa, puts into his mouth the words that not "
    "even a little of the water that falls as rain should flow into the ocean without being made useful to man. "
    "Beside his capital he joined older reservoirs into one shallow lake so large that it was called a samudra, a "
    "sea, held back by a long earthen embankment and fed by a canal from the river. Its sluices watered the rice "
    "fields of the plain around the city, and the people of the district still farm by its water. The tanks of Sri "
    "Lanka were not only reservoirs: their banks, sluices and channels were kept up by the villages below them for "
    "two thousand years.",
    "The great tank of Polonnaruwa: much food, a food bonus, a city that keeps part of its food when it grows, and "
    "better health.")
T['HZ_ANANDA_TEMPLE'] = (
    "Of the more than two thousand temples and stupas that still stand on the plain of Bagan beside the Irrawaddy, "
    "the Ananda is among the best loved. King Kyansittha completed it around 1105. Tradition tells that eight monks "
    "came to his palace for alms and described the cave temple of Nandamula where they had lived, and the king had "
    "a temple built in its image. It is a white, cross-shaped building with a gilded spire, and in its heart stand "
    "four gilded standing Buddhas, each about nine and a half metres tall, facing the four directions: the four "
    "Buddhas of the present age, Kakusandha, Konagamana, Kassapa and Gautama. Corridors circle them, their walls "
    "lined with stone reliefs of the life of the Buddha. Pilgrims still come to its festival every year.",
    "A temple of the four Buddhas: culture, happiness, Priest slots and Great Prophet points.")
T['HZ_TEMPLE_OF_LITERATURE'] = (
    "In 1070 the emperor Ly Thanh Tong founded the Van Mieu in his capital Thang Long, today Hanoi, a temple to "
    "Confucius and his disciples. In 1076 his successor set up beside it the Quoc Tu Giam, the Imperial Academy, the "
    "first national university of Vietnam, which taught the classics first to princes and the sons of mandarins and "
    "later to gifted commoners, until 1779. From 1484 the Le kings raised stone stelae on the backs of stone "
    "tortoises in its courtyards, engraved with the names and home villages of those who had passed the highest "
    "examinations of the state. Eighty-two of them survive, recording the examinations from 1442 to 1779, and in "
    "2011 they were entered in UNESCO's Memory of the World Register. Students still come to the temple before "
    "their own examinations to pray for success.",
    "The academy of an examination state: research, a research bonus, culture, education and Great Scientist "
    "points.")
T['HZ_SHALIMAR_GARDENS'] = (
    "Shah Jahan, the Mughal emperor who built the Taj Mahal, laid out the Shalimar Gardens just outside Lahore in "
    "1641 and 1642. The water came by a canal of more than a hundred miles from the foothills of the mountains, "
    "credited to his noble Ali Mardan Khan. The garden is a walled Persian chahar bagh on three terraces, each lower "
    "than the last: water runs down carved marble cascades, gathers in great tanks with pavilions in the middle and "
    "rises from hundreds of fountains, whose spray cooled the air in the heat of the Punjab summer. The emperor and "
    "his court came here to rest and feast among the fruit trees and the flowers. Together with the Lahore Fort the "
    "garden has been a World Heritage Site since 1981, and the people of Lahore still spend their holidays in it.",
    "A Mughal garden of water and shade: happiness, health, culture and many visitors.")
T['HZ_PUNAKHA_DZONG'] = (
    "A dzong is the characteristic building of Bhutan: a fortress, a monastery and a seat of government in one, "
    "with high whitewashed walls, a central tower and separate courtyards for the monks and for the officials. "
    "Ngawang Namgyal, the first Zhabdrung, who united Bhutan in the seventeenth century, had the Punakha Dzong built "
    "in 1637 and 1638 on a tongue of land where the Pho Chhu and Mo Chhu rivers meet. It was the seat of the "
    "government of Bhutan until the capital moved to Thimphu in the 1950s, the first king, Ugyen Wangchuck, was "
    "crowned in it in 1907, and the central monk body of the country still spends the winter there. The Zhabdrung "
    "died at Punakha, and his remains are kept in one of its temples.",
    "Fortress, monastery and government under one roof: cheaper administration, stronger walls, culture, "
    "happiness and Great Prophet points.")
T['HZ_AYUTTHAYA'] = (
    "Founded in 1351 on an island where three rivers meet, Ayutthaya was the capital of Siam for four hundred years "
    "and one of the great ports of Asia. Its kings gathered rice, timber, hides and the goods of the forests from "
    "the interior and sold them through royal warehouses to ships from China, Japan, India, Persia and Europe, and "
    "they let foreign merchants live in quarters of their own outside the walls: there were Chinese, Japanese, "
    "Malay, Persian, Portuguese, Dutch and French settlements along the river. In 1686 King Narai sent an embassy "
    "under Kosa Pan to Louis XIV of France, and on 1 September the envoys were received at Versailles. In 1767 a "
    "Burmese army took and burned the city. Its ruined temples and palaces have been a World Heritage Site since "
    "1991.",
    "The emporium of Siam: extra trade routes, richer trade with foreign cities, gold and Great Merchant points.")
T['HZ_GANGES_CANAL'] = (
    "After the famine of 1837 and 1838 had killed hundreds of thousands of people in the Doab, the plain between the "
    "Ganges and the Yamuna, Proby Cautley, an officer of the Bengal Artillery who had already restored an old Mughal "
    "canal of the Yamuna, pressed the East India Company for a canal that would carry water from the Ganges across "
    "it. He took the new channel from the river at Haridwar, where it leaves the hills; at Roorkee it crosses the "
    "valley of the Solani on a great masonry aqueduct, and the engineering college founded there in 1847, the first "
    "in British India, trained men for the work. The Governor-General opened the Ganges Canal on 8 April 1854. With "
    "its branches it watered the fields of the upper Doab and kept famine from districts that had known it often.",
    "A great irrigation canal: more food from every river plot the city works, much more food, better health and "
    "Great Engineer points. The city must stand on a river.")
T['HZ_CHHATRAPATI_SHIVAJI_TERMINUS'] = (
    "India's first passenger train ran on 16 April 1853 from Bori Bunder in Bombay to Thane, 34 kilometres away, on "
    "the line of the Great Indian Peninsula Railway. Beside the old Bori Bunder station the company built its "
    "headquarters and terminus, designed by the architect Frederick William Stevens and begun in 1878: a palace of "
    "the railway age in Victorian Gothic of local stone, crowned by a high dome and full of carved peacocks, "
    "monkeys, lions and foliage made by Indian craftsmen. It was named Victoria Terminus in 1887, the year of the "
    "Queen's Golden Jubilee, and finished in 1888. In 1996 it was renamed after Chhatrapati Shivaji, the founder of "
    "the Maratha state. It is still one of the busiest railway stations of India, the end of long-distance lines "
    "and of suburban trains alike, and it has been a World Heritage Site since 2004.",
    "The great railway station: extra and richer trade routes, gold, production and Great Merchant points.")
T['HZ_KUTHODAW_PAGODA'] = (
    "At the foot of Mandalay Hill, King Mindon of Burma, who founded Mandalay as his royal city in 1857, built the "
    "Kuthodaw Pagoda, the Maha Lawka Marazein, so that the teaching of the Buddha would last. Around its gilded "
    "stupa stand 729 small white shrines, and in each is a marble slab inscribed on both sides with part of the "
    "Tipitaka, the Pali canon of Theravada Buddhism, as the most learned monks of the kingdom had checked it: 111 "
    "slabs of the Vinaya, the discipline of the monastic order, 410 of the Suttas, the discourses, and 208 of the "
    "Abhidhamma. The work was finished on 4 May 1868. In 1871 Mindon called some 2,400 monks to Mandalay, to the "
    "council counted in Burma as the Fifth Buddhist Council, which recited and confirmed the whole text. The slabs, "
    "often called the largest book in the world, entered UNESCO's Memory of the World Register in 2013.",
    "The Buddhist canon in stone: culture, research, happiness, education and many Great Prophet points.")
T['HZ_THUMBA_ROCKET_STATION'] = (
    "In 1962 the young Indian space programme of the physicist Vikram Sarabhai chose Thumba, a fishing village near "
    "Thiruvananthapuram in Kerala, for its first launching range, because the magnetic equator of the Earth passes "
    "close by and the electric currents that flow high above it could be studied there with rockets. The church of "
    "St Mary Magdalene was handed over to the scientists for their work, the launch pad stood in the coconut grove "
    "in front of it, and the nose cone of the first rocket was carried to the pad on a bicycle. On 21 November 1963 "
    "a Nike-Apache sounding rocket, built in the United States and carrying a French sodium-vapour payload, rose "
    "from Thumba. Scientists of many countries later flew their experiments from the range, and India's own rockets "
    "grew there.",
    "Rockets from the equator: much research, a research bonus, Engineer slots and Great Scientist points. The city "
    "must be on the coast.")
T['HZ_ISTIQLAL_MOSQUE'] = (
    "Istiqlal is Arabic for independence. After Indonesia won its freedom, President Sukarno wanted a national "
    "mosque in Jakarta worthy of the country with the largest Muslim population on Earth, and a competition held in "
    "1955 was won by Friedrich Silaban, a Protestant Christian architect from the Batak lands of Sumatra. The first "
    "stone was laid on 24 August 1961, and after seventeen years of building, slowed by the turmoil of the 1960s, "
    "President Suharto opened the mosque on 22 February 1978. Its great dome is 45 metres across, for the year of "
    "independence, 1945, and its prayer halls and courtyards can hold more than a hundred thousand worshippers: it "
    "is the largest mosque of Southeast Asia. It stands across the street from the Catholic cathedral of Jakarta, "
    "and the two are shown to visitors together as a sign that the faiths of Indonesia live side by side.",
    "The mosque of independence: happiness, much culture, visitors and Great Prophet points.")
T['HZ_JATIYA_SANGSAD_BHABAN'] = (
    "In the early 1960s the government of Pakistan, on the advice of the Bengali architect Muzharul Islam, "
    "commissioned the American architect Louis Kahn to design a capitol in Dhaka, then the capital of East "
    "Pakistan. Kahn worked on it for the rest of his life. Building stopped during the war of 1971 that made "
    "Bangladesh independent; in 1974 the new state decided to finish it without changing the design, and Kahn died "
    "that year with about three quarters of it built. It was completed on 28 January 1982 as the Jatiya Sangsad "
    "Bhaban, the house of the national parliament. It is a cluster of massive concrete volumes inlaid with bands of "
    "white marble and pierced by great circles, triangles and squares that throw daylight into the halls within, "
    "and it rises from an artificial lake that surrounds it on three sides.",
    "A house for a nation's parliament: much culture, a culture bonus, happiness, less war weariness, visitors and "
    "Great Statesman points.")
T['HZ_GLOBAL_VIPASSANA_PAGODA'] = (
    "Vipassana, insight, is the meditation of the Buddha's teaching as it was handed down in the Theravada "
    "tradition. In Burma a line of monks and lay teachers kept it alive, and the teacher S. N. Goenka, born in "
    "Mandalay in 1924, brought it back to India in 1969. His students built the Global Vipassana Pagoda on the shore "
    "at Gorai, near Mumbai, in gratitude to Burma, and gave it the outline of the Shwedagon Pagoda of Yangon. Under "
    "its gilded spire is a meditation hall for about 8,000 people with no pillars at all: its dome is built of "
    "interlocking stones that carry their own weight. Relics of the Buddha were enshrined in it in 2006, and the "
    "pagoda was inaugurated on 8 February 2009. Its courses of silent meditation are open to people of every faith "
    "and of none.",
    "A hall of silent meditation: health, happiness, a calmer city with less crime, culture, visitors and Great "
    "Prophet points.")
T['HZ_DELHI_METRO'] = (
    "Delhi grew from under two million people at independence to one of the largest cities on Earth, and its "
    "streets choked on buses, cars and smoke. Work on a metro began in 1998, and on 24 December 2002 the first line "
    "was opened, an elevated stretch from Shahdara to Tis Hazari. Over the next two decades the network grew by "
    "hundreds of kilometres, underground and on viaducts, and came to carry millions of passengers a day. Its trains "
    "turn their braking energy back into electricity, and in 2007 that system became the first railway project "
    "registered under the Clean Development Mechanism of the Kyoto Protocol, earning carbon credits for the "
    "emissions it saved. Every passenger it carries is one person fewer on the roads, and the air of the city is "
    "the better for it.",
    "Mass transit for a megacity: happiness, health, much cleaner air, gold and extra trade routes. It can only be "
    "begun in a city that is already large.")
T['HZ_MARINA_BARRAGE'] = (
    "Singapore is an island without large rivers and with little room to store rain, and for most of its history it "
    "bought much of its water from its neighbour. Its answer was to turn the city itself into a catchment. The "
    "Marina Barrage, a dam 350 metres long across the mouth of the Marina Channel, was opened on 31 October 2008. It "
    "keeps out the sea and turns the basin behind it into Singapore's fifteenth reservoir, a freshwater lake in the "
    "middle of the business district fed by a catchment of about 10,000 hectares, a sixth of the country. When "
    "heavy rain falls at high tide, its seven great pumps throw the storm water over the barrage into the sea, "
    "protecting the low-lying old town from floods, and the calm basin has become a place for boating and "
    "picnics.",
    "A reservoir in the heart of the city: food, health, happiness, cleaner water, readiness for disasters and "
    "visitors. The city must be on the coast.")
T['HZ_HOSPITALS_OF_JAYAVARMAN'] = (
    "Jayavarman VII, king of the Khmer from 1181 to about 1218 and a devout Mahayana Buddhist, founded 102 "
    "hospitals, arogyasala or houses of health, across his empire. Each had a chapel of the healing Buddha and a "
    "stone charter with the same text, setting out its staff, from doctors and nurses to cooks and the men who "
    "prepared the medicines, and the rice, medicines and other supplies that the royal stores sent to it each year. "
    "The great inscription of the temple of Ta Prohm, of 1186, counts the hospitals; the charter found at Say Fong "
    "near Vientiane says that the king suffered from the illnesses of his subjects more than from his own, because "
    "it is the pain of the people that is the pain of kings. An inscription of Preah Khan adds 121 rest houses with "
    "fire along the royal roads.",
    "A kingdom's network of hospitals: health here and in all your cities, less disease and Great Doctor points.")
T['HZ_AIN_I_AKBARI'] = (
    "The Ain-i-Akbari, the Institutes of Akbar, is the last part of the Akbarnama, the history of the Mughal emperor "
    "Akbar written by his minister Abu'l-Fazl and compiled in the 1590s. It describes an empire in numbers: the "
    "household, the army and the ranks of the nobles, the coinage and prices, and for every province its districts, "
    "crops, revenue and peoples. At its heart is the revenue system that Raja Todar Mal introduced from 1580, the "
    "dahsala: the land was measured, the yields and prices of each crop over ten years were recorded and averaged, "
    "and from them a fixed cash demand for each measure of land was set, so that the peasants knew in advance what "
    "the state would take. Historians still read it as the richest statistical account of any state of its age.",
    "A survey of the realm and its revenue: more gold, cheaper administration and Great Statesman points.")
T['HZ_PLANNING_COMMISSION'] = (
    "On 15 March 1950, a few weeks after India became a republic, a resolution of the government set up the "
    "Planning Commission, with the Prime Minister, Jawaharlal Nehru, as its chairman, to assess the resources of the "
    "country and draw up plans for their most effective use. Its First Five-Year Plan, from 1951, put irrigation and "
    "farming first; the second, from 1956, built on the model of the statistician Prasanta Chandra Mahalanobis, "
    "turned the state to steel mills, dams, power stations and heavy machinery. Through twelve five-year plans the "
    "Commission decided where the public investment of the country went, until a new body replaced it on 1 January "
    "2015. Its plans built much of the heavy industry of modern India.",
    "Planned industry: more production in this city, research and Great Engineer points.")
T['HZ_GROSS_NATIONAL_HAPPINESS'] = (
    "In the 1970s Bhutan began to say that the purpose of government is the happiness of its people rather than the "
    "growth of their income, and that Gross National Happiness matters more than Gross National Product. In January "
    "2008 the Planning Commission of the country was renamed the Gross National Happiness Commission and charged "
    "with weighing every policy and five-year plan against that aim, and the constitution adopted that July directs "
    "the state to promote the conditions that will enable the pursuit of Gross National Happiness. Bhutan's "
    "researchers built an index from a national survey that weighs nine domains of life, among them health, "
    "education, the use of time, community, culture, good government and the living environment. In 2011 the "
    "General Assembly of the United Nations, on Bhutan's initiative, invited all countries to give more weight to "
    "happiness and well-being in measuring their development.",
    "Government measured by well-being: happiness here and in all your cities, and culture.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_IRON_PILLAR_OF_DELHI'] = (
    "A tall dark iron column with a bell-shaped capital, standing alone on a stone courtyard.",
    "A sunlit courtyard of red sandstone ruins with carved colonnades; in its centre a slender dark iron pillar "
    "about seven metres high with a fluted bell capital, its smooth shaft barely rusted; a few visitors in the "
    "shade of the arches.",
    "Charcoal iron, warm red sandstone, pale Delhi sky; calm, timeless.")
A['HZ_AJANTA_CAVES'] = (
    "A carved cave entrance with a horseshoe-shaped window in a cliff face.",
    "A curving cliff above a green river gorge, its face cut with a row of pillared cave fronts; in the foreground, "
    "inside one dim hall, wall paintings in ochre, green and lapis of crowned figures and elephants glow in a shaft "
    "of light.",
    "Ochre, earth red, malachite green and lapis blue in cave shadow; reverent, rich.")
A['HZ_GRAND_ANICUT'] = (
    "A long low stone weir across a river with water pouring over it.",
    "A broad brown river in flood season pouring over a long, low weir of rough grey stones; beyond, channels lead "
    "off into bright green rice fields and palm groves; a few people stand on the stone crest.",
    "River brown, stone grey and vivid paddy green; abundant, steady.")
A['HZ_KAILASA_TEMPLE'] = (
    "A tiered stone temple tower standing inside a deep rectangular pit cut into a hillside.",
    "Seen from the rim of the cliff: a huge pyramidal temple carved from dark basalt stands in a vast pit cut down "
    "into the rock, ringed by galleries cut into the pit walls; stone elephants at its base; tiny figures of "
    "pilgrims in the courtyard.",
    "Dark grey basalt, warm evening light, dry gold grass; monumental, awed.")
A['HZ_RANI_KI_VAV'] = (
    "Steep flights of steps descending between carved pillared galleries to dark water.",
    "Looking down a long stepwell: tier after tier of pillared pavilions and stairways step down into the earth, "
    "every wall covered with rows of carved figures, to a still green pool of water far below; soft light falls "
    "from above.",
    "Honey sandstone, deep shadow, jade water; cool, intricate.")
A['HZ_PARAKRAMA_SAMUDRA'] = (
    "A wide calm lake held by a long grassy embankment, with a stone sluice.",
    "A vast still reservoir stretching to the horizon under a monsoon sky, a long earthen embankment with a stone "
    "sluice gate in the foreground; below it, terraced rice fields and the white dome of a stupa among trees.",
    "Silver water, green paddies, white stupa, grey monsoon cloud; serene, wide.")
A['HZ_ANANDA_TEMPLE'] = (
    "A white temple with stepped terraces and a gilded pointed spire.",
    "A white cross-shaped temple with stepped roofs and a tall gilded spire rising over a dusty plain dotted with "
    "hundreds of brick stupas; a hot-air haze at dawn; in an inset of the inner corridor, a towering gilded "
    "standing Buddha in a tall niche.",
    "White, gold and dusty rose brick under pale dawn; peaceful, devout.")
A['HZ_TEMPLE_OF_LITERATURE'] = (
    "A stone tortoise carrying an upright inscribed stele on its back.",
    "A quiet courtyard of a Vietnamese temple with red-lacquered gates and tiled roofs; rows of stone tortoises "
    "each carry an upright stele carved with columns of characters (unreadable); a square pond and old trees; a "
    "few scholars in blue robes.",
    "Lacquer red, grey stone, moss green, ink black; scholarly, still.")
A['HZ_SHALIMAR_GARDENS'] = (
    "A marble pavilion in a long pool with fountains in a row.",
    "A walled Mughal garden on three terraces: long canals with rows of fountains, a marble water cascade between "
    "terraces, a pavilion in a great tank, red sandstone walls and tall cypress and fruit trees, in golden late "
    "afternoon light.",
    "Red sandstone, white marble, turquoise water, green cypress; refined, joyful.")
A['HZ_PUNAKHA_DZONG'] = (
    "A white fortress-monastery with a red band and golden roof crowning, between two rivers.",
    "A great white dzong with sloping walls, a band of deep red under its roofs and golden pinnacles, set on a "
    "spit of land where two blue-green mountain rivers meet; a covered wooden bridge, purple jacaranda trees and "
    "forested hills behind.",
    "Whitewash, maroon, gold and glacier blue; serene, majestic.")
A['HZ_AYUTTHAYA'] = (
    "A tall Khmer-style corn-cob temple tower beside a river with a junk sailing past.",
    "A river capital at its height: tall corncob-shaped temple towers and gilded roofs on an island, the river "
    "crowded with Chinese junks, Dutch and Portuguese ships and royal barges; foreign trading houses along the "
    "banks.",
    "Brick red, gold, river brown and green palms; busy, prosperous.")
A['HZ_GANGES_CANAL'] = (
    "A broad canal crossing a valley on a long arched masonry aqueduct.",
    "A wide canal carried over a dry riverbed on a long brick aqueduct of many arches, with great stone lions at "
    "its end; fields on both sides; a bullock cart on the bank and distant blue Himalayan foothills.",
    "Brick red, canal blue-green, dusty gold fields; grand, practical.")
A['HZ_CHHATRAPATI_SHIVAJI_TERMINUS'] = (
    "A Gothic railway station with pointed arches and a large central dome.",
    "A grand Victorian Gothic railway terminus in yellow and grey stone with pointed arches, turrets and a high "
    "ribbed central dome topped by a statue; a busy street and a steam train under the train shed beside it at "
    "evening.",
    "Honey stone, grey trim, sky blue and lamp gold; bustling, proud.")
A['HZ_KUTHODAW_PAGODA'] = (
    "Rows of small white shrines around a golden stupa.",
    "Seen from a hillside: a golden bell-shaped stupa surrounded by hundreds of small white shrines in neat rows, "
    "each sheltering an upright marble slab; palm trees and a hill with stairways behind.",
    "Gleaming gold, chalk white, palm green, clear blue sky; ordered, devout.")
A['HZ_THUMBA_ROCKET_STATION'] = (
    "A slim white sounding rocket rising from a palm grove by the sea.",
    "A slim white two-stage rocket rising on a bright flame from a coconut grove on a sandy shore; a small old "
    "church with a white facade nearby; fishing boats pulled up on the beach and onlookers watching.",
    "Palm green, sand, white rocket, tropical blue; hopeful, pioneering.")
A['HZ_ISTIQLAL_MOSQUE'] = (
    "A large white dome on a square hall with a single slender minaret.",
    "A vast modern mosque of white marble and steel with a great white dome and one tall slender minaret, a broad "
    "courtyard filled with worshippers in white; across the street the twin spires of a neo-Gothic cathedral; a "
    "tropical city skyline.",
    "White marble, steel grey, soft green and blue sky; calm, generous.")
A['HZ_JATIYA_SANGSAD_BHABAN'] = (
    "A massive concrete block pierced by a huge circle and triangle, reflected in water.",
    "A monumental group of concrete volumes with bands of white marble, cut by enormous circular and triangular "
    "openings, rising from a still lake that mirrors it; evening sun turns the concrete gold.",
    "Concrete grey, white marble, gold light, mirror water; solemn, modern.")
A['HZ_GLOBAL_VIPASSANA_PAGODA'] = (
    "A golden bell-shaped pagoda with a tall spire on a broad white base.",
    "A huge golden pagoda in the shape of a bell with a soaring spire, on white terraces by the sea at sunrise; "
    "inside, in an inset, a vast pillarless domed hall where rows of people sit in silent meditation.",
    "Gold, white, sea blue and soft dawn pink; quiet, luminous.")
A['HZ_DELHI_METRO'] = (
    "A modern metro train on a curving elevated viaduct.",
    "A sleek steel metro train glides along a curving concrete viaduct above a crowded city avenue; below, "
    "traffic and street life; in the distance a red sandstone Mughal monument under a hazy sky clearing to blue.",
    "Steel silver, metro red and blue, warm city tones; modern, lively.")
A['HZ_MARINA_BARRAGE'] = (
    "A low dam with gates separating a calm freshwater bay from the sea.",
    "A long low dam with steel gates and a grassy roof garden where families fly kites, holding a calm freshwater "
    "bay on one side against the sea on the other; a modern city skyline behind the bay.",
    "Sea blue, fresh green, steel and white; clean, safe.")
A['HZ_HOSPITALS_OF_JAYAVARMAN'] = (
    "A small laterite chapel with a single tower behind a stone enclosure wall.",
    "A Khmer hospital compound in a forest clearing: a small sandstone chapel tower in a walled court, thatched "
    "wards of wood around it, attendants carrying jars and baskets of herbs to patients; a carved inscribed stele by "
    "the gate (unreadable).",
    "Laterite red, sandstone grey, forest green; caring, gentle.")
A['HZ_AIN_I_AKBARI'] = (
    "An open illuminated manuscript with a measuring rope coiled beside it.",
    "A Mughal court office: scribes on carpets compile great ledgers by lamplight, while through the arches "
    "surveyors with measuring ropes and bamboo rods mark out fields; an illuminated book lies open in front.",
    "Saffron, deep green, gold leaf and ink; orderly, learned.")
A['HZ_PLANNING_COMMISSION'] = (
    "A blueprint of a dam and a steel mill on a desk.",
    "A plain government hall of the 1950s: officials and engineers bend over a long table covered with maps, charts "
    "and blueprints of a dam and a steel mill; through tall windows a new dam and smoking chimneys stand far away.",
    "Khaki, blueprint blue, white paper and steel grey; earnest, hopeful.")
A['HZ_GROSS_NATIONAL_HAPPINESS'] = (
    "A white prayer-flag mast with a gentle smile-shaped arc of mountains behind.",
    "A Himalayan valley of terraced fields and white farmhouses with painted windows; villagers answering a "
    "surveyor with a notebook in a sunny courtyard; prayer flags on a ridge and snow peaks beyond.",
    "Snow white, terrace green, prayer-flag colours, clear blue; content, gentle.")


# place of each wonder for the painter (ART_BRIEF_R11 4: every brief starts "era; place;")
PLACE = {
    'HZ_IRON_PILLAR_OF_DELHI': 'Mehrauli, Delhi, India', 'HZ_AJANTA_CAVES': 'Ajanta, Maharashtra, India',
    'HZ_GRAND_ANICUT': 'Kaveri river near Tiruchirappalli, Tamil Nadu, India',
    'HZ_KAILASA_TEMPLE': 'Ellora, Maharashtra, India', 'HZ_RANI_KI_VAV': 'Patan, Gujarat, India',
    'HZ_PARAKRAMA_SAMUDRA': 'Polonnaruwa, Sri Lanka', 'HZ_ANANDA_TEMPLE': 'Bagan, Myanmar',
    'HZ_TEMPLE_OF_LITERATURE': 'Hanoi, Vietnam', 'HZ_SHALIMAR_GARDENS': 'Lahore, Pakistan',
    'HZ_PUNAKHA_DZONG': 'Punakha, Bhutan', 'HZ_AYUTTHAYA': 'Ayutthaya, Thailand',
    'HZ_GANGES_CANAL': 'Haridwar and Roorkee, India', 'HZ_CHHATRAPATI_SHIVAJI_TERMINUS': 'Mumbai, India',
    'HZ_KUTHODAW_PAGODA': 'Mandalay, Myanmar', 'HZ_THUMBA_ROCKET_STATION': 'Thumba, Kerala, India',
    'HZ_ISTIQLAL_MOSQUE': 'Jakarta, Indonesia', 'HZ_JATIYA_SANGSAD_BHABAN': 'Dhaka, Bangladesh',
    'HZ_GLOBAL_VIPASSANA_PAGODA': 'Gorai, Mumbai, India', 'HZ_DELHI_METRO': 'Delhi, India',
    'HZ_MARINA_BARRAGE': 'Singapore', 'HZ_HOSPITALS_OF_JAYAVARMAN': 'Khmer Empire, Cambodia',
    'HZ_AIN_I_AKBARI': 'Mughal India', 'HZ_PLANNING_COMMISSION': 'New Delhi, India',
    'HZ_GROSS_NATIONAL_HAPPINESS': 'Bhutan',
}


# ------------------------------------------------------------------ writers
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
    nw = b['cls'] == 'NW'
    b['cost'], b['tech_used'], b['gx'], b['cc'], b['era'], b['prov'] = cost_of(b)
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t),
         tagline(3, 'iMaxPlayerInstances' if nw else 'iMaxGlobalInstances', 1), '\t\t\t<MapCategoryTypes>']
    for c in EARTH:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tagline(3, 'fVisibilityPriority', 1), tagline(3, 'PrereqTech', b['tech_used'])]
    if b.get('river'):
        L.append(tagline(3, 'bRiver', 1))
    if b.get('coast'):
        L.append(tagline(3, 'bWater', 1))
    if b.get('pop'):
        # ONE-TIME gate (PRIMER 4.1): the city needs more than N citizens while it is being built
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
              tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'), tagline(5, 'Constant', b['pop']),
              '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    L.append(tagline(3, 'iCost', b['cost']))
    mods = (1, 0, 0, 1) if nw else (2, 0, 1, 2)
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     mods):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 100))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    if b.get('riverfood'):
        L += vec('RiverPlotYieldChanges', 'iYield', (b['riverfood'], 0, 0))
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
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    L.append(tagline(3, 'iAsset', 6 if nw else 10))
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if nw:
        L.append(tagline(3, 'bNeverCapture', 1))
    else:
        L.append(tagline(3, 'iConquestProb', 100))
        L.append(tagline(3, 'bNukeImmune', 1))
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
    assert len(set(b['tech'] for b in B)) == len(B), 'one wonder per technology'
    for b in B:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)

    nww = sum(1 for b in B if b['cls'] == 'WW')
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch PB (round 11 "Grandeur"): wonders of South and Southeast Asia, %d World '
          'Wonders and %d National Wonders. Generated by _work/gen_pb.py - do not edit by hand. -->'
          % (nww, len(B) - nww),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PB_CIV4BuildingInfos.xml'), bx)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PB_CIV4GameText.xml'), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in B:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        what = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
        pre = '%s; %s; ' % (b['era'].replace('C2C_ERA_', '').capitalize(), PLACE[b['key']])
        icon, splash = pre + icon, pre + splash
        rows.append('\t'.join((i, 'icon', b['name'], icon + ' ' + pal +
                               ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'], splash + ' ' + pal + ' %s splash; no readable text.' % what)))
    write(os.path.join(OUT, 'art_PB.tsv'), rows + [''])

    md = ['| name | Type | class | technology (live col / cost col) | era | cost | effect |',
          '|---|---|---|---|---|---|---|']
    for b in B:
        md.append('| %s | BUILDING_%s | %s | %s (%s / %s) | %s | %d | %s |' % (
            b['name'], b['key'], b['cls'], b['tech_used'], b['gx'], b['cc'], b['era'].replace('C2C_ERA_', ''),
            b['cost'], b['effect']))
    write(os.path.join(HERE, 'table_pb.md'), md + [''])

    print('PB: %d World Wonders, %d National Wonders written (technology source: %s)' % (nww, len(B) - nww,
                                                                                       PLAN_SRC))
    for b in B:
        if b['prov']:
            print('PROVISIONAL: %s (fallback %s)' % (b['tech'], b['tech_used']))
    for b in B:
        print('%-36s %s %-30s x%-4s cc%-3s cost %6d  pedia %3d words  strat %2d words' % (
            b['key'], b['cls'], b['tech_used'], b['gx'], b['cc'], b['cost'], len(T[b['key']][0].split()),
            len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
