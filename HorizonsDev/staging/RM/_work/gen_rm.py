# -*- coding: ascii -*-
"""Generator for Horizons batch RM (round 11 "Grandeur"): the thread "the Trek" - colonisation and migration.

    python gen_rm.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RM_CIV4BuildingInfos.xml       7 ordinary buildings (2 orbital), 3 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RM_CIV4UnitInfos.xml           2 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RM_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RM_CIV4GameText.xml   buildings, units, the four texts of the 6 technologies
  techs_RM.tsv, art_RM.tsv, rehome_RM.tsv, gp_names_RM.tsv, hints_RM.json, _work\\items_RM.tsv, _work\\diff_RM.txt
Edit here and re-run; never hand-edit the generated files. notes_RM.md is written by hand.
Patterns: round 11 batch RW (gen_rw.py) and RY (gen_ry.py); units as round 8's MC.

Prices (ROUND11_GUIDE 4.2): TECH_PLAN_R11.tsv (round 11, thread RM) is read at EVERY run; a technology not yet in the
plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed. Until the marker content\\r11\\TECH_PLAN_R11.final exists a must row missing from
the plan is a draft technology (DECISIONS_R11 9); after it, a missing row stops the run ("dropped") and a placed
spare row of RM stops it until it has a TECHS row and a building.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RM))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
TRADITION = 'PROMOTION_HZ_TRADITION_TREK'     # the capstone's free promotion; batch NA writes it (DECISIONS_R11 9)


def tradition_known():
    """USE_TRADITION switch (DECISIONS_R11 9): on when the promotion is live or staged by NA"""
    if TRADITION in set(R.get('types') or []):
        return True
    d = os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons')
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.endswith('.xml') and ('<Type>%s</Type>' % TRADITION) in io.open(os.path.join(d, f), encoding='utf-8',
                                                                                  errors='replace').read():
                return True
    return False


USE_TRADITION = tradition_known()


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RM')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RM')
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
FINAL = os.path.isfile(PLAN_FINAL)
if FINAL:      # review: after the marker only the plan counts (dropped musts out, the placed spare Guest Work in)
    MUST = sorted(PLAN_ROWS)
GRID_X = dict((d['type'], float(d['x_new'])) for d in read_tsv(GRID) if d.get('x_new', '').strip())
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
        return int(float(PLAN_ROWS[tech]['cost_col']))
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_col(tech):
    """column on the NEW grid (plan x_new / grid_after.tsv); a draft-only technology: None"""
    if tech in PLAN_ROWS:
        return float(PLAN_ROWS[tech]['x_new'])
    return GRID_X.get(tech)


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    if t in PLAN_ROWS and PLAN_ROWS[t].get('required_by', '').strip():
        return [tech_name(x.split(':')[0]) for x in PLAN_ROWS[t]['required_by'].split()]
    return [tech_name(x) for x in re.findall(r'TECH_[A-Z0-9_]+', DRAFT_ROWS[t]['to'])]


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


# ------------------------------------------------------------------ XML value helpers (RW / CL pattern)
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


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


# Review 2026-11-28 (r11-rev-t2): the final plan DROPPED Mass Emigration and Refugee Protection (DECISIONS_R11 18) and
# placed the spare Guest Work (Atomic). Their content moved to Guest Work (the thread's only technology after the
# Medieval era and before space); their texts went; the Ellis Island re-home was withdrawn.
DC, FS, DI, GW, FP = ('TECH_HZ_DAUGHTER_COLONIES', 'TECH_HZ_FRONTIER_SETTLEMENT', 'TECH_HZ_DIASPORAS',
                      'TECH_HZ_GUEST_WORK', 'TECH_HZ_FOUNDER_POPULATIONS')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[DC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_GOLD:2;FLAVOR_CULTURE:2', '',
    'Plato, Phaedo 109a-b, trans. Harold North Fowler, Plato in Twelve Volumes vol. 1 (Loeb, 1966); 109a and 109b read at the Perseus Digital Library (review 2026-11-28: quote completed from the source)',
    "From the eighth century BC the trading cities of the Mediterranean founded new cities overseas. Phoenician Tyre "
    "planted Kition on Cyprus, Gadir beyond the Pillars of Heracles and, by tradition in 814 BC, Carthage. A Greek "
    "city sent out its colonists under a founder, the oikistes, who usually asked the oracle of Apollo at Delphi "
    "first. Euboeans settled on the island of Pithekoussai off the bay of Naples in the eighth century BC, Corinthians "
    "founded Syracuse in the 730s BC and Phocaeans Massalia around 600 BC, and Miletus was credited with dozens of colonies around "
    "the Black Sea. Each colony was a free city of its own, tied to its mother city by cult and kinship, and new towns "
    "such as Megara Hyblaea in Sicily were among the first Greek towns laid out on a regular plan. The land was rarely "
    "empty: Thucydides records that the founder of Syracuse first drove the Sicels from the island where he built, "
    "and colonists fought, traded and married with the peoples around them for centuries. The sea routes of the "
    "colonists widened the Greek picture of the world, and the first Greek maps were drawn in Miletus.",
    '"I believe that the earth is very large and that we who dwell between the pillars of Hercules and the river '
    'Phasis live in a small part of it about the sea, like ants or frogs about a pond." - Plato',
    "Daughter Colonies bring the Founder's Heroon, the Oikistes and the Valley of the Temples",
    'A Greek trading ship with a single square sail approaching a rocky headland where a small temple stands. Sea '
    'blue, ochre sail and white stone.')
TECHS[FS] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:2;FLAVOR_MILITARY:2', 'iFeatureProductionModifier:10',
    'Helmold of Bosau, Chronica Slavorum (c. 1170), book I, on Count Adolf II settling Wagria (1143), in the '
    'English wording printed in Wikipedia "Wagria" (read 2026-11-28; translator not named). Review: the earlier '
    'Tschan wording could not be found on any page and was replaced by this passage of the same chapter',
    "In the High Middle Ages lords and kings who held empty, wasted or newly won land competed for settlers. From the "
    "twelfth century German princes, bishops and monasteries recruited peasants from Flanders, Holland and the "
    "German west for the lands east of the Elbe. Agents called locators led the settlers, laid out villages and towns "
    "and were paid with a hereditary office; the settlers were promised land at fixed rents, years free of dues and "
    "their own law, and hundreds of towns from Silesia to Lithuania received the law of Magdeburg, Krakow among them "
    "in 1257. In Iberia the Christian kingdoms resettled the frontier of the Reconquista with town charters, the "
    "fueros and cartas pueblas, that granted settlers freedoms and land in return for defence. In China soldiers and "
    "settlers had farmed state land on the frontiers since the Han, in the system called tuntian. Frontier settlement "
    "was often conquest by other means: in Prussia it followed the crusade of the Teutonic Order against the Old "
    "Prussians, and in Andalusia the flight and expulsion of much of the Muslim population. Town charters spread "
    "with the settlers.",
    '"Then a countless number of people from different tribes left, took their families and possessions with them '
    'and went with Count Adolf in Wagria to take possession of their promised land." - Helmold of Bosau',
    "Frontier Settlement brings the Tuntian Garrison Farm and the Biertan Fortified Church",
    'A wooden plough and a bundle of grain in front of a sealed parchment charter with a red wax seal. Wood brown, '
    'straw gold and red.')
TECHS[DI] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_CULTURE:3;FLAVOR_GROWTH:2', '',
    'Psalm 137, verse 1, King James Version (1611)',
    "A diaspora is a people living scattered among others while keeping its ties across distance. Expulsions created "
    "several in the early modern age, and those driven out paid dearly. The Jews expelled from Spain in 1492, and "
    "those forced to convert in Portugal in 1497, lost homes and goods and settled in the Ottoman Empire, where "
    "Salonica became a great Sephardic city, and later in Livorno, Amsterdam, London and the Americas. In 1604 and "
    "1605 Shah Abbas I of Persia deported hundreds of thousands of Armenians from the Araxes valley, and thousands "
    "died at the river crossing alone; the merchants of Julfa were resettled at his capital Isfahan, where their new "
    "suburb, New Julfa, became the centre of a trading network that reached from Amsterdam to Manila. After Louis XIV "
    "revoked the Edict of Nantes in 1685, Huguenots left France in their hundreds of thousands. Rulers who wanted "
    "their skills and capital granted such refugees toleration and privileges. Scattered communities trusted "
    "one another across borders through kinship, letters and their own courts, and in 1688 Joseph de la Vega, a "
    "Sephardic merchant of Amsterdam, published Confusion of Confusions, the first study of the Amsterdam stock "
    "exchange and its shareholders.",
    '"By the rivers of Babylon, there we sat down, yea, we wept, when we remembered Zion." - Psalm 137',
    "Diasporas bring the Diaspora Merchants' Hall, the Julfan Merchants and the Portuguese Synagogue",
    'A bundle of sealed letters tied with string lying on a small merchant\'s chest with brass corners, a ship\'s '
    'silhouette behind. Brown leather, brass and paper cream.')
TECHS[GW] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'Max Frisch, essay Ueberfremdung 1 (1965), English wording as printed in Wikipedia "Max Frisch" (read 2026-11-28); year from de.wikipedia "Gastarbeiter"',
    "After the Second World War the growing industrial economies ran short of hands and recruited workers "
    "abroad for a limited time. The United States and Mexico began the Bracero Program in 1942, and until "
    "1964 it brought millions of Mexican contract workers north to farms and railways. West Germany signed "
    "recruitment agreements with Italy in 1955 and then with Spain, Greece, Turkey and other countries, and "
    "the Netherlands, Belgium, Switzerland, Austria and the Nordic countries ran programmes of their own. The "
    "workers were meant to rotate: to come for a season or a few years, send their wages home and leave "
    "again; recruits from Turkey, Morocco and Tunisia had at first to be unmarried, pass a health check and "
    "go home after two years. Many lived in labour camps with few rights and did the hardest and worst-paid "
    "work, and many braceros never received the savings deducted from their pay. When West Germany stopped "
    "recruiting in 1973, many of the workers stayed and brought their families. Many states of the Arabian "
    "Peninsula later hired contract labour under kafala, a sponsorship system that binds a worker's residence "
    "and employment to one employer.",
    '"A small master nation sees itself in danger: workers have been called and human beings are coming." - Max Frisch',
    "Guest Work brings the Labour Recruitment Office, the Remittance Office, the Refugee Reception Centre and the "
    "Hamburg Emigrant Halls, the capstone of the Trek",
    'A worn cardboard suitcase tied with string standing on a railway platform beside a factory gate with a '
    'numbered work pass. Brown cardboard, grey concrete and yellow pass.')
TECHS[FP] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:4', '',
    'J.-M. Salotti, "Minimum Number of Settlers for Survival on Another Planet", Scientific Reports 10, 9700 (2020), '
    'abstract',
    "How many people does a new world need? Population genetics and demography answer in numbers. A small founding "
    "group carries only part of the genetic variety of the people it left, and over the generations chance and "
    "inbreeding can thin it further; conservation biologists had learned the same lesson from small populations of "
    "animals. For a voyage of centuries the anthropologist John Moore argued that about 160 people living by rules "
    "of kinship and marriage could keep a normal family life on board, while Cameron Smith's model asked for a "
    "population in the tens of thousands to be safe against epidemics and disasters. In 2018 Frederic Marin and "
    "Camille Beluffi simulated births, deaths and marriages on a ship bound for the nearest star to compute the "
    "smallest crew that could arrive healthy. For a settlement on Mars, "
    "Jean-Marc Salotti calculated in 2020 that about 110 people could survive if they shared their work cleverly. "
    "Banks of frozen cells could add variety without adding mouths to feed. Worldship and generation-ship designs are "
    "drawn up around such numbers.",
    '"The minimum number of settlers has been calculated and the result is 110 individuals." - Jean-Marc Salotti',
    "Founder Populations bring the Settler Exchange and the Colony Demography Institute for space cities",
    'A small branching family tree of glowing dots inside a ring-shaped habitat outline against black space. Teal, '
    'white and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Daughter Colonies (Ancient)
B(key='HZ_FOUNDERS_HEROON', kind='REG', name="Founder's Heroon", tech=DC, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1), ('iTradeRoutes', 1)],
  props=[], flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 trade route, +2 culture, +1 happy',
  pedia="A Greek colony honoured the man who had led its settlers out and divided its land as a hero. When he died "
        "the founder was buried not outside the walls like other people but inside the city, beside the market "
        "place, and the citizens brought him sacrifices every year. The poet Pindar sang of Battus, the founder of "
        "Cyrene, lying apart in death at the end of the agora. The honour was political as well as religious. In 422 "
        "BC the people of Amphipolis, who had broken with Athens, buried the Spartan general Brasidas, killed while "
        "defending them, in front of their agora, made him their founder with yearly games and sacrifices, and "
        "pulled down the memorials of the Athenian Hagnon, who had actually founded the town fifteen years before.",
  strategy="The founder's tomb-shrine ties a young city to its mother city with trade and gives it pride and culture. "
           "The Valley of the Temples needs one in its city.",
  icon='A small stone shrine with two columns and a pediment standing over a grave slab, a laurel wreath on the '
       'slab. Pale limestone and laurel green.',
  splash=None)

B(key='HZ_VALLEY_OF_THE_TEMPLES', kind='WW', name='Valley of the Temples', tech=DC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_FOUNDERS_HEROON']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(3, 0, 6))] + culture_doubling(1) + [('iTradeRoutes', 1)],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=True, power=0,
  summary='+3 happy, +3 gold, +6 culture (doubles), +1 trade route, Great Artist points, tourism 4; needs pop 5 and '
          "a Founder's Heroon",
  pedia="Akragas on the south coast of Sicily was founded around 580 BC by colonists from Gela, itself a colony of "
        "Rhodes and Crete. Rich from its farmland and its trade with Carthage, the city built a row of Doric temples "
        "along the ridge of its southern wall. The temple now called the Temple of Concordia, of about 440 BC, "
        "survives almost whole because it was made into a church in the sixth century AD. The Temple of "
        "Olympian Zeus, probably begun after the Greek victory over Carthage at Himera in 480 BC, was among the largest Doric "
        "temples ever planned, with giant stone figures of men standing between its columns; it was never finished. "
        "The poet Pindar called Akragas the fairest of mortal cities. Carthage sacked it in 406 BC. The temples "
        "have been a World Heritage Site since 1997.",
  strategy="The temples of a rich colony make its city a place of pride, art and pilgrimage. It needs a Founder's "
           "Heroon.",
  icon='A honey-coloured Doric temple with its pediment intact on a ridge among olive trees. Golden stone, olive '
       'green and blue sky.',
  splash='Sicily in the fifth century BC: on a long ridge above the sea a row of honey-coloured Doric temples glows in '
         'the late afternoon sun, the nearest one with painted pediment and bronze roof ornaments, pilgrims with '
         'garlands climbing a path between almond trees, and the blue sea beyond. Gold, almond white and deep blue.')

# ------------------------------------------------------------------ Frontier Settlement (Medieval)
B(key='HZ_TUNTIAN_GARRISON_FARM', kind='REG', name='Tuntian Garrison Farm', tech=FS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(2, 1)), ('iMilitaryProductionModifier', 10)],
  props=[], flav=[('GROWTH', 4), ('MILITARY', 2)],
  summary='+2 food, +1 production, +10 percent military production',
  pedia="Feeding an army on a distant frontier was costly, so Chinese states made the garrisons grow their own grain. "
        "Under the Han, soldiers and settlers were placed on state land along the northwestern frontier, and the "
        "warlord Cao Cao extended the system to landless peasants and refugees in northern China from 196 AD, "
        "giving them land and oxen in return for more than half of the harvest; the granaries filled in this way carried his armies "
        "through the wars at the end of the Han. Later dynasties revived the military farms, and under the Ming the "
        "hereditary soldier families of the guard system farmed fields near their posts. A garrison farm put "
        "soldiers, settlers and granaries on the same ground and held a border by living on it.",
  strategy="Soldiers who farm their own fields feed the city and its garrison and make troops quicker to raise. "
           "Build it in frontier cities that must feed an army.",
  icon='A small walled farm compound with a watchtower, rice fields in front and a stack of spears by the gate. '
       'Green fields, earth brown and grey tiles.',
  splash=None)

B(key='HZ_BIERTAN_FORTIFIED_CHURCH', kind='WW', name='Biertan Fortified Church', tech=FS, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6)],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 5))] + culture_doubling(1) +
      [('iDefense', 25), ('YieldChanges', yields(0, 2))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('MILITARY', 2), ('GROWTH', 2)],
  nuke=True, power=0,
  summary='+2 happy, +2 gold, +5 culture (doubles), +2 production, +25 percent city defence, Great Engineer points, '
          'tourism 3; needs pop 6',
  pedia="In the twelfth century King Geza II of Hungary invited settlers from the Low Countries, the Moselle and the Rhineland, later known "
        "as the Transylvanian Saxons, to hold the southern frontier of Transylvania, and in 1224 King Andrew II "
        "confirmed their self-government in a charter, the Andreanum. Their villages lay on the road of Ottoman and "
        "Tatar raids, so they turned their churches into strongholds with rings of walls and towers in which the "
        "villagers could shelter with their stores. The church of Biertan, a late Gothic hall church built from 1486 "
        "to 1524 inside three rings of walls, is the grandest of them. From 1572 to 1867 it was the seat of the "
        "Lutheran bishops of the Saxons. A small room in one of its towers is said to have held quarrelling couples "
        "until they made peace. It belongs to the World Heritage Site of the villages with fortified churches.",
  strategy="A settlers' church built as a fortress makes its city hard to take and proud of its culture. It needs a "
           "city of some size.",
  icon='A tall Gothic church on a hilltop enclosed by two rings of stone walls with square towers. Grey stone, red '
       'roof tiles and green hill.',
  splash='Transylvania around 1530: on a green hill above a village of tiled houses a tall late Gothic church rises '
         'inside rings of stone walls and towers, villagers driving carts loaded with grain through the gate while '
         'a watchman looks out from the highest tower. Grey stone, terracotta roofs, autumn gold.')

# ------------------------------------------------------------------ Diasporas (Renaissance)
B(key='HZ_DIASPORA_MERCHANTS_HALL', kind='REG', name="Diaspora Merchants' Hall", tech=DI, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 20)],
  props=[], flav=[('GOLD', 5), ('CULTURE', 1)],
  summary='+1 trade route, +20 percent yield of foreign trade routes, +2 gold, +1 culture',
  pedia="A merchant diaspora worked like one great firm without a head office. The Armenian merchants of New Julfa "
        "sent young agents abroad with goods and capital on contracts that shared the profit, and the agents wrote "
        "home in their own dialect of Armenian from Venice, Amsterdam, Moscow, Madras and Manila; quarrels were "
        "judged by the merchants' own assembly in Julfa. Sephardic families in Amsterdam, Livorno, London and the "
        "Caribbean traded with cousins in the Ottoman ports, and Chinese merchants from Fujian did the same across "
        "the South China Sea. A merchants' hall was the meeting place of such a community in a foreign port: a "
        "counting room, lodgings for travellers, a place to send letters and settle disputes, often with a school "
        "and a house of prayer beside it.",
  strategy="A hall for a trading community from abroad brings more trade routes and makes trade with foreign cities "
           "pay better. The Portuguese Synagogue needs one in its city, and the Hamburg Emigrant Halls need two.",
  icon='A narrow merchant house with a stepped gable and a hoist beam, bales and a small chest at its door. Brick '
       'red, white trim and canvas.',
  splash=None)

B(key='HZ_PORTUGUESE_SYNAGOGUE', kind='WW', name='Portuguese Synagogue', tech=DI, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DIASPORA_MERCHANTS_HALL']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(4, 2, 5))] + culture_doubling(1) +
      [('iForeignTradeRouteModifier', 25)],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3), ('EDUCATION', 5)], flav=[('CULTURE', 5), ('GOLD', 3)], nuke=True,
  power=0,
  summary='+2 happy, +4 gold, +2 research, +5 culture (doubles), +25 percent yield of foreign trade routes, Great '
          "Merchant points, tourism 3, education 5; needs pop 7 and a Diaspora Merchants' Hall",
  pedia="The Portuguese Jews of Amsterdam were descendants of families forced to convert in Spain and Portugal, who "
        "had found in the Dutch Republic a place where they could live openly as Jews again. Their three congregations "
        "had merged into one, and on 2 August 1675 the community inaugurated its great synagogue, designed by the "
        "architect Elias Bouman and very large for its time. Its interior is still "
        "lit only by candles in brass chandeliers, and fine sand covers the wooden floor. Beside it the library Ets "
        "Haim, founded in 1616, still keeps its books. The community of merchants, "
        "physicians, printers and scholars that built it took part in the trade of half the world.",
  strategy="The great synagogue of a merchant diaspora brings culture, gold and Great Merchants and makes trade with "
           "foreign cities pay better. It needs a Diaspora Merchants' Hall.",
  icon='A massive square brick building with tall arched windows and a flat roof seen across a cobbled courtyard. '
       'Dark red brick, white window frames and grey sky.',
  splash="Amsterdam in 1675: candlelight from hundreds of candles in great brass chandeliers fills a vast high hall "
         "with tall arched windows and wooden benches, men in black hats and coats gathered around a raised reading "
         "platform, fine sand glittering on the floor. Warm gold candlelight, dark wood and brass.")

# ------------------------------------------------------------------ Guest Work (Atomic; review: the content of the dropped
# Mass Emigration and Refugee Protection, the capstone, and the Labour Recruitment Office written for Guest Work)
B(key='HZ_LABOUR_RECRUITMENT_OFFICE', kind='REG', name='Labour Recruitment Office', tech=GW, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(2))],
  props=[], flav=[('PRODUCTION', 4), ('GROWTH', 2)],
  summary='+4 production, +2 gold',
  pedia="A state that recruited workers abroad had to find, examine and move them by the thousand. Under West "
        "Germany's agreements recruits were chosen in their own countries, and those from Turkey, Morocco and "
        "Tunisia had to pass a health check and an aptitude test for their work before they were given a "
        "contract. Braceros bound for the American fields were inspected by health officials, as many as forty "
        "men to a room after hours of waiting, and sprayed with the insecticide DDT before they were contracted "
        "to growers. A recruitment office matched the orders of factories, mines, farms and building sites with "
        "the names on its lists, arranged papers, travel and first lodgings, and stood between workers who knew "
        "little of the country they were going to and employers who wanted hands rather than neighbours.",
  strategy="Workers recruited abroad fill the factories and building sites of the city and add to its production.",
  icon='A low concrete office with a round clock over its door and a queue of men holding cardboard suitcases '
       'outside. Grey concrete, brown cardboard and white.',
  splash=None)

B(key='HZ_REMITTANCE_OFFICE', kind='REG', name='Remittance Office', tech=GW, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(5)), ('iHappiness', 1)],
  props=[], flav=[('GOLD', 5), ('GROWTH', 1)],
  summary='+5 gold, +1 happy',
  pedia="For emigrants and guest workers alike the first duty in a new country was to send money home. In the age of "
        "the great migrations letters from abroad carried banknotes and prepaid tickets for brothers, wives and "
        "parents, and in villages from Ireland and Italy to Poland and southern China the money paid rents, bought "
        "land, built houses and paid for the next passage; in the twentieth century the wages of guest workers did the "
        "same for villages in Turkey, Yugoslavia and Mexico. Post offices, banks, shipping agents and emigrant "
        "societies handled the flow, and some governments organised it themselves so that the savings would reach "
        "families safely and cheaply. A remittance office in a market town counted the money in, exchanged it, paid "
        "it out and often wrote and read the letters for families who could not.",
  strategy="Money sent home by emigrants brings gold and contentment to the city. Two of them are needed for the "
           "Hamburg Emigrant Halls.",
  icon='An envelope with foreign stamps half open, a folded banknote and a few coins spilling out on a counter. '
       'Paper cream, banknote green and copper.',
  splash=None)

B(key='HZ_CAPSTONE_TREK', kind='NW', name='Hamburg Emigrant Halls', tech=GW, adv='ADVISOR_GROWTH', capstone='TREK',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_DIASPORA_MERCHANTS_HALL', 2),
                                           ('BUILDING_HZ_REMITTANCE_OFFICE', 2)]))],
  # review: trimmed to the capstone rule exactly (1.5 x own iCost x Atomic median 5.24 = 26.5; was 65.2): 27.0
  # integration r11 (DECISIONS_R11 23): investment = own 3370 + 2 x 380 + 2 x 1685 = 7500; target 1.5 x 7500 x 5.24 /
  # 1000 = 59.0; strengthening lines Heroon +1 -> +3 culture, Merchants' Hall +1 -> +3 gold, Remittance Office
  # +1 -> +4 gold: value 58.2
  eff=[('CommerceChanges', commerce(3, 0, 2)), ('iHappiness', 1),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FOUNDERS_HEROON', (0, 0, 3)),
                                               ('BUILDING_HZ_DIASPORA_MERCHANTS_HALL', (3, 0, 0)),
                                               ('BUILDING_HZ_REMITTANCE_OFFICE', (4, 0, 0))]))],
  gp=('UNIT_MERCHANT', 1), props=[('TOURISM', 2)], flav=[('GROWTH', 5), ('GOLD', 3)], nuke=False, power=0,
  summary="capstone: every Founder's Heroon +3 culture, every Diaspora Merchants' Hall +3 gold, every Remittance "
          'Office +4 gold; +3 gold, +2 culture, +1 happy, Great Merchant points, tourism 2, '
          "Tradition of the Trek for units trained here; needs 2 Diaspora Merchants' Halls and 2 Remittance Offices",
  pedia="From the middle of the nineteenth century to the 1930s more than five million emigrants left Europe through "
        "Hamburg. Because the shipping line had to carry back at its own cost anyone refused entry in America, it "
        "offered to house its passengers before they sailed, and in 1901 the Hamburg-America Line under its director "
        "Albert Ballin opened emigrant halls on the Veddel, a town of its own outside the city with dormitory pavilions, "
        "a great dining hall, washrooms, a church for the two Christian denominations and a synagogue. In 1906 and 1907 "
        "it was enlarged with more lodgings, a reception building and separate kitchens and dining rooms for Jews and "
        "Christians, and it grew to some thirty buildings. Emigrants waited there for days, washed and registered, and "
        "then went aboard. Part of it has been rebuilt as a museum of emigration.",
  strategy="The capstone of the Trek makes every Founder's Heroon, Diaspora Merchants' Hall and Remittance Office you "
           "own earn more and gives units trained in its city the Tradition of the Trek. It needs two halls and two "
           "remittance offices in your empire.",
  icon='Long brick pavilions with steep roofs around a courtyard by a harbour, a steamship funnel behind them. Red '
       'brick, slate grey and harbour blue.',
  splash='Hamburg around 1905: families with bundles and trunks stand in line in a long brick hall with iron roof '
         'trusses while a doctor in a white coat inspects a child, signs on the wall in several alphabets, and through '
         'tall windows the funnels of a steamship rise in the harbour. Brick red, white coats and steel grey.')

B(key='HZ_REFUGEE_RECEPTION_CENTRE', kind='REG', name='Refugee Reception Centre', tech=GW, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(-1, 3, 3)), ('iPopulationgrowthratepercentage', -10)],
  props=[], flav=[('GROWTH', 5), ('CULTURE', 2)],
  summary='city grows 10 percent faster, +3 research, +3 culture, -1 gold',
  pedia="When refugees arrive in numbers they first need a safe place to sleep, food, a doctor and a name on a "
        "register. Reception centres run by governments, the Red Cross and the refugee agency of the United Nations "
        "provide them, hear claims to asylum, trace lost relatives and teach the language and customs of the new "
        "country. Some are tents in a border field, others old barracks or purpose-built villages. The best try to "
        "keep the stay short and to bring people quickly into work, school and ordinary homes, because a camp that "
        "lasts for years turns those who wait in it into prisoners of waiting. Many of those who passed through such "
        "centres became doctors, scientists, artists and founders of businesses in their new countries.",
  strategy="Taking in refugees costs gold, but the city grows faster and gains research and culture from its "
           "newcomers.",
  icon='A row of white tents behind a low fence with a simple field kitchen and a blue flag on a pole. White, '
       'pale blue and grey.',
  splash=None)

# ------------------------------------------------------------------ Founder Populations (Transhuman; orbital)
B(key='HZ_SETTLER_EXCHANGE', kind='REG', name='Settler Exchange', tech=FP, adv='ADVISOR_GROWTH', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 2), ('iHealth', 3), ('CommerceChanges', commerce(8, 0, 10))],
  props=[], flav=[('GROWTH', 5), ('CULTURE', 2)],
  summary='space: +2 happy, +3 health, +8 gold, +10 culture',
  pedia="A small colony can lose its genetic variety within a few generations. A settler exchange keeps it alive by "
        "moving people: young families and single settlers transfer between habitats under an agreed plan, records "
        "of descent warn against marriages between close kin, and newcomers from Earth and other colonies are met "
        "with housing and work. Population geneticists have long known that a few migrants in each generation are "
        "enough to keep small groups from inbreeding; the exchange makes that rule a part of everyday life.",
  strategy="Moving settlers between habitats keeps an orbital city healthy, content and lively. The Colony "
           "Demography Institute needs one in the city.",
  icon='Two ring-shaped habitats linked by a thin arc of small glowing capsules travelling between them. Silver, '
       'teal and black.',
  splash=None)

B(key='HZ_COLONY_DEMOGRAPHY_INSTITUTE', kind='REG', name='Colony Demography Institute', tech=FP,
  adv='ADVISOR_SCIENCE', cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SETTLER_EXCHANGE']))],
  eff=[('CommerceChanges', commerce(6, 14)), ('iHealth', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[], flav=[('SCIENCE', 5), ('GROWTH', 2)],
  summary='space: +14 research, +6 gold, +1 health, 1 Scientist slot; needs a Settler Exchange',
  pedia="Every off-world town lives by its numbers: births and deaths, the ages of its people, the skills it lacks "
        "and the newcomers it must take in. A demography institute keeps the colony's census, projects its "
        "population decades ahead and advises its council on schools, housing and the size of each group of "
        "arrivals. Its models descend from those that Jean-Marc Salotti, Frederic Marin and Camille Beluffi built for "
        "Mars settlements and generation ships, now fed with the real records of the habitat.",
  strategy="Counting and projecting the colony's people adds research and gold and a place for a scientist. It "
           "needs a Settler Exchange.",
  icon='A curved console screen showing a population pyramid of glowing bars inside a habitat window. Amber, teal '
       'and dark grey.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); only mesh group 0 gets the new define
UNIT_SPEC = [
    dict(type='UNIT_HZ_OIKISTES', name='Oikistes', clone='UNIT_SETTLER', tech=DC, and_techs=[],
         art='ART_DEF_UNIT_SETTLER_MALE', upgrades=['UNIT_COLONIST'], obsolete='TECH_COLONIALISM',
         set=dict(iBaseUpkeep=5), insert=[('bIgnoreTerrainCost', 1, 'iMoves')], cost_note='no iCost, like its clone',
         neighbours='Settler x19 new grid (no iCost) -> Colonist x64 new grid (Colonialism)',
         pedia="A Greek colony set out as a group of settlers under one leader, the oikistes. Chosen by the mother "
               "city, often from a noble family, he asked the oracle of Apollo at Delphi for guidance, led the ships, "
               "chose the site, laid out the town, divided the land among the settlers and founded the colony's "
               "cults. Archias of Corinth led the founders of Syracuse in the 730s BC, and Battus, sent from the island of "
               "Thera after the oracle told him to settle in Libya, founded Cyrene around 631 BC. The settlers were "
               "mostly young men, and many of them found wives among the neighbouring peoples. When the founder died "
               "he was honoured as a hero in the city he had made.",
         help="Colonists led by a founder: they found a city like Settlers but ignore terrain costs when moving. They "
              "upgrade to Colonists.",
         brief='A Greek leader in a white cloak holding a laurel branch, a group of settlers with amphorae and a '
               'goat behind him on a rocky shore. White, terracotta and sea blue.'),
    dict(type='UNIT_HZ_JULFAN_MERCHANTS', name='Julfan Merchants', clone='UNIT_SUPPLY_TRAIN', tech=DI, and_techs=[],
         art='ART_DEF_UNIT_TRADE_CARAVAN_ASIAN', upgrades=['UNIT_FREIGHT'], obsolete='TECH_MOTORIZED_TRANSPORTATION',
         set=dict(iCost=340, iBaseTrade=70, iTradeMultiplier=2), hurry=290, cost_note='',
         neighbours='Supply Train x48 new grid (240, trade 60 x1), Mule Train x64 (330, 85 x1), Conestoga Wagon '
                    '(450) -> Supply Freight x87 new grid (660)',
         pedia="The Armenian merchants of New Julfa, the suburb of Isfahan where Shah Abbas I had settled the "
               "Armenians deported from Julfa in the first years of the seventeenth century, carried Persian raw silk to the markets of the world. "
               "Family firms in New Julfa sent travelling agents out with goods and capital under contracts that "
               "shared the profit, and the agents journeyed by caravan and ship for years, reporting home in long "
               "letters. In the seventeenth and early eighteenth centuries their network linked Isfahan with Venice, "
               "Amsterdam, Moscow, the ports of India and Manila, and Armenian merchants served as agents of the "
               "Persian shahs and of European trading companies. The network declined in the eighteenth century, "
               "after the fall of the Safavid capital in 1722.",
         help="Merchants of a trading diaspora: their trade missions earn twice as much in foreign cities. They need "
              "a Trading Post or Shopping District, can hurry production, and upgrade to Supply Freight.",
         brief='Two Armenian merchants in long robes and tall hats leading a camel loaded with silk bales. Deep red, '
               'indigo and sand.'),
]

# ---------------------------------------------------------------- re-home proposals
# review 2026-11-28: the Ellis Island re-home onto Mass Emigration is WITHDRAWN (the plan dropped Mass Emigration;
# coordinator's instruction). No re-home proposals remain.
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Anaximander', 'Greek philosopher of Miletus, c. 610-546 BC; drew the first Greek map of the world'),
    ('UNIT_SCIENTIST', 'Hecataeus of Miletus', 'Greek geographer, c. 550-476 BC; Journey round the World, improved map'),
    ('UNIT_MERCHANT', 'Joseph de la Vega', 'Sephardic merchant and writer of Amsterdam, 1650-1692; Confusion of Confusions (1688)'),
    ('UNIT_GREAT_ENGINEER', 'Elias Bouman', 'Dutch architect, 1636-1686; Portuguese Synagogue of Amsterdam (1675)'),
    ('UNIT_ARTIST', 'Emma Lazarus', 'American poet, 1849-1887; The New Colossus (1883)'),
    ('UNIT_MERCHANT', 'Albert Ballin', 'German shipping director, 1857-1918; Hamburg-America Line, emigrant halls (1901)'),
    ('UNIT_GREAT_STATESMAN', 'Fridtjof Nansen', 'Norwegian explorer and diplomat, 1861-1930; League High Commissioner for Refugees, Nansen passport'),
    ('UNIT_GREAT_STATESMAN', 'Gerrit Jan van Heuven Goedhart', 'Dutch journalist and politician, 1901-1956; first UN High Commissioner for Refugees 1951-1956'),
]

HINTS = [
    "The Oikistes founds cities like a Settler but ignores terrain costs; it can be trained from Daughter Colonies "
    "until the Colonist replaces it.",
    "The Hamburg Emigrant Halls, the capstone of the Trek, need two Diaspora Merchants' Halls and two Remittance "
    "Offices in your empire, and then make every one of them earn more gold.",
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
    if e.get('capstone'):      # review: as the installed round-8 capstone BUILDING_HZ_CAPSTONE_BELL (DECISIONS_R11 13)
        L.append(('bForceNoPrereqScaling', 1))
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
    return [DC, FS, DI, GW, FP]


def strategy_text(t):
    # review: no "it leads to <technology>" any more - half of the new arrows are layout arrows (DECISIONS_R11 18)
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


# ====================================================================================== EMIT: units (MC / RW pattern)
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
    missing = set(wanted) - set(out)
    if missing:
        sys.exit('live %s not found: %s' % (kind, sorted(missing)))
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
        put(el, 'ObsoleteTech', u['obsolete'], after='PrereqTech')
        put(el, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', u['upgrades']))
        for k, v in u['set'].items():
            if v is not None:
                put(el, k, v)
        for tag, v, anchor in u.get('insert', []):
            put(el, tag, v, after=anchor)
        if u.get('hurry'):
            consts = [c for c in el.iter() if ln(c) == 'Constant']
            assert len(consts) == 1, u['type']
            consts[0].text = str(u['hurry'])
        if child(el, 'Capture') is not None and (child(el, 'Capture').text or '').strip() == u['clone']:
            put(el, 'Capture', u['type'])
        mg = child(el, 'UnitMeshGroups')
        g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
        put(g0, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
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
def check_plan():
    """DECISIONS_R11 9: before the .final marker a must row the plan lacks is a draft technology"""
    expected = MUST
    missing = [t for t in expected if t not in TECHS] + [t for t in TECHS if t not in expected]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    spare_placed = [t for t in PLAN_ROWS if t not in TECHS]
    if spare_placed:
        sys.exit('the plan places RM technologies without content here: %s (give each texts and one building)'
                 % spare_placed)
    if FINAL:
        dropped = [t for t in TECHS if t not in PLAN_ROWS]
        if dropped:
            sys.exit('DROPPED by the final plan: %s - move their items to the nearest RM technology and delete '
                     'their TECHS rows (ROUND11_GUIDE 4.2)' % dropped)


def main():
    check_plan()
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RM (round 11 "Grandeur", thread "the Trek"): colonisation and migration - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rm.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RM, 'Modules', 'Horizons', 'Horizons_RM_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RM: two units of the Trek. Every unit is a copy of a live unit of the '
           'same role with a short list of edits (staging/RM/notes_RM.md) and reuses a live model; generated by '
           '_work/gen_rm.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RM, 'Modules', 'Horizons', 'Horizons_RM_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RM: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RM, 'Modules', 'Horizons', 'Horizons_RM_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    dl = []
    for u, d in zip(UNIT_SPEC, diffs):
        dl.append('%s (clone %s):' % (u['type'], u['clone']))
        dl += d
    write(os.path.join(HERE, 'diff_RM.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RM_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RM, 'techs_RM.tsv'), '\n'.join(rows) + '\n')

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
                              u['brief'] + ' Unit button; one figure or group, readable at 64 px; no text.')))
    write(os.path.join(RM, 'art_RM.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RM, 'rehome_RM.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RM, 'gp_names_RM.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RM, 'hints_RM.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']),
                                str(u['set'].get('iCost', '-')), str(cc), 'MAPCATEGORY_EARTH', u['neighbours'])))
    write(os.path.join(HERE, 'items_RM.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-30s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        med = sorted(UNIT_MEDIAN.get(cc, [0]))
        print('  UNIT %-30s %-30s %6s  cc%d (column median unit cost %s)' % (u['type'], u['tech'],
                                                                          u['set'].get('iCost', '-'), cc,
                                                                          med[len(med) // 2]))
    print('plan: %d RM rows (%s); final marker: %s' % (len(PLAN_ROWS), ', '.join(sorted(PLAN_ROWS)) or '-', FINAL))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))
    if not USE_TRADITION:
        print('TRADITION: %s not staged yet (batch NA): the capstone carries no FreePromoTypes block' % TRADITION)


if __name__ == '__main__':
    main()
