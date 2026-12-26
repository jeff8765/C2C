# -*- coding: ascii -*-
"""Generator for Horizons batch JD (round 14 "Cavalcade"): the thread "the Deed" - land records, notaries, cadastre.

    python gen_jd.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JD_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone NW
  XML\\GameText\\Modules\\Horizons\\Horizons_JD_CIV4GameText.xml   buildings and the four texts of the 7 technologies
  techs_JD.tsv, _work\\art_JD.tsv
Prices: content\\r14\\plan\\techs_r14.tsv cost_col -> content\\r8\\cost_levels_r8.tsv (the house rule, as
content\\r14\\tools\\cost_r14.py). Edit here and re-run; never hand-edit the generated files. notes_JD.md is by hand.
Pattern: HZ\\staging\\RK\\_work\\gen_rk.py (round 11), writer emit_jd.py.
"""
import io, os, sys
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
HZ = os.path.dirname(os.path.dirname(R14))
PLAN = os.path.join(R14, 'plan', 'techs_r14.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
EARTH = ['MAPCATEGORY_EARTH']
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'JD'
FREE_HANDOVER = False   # DECISIONS_R14 26: chains by obsolescence and replacement only, no ObsoletesToBuilding
TITLE = 'the Deed'


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ALL = dict((d['type'], d) for d in read_tsv(PLAN))
PLAN_MINE = dict((t, d) for t, d in PLAN_ALL.items() if d['thread'] == THREAD)
LIVE_COLS = dict((d['type'], float(d['cost_col'])) for d in read_tsv(COLS) if d.get('cost_col', '').strip())
LEVEL = {}
for _d in read_tsv(LEVELS):
    if _d.get('cost_col', '').strip() and _d.get('rule_REG', '').strip():
        LEVEL.setdefault(int(float(_d['cost_col'])), _d)


def cost_col(tech):
    if tech in PLAN_ALL:
        return int(float(PLAN_ALL[tech]['cost_col']))
    return int(LIVE_COLS[tech])


def cost(e):
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(float(LEVEL[c][RULE[e['kind']]]))


def tech_name(t):
    return PLAN_ALL[t]['name']


def successor_tech(key):
    return [e for e in SPEC if e['key'] == key][0]['tech']


# ------------------------------------------------------------------ XML value helpers (RK pattern)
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


CEN, PRR, NOT, CAD, TIT, LCO, LIS = (
    'TECH_HZ_CENTURIATION', 'TECH_HZ_PROPERTY_REGISTERS', 'TECH_HZ_NOTARIAL_REGISTERS', 'TECH_HZ_CADASTRAL_SURVEY',
    'TECH_HZ_TITLE_REGISTRATION', 'TECH_HZ_LAND_CONSOLIDATION', 'TECH_HZ_LAND_INFORMATION_SYSTEMS')
ORDER = [CEN, PRR, NOT, CAD, TIT, LCO, LIS]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CEN] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'Ovid, Fasti II.639-684 (the Terminalia), trans. James G. Frazer (Loeb Classical Library, 1931), text at '
    'theoi.com/Text/OvidFasti2.html (fetched 2026-12-05)',
    "Centuriation, limitatio to the Romans, was the art of laying a square grid over the land. A surveyor set up his "
    "groma, a rotating cross hung with four plumb lines, at a chosen central point, sighted the two main axes, the "
    "decumanus maximus and the cardo maximus, and then ran parallel roads and ditches at regular intervals. The usual "
    "unit, the centuria of twenty by twenty actus, about 710 metres a side, held two hundred iugera, and a iugerum was "
    "what a pair of oxen could plough in a day. Rome used the method for new colonies from the fourth century BC, on "
    "a great scale in the Po Valley from the founding of Ariminum in 268 BC, and for the veterans of the civil wars: "
    "Virgil complained in his Eclogues that his land near Mantua went to the soldiers after Philippi. Traces of the "
    "grid still shape roads and fields across northern Italy, and it has been suggested that it inspired the township "
    "grid of the United States.",
    '"Thou dost set bounds to peoples and cities and vast kingdoms; without thee every field would be a root of '
    'wrangling." - Ovid, Fasti',
    "Centuriation brings the Boundary Stone Field, the Agrimensor's School and the Cadastre of Orange, the first steps "
    "of the Deed.",
    'A Roman surveying groma - an iron staff with a rotating cross and four hanging plumb bobs - over a field cut into '
    'neat squares. Iron grey, bronze and wheat gold.')
TECHS[PRR] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_GROWTH:2', '',
    'Jeremiah 32:10, King James Version (1611), Project Gutenberg ebook 10 (fetched 2026-12-05)',
    "Owning land means little if no one can prove it. In Egypt scribes drew up conveyances with legal formalities, "
    "and under the Ptolemies officials called agoranomoi gave deeds authenticity without the need for witnesses. The "
    "Greek cities kept public instruments, usually deeds and conveyances, in official registers written by scribes "
    "tied to a district, whose written acts outweighed spoken testimony. Rome inherited these practices. Its "
    "tabelliones, professional scriveners without public office, drew up sales, leases and wills in the forum, had "
    "them attested by witnesses and closed them with a formal docquet, and in later centuries such acts could be "
    "deposited in public archives, which gave them public faith and credit. The prophet Jeremiah tells of a field "
    "bought at Anathoth with two copies of the deed, one sealed and one open, put into an earthen vessel that they "
    "might continue many days. A register turns a claim into a record that outlives the people who made it.",
    '"And I subscribed the evidence, and sealed it, and took witnesses, and weighed him the money in the balances." '
    '- Jeremiah 32:10',
    "Property Registers brings the Archive of Deeds and the Tabellion's Stall, two early sources of gold.",
    'A clay jar with two rolled deeds standing in it, one tied and sealed with a lump of clay, one open. Terracotta, '
    'papyrus tan and dark red.')
TECHS[NOT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_SCIENCE:2', '',
    'Habakkuk 2:2, King James Version (1611), Project Gutenberg ebook 10 (fetched 2026-12-05)',
    "In the cities of northern Italy the notary became the keeper of private memory. When the communes freed "
    "themselves from imperial and episcopal rule in the late eleventh century, their consuls relied on lay notaries "
    "to draw up, archive and standardise public instruments under the city's seal, and law schools such as the "
    "University of Bologna trained notaries in Roman law. Lay notaries took over the work of the church: in Bologna "
    "the bishop's last clerical notary died in 1133, and in 1211 Pope Innocent III ruled that no notary of a church "
    "court could hold major orders. A notary entered the particulars of every act in his register and kept a minute "
    "from which he could issue a full, sealed copy whenever a party asked, so that a sale or a will could be proved "
    "long after its makers were dead. The Italian profession spread through trade to Languedoc and southern France, "
    "north to Bruges and east across the Mediterranean, and its registers are among the richest sources of "
    "medieval history.",
    '"Write the vision, and make it plain upon tables, that he may run that readeth it." - Habakkuk 2:2',
    "Notarial Registers brings the Notary's Office, which replaces the Tabellion's Stall: a lasting source of gold "
    "that keeps fraud down.",
    'A thick leather-bound register lying open with a quill, beside a notary\'s drawn sign of interlaced loops. Brown '
    'leather, black ink and gold.')
TECHS[CAD] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:2', '',
    'Adam Smith, An Inquiry into the Nature and Causes of the Wealth of Nations (1776), Book V, chapter 2, part 2, '
    'article 1, Project Gutenberg ebook 3300 (fetched 2026-12-05)',
    "A cadastral survey measures every parcel of a country, maps it, values it and enters its holder in a register, "
    "so that the tax on land can be shared fairly. The Romans had done it for colonies; early modern states did it "
    "for whole countries. The survey of the duchy of Milan was begun in 1718 by a commission named by the emperor "
    "Charles VI, measured mostly in 1722 and 1723 and put in force only in 1760, and Adam Smith called it one of the "
    "most accurate ever made; Prussia, Bohemia, Savoy and Piedmont also taxed land by survey and valuation. In France a model cadastre was defined in 1802, and the law "
    "of 15 September 1807 ordered a single, centralised parcel cadastre for the whole country: surveyors mapped every "
    "commune, and the finished plans held about a hundred million parcels. The cadastral plan, with every field "
    "numbered, became the base of taxation, of street and road planning and of every later register of land; "
    "historians, planners and ecologists still read it today.",
    '"The survey of the duchy of Milan ... was not perfected till after 1760. It is esteemed one of the most accurate '
    'that has ever been made." - Adam Smith, The Wealth of Nations',
    "Cadastral Survey brings the Cadastral Office, the Parcel Map Office, the Napoleonic Cadastre and the Land "
    "Registry Court, the crowning institution of the Deed.",
    'A surveyor\'s plane table on a tripod in a green field, a half-drawn parcel map pinned to it and a brass sighting '
    'rule on top. Green, brass and cream paper.')
TECHS[TIT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_GROWTH:2', '',
    'Universal Declaration of Human Rights (United Nations General Assembly, 10 December 1948), article 17, '
    'un.org/en/about-us/universal-declaration-of-human-rights (fetched 2026-12-05)',
    "Under the old law of conveyancing a buyer of land had to trace a chain of deeds back through the years, any one "
    "of which might be flawed, and every sale repeated the cost. Robert Richard Torrens, a former customs official "
    "who became Registrar-General and Treasurer of South Australia, proposed that the state keep a register of title "
    "instead. Borrowing from the registration of merchant ships and from the advice of Ulrich Huebbe, a German lawyer "
    "who knew the land books of Hamburg, he carried the Real Property Act through the colonial parliament in 1858. "
    "Under it the register mirrors every right in a parcel, the certificate of title is a copy of the register and "
    "needs nothing behind it, and a fund pays anyone who loses land through fraud or a registrar's error. The first "
    "sale under the act was registered on 25 August 1858, and every Australian colony adopted the system by 1875. "
    "Secure title made land a safe pledge for loans, and so a source of credit.",
    '"No one shall be arbitrarily deprived of his property." - Universal Declaration of Human Rights, article 17',
    "Title Registration brings the Land Registry, which replaces the Archive of Deeds: a large source of gold and "
    "trade.",
    'A crisp certificate of title with a red wax seal and a small coloured plan of a parcel in its corner. Cream, '
    'red and blue.')
TECHS[LCO] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:4', '',
    'Jonathan Swift, Gulliver\'s Travels (1726), Part II (A Voyage to Brobdingnag), chapter 7, Project Gutenberg '
    'ebook 829 (fetched 2026-12-05)',
    ("Centuries of equal inheritance and unregulated sales left many European farmers owning dozens of small fields "
    "scattered far apart, with no road to most of them; time was lost walking between plots, and machines could "
    "hardly be used. Land consolidation redraws the map: the parcels of a whole district are pooled, valued and handed "
    "back in fewer, larger and better shaped blocks, each owner receiving land of equal value, with new farm roads, "
    "drains and ditches. France saw a first modern consolidation at Rouvres-en-Plaine in 1707 and a law of 1824 that "
    "allowed owners to exchange land. In the Netherlands a scheme of 1916 reduced 3,659 plots to 500, and when a "
    "single owner blocked another scheme in 1919, the Land Consolidation Act of 1924 let such work go on without the "
    "consent of a few holdouts. Germany's Flurbereinigungsgesetz of 1953 drove a great reshaping of its countryside "
    "after the Second World War, and from the late 1970s schemes also set out to restore streams, hedges and wildlife."),
    '"...whoever could make two ears of corn, or two blades of grass, to grow upon a spot of ground where only one '
    'grew before, would deserve better of mankind..." - Jonathan Swift, Gulliver\'s Travels',
    "Land Consolidation brings the Land Consolidation Board, which adds production and gold to a farming city.",
    'A patchwork of thin crooked strip fields on the left turning into a few broad rectangular fields with a straight '
    'farm road on the right. Greens, yellow and brown.')
TECHS[LIS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GOLD:4', '',
    'Juerg Kaufmann and Daniel Steudler, Cadastre 2014: A Vision for a Future Cadastral System (International '
    'Federation of Surveyors, July 1998), statement 3; fig.net PDF c2014-english.pdf (fetched 2026-12-05)',
    ("A cadastre on paper is a room of maps and ledgers that must be redrawn whenever a parcel changes. In 1960 Roger "
    "Tomlinson of an aerial survey firm in Ottawa saw that computers could take over such work, and after he met the "
    "head of the Canada Land Inventory in 1962, the government of Canada began the Canada Geographic "
    "Information System, which stored and analysed land-use maps of the whole country and ran until the late 1980s. "
    "Land and survey offices followed, turning their parcel plans into digital boundaries linked to registers of "
    "ownership, value and use. A land information system keeps each parcel as a coded shape with its rights, "
    "restrictions and responsibilities, open at once to planners, tax offices, utilities, emergency services and "
    "buyers, and it ends the copying of the same facts from office to office. In 1998 the International Federation "
    "of Surveyors published Cadastre 2014, a vision of a fully digital cadastre that would show the complete legal "
    "situation of land, including public rights and restrictions."),
    '"Paper and pencil - cadastre will have gone!" - Cadastre 2014, International Federation of Surveyors, 1998',
    "Land Information Systems brings the Parcel Database Centre, which replaces the Parcel Map Office, saves upkeep "
    "and adds gold and research.",
    'A glowing computer screen showing a map of coloured land parcels with one parcel highlighted. Dark blue, '
    'bright green and white.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# into = the successor this building obsoletes into (ObsoleteTech = successor's tech, ObsoletesToBuilding,
# ReplacementBuildings)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('into', None)
    SPEC.append(k)


STONE, AGRI, ARCH, TABE, NOTA, CADO, PMAP, LREG, LCB, PDB = (
    'BUILDING_HZ_BOUNDARY_STONE_FIELD', 'BUILDING_HZ_AGRIMENSORS_SCHOOL', 'BUILDING_HZ_ARCHIVE_OF_DEEDS',
    'BUILDING_HZ_TABELLIONS_STALL', 'BUILDING_HZ_NOTARYS_OFFICE', 'BUILDING_HZ_CADASTRAL_OFFICE',
    'BUILDING_HZ_PARCEL_MAP_OFFICE', 'BUILDING_HZ_LAND_REGISTRY', 'BUILDING_HZ_LAND_CONSOLIDATION_BOARD',
    'BUILDING_HZ_PARCEL_DATABASE_CENTRE')
LAWYER = 'SPECIALIST_LAWYER'

# ------------------------------------------------------------------ Centuriation (Classical, column 46)
B(key='HZ_BOUNDARY_STONE_FIELD', kind='REG', name='Boundary Stone Field', tech=CEN, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), into='HZ_PARCEL_MAP_OFFICE', gates=[],
  eff=[('CommerceChanges', commerce(1, 0, 1))],
  props=[('CRIME', -3)], flav=[('GROWTH', 2), ('GOLD', 2), ('CULTURE', 1)],
  summary='+1 gold, +1 culture, crime -3; obsoletes into the Parcel Map Office at Cadastral Survey',
  pedia="In the Roman countryside the corners of every holding were marked by stones or posts, and a god lived in "
        "them: Terminus. Each February at the Terminalia the owners on both sides crowned the stone with garlands, "
        "brought cakes, honey and wine, and feasted with their neighbours, as Ovid describes in his Fasti. Tradition "
        "held that King Numa had made the first law requiring boundary stones around private land and had punished "
        "anyone who moved one with death. The Greeks marked fields, roads and even the edge of the Athenian agora "
        "with stones inscribed horos, boundary. A field of such stones, set along the surveyed lines of a "
        "centuriated plain, settled most quarrels before they began: anyone could see where one man's land ended "
        "and his neighbour's began.",
  strategy="Marked boundaries add a little gold and culture and keep disputes, and crime, down. They give way to the "
           "Parcel Map Office once the land is surveyed parcel by parcel.",
  icon='A weathered upright boundary stone with a cross cut into its top, standing at the corner of two ploughed '
       'fields. Grey stone, brown earth and green.',
  splash=None)

B(key='HZ_AGRIMENSORS_SCHOOL', kind='REG', name="Agrimensor's School", tech=CEN, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), into='HZ_CADASTRAL_OFFICE', gates=[],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 2))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 3), ('PRODUCTION', 1)],
  summary='+1 production, +2 research, education 2; obsoletes into the Cadastral Office at Cadastral Survey',
  pedia="The land surveyors of Rome, called finitores in the early Republic and later mensores and agrimensores, laid "
        "out colonies, marked the limits of each centuria and restored boundaries where they had been confused. "
        "Their chief instrument was the groma, a rotating cross with a plumb line at each arm, mounted on an iron "
        "staff; it is the only Roman surveying tool of which examples survive. Teachers of geometry in the great "
        "cities of the empire gave practical instruction in the craft, and Frontinus, Hyginus, Siculus Flaccus and "
        "others set down its rules in works later gathered as the Corpus Agrimensorum Romanorum. A rescript of "
        "Constantine and Constans in 344 freed the teachers and students of geometry from civic burdens, a sign of "
        "how much the empire needed them.",
  strategy="A school of land surveyors adds research, a little production and education. It goes out of use with "
           "Cadastral Survey, when the Cadastral Office takes over its work.",
  icon='A small columned schoolroom with a geometry figure drawn on a wax board on an easel and a measuring rod '
       'leaning by the door. Ochre plaster, iron grey and cream.',
  splash=None)

B(key='HZ_CADASTRE_OF_ORANGE', kind='WW', name='Cadastre of Orange', tech=CEN, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqOrBuildings', blist([STONE, PMAP, PDB]))],   # the stone field's line
  eff=[('CommerceChanges', commerce(4, 0, 3)), ('iHappiness', 1), ('iMaintenanceModifier', -10),
       ('GlobalBuildingExtraCommerces', gbec([(STONE, (1,)), (PMAP, (1,))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 2)],
  flav=[('GOLD', 5), ('GROWTH', 2), ('CULTURE', 2)], nuke=False,
  summary='+4 gold, +3 culture, +1 happiness, -10 percent maintenance, every Boundary Stone Field and Parcel Map '
          'Office +1 gold, Great Statesman points, tourism 2; needs pop 5 and a Boundary Stone Field (or its successors)',
  pedia="Arausio, the modern Orange in the Rhone valley, was founded as a Roman colony in 35 BC for veterans of the "
        "Second Legion Gallica, and its surveyors divided the plain into centuriae. The colony displayed great "
        "marble plans of its land in public. In AD 77 the emperor Vespasian ordered a survey to recover state land "
        "that private men had occupied, and a plan was set up recording for each century the annual rent it owed. "
        "Fragments of the marble plans turned up from 1856; in 1949, when a bank dug a strongroom near the ancient "
        "theatre, a mass of marble pieces came to light, and excavations to 1953 recovered parts of three different "
        "cadastres, known as A, B and C, together with Vespasian's inscription. Andre Piganiol published them in "
        "1962, and scholars still work to fit the fragments back onto the plain they describe.",
  strategy="The marble land plans of a Roman colony bring gold, culture, lower upkeep and Great Statesmen, and every "
           "Boundary Stone Field and Parcel Map Office you own yields more gold. It needs a Boundary Stone Field, "
           "Parcel Map Office or Parcel Database Centre in the city.",
  icon='A slab of white marble engraved with a neat grid of squares crossed by a winding river line. White marble, '
       'grey and pale blue.',
  splash='A Roman colony in Gaul in the first century AD: beside a great stone theatre, a long wall hung with white '
         'marble slabs engraved with a grid of square fields, rivers and roads; a magistrate in a toga points to one '
         'square while veterans and farmers crowd to read it. White marble, warm limestone and blue Provence sky.')

# ------------------------------------------------------------------ Property Registers (Classical, column 47)
B(key='HZ_ARCHIVE_OF_DEEDS', kind='REG', name='Archive of Deeds', tech=PRR, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), into='HZ_LAND_REGISTRY', gates=[],
  eff=[('CommerceChanges', commerce(2)), ('iMaintenanceModifier', -5)],
  props=[], flav=[('GOLD', 3)],
  summary='+2 gold, -5 percent maintenance; obsoletes into the Land Registry at Title Registration',
  pedia="Roman law learned only slowly to trust writing over memory. A contract drawn up by a private scrivener was "
        "at first no proof at all until a court had heard both parties on it, but in later centuries the acts of "
        "the tabelliones could be registered and deposited in public archives, which gave them public faith and "
        "credit. The guilds of exceptores and tabelliones saw to the official recording of both public and private "
        "acts, and cities kept their deeds, wills and conveyances beside their courts. An archive of deeds made a "
        "claim to land a matter of record: a buyer could look up who had held a field before him, and a judge could "
        "settle a quarrel from the shelves rather than from rival witnesses.",
  strategy="An archive of recorded deeds adds gold and lowers the city's upkeep. It goes out of use with "
           "Title Registration, when the Land Registry takes over its work.",
  icon='Rows of rolled papyrus scrolls with clay seals stacked in wooden pigeonholes. Papyrus tan, dark wood and red '
       'seal wax.',
  splash=None)

B(key='HZ_TABELLIONS_STALL', kind='REG', name="Tabellion's Stall", tech=PRR, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), into='HZ_NOTARYS_OFFICE', gates=[],
  eff=[('CommerceChanges', commerce(2)), ('iTradeRouteModifier', 5)],
  props=[('CRIME', -2)], flav=[('GOLD', 3)],
  summary='+2 gold, +5 percent trade route yield, crime -2; obsoletes into the Notary\'s Office at Notarial Registers',
  pedia="In the public places of a Roman town the tabellio waited to write: a professional scrivener who held no "
        "office but knew the forms of the law. His clerks took down the parties' wishes in shorthand, he wrote them "
        "out as a minute, then engrossed a full deed, had it attested by witnesses and closed it with his completio. "
        "Tabelliones drew up sales, leases, loans and wills and were organised in guilds, and they wrote so fast in "
        "their cursive hand that they were nicknamed cursores, runners; from the places where they worked they were "
        "also called forenses and publici. In Ravenna their trade outlived the empire, and by the thirteenth century "
        "many Italian professionals called themselves notarius et tabellio.",
  strategy="A public scribe of contracts adds gold, helps trade and keeps fraud down. It goes out of use with "
           "Notarial Registers, when the Notary's Office takes over its work.",
  icon='A wooden writing desk under a sunny arcade with a wax tablet, a stylus and a half-written scroll. Warm wood, '
       'cream and terracotta.',
  splash=None)

# ------------------------------------------------------------------ Notarial Registers (Medieval, column 62)
B(key='HZ_NOTARYS_OFFICE', kind='REG', name="Notary's Office", tech=NOT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(5)), ('iTradeRouteModifier', 5),
       ('SpecialistCounts', specialists([(LAWYER, 1)]))],
  props=[('CRIME', -5)], flav=[('GOLD', 4)],
  summary='+3 gold, +5 percent gold, +5 percent trade route yield, 1 Lawyer slot, crime -5',
  pedia="A notary's office keeps acts for ever. For every sale, lease, partnership, loan or will the notary notes "
        "the particulars in his register, keeps an unexecuted original, the minute, in his protocol, and issues to "
        "the parties a fully engrossed copy bearing his signature and seal. Because the minute never leaves the "
        "office, a further authentic copy can be made whenever it is needed, long after the parties are dead. A "
        "notarial instrument is presumed regular and is full proof of the agreement it contains. In the countries "
        "of the civil law the notary still conveys houses and land, drafts contracts, forms companies and settles "
        "estates, and in the Netherlands, France, Italy and Quebec, among others, keeps a minute of every act.",
  strategy="The registered act adds gold, a share of trade and a lawyer's place, and keeps fraud down. Two of them "
           "are needed for the Land Registry Court.",
  icon='A narrow arcaded town-house front with a carved stone doorway, a brass seal-press in the window and '
       'shuttered upper windows. Warm stone, brass and dark green.',
  splash=None)

# ------------------------------------------------------------------ Cadastral Survey (Renaissance, column 80)
B(key='HZ_CADASTRAL_OFFICE', kind='REG', name='Cadastral Office', tech=CAD, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(4, 2)), ('CommerceModifiers', commerce(5)),
       ('iMaintenanceModifier', -5)],
  props=[('EDUCATION', 2)], flav=[('GOLD', 4), ('SCIENCE', 2)],
  summary='+1 production, +4 gold, +2 research, +5 percent gold, -5 percent maintenance, education 2',
  pedia="A cadastral office keeps the parcel survey of its district alive. Its plan shows every field, building and "
        "road of each section of the district with a number on each parcel, and its register lists for each "
        "holder the parcels held, their area, their use and their taxable value. Whenever land is sold, inherited "
        "or divided, the office redraws the lines and changes the entries, so that the land tax falls on the right "
        "person and the plan stays true. Surveyors from the office walk out with chain and plane table to settle "
        "a disputed boundary, and lawyers, planners and engineers come to its counter for extracts. In France the "
        "plans begun under the law of 1807 still serve as the base of town planning.",
  strategy="Keeping the parcel survey up to date adds gold, research and a little production and lowers upkeep. "
           "Two of them are needed for the Land Registry Court, and the Napoleonic Cadastre makes every one richer.",
  icon='A wide table covered with a hand-coloured parcel map, a brass protractor and a ledger open beside it. Pale '
       'green, brass and brown.',
  splash=None)

B(key='HZ_PARCEL_MAP_OFFICE', kind='REG', name='Parcel Map Office', tech=CAD, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), into='HZ_PARCEL_DATABASE_CENTRE', gates=[],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1, 3, 1))],
  props=[('EDUCATION', 3), ('CRIME', -3)], flav=[('SCIENCE', 3), ('GOLD', 1)],
  summary='+1 production, +1 gold, +3 research, +1 culture, education 3, crime -3; obsoletes into the Parcel '
          'Database Centre at Land Information Systems',
  pedia="Once a country had a parcel survey, everyone wanted its maps. A parcel map office copied the sheets of the "
        "cadastral plan, reduced and printed them and sold them to engineers laying out roads, canals and railways, "
        "to towns planning new streets and drains, to notaries describing land in deeds and to owners who wanted to "
        "know their own fields. Draughtsmen with fine pens and coloured washes kept the plates up to date as parcels "
        "were divided, and clerks answered questions over the counter. The printed parcel map made the cadastre a "
        "public tool rather than a tax collector's secret.",
  strategy="Printed plans for everyone add research, a little gold, culture and production, and help to settle "
           "disputes. They go out of use with Land Information Systems, when the Parcel Database Centre takes over.",
  icon='A rolled-out printed map sheet held flat by a brass ruler, its parcels numbered in red. Cream paper, red and '
       'brass.',
  splash=None)

B(key='HZ_NAPOLEONIC_CADASTRE', kind='WW', name='Napoleonic Cadastre', tech=CAD, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([CADO]))],
  eff=[('CommerceChanges', commerce(6, 2)), ('CommerceModifiers', commerce(10)),
       ('GlobalBuildingExtraCommerces', gbec([(CADO, (2,))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[],   # reviewer, DECISIONS_R14 24: trimmed to 1.6 x the median or below
  flav=[('GOLD', 6), ('SCIENCE', 2)], nuke=True,
  summary='+6 gold, +2 research, +10 percent gold, every Cadastral Office +2 gold, Great Statesman points; '
          'needs pop 8 and a Cadastral Office',
  pedia="Before the Revolution the land of France was described in thousands of manorial terriers, each with its own "
        "form and even its own units of measure. A model cadastre was defined in November 1802, and the law of 15 "
        "September 1807 ordered a single, centralised cadastre of every parcel in the country, so that each citizen "
        "would pay a fair share of the land tax. Surveyors measured and mapped commune after commune; when the work "
        "was done the plan held about a hundred million parcels on one consistent pattern, and it was revised only "
        "by a law of 1930. The Napoleonic cadastre is regarded as the forerunner of most modern cadastres. Its "
        "sheets are still read by historians, genealogists, archaeologists, planners and ecologists, and climate "
        "scientists have used them to measure how far glaciers have retreated since 1850.",
  strategy="The parcel survey of a whole country brings gold, a gold bonus and Great Statesmen, and every Cadastral "
           "Office you own collects more. It needs a Cadastral Office in the city.",
  icon='A large hand-drawn French cadastral plan sheet with numbered parcels, a village church and a river, and a '
       'surveyor\'s chain coiled on top. Cream, green and brown.',
  splash='A French village in the early nineteenth century: a surveyor in a long coat and bicorne hat sights through '
         'an alidade on a plane table while assistants stretch a measuring chain across a meadow; behind them '
         'hedged fields, a church spire and a mayor watching with a register under his arm. Summer greens, cream '
         'paper and dark blue coats.')

B(key='HZ_CAPSTONE_DEED', kind='NW', name='Land Registry Court', tech=CAD, adv='ADVISOR_ECONOMY',
  capstone='DEED', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(NOTA, 2), (CADO, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(3, 0, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(NOTA, (1,)), (CADO, (1,)), (PMAP, (0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 1), props=[], flav=[('GOLD', 5), ('SCIENCE', 2)],
  summary="capstone: every Notary's Office and Cadastral Office +1 gold, every Parcel Map Office +1 research; +3 "
          "gold, +2 culture, Great Statesman points; needs 2 Notary's Offices and 2 Cadastral Offices (not scaled "
          "by map size)",
  pedia=("In 1857 a Royal Commission proposed that England register title to land in a central registry in London with "
        "district offices, and the Land Registry Act 1862, introduced by the Lord Chancellor, Lord Westbury, set it "
        "up. Brent Spencer Follett, the first Chief Land Registrar, opened its first offices at 34 Lincoln's Inn "
        "Fields on 15 October 1862 with a staff of six. Registration was voluntary and little used at first; the "
        "Land Transfer Act 1875 laid the basis of the modern system, a report on the German land books by Charles "
        "Brickdale helped to bring in compulsion in 1897, and the Land Registration Act 1925 followed. In Germany "
        "the land books go back to the Schreinsbuecher of Cologne, begun around 1130. The registry guarantees title "
        "to registered land, and by 2024 its register held more than 26 million titles."),
  strategy="The court of the registrar strengthens every notary's office, cadastral office and parcel map office "
           "you own. It needs two Notary's Offices and two Cadastral Offices in your empire.",
  icon='A stately stone doorway with a carved key and scroll above it and a large brass-bound register on a lectern '
       'inside. Grey stone, gold and dark red.',
  splash='A London office in 1862: a high room with tall windows where clerks in frock coats at sloping desks '
         'enter parcels into huge bound registers, a large plan of the city on the wall, and the registrar hands a '
         'sealed certificate across a counter to a gentleman in a top hat. Dark wood, green baize, cream paper and '
         'gaslight gold.')

# ------------------------------------------------------------------ Title Registration (Industrial, column 99)
B(key='HZ_LAND_REGISTRY', kind='REG', name='Land Registry', tech=TIT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(6)), ('CommerceModifiers', commerce(10)), ('iTradeRouteModifier', 10),
       ('iMaintenanceModifier', -5)],
  props=[], flav=[('GOLD', 5)],
  summary='+6 gold, +10 percent gold, +10 percent trade route yield, -5 percent maintenance',
  pedia="A land registry keeps a register of title in which every parcel has its own folio: a description and plan "
        "of the land, the name of the registered owner, and every mortgage, lease, easement and covenant that "
        "affects it. A sale is made by changing the register, not by handing over a bundle of deeds, and the "
        "registrar must first be satisfied that the change is lawful. Anyone acting in good faith may rely on what "
        "the register shows, the owner's certificate is simply a copy of the folio, and if fraud or the registrar's "
        "error costs someone their land, the state pays compensation. Banks lend more readily on land whose title "
        "is guaranteed in this way.",
  strategy="Guaranteed title brings much gold, a gold bonus and richer trade, and lowers upkeep.",
  icon='A tall stack of numbered folio ledgers beside a stamp and a red seal, a parcel plan pinned above. Dark green '
       'bindings, red and cream.',
  splash=None)

# ------------------------------------------------------------------ Land Consolidation (Atomic, column 122)
B(key='HZ_LAND_CONSOLIDATION_BOARD', kind='REG', name='Land Consolidation Board', tech=LCO, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(4)), ('iHealth', 1)],
  props=[], flav=[('GROWTH', 3), ('PRODUCTION', 3), ('GOLD', 2)],
  summary='+4 production, +4 gold, +1 health',
  pedia=("A land consolidation board does the slow work of fairness. Its surveyors map every parcel of the district and "
        "record who owns it; its valuers grade the soil and weigh each field's distance from roads, water and "
        "farmsteads, because an owner must end up with land worth as much as before, or be paid the difference. "
        "Objections about boundaries, values and the first inventory of rights are heard and settled. Then the "
        "engineers design the new pattern of blocks, farm roads, drains and watercourses, and the board hands out "
        "the new holdings. In Germany such boards reshaped whole landscapes after 1950, and in the steep vineyards of "
        "rivers such as the Mosel they reorganised the slopes so that the vines could be worked and drained better."),
  strategy="Redrawn fields and new farm roads add production, gold and health.",
  icon='A surveyor\'s theodolite on a tripod at the edge of a newly drawn wide field with a fresh gravel farm road. '
       'Green, yellow and grey.',
  splash=None)

# ------------------------------------------------------------------ Land Information Systems (Atomic, column 125)
B(key='HZ_PARCEL_DATABASE_CENTRE', kind='REG', name='Parcel Database Centre', tech=LIS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(6, 6, 1)), ('iMaintenanceModifier', -10)],
  props=[('EDUCATION', 4), ('CRIME', -3)], flav=[('SCIENCE', 4), ('GOLD', 4)],
  summary='+2 production, +6 gold, +6 research, +1 culture, -10 percent maintenance, education 4, crime -3; needs '
          'power',
  pedia=("A parcel database centre keeps the cadastre as data. Every parcel is stored as a precisely surveyed shape with "
        "a unique number, linked to its owner, its registered rights and charges, its value, its permitted use and "
        "the buildings on it. Surveyors send in new boundaries measured in the field; the registry, the tax office "
        "and the planners update their own layers; and anyone with a right to see the record can call up a parcel "
        "on a screen instead of waiting at a counter for a copy of a map. The database feeds land-use planning, the "
        "upkeep of roads and pipes, environmental protection, emergency services and the land market, and the same "
        "facts no longer have to be written out again and again in different offices."),
  strategy="The cadastre on a computer adds gold, research and production and lowers upkeep in a powered city.",
  icon='A row of computer cabinets with a large monitor showing a coloured parcel map. Steel grey, dark blue and '
       'green.',
  splash=None)


def is_space(e):
    return False


# ====================================================================================== WRITE
def main():
    import emit_jd as X
    want = set(PLAN_MINE)
    if want != set(TECHS):
        sys.exit('techs not matching the plan: %s' % sorted(want ^ set(TECHS)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-36s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jd', sys.modules[__name__])
    main()
