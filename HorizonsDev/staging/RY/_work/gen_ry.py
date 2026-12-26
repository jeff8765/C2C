# -*- coding: ascii -*-
"""Generator for Horizons batch RY (round 11 "Grandeur"): the thread "the Street" - cities and their planning.

    python gen_ry.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RY_CIV4BuildingInfos.xml       8 ordinary buildings (3 for space cities), 4 World Wonders,
                                                             1 National Wonder (the capstone)
  Modules\\Horizons\\Horizons_RY_CIV4UnitInfos.xml           2 units (clones of live units with short edit lists)
  Modules\\Horizons\\zDepend_Horizons_RY_CIV4UnitInfos.xml   the upgrade edge Settler -> Locator (sparse merge entry)
  Modules\\Horizons\\Horizons_RY_CIV4ArtDefines_Unit.xml     the two units' art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RY_CIV4GameText.xml   buildings, units and the four texts of the 7 techs
  techs_RY.tsv, art_RY.tsv, rehome_RY.tsv, gp_names_RY.tsv, hints_RY.json
Edit here and re-run; never hand-edit the generated files. notes_RY.md is written by hand.
Pattern: round 8 batches CL (buildings, texts) and MB (units).

Prices (ROUND11_GUIDE 4.2): read at EVERY run from content\\r11\\TECH_PLAN_R11.tsv (rows thread RY, round 11:
`cost_col`); a technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live
technologies of its draft era, and one line `PROVISIONAL: <type>` is printed. House rule at cost_col
(content\\r8\\cost_levels_r8.tsv rule_REG / rule_NW / rule_WW; units: median_unit).
"""
import collections, copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RY = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RY))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_BY_THREAD = os.path.join(R11, 'weave', 'plan_by_thread_r11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'RY'
TRADITION = 'PROMOTION_HZ_TRADITION_STREET'   # the capstone's free promotion; batch NA writes it (ROUND11_GUIDE 3.1)


def tradition_known():
    """True once the promotion exists (installed game or a staged batch's PromotionInfos): until then the
    FreePromoTypes block is left out, because the validator refuses an unknown identifier (rule of 2026-11-28:
    staging/NA did not exist yet). Re-run this generator after NA is staged."""
    if TRADITION in set(R.get('types') or []):
        return True
    stg = os.path.dirname(RY)
    for b in os.listdir(stg):
        d = os.path.join(stg, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if f.endswith('PromotionInfos.xml'):
                if ('<Type>%s</Type>' % TRADITION) in io.open(os.path.join(d, f), encoding='utf-8', errors='replace').read():
                    return True
    return False


USE_TRADITION = tradition_known()


# ====================================================================================== plan / draft / prices
def read_tsv(path):
    if not os.path.isfile(path):
        return []
    lines = io.open(path, encoding='utf-8').read().splitlines()
    if not lines:
        return []
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def plan_rows():
    """round-11 rows of this thread from the plan (TECH_PLAN_R11.tsv, else weave\\plan_by_thread_r11.tsv)"""
    for path in (PLAN, PLAN_BY_THREAD):
        rows = [r for r in read_tsv(path) if r.get('thread') == THREAD and r.get('round', '11') == '11'
                and r.get('type', '').startswith('TECH_')]
        if rows:
            return dict((r['type'], r) for r in rows), path
    return {}, None


PLAN_RY, PLAN_SRC = plan_rows()
DRAFT_RY = collections.OrderedDict((r['type'], r) for r in read_tsv(DRAFT)
                                   if r.get('batch') == THREAD and r.get('priority') == 'must')
DRAFT_ALL = dict((r['type'], r) for r in read_tsv(DRAFT))


def era_key(s):
    s = (s or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if s == 'STELLAR' else ('C2C_ERA_' + s)


def era_middle_cols():
    d = collections.defaultdict(list)
    for t, v in R['techs'].items():
        if v.get('enabled') and v.get('era'):
            d[v['era']].append(v['x'])
    out = {}
    for e, l in d.items():
        l.sort()
        out[e] = l[(len(l) - 1) // 2] if len(l) % 2 else (l[len(l) // 2 - 1] + l[len(l) // 2]) // 2
    return out


ERA_MID = era_middle_cols()
PROVISIONAL = []


ERA_ORDER = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
             'NANOTECH', 'TRANSHUMAN', 'STELLAR']


def our_techs():
    """the thread's technologies: the draft's must rows plus any plan row of the thread (a placed spare), in era
    order, then plan column (draft order inside an era for rows the plan does not hold yet). The plan is written
    era by era (2026-11-28: only some eras placed), so a must row missing from the plan is NOT taken as dropped
    until the plan is complete - see notes_RY.md 2."""
    order = list(DRAFT_RY) + [t for t in PLAN_RY if t not in DRAFT_RY]

    def key(t):
        row = PLAN_RY.get(t) or DRAFT_ALL[t]
        era = ERA_ORDER.index((row.get('era') or '').upper())
        x = float(PLAN_RY[t]['x_new']) if t in PLAN_RY and PLAN_RY[t].get('x_new') else None
        return (era, order.index(t) if x is None else -1, x or 0)
    return sorted(order, key=key)


def tech_cost_col(t):
    if t in PLAN_RY and PLAN_RY[t].get('cost_col'):
        return int(float(PLAN_RY[t]['cost_col']))
    if t in DRAFT_ALL:
        c = ERA_MID[era_key(DRAFT_ALL[t]['era'])]
        if t not in PROVISIONAL:
            PROVISIONAL.append(t)
        return c
    return int(R['techs'][t]['x'])             # a live technology: its frozen cost column


def levels():
    out = {}
    for r in read_tsv(LEVELS):
        if not r.get('cost_col', '').strip():
            continue
        c = int(float(r['cost_col']))
        if c not in out:
            out[c] = r
        elif not out[c].get('median_unit') and r.get('median_unit'):
            out[c]['median_unit'] = r['median_unit']
    return out


LEVELS_BY_COL = levels()


def cost(e):
    """the house rule at the most advanced cost column of PrereqTech + TechTypes"""
    col = max([tech_cost_col(e['tech'])] + [tech_cost_col(t) for t in e.get('and_techs', [])])
    return int(LEVELS_BY_COL[col][RULE[e['kind']]])


def unit_cost(tech):
    col = tech_cost_col(tech)
    for c in range(col, 0, -1):                 # median_unit is empty on a few columns: nearest earlier one
        v = LEVELS_BY_COL.get(c, {}).get('median_unit')
        if v:
            return int(float(v))
    raise KeyError(tech)


def tech_name(t):
    if t in PLAN_RY:
        return PLAN_RY[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    """display names of the technologies that require t: the plan's required_by, else the draft's `to`"""
    if t in PLAN_RY:
        return [tech_name(x.split(':')[0]) for x in PLAN_RY[t].get('required_by', '').split() if x]
    names = []
    for part in DRAFT_ALL[t].get('to', '').split(';'):
        part = part.strip()
        if part:
            names.append(re.sub(r'\s*\(TECH_[A-Z0-9_]+\)\s*$', '', part))
    return names


def strategy_text(t):
    names = leads_to(t)
    if not names:
        return TECHS[t][6] + '.'
    # review r11-rev-t4: no "it leads to <technology>" (THREAD_NOTES 3, REVIEW_BRIEF 5; half the arrows are layout arrows)
    return TECHS[t][6] + '.'


# ====================================================================================== XML value helpers (CL pattern)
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


def pop_above(n):
    """ONE-TIME big-city gate (ROUND3_GUIDE tag table): more than n citizens while it is being built"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


PT, BP, GC, NT, SU, AT, SSD = ('TECH_HZ_PLANNED_TOWNS', 'TECH_HZ_BOULEVARD_PLANNING', 'TECH_HZ_GARDEN_CITIES',
                               'TECH_HZ_NEW_TOWNS', 'TECH_HZ_SLUM_UPGRADING', 'TECH_HZ_ARCOLOGY_THEORY',
                               'TECH_HZ_SPACE_SETTLEMENT_DESIGN')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PT] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_GOLD:4;FLAVOR_CULTURE:2', '',
    'German legal proverb "Stadtluft macht frei", the nineteenth-century formulation of the medieval town-law rule that '
    'a serf who lived a year and a day in a chartered town became free (e.g. H. Mitteis, "Uber den Rechtsgrund des '
    'Satzes Stadtluft macht frei", 1952; Encyclopaedia Britannica, "Stadtluft macht frei")',
    "In the twelfth and thirteenth centuries lords across Europe founded towns on empty ground and drew them out with "
    "cord and stake before a single house stood. The dukes of Zahringen laid out Freiburg im Breisgau in 1120 and Bern "
    "in 1191 along broad market streets. In south-western France the kings of France and England and their vassals "
    "planted several hundred bastides, among them Monpazier in the 1280s, each a grid of equal house plots around an arcaded "
    "market square. Edward I of England founded Flint in 1277 and laid out New Winchelsea in 1288, and east of the "
    "Elbe agents called locators recruited settlers and measured out hundreds of new towns under the town laws of "
    "Magdeburg and Lubeck. A charter promised the newcomers plots, a market and freedoms that drew people from the "
    "countryside. The same chartered grid around a central plaza crossed the Atlantic with Spain, from Santo Domingo in "
    "1502 to the town-planning rules of King Philip II's Ordinances of 1573, and became a tool of colonial rule.",
    '"City air makes you free." - German legal proverb',
    "Planned Towns brings the Bastide Square and the bastide of Monpazier",
    'A town plan seen from above: a neat square grid of streets inside an oval wall, a small open market square at its '
    'centre. Parchment cream, ink brown and brick red.')
TECHS[BP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:4;FLAVOR_GOLD:3', 'iHappiness:1',
    'Charles Baudelaire, "Le Cygne" (dedicated to Victor Hugo), Les Fleurs du mal, 2nd edition (Paris, 1861), '
    'Tableaux parisiens: "Le vieux Paris n\'est plus (la forme d\'une ville / Change plus vite, helas! que le coeur '
    'd\'un mortel)"; English rendering by the author of this batch',
    "In 1853 Napoleon III made Georges-Eugene Haussmann prefect of the Seine, and over the next seventeen years Paris "
    "was cut open and rebuilt. Long straight boulevards were driven through the crowded old quarters to join the new "
    "railway stations, squares and monuments, lined with apartment houses of one height and one cornice line. Beneath "
    "them the engineer Eugene Belgrand built a new system of sewers and brought spring water from distant valleys, and "
    "beside them Jean-Charles Alphand laid out parks and squares, from the Bois de Boulogne to the Buttes-Chaumont, "
    "opened in 1867. Other cities followed. In 1857 Emperor Franz Joseph ordered the walls of Vienna pulled down to "
    "make room for the Ringstrasse; in 1859 Ildefons Cerda planned the grid of Barcelona's Eixample, and in 1867 he "
    "published a general theory of urbanisation; in 1909 Daniel Burnham and Edward Bennett published the Plan of "
    "Chicago. The boulevards came with park systems and with uniform rules for the height and line of buildings, "
    "the beginnings of modern building regulation.",
    '"Old Paris is no more; the form of a city changes faster, alas, than a mortal heart." - Charles Baudelaire',
    "Boulevard Planning brings the Grand Boulevard and the Ringstrasse of Vienna, and makes every city a little happier",
    'A broad tree-lined boulevard in perspective running to a domed monument, rows of pale stone facades on both sides. '
    'Cream stone, leaf green and slate blue roofs.')
TECHS[GC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_CULTURE:2;FLAVOR_PRODUCTION:2', 'iHealth:1',
    'Ebenezer Howard, To-morrow: A Peaceful Path to Real Reform (London: Swan Sonnenschein, 1898), chapter 1 "The '
    'Town-Country Magnet" (also in Garden Cities of To-morrow, 1902)',
    "In 1898 Ebenezer Howard, a London shorthand writer, published To-morrow: A Peaceful Path to Real Reform, reissued "
    "in 1902 as Garden Cities of To-morrow. To stop the drift of people into overcrowded cities he proposed new towns "
    "of about 32,000 people on land owned by the community, each ringed by a permanent belt of farms and open country, "
    "so that the advantages of town and country could be joined. In 1903 First Garden City Limited bought an estate in "
    "Hertfordshire and began Letchworth to a plan by Barry Parker and Raymond Unwin; Hampstead Garden Suburb followed "
    "in 1907 and Welwyn Garden City in 1920. The idea spread to Germany, where Hellerau near Dresden was founded in "
    "1909, and to the United States, where Radburn in New Jersey separated its footpaths from its roads in 1929. "
    "Planners of the twentieth century kept Howard's green belts, low densities and neighbourhood plans, and the new "
    "urbanists of the 1980s took up again his walkable towns of homes, work and fields within reach of each other.",
    '"Town and country must be married, and out of this joyous union will spring a new hope, a new life, a new '
    'civilisation." - Ebenezer Howard',
    "Garden Cities brings the Cottage Estate and the Town Planning Institute, the capstone of the Street, and makes "
    "every city a little healthier",
    'A ring of small red-roofed cottages around a green circle, with a wide band of fields and trees encircling the '
    'whole. Brick red, meadow green and wheat gold.')
TECHS[NT] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'Lucio Costa, Relatorio do Plano Piloto de Brasilia (1957), section 1: "Nasceu do gesto primario de quem assinala '
    'um lugar ou dele toma posse: dois eixos cruzando-se em angulo reto, ou seja, o proprio sinal da cruz"; English '
    'rendering by the author of this batch; Portuguese wording verified by the reviewer (2026-11-28) on pt.wikipedia '
    '"Plano Piloto de Brasilia" (quoting item 1 of the Relatorio) and "Relatorio do Plano Piloto de 1957"',
    "After the Second World War states built whole towns from nothing. Britain's New Towns Act of 1946 let the "
    "government designate a site and hand it to a development corporation that bought the land, planned the town and "
    "built its houses, factories and centre; Stevenage was the first, designated in November 1946, and Milton Keynes, "
    "designated in 1967, was among the last and largest. Finland began the garden town of Tapiola in the early 1950s, "
    "and Stockholm opened the centre of Vallingby, built around a station of its new underground railway, in 1954. In "
    "India Le Corbusier planned Chandigarh, the new capital of the Punjab, from 1951, and in Brazil Lucio Costa's plan "
    "for a new capital was chosen in 1957; Brasilia was inaugurated on 21 April 1960. Many of these towns followed the "
    "Athens Charter of the modern architects, with separate zones for living, work, recreation and traffic. Shenzhen, "
    "a market town declared a special economic zone in 1980, grew into one of the great cities of the world.",
    '"It was born of the first gesture of one who marks a place or takes possession of it: two axes crossing at right '
    'angles, the sign of the cross itself." - Lucio Costa',
    "New Towns brings the Development Corporation, the Candangos who build at speed and the Pilot Plan of Brasilia",
    'Two broad white axes crossing on a red-earth plateau, one straight and one gently curved like a drawn bow, seen '
    'from above. Red earth, white concrete and sky blue.')
TECHS[SU] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_GOLD:2;FLAVOR_CULTURE:2', '',
    'Jane Jacobs, The Death and Life of Great American Cities (New York: Random House, 1961), part four; the chapter '
    'was not checked against a printed copy (the sentence is quoted verbatim in many studies of the book)',
    "For much of the twentieth century governments answered slums by clearing them. From the 1960s a different idea "
    "took hold: improve the informal settlements where people already lived. In 1969 Jakarta began its Kampung "
    "Improvement Programme, paving lanes, digging drains and building water points and clinics in the crowded urban "
    "villages, and the programme won an Aga Khan Award for Architecture in 1980. The British architect John F. C. "
    "Turner, who had worked in the squatter settlements of Peru, argued in Housing by People (1976) that people who "
    "build and control their own homes house themselves better than any housing authority, and from 1972 the World "
    "Bank lent money for sites and services, plots with water and roads on which families built their own houses. In "
    "the 1980s Akhter Hameed Khan began the Orangi Pilot Project in Karachi, where residents laid and paid for their "
    "own lane sewers; Rio de Janeiro began its Favela-Bairro programme in the 1990s, and in 2004 Medellin joined its hillside districts to "
    "the metro by cable car. Much of every great city of the global south has been built this way.",
    '"Cities have the capability of providing something for everybody, only because, and only when, they are created '
    'by everybody." - Jane Jacobs',
    "Slum Upgrading brings the Settlement Upgrading Office and the Metrocable of Medellin",
    'A steep hillside of small brick houses with a red cable car gondola gliding above them on a thin wire. Brick '
    'orange, cable red and hillside green.')
TECHS[AT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:3', '',
    'HONEST EPIGRAPH (a title page): Paolo Soleri, Arcology: The City in the Image of Man (Cambridge, Mass.: MIT '
    'Press, 1969) - the title of the book, not a sentence from it (none could be checked against its text); accepted '
    'as an honest epigraph by DECISIONS_R11 10 (RY)',
    "An arcology, a word the Italian-born architect Paolo Soleri made from architecture and ecology, is a city built as "
    "one dense structure instead of a spread of separate buildings. Soleri argued that sprawl wastes land, energy and "
    "time, and that a city folded into three dimensions, where homes, work, schools and gardens lie within walking "
    "distance and open country begins at its edge, would be both more frugal and more humane. He set out the idea in "
    "Arcology: The City in the Image of Man, published in 1969, and in 1970 began to build Arcosanti, an experimental "
    "town in the Arizona desert, with students and volunteers. Later proposals imagined pyramids and towers holding a "
    "million people, and Masdar City, begun near Abu Dhabi in 2008, tested a compact district without private cars. "
    "Engineers who planned settlements in space took up the same reasoning, since there every cubic metre must be "
    "built, shielded and lit, and the designs for whole space colonies built as one structure return to it.",
    '"Arcology: the city in the image of man." - Paolo Soleri',
    "Arcology Theory brings the Arcology Block and the Arcology Utility Spine for space cities",
    'A single tall stepped structure like a terraced mountain of glass and concrete, small windows glowing, rising from '
    'a desert floor. Sand ochre, concrete grey and warm window gold.')
TECHS[SSD] = (
    'ADVISOR_SCIENCE', 'FLAVOR_GROWTH:6;FLAVOR_SCIENCE:4;FLAVOR_CULTURE:2', '',
    'Gerard K. O\'Neill, interview with Stewart Brand, July 1975, in Space Colonies, ed. Stewart Brand (CoEvolution '
    'Book, 1977) (wikiquote, sourced to the NASA Ames space settlement pages)',
    "How should a town be laid out on the inside of a spinning wheel? In September 1974 the physicist Gerard K. "
    "O'Neill of Princeton described large rotating habitats in the journal Physics Today, and in the summer of 1975 "
    "NASA's Ames Research Center and Stanford University brought together engineers, physicists, architects and social "
    "scientists for a ten-week design study. Their report, Space Settlements: A Design Study, published by NASA in 1977 "
    "as SP-413, planned a ring about 1.8 kilometres across that would turn once a minute to give Earth-like weight to "
    "10,000 people. The study did not stop at the hull. It asked how much floor space each person needs, where homes, "
    "farms and industry should go on the curved floor and how to keep a sense of open sky, and it treated the "
    "habitat as a community as much as a machine. Later designs such as Kalpana One refined the plan: spin gives "
    "such a settlement its weight, and design gives it its streets.",
    '"Is the surface of a planet really the right place for expanding technological civilization?" - Gerard K. O\'Neill',
    "Space Settlement Design brings the Habitat Planning Office, which keeps the largest space cities content",
    'A great wheel-shaped space habitat seen at an angle, a band of green land and blue water visible through its inner '
    'windows, a large flat mirror above it. Steel white, leaf green and black space.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity modifiers
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('props', [])
    SPEC.append(k)


# ------------------------------------------------------------------ Planned Towns (Medieval)
B(key='HZ_BASTIDE_SQUARE', kind='REG', name='Bastide Square', tech=PT, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(2, 0, 1))],
  flav=[('GOLD', 4), ('GROWTH', 2)],
  summary='+1 trade route, +2 gold, +1 culture',
  pedia="The heart of a bastide, the new town of medieval south-western France, was its market square. Around it the "
        "house plots of the founding charter were laid out in equal strips, and the houses facing the square stood on "
        "arcades, called cornieres in the south, that sheltered stalls and passers-by from sun and rain. In the middle "
        "stood a covered market hall where the lord's officers kept the standard measures and collected the market "
        "dues, while the church usually stood a block away rather than on the square itself. Here the town's consuls "
        "met, the weekly market and the yearly fairs were held, and traders from the countryside came for the "
        "freedoms of the charter. Many bastide squares, at Monpazier, Villefranche-de-Rouergue and Mirepoix among "
        "others, are still market places today.",
  strategy="An arcaded market square opens a trade route and earns gold and a little culture in any city. Monpazier "
           "and the Town Planning Institute make every one richer.",
  icon='A small square surrounded by low stone houses standing on round arches, a timber market hall roof in the '
       'middle. Warm limestone, terracotta and timber brown.',
  splash=None)

B(key='HZ_MONPAZIER', kind='WW', name='Monpazier', tech=PT, adv='ADVISOR_ECONOMY', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BASTIDE_SQUARE']))],
  eff=[('CommerceChanges', commerce(6, 0, 4))] + culture_doubling(1) +
      [('iHappiness', 2), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_BASTIDE_SQUARE', (1, 0))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 5), ('CULTURE', 3)], nuke=True,
  summary='+6 gold, +4 culture (doubles), +2 happy, every Bastide Square +1 gold, Great Merchant points, tourism 3; '
          'needs pop 6 and a Bastide Square',
  pedia="Monpazier in the Perigord is often called the most complete of the bastides. It was founded in the 1280s "
        "under a pareage, a sharing agreement between King Edward I of England, who was then also duke of Gascony, "
        "and the lord of Biron, who gave the land; the two divided the town's dues between them. Its plan is a rectangle of straight "
        "streets crossing at right angles, with narrow gaps between the houses against fire and for drainage. The "
        "central square is lined on every side by arcaded houses, its corners opened by passages, and its covered "
        "market hall still keeps old measures for grain. The town suffered in the Hundred Years' War and the wars of "
        "religion, but its plan survived almost unchanged, and it is still a living market town of the Dordogne.",
  strategy="The model bastide brings gold, lasting culture, contentment and Great Merchants, and every Bastide Square "
           "you own earns more. It needs a Bastide Square in the city.",
  icon='An arcaded medieval market square with an open timber market hall in the centre, honey-coloured stone houses '
       'all around. Honey stone, timber brown and blue sky.',
  splash='Market morning in Monpazier around 1350: a square of honey-coloured stone houses on round and pointed arches, '
         'merchants under the arcades with bolts of cloth and baskets of walnuts, peasants leading a mule past the '
         'great timber market hall where an official checks grain in stone measures; a church tower rises over the '
         'roofs. Honey stone, sky blue, timber brown.')

# ------------------------------------------------------------------ Boulevard Planning (Industrial)
B(key='HZ_GRAND_BOULEVARD', kind='REG', name='Grand Boulevard', tech=BP, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_SEWER_SYSTEM']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 2))],
  props=[('CRIME', -10), ('TOURISM', 3)], flav=[('CULTURE', 4), ('GROWTH', 3), ('GOLD', 2)],
  summary='+2 happy, +2 gold, +2 culture, crime -10, tourism 3; needs a Sewer System',
  pedia="A grand boulevard was a street built as a whole: a broad carriageway, wide pavements planted with rows of "
        "trees, gas lamps, benches and kiosks, and unbroken facades of apartment houses held to one height and one "
        "cornice line. Under Haussmann the boulevards of Paris were laid over new sewers and water mains, so that "
        "cutting the street also rebuilt the drains. The boulevard opened views to monuments and stations, let air and "
        "light into crowded quarters and carried the traffic of a growing city, and its cafes, theatres and shops made "
        "walking a pleasure. Critics then and since pointed to the poorer households driven out to the edges of the "
        "city by the demolitions, and to wide streets on which troops could move faster than barricades could rise.",
  strategy="A tree-lined boulevard over the new sewers makes a city happier, earns gold and culture, draws visitors and "
           "cuts crime. It needs a Sewer System; two are needed for the Town Planning Institute.",
  icon='A wide straight avenue between two rows of young plane trees, stone apartment fronts with iron balconies '
       'behind, a gas lamp in front. Cream stone, leaf green and black iron.',
  splash=None)

B(key='HZ_RINGSTRASSE', kind='WW', name='Ringstrasse', tech=BP, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist(['BUILDING_HZ_GRAND_BOULEVARD']))],
  eff=[('CommerceChanges', commerce(0, 0, 10))] + culture_doubling(1) +
      [('iHappiness', 3), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_GRAND_BOULEVARD', (1, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=True,
  summary='+10 culture (doubles), +3 happy, every Grand Boulevard +1 gold +1 culture, Great Artist points, tourism 6; '
          'needs pop 12 and a Grand Boulevard',
  pedia="In December 1857 Emperor Franz Joseph ordered the walls and open glacis around the old town of Vienna to be "
        "removed to make room for a great ring road. The Ringstrasse, about five kilometres long and lined with "
        "trees, was formally opened on 1 May 1865, and over the following decades the state and the city built along "
        "it in the styles of the past: the Court Opera, the Parliament in the Greek manner, the City Hall in Gothic, "
        "the University in the style of the Renaissance, the Burgtheater and the great museums of art and natural "
        "history. Between them rose the apartment palaces of the new rich, and parks took the place of the old "
        "fortifications. The ensemble became the face of the capital, and it is part of the historic centre of Vienna "
        "on UNESCO's World Heritage List.",
  strategy="Vienna's ring of monuments brings lasting culture, contentment and Great Artists, and every Grand Boulevard "
           "you own earns more gold and culture. It needs a Grand Boulevard in the city.",
  icon='A broad curving avenue lined with trees, a Gothic city hall tower and a classical colonnade along it. Pale '
       'stone, leaf green and gold roof ornaments.',
  splash='The Vienna Ringstrasse on a spring evening around 1890: a wide tree-lined avenue with a horse tram and open '
         'carriages, the Gothic spire of the City Hall and the columned front of the Parliament with its golden '
         'statue behind the trees, elegant strollers on the broad pavements. Pale stone, fresh green, gold and dusk '
         'violet.')

# ------------------------------------------------------------------ Garden Cities (Industrial)
B(key='HZ_COTTAGE_ESTATE', kind='REG', name='Cottage Estate', tech=GC, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('AIR_POLLUTION', -5), ('DISEASE', -5)], flav=[('GROWTH', 5), ('CULTURE', 1)],
  summary='+2 health, +1 happy, +1 culture, air pollution -5, disease -5',
  pedia="The garden-city architects Raymond Unwin and Barry Parker argued that houses should stand around greens and "
        "closes rather than in long back-to-back terraces, each with a garden at front and back, and Unwin's pamphlet "
        "Nothing Gained by Overcrowding! of 1912 argued that fewer houses to the acre cost a town nothing. After the First "
        "World War the Tudor Walters Report of 1918, which Unwin helped to write, made these ideas the rule for "
        "council housing in Britain, and the London County Council built great cottage estates such as Becontree in "
        "Essex, begun in 1921, for a time the largest public housing estate in the world. Hundreds of towns built "
        "smaller ones: semi-detached houses with gardens, allotments and playing fields at the edge of town.",
  strategy="Houses with gardens around greens make a city healthier and a little happier and clear the air. Two are "
           "needed for the Town Planning Institute.",
  icon='A pair of white-rendered cottages with steep red-tiled roofs and a hedge-lined front garden on a village green. '
       'White, tile red and grass green.',
  splash=None)

B(key='HZ_CAPSTONE_STREET', kind='NW', name='Town Planning Institute', tech=GC, adv='ADVISOR_GROWTH', capstone='STREET',
  sizes=(1, 0, 0, 2),
  # review r11-rev-t4: trimmed to the capstone rule EXACTLY: 1.5 x 1740 x Industrial median 5.63 / 1000 = 14.7; now
  # 15.0 (GBEC 4.8 + 3.6 + 3.6, two Engineer slots 3.0; was 39.5). bForceNoPrereqScaling as round 8's CAPSTONE_BELL.
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_GRAND_BOULEVARD', 2), ('BUILDING_HZ_COTTAGE_ESTATE', 2)])),
         ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 870 + 2 x 870 = 5220; target 1.5 x 5220 x 5.63 /
  # 1000 = 44.1; Bastide Square +1 -> +3 gold, Grand Boulevard +1 -> +3 culture, Cottage Estate +1 -> +4 culture,
  # value 42.6, plus a third Engineer slot: 44.1
  eff=[('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 3)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_BASTIDE_SQUARE', (3, 0)),
                                               ('BUILDING_HZ_GRAND_BOULEVARD', (0, 0, 3)),
                                               ('BUILDING_HZ_COTTAGE_ESTATE', (0, 0, 4))]))],
  flav=[('GROWTH', 5), ('SCIENCE', 2), ('GOLD', 2)],
  nuke=False,
  summary='capstone: every Bastide Square +3 gold, every Grand Boulevard +3 and Cottage Estate +4 culture; 3 Engineer '
          'slots, Tradition of the Street for units trained here; needs 2 Grand Boulevards and 2 Cottage Estates '
          '(not scaled with the map)',
  pedia="Britain's first town planning law came in 1909, and the new work soon needed a profession of its own. "
        "Architects, surveyors, engineers and lawyers who drew the first town plans formed the Town Planning Institute "
        "in London: its council was elected in December 1913, its first president, Thomas Adams, was elected in March "
        "1914, and its articles of association were signed that September. Adams had been the first manager of "
        "Letchworth Garden City. The institute set examinations and gave planners a common training, received a royal "
        "charter in 1959 and later took the name Royal Town Planning Institute. Adams carried its methods to Canada "
        "and then to the United States, where in the 1920s he directed the Regional Plan of New York and Its Environs.",
  strategy="The school that crowns the Street: every Bastide Square, Grand Boulevard and Cottage Estate in your realm "
           "earns more, and units trained here carry the Tradition of the Street. A National Wonder that never grows "
           "obsolete.",
  icon='A heraldic emblem of a town plan, a circle of streets around a square, set in a laurel wreath above a pair of '
       'dividers. Gold, deep green and white.',
  splash='A meeting of the Town Planning Institute in London around 1914: men in dark suits and a few women around a '
         'long table covered with coloured town plans and a large map of a garden city, one speaker pointing at a '
         'green belt with a pair of dividers, bookcases and framed plans on the panelled walls. Oak brown, map green '
         'and cream.')

# ------------------------------------------------------------------ New Towns (Atomic)
B(key='HZ_DEVELOPMENT_CORPORATION', kind='REG', name='Development Corporation', tech=NT, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('iFoodKept', 10), ('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(3))],
  flav=[('GROWTH', 5), ('PRODUCTION', 3)],
  summary='keeps 10 percent of the food on growth, +3 production, +3 gold',
  pedia="Under the New Towns Act of 1946 each British new town was built by its own development corporation, a public "
        "body whose board was appointed by the minister. It could buy land compulsorily, borrow from the Treasury, "
        "plan the town and build almost all of it: houses for rent, factories for incoming firms, shops, sites for "
        "schools, roads and the town centre. The rents and the rising value of the land were meant to repay the loans "
        "over time. Stevenage Development Corporation, set up in 1946, was the first, and Milton Keynes Development "
        "Corporation, set up in 1967, laid out a city on a grid of fast roads around older villages. When a town was "
        "complete, its corporation was wound up and its houses and land passed to the local council and to a "
        "commission for the new towns.",
  strategy="A public builder of whole towns helps a city grow faster after each new citizen and adds production and "
           "gold. The Pilot Plan of Brasilia makes every one richer.",
  icon='A white architect\'s model of a small new town with blocks, roads and trees on a table, a drawing roll beside '
       'it. White, pale green and blueprint blue.',
  splash=None)

B(key='HZ_BRASILIA_PILOT_PLAN', kind='WW', name='Pilot Plan of Brasilia', tech=NT, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 3),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_DEVELOPMENT_CORPORATION']))],
  eff=[('CommerceChanges', commerce(0, 0, 15))] + culture_doubling(1) +
      [('iHappiness', 3), ('YieldModifiers', yields(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DEVELOPMENT_CORPORATION', (2, 0, 2))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 5)], flav=[('GROWTH', 5), ('CULTURE', 4), ('PRODUCTION', 3)],
  nuke=True,
  summary='+15 culture (doubles), +3 happy, +10 percent production, every Development Corporation +2 gold +2 culture, '
          'Great Engineer points, tourism 5; needs a Development Corporation',
  pedia="In 1956 President Juscelino Kubitschek set out to build the inland capital that Brazil's constitution had "
        "called for since 1891, on the empty central plateau. A competition for its plan was won in 1957 by "
        "Lucio Costa, whose short report and sketches showed two axes crossing: a monumental axis of ministries ending "
        "at the Square of the Three Powers, and a curved residential axis of superblocks, each a group of apartment "
        "slabs raised on pillars around green space and a school. Oscar Niemeyer designed the principal buildings, and "
        "tens of thousands of workers built the city in less than four years. Brasilia was inaugurated on 21 April "
        "1960, and in 1987 Costa's Pilot Plan was inscribed on UNESCO's World Heritage List.",
  strategy="A capital built from nothing brings lasting culture, contentment, faster building and Great Engineers, "
           "and every Development Corporation you own earns more. It needs a Development Corporation in the city.",
  icon='The two curved white towers and twin bowls of a modernist parliament seen across a reflecting pool. White '
       'concrete, sky blue and red earth.',
  splash='Brasilia at dawn around 1960: the twin office towers and the upturned and downturned white bowls of the '
         'National Congress mirrored in a long pool, the wide Monumental Axis running away between rows of ministry '
         'slabs under a huge pale sky; on the red earth in the foreground a few workers in hard hats look up at it. '
         'White, red earth and dawn rose.')

# ------------------------------------------------------------------ Slum Upgrading (Information)
B(key='HZ_SETTLEMENT_UPGRADING_OFFICE', kind='REG', name='Settlement Upgrading Office', tech=SU, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('iHappiness', 2), ('iHealth', 2), ('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(3, 0, 2))],
  props=[('CRIME', -15), ('DISEASE', -15)], flav=[('GROWTH', 5), ('GOLD', 2)],
  summary='+2 happy, +2 health, +3 production, +3 gold, +2 culture, crime -15, disease -15',
  pedia="An upgrading office works inside an informal settlement rather than against it. Its engineers, planners and "
        "social workers map the lanes and plots as they are, agree with the residents which paths to pave, where "
        "drains, water points and toilets should go and which few houses must move, and help households gain secure "
        "title to the ground they occupy. Programmes on this model, from Jakarta's kampung improvement to Rio's "
        "Favela-Bairro, cost far less per family than rehousing, and residents who were sure they would not be "
        "evicted went on to rebuild their own houses in brick and concrete. The Orangi Pilot Project in Karachi showed "
        "that lane committees could build and pay for their own sewers when engineers gave them simple designs and "
        "tools.",
  strategy="Improving the settlements people have built for themselves makes a city happier and healthier, cuts crime "
           "and disease and adds production and gold. The Metrocable of Medellin makes every office stronger.",
  icon='A narrow hillside lane being paved with concrete, a new drain channel beside it and a water tap, brick houses '
       'on both sides. Concrete grey, brick orange and water blue.',
  splash=None)

B(key='HZ_METROCABLE_MEDELLIN', kind='WW', name='Metrocable of Medellin', tech=SU, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 20), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SETTLEMENT_UPGRADING_OFFICE']))],
  eff=[('iHappiness', 4), ('CommerceChanges', commerce(10, 0, 10)), ('iTradeRoutes', 1),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SETTLEMENT_UPGRADING_OFFICE', (2, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('CRIME', -20), ('TOURISM', 4)], flav=[('GROWTH', 5), ('GOLD', 3)],
  nuke=True,
  summary='+4 happy, +10 gold, +10 culture, +1 trade route, every Settlement Upgrading Office +2 gold +1 research, '
          'Great Engineer points, crime -20, tourism 4; needs pop 20 and a Settlement Upgrading Office',
  pedia="Medellin in Colombia fills the steep Aburra valley, and its poorest districts grew on slopes where no road could "
        "climb. On 7 August 2004 the city opened Line K of its Metrocable, a gondola lift of the kind built for ski "
        "resorts, rising from the Acevedo station of the metro to Santo Domingo Savio in the north-east, the first "
        "cable car in the world built for daily public transport. A journey that had taken residents more than two "
        "hours each way became a short ride above the roofs. The city built schools, parks, walkways and the Spain "
        "Library Park around the stations, "
        "and the cable car became the emblem of a city that set out to reach its poorest neighbourhoods first. More "
        "lines followed, and cities from Caracas to La Paz built their own.",
  strategy="A cable car to the hillside districts brings contentment, gold, culture, a trade route and Great Engineers, "
           "and every Settlement Upgrading Office you own earns more. It needs a large city with an upgrading office.",
  icon='A red gondola cabin hanging from a cable above a steep slope of brick houses, a pylon behind. Cable red, brick '
       'orange and valley green.',
  splash='Medellin in the late afternoon: a line of small red cable-car cabins climbs on steel pylons over a steep '
         'hillside packed with brick and concrete houses with flat roofs, children waving from a rooftop, the city '
         'spread in the valley below and green mountains beyond under towering clouds. Brick orange, cable red, green '
         'and gold light.')

# ------------------------------------------------------------------ Arcology Theory (Nanotech): space cities
# Caps (ROUND9_GUIDE 5, Nanotech, ordinary building; checked by hand in verify_ry.py): flat commerce <= 40, flat
# production <= 10, happiness + health <= 4, specialist slots <= 2, one percent modifier <= 3 / maintenance -5,
# no food, no per-citizen effect except as noted, property sources 10-35.
B(key='HZ_ARCOLOGY_BLOCK', kind='REG', name='Arcology Block', tech=AT, adv='ADVISOR_GROWTH', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_BERNAL_SPHERE'])), pop_above(40)],
  eff=[('iHappiness', 2), ('iHealth', 1), ('YieldChanges', yields(0, 8)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  flav=[('GROWTH', 4), ('PRODUCTION', 4)],
  cap='R9 ordinary Nanotech: production 8 of 10, happiness + health 3 of 4, 1 of 2 slots, no commerce, no food, no '
      'per-citizen effect',
  summary='space: +8 production, +2 happy, +1 health, 1 Engineer slot; needs a Bernal Sphere and more than 40 citizens '
          'while it is built',
  pedia="Soleri's arcologies were meant to put a whole town into one structure, with homes, workshops, schools and "
        "gardens stacked within a few minutes' walk of each other. In a habitat where every cubic metre has been "
        "lifted or mined and must be pressurised, shielded and lit, that density is a necessity rather than a choice. "
        "An arcology block folds housing, light industry and services into one deep structure built along the hull, "
        "with lifts, ramps and stairs in place of streets, so that a large population can live and work without "
        "crossing the habitat every day.",
  strategy="A compact block of homes and workshops adds production, contentment and an engineer to a grown space city. "
           "It needs a Bernal Sphere and a city of more than forty citizens while it is built.",
  icon='A tall stepped block of terraces and windows standing on the curved inner floor of a habitat, small gardens on '
       'its ledges. Concrete white, window gold and leaf green.',
  splash=None)

B(key='HZ_ARCOLOGY_UTILITY_SPINE', kind='REG', name='Arcology Utility Spine', tech=AT, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ARCOLOGY_BLOCK']))],
  eff=[('iMaintenanceModifier', -5), ('CommerceChanges', commerce(10))],
  props=[('AIR_POLLUTION', -15), ('WATER_POLLUTION', -15)], flav=[('GOLD', 4), ('PRODUCTION', 2)],
  cap='R9 ordinary Nanotech: maintenance -5 (the ordinary value), commerce 10 of 40, property sources -15 each '
      '(10-35), no food, no per-citizen effect',
  summary='space: -5 percent maintenance, +10 gold, air pollution -15, water pollution -15; needs an Arcology Block',
  pedia="The compact city was also meant to be a frugal one, sharing walls, heat and transport so that each resident "
        "needed less energy and land. In a space habitat the idea becomes a single utility spine running through the "
        "arcology blocks: one trunk for power, water, air, heat and waste, with recycling plants at its nodes and "
        "service galleries for the crews who keep it running. Short runs and shared plant lower the cost of running "
        "the city and keep its air and water clean.",
  strategy="One shared trunk for power, water, air and waste makes a space city cheaper to run, earns gold and cleans "
           "its air and water. It needs an Arcology Block.",
  icon='A thick vertical cylinder of bundled pipes and cables threaded through stacked decks, glowing green and blue '
       'lines along it. Steel grey, coolant blue and signal green.',
  splash=None)

# ------------------------------------------------------------------ Space Settlement Design (Nanotech): space cities
B(key='HZ_HABITAT_PLANNING_OFFICE', kind='REG', name='Habitat Planning Office', tech=SSD, adv='ADVISOR_GROWTH',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_BERNAL_SPHERE'])), pop_above(100)],
  eff=[('iHappinessPercentPerPopulation', 2), ('CommerceChanges', commerce(0, 5, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  flav=[('GROWTH', 5), ('CULTURE', 3)],
  cap='R9 per-citizen exception of batch BH (happiness 2 percent of population: +6 at 300 citizens, +9 at 450); '
      'commerce 15 of 40, 1 of 2 slots, no food; the big-city gate is the ONE-TIME ConstructCondition form',
  summary='space: happiness +2 percent of the population, +5 research, +10 culture, 1 Engineer slot; needs a Bernal '
          'Sphere and more than 100 citizens while it is built',
  pedia="The planners of the 1975 summer study treated a space settlement as a town to be laid out, not only a hull to "
        "be pressurised. The planning office of a grown habitat carries on that work for a population many times the "
        "study's ten thousand: it decides where new housing decks, workshops, parks and transit lines go on the curved "
        "floor, keeps views long and the sky open overhead, and hears residents before every change. A well-planned "
        "neighbourhood keeps a crowded city content as it grows.",
  strategy="Planning the curved streets of a very large habitat keeps its people content in proportion to their "
           "number and adds research and culture. Build it once the city has grown past a hundred citizens.",
  icon='A drafting table with a curved, ring-shaped town plan pinned to it, a small model of a wheel habitat beside '
       'it. Blueprint blue, white and soft green.',
  splash=None)

# ---------------------------------------------------------------- units (MB pattern: deep copy of a live unit + edits)
# Clones are taken with the UNION of every live entry's Builds (round-10 batches GL GS WI add builds to the live
# workers by merge entries; a clone of the core entry alone would lack them).
# review r11-rev-t4: the Locator is DROPPED (DECISIONS_R11 10, RY: a settler open for one column before the Colonist);
# its definition is kept below only as a record and is NOT emitted (UNITS filters it out).
DROPPED_UNITS = ['UNIT_HZ_LOCATOR']
UNITS = [
    dict(t='UNIT_HZ_LOCATOR', name='Locator', era='Medieval', src='UNIT_SETTLER', tech=PT, cost=None,
         upkeep=5, upg=['UNIT_COLONIST'], from_=['UNIT_SETTLER'], art_src='ART_DEF_UNIT_SETTLER_MALE', scale=1.0,
         pedia="When German-speaking settlers moved into the lands east of the Elbe in the twelfth and thirteenth "
               "centuries, a lord who wanted a new village or town engaged a locator, an entrepreneur who recruited the "
               "settlers, often from Flanders, the Rhineland or Saxony, led them to the site, measured out the streets "
               "and plots and arranged their first years free of dues. In return the locator received the hereditary "
               "office of village or town judge, several plots of his own and a share of the court fees, and often "
               "the right to run the mill or the inn. Hundreds of towns from Silesia to Prussia were laid out in this "
               "way under the town laws of Magdeburg and Lubeck.",
         help="A medieval founding party: it founds a city exactly as a Settler does, but its surveyed route lets it "
              "ignore the cost of terrain on the way to the site. Settlers can be upgraded to Locators, and Locators "
              "to Colonists.",
         brief="A medieval man in a fur-trimmed coat holding a long measuring rod and a rolled charter, leading a "
               "small group of settlers with a laden cart along a forest track. Earth brown, forest green and "
               "parchment cream.", dropped=True),
    # review: cost 1020 = the Modern Era Worker's 848 x 1.2 for its 1.2 x work rate (the column-median rule gave 1700,
    # twice the clone and close to the Robotic Work Crew's 2000, so no player would train it)
    dict(t='UNIT_HZ_CANDANGOS', name='Candangos', era='Atomic', src='UNIT_WORKER_MODERN', tech=NT, cost=1020,
         upkeep=5, workrate=420, upg=['UNIT_HZ_ROBOTIC_WORK_CREW'], from_=[], art_src='ART_DEF_UNIT_WORKERMODERN',
         scale=1.0,
         pedia="Candango was the name given to the workers who came from every part of Brazil, many from the poor "
               "north-east, to build Brasilia between 1956 and 1960. They cleared the plateau, poured the concrete of "
               "the superblocks and ministries and lived at first in wooden camps and in the Cidade Livre, the Free "
               "Town, a temporary settlement that later became the satellite town of Nucleo Bandeirante. At the peak "
               "tens of thousands worked in shifts by day and by floodlight at night to finish the capital in time "
               "for its inauguration. Bruno Giorgi's bronze sculpture Os Candangos, also called The Warriors, has "
               "stood in the Square of the Three Powers since 1959, and the word came to mean any native of the "
               "Federal District.",
         help="The builders of a new capital: an Atomic-era worker that works faster than the Modern Era Worker. It "
              "upgrades to the Robotic Work Crew.",
         brief="Construction workers in work shirts and straw hats with shovels and a wheelbarrow, a half-built white "
               "concrete tower and red earth behind them. Red earth, white concrete and denim blue."),
]
UNITS = [r for r in UNITS if not r.get('dropped')]

# review r11-rev-t4: batch WN's six LAND builds (staging\WN\notes_WN.md "Request to other batches' reviewers",
# DECISIONS_R11 15). WN merges them onto every live carrier of BUILD_FARM; the Candangos are a full copy and get them
# here (as UD / UE do). All six technologies (latest Coastal Engineering, new-grid 116) are reachable while the
# Candangos are trainable (New Towns 117 to Personal Robots 149); Saltpetre Beds' build is obsolete from Nitrogen
# Fixation (98), so the engine never offers it to them - harmless, listed as UD and UE list it.
WN_LAND_BUILDS = ['BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_CATTLE_RANCH', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_POLDER',
                  'BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_SALTPETRE_BEDS']

# ---------------------------------------------------------------- re-home proposals (verdicts: notes_RY.md 3)
# review r11-rev-t4: all three proposals REFUSED on the final plan (new-grid columns, the acceptance rule of
# tools/rehome_check_r11.py --all and DECISIONS_R11 10): Garden City New Urbanism 110 -> Garden Cities 91 = 19 columns
# EARLIER (limit -15); Arcosanti Renewable Energy 123 -> Arcology Theory 148 = 25 later and Kalpana One Automated
# Urbanization 143 -> Space Settlement Design 165 = 22 later (no live wonder moves more than 9 columns later in round
# 11). rehome_check verdicts were SAFE-EARLIER / SAFE-LATER / SAFE-LATER; the distance rule refuses them.
REFUSED_REHOME = ['BUILDING_GARDEN_CITY', 'BUILDING_ARCOSANTI', 'BUILDING_HZ_KALPANA_ONE']
REHOME = []

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_GREAT_ENGINEER', 'Georges-Eugene Haussmann', 'French administrator, 1809-1891; prefect of the Seine 1853-1870, rebuilt Paris'),
    ('UNIT_GREAT_ENGINEER', 'Eugene Belgrand', 'French engineer, 1810-1878; the sewers and spring-water supply of Haussmann\'s Paris'),
    ('UNIT_GREAT_ENGINEER', 'Ildefons Cerda', 'Catalan engineer, 1815-1876; plan of the Barcelona Eixample (1859), Teoria general de la urbanizacion (1867)'),
    ('UNIT_ARTIST', 'Daniel Burnham', 'American architect, 1846-1912; Plan of Chicago (1909, with Edward Bennett)'),
    ('UNIT_GREAT_STATESMAN', 'Ebenezer Howard', 'English reformer, 1850-1928; To-morrow (1898), founder of the garden city movement'),
    ('UNIT_GREAT_ENGINEER', 'Raymond Unwin', 'English architect and planner, 1863-1940; plans of Letchworth and Hampstead Garden Suburb'),
    ('UNIT_GREAT_STATESMAN', 'Thomas Adams', 'Scottish planner, 1871-1940; first president of the Town Planning Institute (1914)'),
    ('UNIT_ARTIST', 'Le Corbusier', 'Swiss-French architect, 1887-1965; plan of Chandigarh (from 1951)'),
    ('UNIT_ARTIST', 'Lucio Costa', 'Brazilian architect and planner, 1902-1998; Pilot Plan of Brasilia (1957)'),
    ('UNIT_GREAT_STATESMAN', 'Akhtar Hameed Khan', 'Pakistani development pioneer, 1914-1999; founded the Orangi Pilot Project (1980)'),
    ('UNIT_GREAT_STATESMAN', 'Jane Jacobs', 'American-Canadian writer, 1916-2006; The Death and Life of Great American Cities (1961)'),
    ('UNIT_ARTIST', 'Paolo Soleri', 'Italian-American architect, 1919-2013; coined arcology (1969), began Arcosanti (1970)'),
]

HINTS = [
    "The Town Planning Institute, the capstone of the Street, needs two Grand Boulevards and two Cottage Estates in "
    "your empire, and makes every Bastide Square, Grand Boulevard and Cottage Estate you own earn more.",
    "The Habitat Planning Office keeps a space city content in proportion to its population, but it can only be "
    "built in a city of more than a hundred citizens.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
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
    if e.get('capstone') and USE_TRADITION:      # schema order: FreePromoTypes immediately before MapCategoryTypes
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
    if is_space(e) and e['kind'] == 'REG':
        s = (1, 1, 1, 1)
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if is_space(e) else 10, 'NW': 6, 'REG': 4}[e['kind']]))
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


# ====================================================================================== EMIT: units (lxml)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, want):
    """Type -> [elements] for the wanted Types: every entry (full ones and zDepend merge entries) in load order"""
    out = collections.defaultdict(list)
    for rel in R['kinds'][kind]['files']:
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in want:
                    out[tt[0].text.strip()].append((rel, e))
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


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
        raise KeyError('<%s> not in clone and no anchor given' % tag)
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def full_entry(entries):
    for rel, e in entries:
        if not os.path.basename(rel).lower().startswith('zdepend') and child(e, 'Domain') is not None:
            return e
    raise KeyError('no full entry')


def union_builds(entries):
    seen = []
    for rel, e in entries:
        b = child(e, 'Builds')
        if b is None:
            continue
        for c in b:
            if ln(c) == 'BuildType' and c.text and c.text.strip() not in seen:
                seen.append(c.text.strip())
    return seen


def art_type(r):
    return 'ART_DEF_UNIT_HZ_' + r['t'][len('UNIT_HZ_'):]


def build_unit(r, live):
    entries = live[r['src']]
    u = strip_ns(copy.deepcopy(full_entry(entries)))
    t = r['t']
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', r['tech'])
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg'])))
    put(u, 'iBaseUpkeep', r['upkeep'])
    if r['cost'] == 'rule':
        put(u, 'iCost', unit_cost(r['tech']))
    elif isinstance(r['cost'], int):
        put(u, 'iCost', r['cost'])
    b = union_builds(entries)
    if 'BUILD_FARM' in b:
        b += [x for x in WN_LAND_BUILDS if x not in b]
    if b:
        put(u, 'Builds', X('<Builds>%s</Builds>' % ''.join('<BuildType>%s</BuildType>' % x for x in b)))
    k = t[len('UNIT_HZ_'):]
    if k == 'LOCATOR':
        put(u, 'bIgnoreTerrainCost', 1, after='iMoves')          # the place the Colonist has it
    elif k == 'CANDANGOS':
        put(u, 'Capture', t)
        put(u, 'iWorkRate', r['workrate'])
    else:
        raise KeyError(k)
    # the button is mesh group 0's early art define: ours
    groups = [g for g in child(u, 'UnitMeshGroups') if ln(g) == 'UnitMeshGroup']
    child(groups[0], 'EarlyArtDefineTag').text = art_type(r)
    return u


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


def write_units():
    live = load_live('UnitInfo', set(r['src'] for r in UNITS) | set(s for r in UNITS for s in r['from_']))
    arts = load_live('UnitArtInfo', set(r['art_src'] for r in UNITS))
    built = [(r, build_unit(r, live)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 batch RY (thread "the Street"): two units, clones of live units with short '
           'edit lists; generated by HorizonsDev/staging/RY/_work/gen_ry.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RY, 'Modules', 'Horizons', 'Horizons_RY_CIV4UnitInfos.xml'), '\n'.join(out))

    merges = collections.OrderedDict()
    for r in UNITS:
        for src in r['from_']:
            merges.setdefault(src, []).append(r['t'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 batch RY: upgrade edges from live units into the new units. Sparse merge '
           'entries: Type + UnitUpgrades (lists unite, every live upgrade stays); FormationType restated as '
           'FORMATION_TYPE_DEFAULT; CivilizationNames / ExtraHoverText / combat modifiers copied where the live entry '
           'has them. Generated by gen_ry.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for src, tgts in merges.items():
        lv = full_entry(live[src])
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = src
        for tag in ('CivilizationNames', 'ExtraHoverText'):
            c = child(lv, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        e.append(X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in tgts)))
        for tag in ('iAttackCombatModifier', 'iDefenseCombatModifier'):
            c = child(lv, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        out.append('\t\t<!-- %s gains the upgrade %s -->' % (src, ', '.join(tgts)))
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    zp = os.path.join(RY, 'Modules', 'Horizons', 'zDepend_Horizons_RY_CIV4UnitInfos.xml')
    if merges:
        write(zp, '\n'.join(out))
    elif os.path.exists(zp):
        os.remove(zp)          # review: the only merge edge (Settler -> Locator) went with the Locator

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11 batch RY: unit art defines. Every model, animation and shadow is an existing '
           'one; only Type, Button and fScale are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(arts[r['art_src']][0][1]))
        for k in list(a.attrib):
            del a.attrib[k]
        put(a, 'Type', art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        if r['scale'] != 1.0:
            sc = child(a, 'fScale')
            sc.text = '%.3g' % (float(sc.text) * r['scale'])
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RY, 'Modules', 'Horizons', 'Horizons_RY_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    return built, merges


# ====================================================================================== main
def text_entries():
    out = []
    for t in our_techs():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        k = 'TXT_KEY_' + r['t']
        out += [(k, r['name']), (k + '_PEDIA', r['pedia']), (k + '_HELP', r['help'])]
    return out


def main():
    techs = our_techs()
    missing = [t for t in techs if t not in TECHS] + [t for t in TECHS if t not in techs]
    if missing:
        # a technology the plan dropped or placed: move its content (ROUND11_GUIDE 4.2) - stop until the table follows
        sys.exit('technologies not matching the plan / draft: %s' % missing)
    for e in SPEC:
        if e['tech'] not in techs:
            sys.exit('building %s on a technology outside the thread: %s' % (e['key'], e['tech']))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RY (round 11 "Grandeur", thread "the Street"): cities and their planning - '
           '%d ordinary buildings (%d for space cities), %d World Wonders, %d National Wonder; generated by '
           'HorizonsDev/staging/RY/_work/gen_ry.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'REG' and is_space(e)),
               sum(1 for e in SPEC if e['kind'] == 'WW'), sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RY, 'Modules', 'Horizons', 'Horizons_RY_CIV4BuildingInfos.xml'), '\n'.join(xml))

    built, merges = write_units()

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RY, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RY_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in techs:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RY, 'techs_RY.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in techs:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'], r['brief'] + ' Unit button, readable at 64 pixels.')))
    write(os.path.join(RY, 'art_RY.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RY, 'rehome_RY.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RY, 'gp_names_RY.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RY, 'hints_RY.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s' % (PLAN_SRC or 'none (draft rows)'))
    if not USE_TRADITION:
        print('TRADITION: %s is not staged yet (batch NA): the capstone carries no FreePromoTypes block - re-run '
              'gen_ry.py once NA is staged' % TRADITION)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)'
              % (t, tech_cost_col(t), DRAFT_ALL[t]['era']))
    print('written: %d buildings, %d units, %d merge entries, %d text entries, %d art rows, %d re-homes, %d names, %d hints'
          % (len(SPEC), len(built), len(merges), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    for r, u in built:
        print('  UNIT %-24s %-32s cost %s' % (r['t'], r['tech'], (child(u, 'iCost').text if child(u, 'iCost') is not None else '(none, as its clone)')))


if __name__ == '__main__':
    main()
