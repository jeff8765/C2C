# -*- coding: ascii -*-
"""Generator for Horizons batch IB (round 11 "Grandeur"): the new civic category Urbanism (CIVICOPTION_HZ_CITIES)
and its 11 civics, a LADDER from the effect-free default to orbital city plans.

    python gen_ib.py

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_IB_CIV4CivicOptionInfos.xml     the option CIVICOPTION_HZ_CITIES ("Urbanism")
    ..\\Modules\\Horizons\\Horizons_IB_CIV4CivicInfos.xml           11 civics, the default first, then by technology column
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_IB_CIV4GameText.xml
    ..\\art_IB.tsv                                                 11 icon requests
    table_IB.txt (here)                                           the short table for the notes (which tech was used)
Edit here, re-run, then run verify_ib.py. Never hand-edit the generated files.

Pattern: round 8's batch VP (staging\\VP\\_work\\gen_vp.py) - writer, tag order, text and art file shapes.

Technologies (AUTHOR brief): each civic names its PLANNED technology (plan column `tech` of
content\\r11\\civics\\CIVICS_PLAN_R11.tsv) and a live FALLBACK. At generation time:
    planned technology live (content\\r11\\weave\\grid_after.tsv) or held by content\\r11\\TECH_PLAN_R11.tsv -> planned
    otherwise (a draft `must` technology the architect has not placed, or dropped)                      -> fallback
The script prints which, and ORDERS the civics by the column of the technology used (new grid); the ladder is by
column, so verify_ib.py checks the effects in that order.

Table fields
    key       <NAME> of CIVIC_HZ_<NAME>;  name  display name (plan)
    era       the plan's era (printed beside the era of the technology actually used)
    tech      planned technology; None = the default of the new category (no upkeep, no anarchy, NO effect tag)
    fallback  live technology used when the planned one is not placed
    branch    'main' for the ladder; 'earth' / 'space' for the Nanotech sidegrade pair (each must beat 'main' below it,
              the top must beat both)
    upkeep    LOW / MEDIUM / HIGH / EXTREME;  anarchy  iAnarchyLength (DECISIONS_R11 6: 1)
    eff       ordered (tag, value) list. Value forms: int; (f, p, c) yields; (g, r, c, e) commerce; [(TYPE, n), ...]
    ai        iAIWeight (per city, CvPlayerAI.cpp 13150; 0 = no tag)
    flav      AI flavours (FLAVOR_ omitted)
    pedia, strategy, icon=(subject, brief)
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import grid_ib as G

BATCH = 'IB'
OPTION_NEW = 'CIVICOPTION_HZ_CITIES'
OPTION_KEY = 'HZ_CITIES'
OPTION_NAME = 'Urbanism'
OPTION_ABBR = 'Urb.'

CIVICS = []


def C(**k):
    k.setdefault('ai', 0)
    k.setdefault('fallback', None)
    k.setdefault('branch', 'main')
    CIVICS.append(k)


# Effect shorthands (the plan's legend): Y yields f/p/c, C commerce g/r/c/e, capC capital commerce, CM city-count
# maintenance, DM distance maintenance, OAM other-area maintenance, HE health, H happiness, LCH happiness in the
# largest cities, SEC commerce per specialist, ANG percent anger, BH happiness on a building.
Y, CO, CAPC = 'YieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers'
CM, DM, OAM = 'iNumCitiesMaintenanceModifier', 'iDistanceMaintenanceModifier', 'iOtherAreaMaintenanceModifier'
HE, H, LCH = 'iExtraHealth', 'iCivicHappiness', 'iLargestCityHappiness'
SEC, ANG, BH = 'SpecialistExtraCommerces', 'iCivicPercentAnger', 'BuildingHappinessChanges'

# ======================================================================================================= URBANISM
# The first entry is the default of the category: no tech, no upkeep, no anarchy weight and NO effect tag at all
# (an old save receives it without its effects being applied, ENGINE_FACTS_R7_CIVIC.md section 6c).
C(key='ORGANIC_GROWTH', name='Organic Growth', era='PREHISTORIC', tech=None, upkeep=None, anarchy=0, eff=[], flav=[],
  pedia="Most towns in history were never planned. Houses went up where paths met, beside a spring, a ford or a "
        "shrine, and each family built as far as its neighbours allowed. At Catalhoyuk in Anatolia, a town lived in for "
        "well over a thousand years from before 7000 BC, the mud-brick houses stood wall against wall with no streets "
        "between them; people walked across the roofs and climbed down into most homes through openings in them. "
        "Later towns grew in the same way along roads and around markets, and their lanes still bend where an old "
        "field boundary or stream once ran: the medina of Fez and the old centres of many European towns kept the "
        "shape of such growth for centuries. Custom, not a plan, decided who built where.",
  strategy="The way every people begins: it costs nothing and does nothing. Choose a plan for your cities when your "
           "realm can pay for one.",
  icon=('Mud-brick houses packed wall to wall with ladders on the roofs',
        'A tight cluster of flat-roofed mud-brick houses built wall against wall with no streets, wooden ladders '
        'leaning out of roof openings, a few people on the roofs, under a pale morning sky. Ochre clay, straw yellow '
        'and soft blue.'))

C(key='TEMPLE_CITIES', name='Temple Cities', era='ANCIENT', tech='TECH_HZ_CENSUS', upkeep='LOW', anarchy=1,
  eff=[(Y, (1, 1, 1)), (CO, (0, 0, 2, 0)), (CM, -5)],
  flav=[('PRODUCTION', 1), ('CULTURE', 1)],
  pedia="In the first cities of southern Mesopotamia the house of the god was also the greatest household in town. "
        "The temples of Uruk, Girsu and their neighbours held fields, herds, orchards and workshops, fed their "
        "workers from their storehouses and wrote down everything they gave out. The oldest writing known, clay "
        "tablets from the Eanna precinct of Uruk from the late fourth millennium BC, is mostly bookkeeping of this "
        "kind: barley, beer, sheep, fields, labour and the rations of workers. In the twenty-fourth century BC the "
        "temple of the goddess Bau at Girsu kept an archive of its estate, and about 1,800 of its tablets survive: "
        "lists of land, harvests, herds and the people the temple fed. The temple storehouse was the granary, the "
        "workshop and the memory of the town, and its scribes kept the whole community in order.",
  strategy="The temple storehouse organises the town: a little more of every yield, some culture and cheaper cities. "
           "A first step beyond custom for a young realm.",
  icon=('A stepped temple platform above a walled town, with a counting tablet',
        'A stepped mud-brick temple platform with a small shrine on top rising above the flat roofs of a walled '
        'town by a river, and in the foreground a palm-sized clay tablet marked with round tally impressions. Sun-'
        'baked clay, river blue and warm gold.'))

C(key='HIPPODAMIAN_PLAN', name='Hippodamian Plan', era='CLASSICAL', tech='TECH_CITY_PLANNING', upkeep='LOW', anarchy=1,
  eff=[(Y, (1, 2, 2)), (CO, (0, 0, 2, 0)), (CM, -5), (HE, 1)],
  flav=[('PRODUCTION', 2), ('GROWTH', 1)],
  pedia="Aristotle names Hippodamus of Miletus, a man of the fifth century BC, as the first to give careful thought to "
        "the arrangement of cities, and says that he laid out the Piraeus, the harbour town of Athens. The method he "
        "stood for was older than he was: straight streets crossing at right angles, blocks of equal house plots, and "
        "land set aside for temples, the market and public buildings. Miletus itself was rebuilt on such a grid after "
        "the Persian wars, and later tradition gave Hippodamus the plans of Thurii in Italy and of Rhodes as well. "
        "Rome carried the grid into its army camps and colonies; Timgad in Numidia, founded by Trajan in AD 100, is a "
        "grid of streets around a forum. A grid was quick to survey, fair to divide and easy to extend, and it is "
        "still the plan of countless towns.",
  strategy="The grid makes every city healthier and more productive, with more commerce from orderly markets and "
           "cheaper cities.",
  icon=('A Greek town on a strict street grid beside a harbour',
        'A small Greek town seen from above at an angle: white stone houses in equal blocks on a strict grid of '
        'straight streets, one open block for the agora and a temple on a terrace, a blue harbour along one edge. '
        'White stone, terracotta roofs and Aegean blue.'))

C(key='CHARTERED_TOWNS', name='Chartered Towns', era='MEDIEVAL', tech='TECH_HZ_PLANNED_TOWNS', fallback='TECH_CHARTERS',
  upkeep='MEDIUM', anarchy=1,
  eff=[(Y, (2, 2, 2)), (CO, (2, 0, 2, 0)), (CM, -10), (HE, 1)],
  flav=[('GOLD', 2), ('PRODUCTION', 1)],
  pedia="In medieval Europe lords and kings founded new towns to fill empty land and their own treasuries. A founder "
        "marked out streets and house plots, often around a market square, and granted the settlers a charter: "
        "personal freedom, fixed rents, a market and a court of their own. The dukes of Zahringen founded Freiburg im "
        "Breisgau in 1120 as a free market town. Between 1222 and 1372 counts of Toulouse and kings of France and "
        "England founded hundreds of planned towns called bastides, among them Monpazier, founded in 1284 for Edward I as "
        "duke of Aquitaine. East of the Elbe, agents called locators recruited settlers and laid out towns and "
        "villages under German town law. The new towns paid their founders in rents, tolls and taxes, and many of "
        "their market squares are still the heart of the town.",
  strategy="Chartered towns pay their founders: more gold, better yields and cheaper cities across a growing realm.",
  icon=('An arcaded market square with a sealed charter',
        'The arcaded stone market square of a small planned medieval town seen from one corner, a timber market hall '
        'in the middle, and in the foreground a parchment charter hanging from a cord with a large red wax seal. '
        'Honey-coloured stone, oak brown and seal red.'))

C(key='GRAND_MANNER', name='Grand Manner', era='RENAISSANCE', tech='TECH_DIVINE_RIGHT', upkeep='MEDIUM', anarchy=1,
  eff=[(Y, (2, 3, 3)), (CO, (2, 0, 3, 0)), (CAPC, (0, 0, 5, 0)), (CM, -10), (HE, 1)],
  flav=[('CULTURE', 3), ('PRODUCTION', 1)],
  pedia="From the late sixteenth century rulers cut straight avenues through their capitals and ended them on a "
        "church, a palace or an obelisk. Pope Sixtus V, in a reign of only five years (1585-90), had his architect "
        "Domenico Fontana open new streets between the great basilicas of Rome and raise four ancient obelisks as "
        "landmarks along them. Louis XIV made Versailles the seat of his court in 1682, and the avenues of its town run "
        "straight to the palace. In 1791 Pierre Charles L'Enfant drew the plan of Washington, with broad diagonal "
        "avenues laid across a grid of streets between the Capitol and the President's House. Such plans served "
        "ceremony and power, and they gave capitals long views, great squares and processions that awed every "
        "visitor.",
  strategy="Avenues and squares raise culture in every city and above all in the capital, with better yields and "
           "cheaper cities.",
  icon=('A straight avenue ending at an obelisk and a dome',
        'A long straight avenue between rows of trees and pale palace facades, ending at a tall stone obelisk in '
        'front of a domed church, in warm evening light. Travertine cream, leaf green and gold.'))

C(key='GRAND_BOULEVARDS', name='Great Renovation',   # review (decision 14): was 'Grand Boulevards' (the Street's building 'Grand Boulevard'); Type stays
  era='INDUSTRIAL', tech='TECH_HZ_BOULEVARD_PLANNING',
  fallback='TECH_MODERN_SANITATION', upkeep='HIGH', anarchy=1, ai=2,
  eff=[(Y, (2, 4, 3)), (CO, (2, 1, 3, 0)), (CAPC, (0, 0, 5, 0)), (CM, -10), (HE, 2), (H, 1)],
  flav=[('PRODUCTION', 3), ('GROWTH', 1)],
  pedia="In the middle of the nineteenth century crowded industrial capitals were cut open and rebuilt as wholes. As "
        "prefect of the Seine from 1853 to 1870, Georges-Eugene Haussmann drove broad boulevards through old Paris "
        "for Napoleon III, lined them with uniform apartment houses and linked the railway stations. The engineer "
        "Eugene Belgrand made the sewers under the streets four times longer in less than twenty years, and Adolphe "
        "Alphand laid out the Bois de Boulogne and the Buttes-Chaumont. In 1857 Emperor Franz Joseph ordered the "
        "walls of Vienna torn down for the Ringstrasse, and in 1859 Ildefons Cerda planned the Eixample of "
        "Barcelona, a grid of square blocks with cut corners. The rebuilt cities were healthier and grander; how "
        "much their poorer people gained or lost by it is argued to this day.",
  strategy="Rebuilding cities as wholes brings health, happiness, production and culture, and keeps a large realm "
           "cheap to run.",
  icon=('A star of tree-lined boulevards with a sewer tunnel below',
        'Broad tree-lined boulevards of cream stone apartment houses with iron balconies meeting at a round star-'
        'shaped square, and below the street a cut-away arched sewer tunnel with water flowing. Cream stone, slate '
        'grey roofs, plane-tree green.'))

C(key='TOWN_AND_COUNTRY_PLANNING', name='Town and Country Planning', era='ATOMIC', tech='TECH_HZ_NEW_TOWNS',
  fallback='TECH_NEW_URBANISM', upkeep='HIGH', anarchy=1,
  eff=[(Y, (3, 4, 4)), (CO, (2, 2, 3, 0)), (CAPC, (0, 0, 5, 0)), (CM, -15), (DM, -5), (HE, 2), (H, 1)],
  flav=[('GROWTH', 2), ('PRODUCTION', 2)],
  pedia="After the Second World War governments took charge of how all land was used. Britain's New Towns Act of 1946 "
        "let the state build whole towns, Stevenage first, and the Town and Country Planning Act of 1947 made almost "
        "every new building need permission under a plan, while green belts kept open country around London and "
        "other cities. Finland built the garden town of Tapiola beside Helsinki from 1953; Stockholm opened Vallingby "
        "in 1954 around a station of its new underground railway; and in 1967 Britain designated Milton Keynes, "
        "planned for a quarter of a million people. Planning put parks, schools and decent homes within reach of "
        "every new street. In 1961 Jane Jacobs warned that it could also drain the life from the streets it "
        "meant to improve.",
  strategy="Planning every city lowers upkeep across the realm, above all in distant provinces, and raises yields, "
           "health and happiness.",
  icon=('A planned new town ringed by a green belt',
        'A neat new town seen from the air: low brick terraces and a few slab blocks around a central tower and '
        'a station, with a broad ring of green fields and woods around it like a belt, and a road leading away. '
        'Brick red, fresh green and pale concrete.'))

C(key='COMPACT_CITY', name='Compact City', era='INFORMATION', tech='TECH_MEGACITIES', upkeep='HIGH', anarchy=1,
  eff=[(Y, (3, 5, 4)), (CO, (3, 2, 3, 0)), (CAPC, (0, 0, 5, 0)), (CM, -15), (DM, -10), (HE, 2), (H, 1), (LCH, 1)],
  flav=[('PRODUCTION', 2), ('GOLD', 2), ('GROWTH', 1)],
  pedia="By the 1970s the spread of suburbs had made many cities long, car-bound and costly to serve. In 1973 the "
        "mathematicians George Dantzig and Thomas Saaty published Compact City, a design for a dense city in which "
        "homes, work and services lie close together. Curitiba in Brazil shaped its growth along dedicated express "
        "bus lanes from 1974. In the following decades planners in many "
        "countries turned against sprawl and began to build up rather than out, around railway stations and "
        "transit lines, mixing homes, offices and shops in the same streets. Compact cities use less land and energy for each "
        "person and keep shops and services within walking distance, and the largest of them grew denser and "
        "richer than ever.",
  strategy="Dense, mixed cities pay most in the largest cities, with better yields, health and happiness and a "
           "cheaper realm.",
  icon=('Dense mid-rise blocks around a station with a bus lane',
        'Dense mid-rise blocks with shops at street level clustered tightly around a glass railway station, a red '
        'bus lane running straight through, trees and cyclists, at dusk with lit windows. Warm window yellow, '
        'brick, glass blue and signal red.'))

C(key='ARCOLOGICAL_PLANNING', name='Arcological Planning', era='NANOTECH', tech='TECH_HZ_ARCOLOGY_THEORY',
  fallback='TECH_AUTOMATED_URBANIZATION', branch='earth', upkeep='HIGH', anarchy=1, ai=2,
  eff=[(Y, (3, 6, 5)), (CO, (3, 3, 3, 0)), (CAPC, (0, 0, 5, 0)), (CM, -15), (DM, -10), (HE, 3), (H, 2), (LCH, 1),
       (BH, [('BUILDING_SKYSCRAPER', 2)])],
  flav=[('PRODUCTION', 3), ('GROWTH', 2)],
  pedia="The architect Paolo Soleri joined two words, architecture and ecology, into arcology: a whole town in one "
        "dense structure, where people walk to everything and the land around stays open. His book Arcology: The "
        "City in the Image of Man (1969) drew dozens of such cities, some for hundreds of thousands of people, and in "
        "1970 he and his students began to build Arcosanti in the Arizona desert, a prototype meant in time for 5,000 "
        "people. Later a Japanese builder proposed a pyramid of linked towers over Tokyo Bay for a million. Arcological "
        "planning makes such designs the rule for a whole city: vertical, compact and mixed, with transport, energy "
        "and food built into its frame, and the countryside left to farms and forest.",
  strategy="For dense cities on Earth: the strongest yields of the age, more health and happiness, and contented "
           "skyscrapers. The orbital choice of the same age favours specialists instead.",
  icon=('A vast terraced pyramid city rising from a desert',
        'A single enormous terraced pyramid-shaped city structure rising from a pale desert plain, its stepped '
        'terraces green with gardens and its faces dotted with windows, a small figure-scale road leading to it. '
        'Sand, concrete grey and garden green under a clear sky.'))

C(key='HABITAT_ZONING', name='Habitat Zoning', era='NANOTECH', tech='TECH_HZ_SPACE_SETTLEMENT_DESIGN',
  fallback='TECH_HZ_SPIN_GRAVITY', branch='space', upkeep='HIGH', anarchy=1, ai=2,
  # review r11-rev-c: the final plan put Space Settlement Design at 165 (Transhuman), 17 columns after its Earth
  # sidegrade Arcological Planning (148): as a LATER rung it would be a downgrade (yields 3/5/4 < 3/6/5). The plan's own
  # fallback Spin Gravity (144, Nanotech) keeps the Earth / orbital pair in one era, as the civics plan designed it.
  use_fallback='review: pair kept in one era (Space Settlement Design 165 would make it a later, weaker rung)',
  eff=[(Y, (3, 5, 4)), (CO, (3, 3, 3, 0)), (CAPC, (0, 0, 5, 0)), (CM, -15), (DM, -10), (OAM, -10), (HE, 2), (H, 2),
       (LCH, 2), (SEC, (1, 0, 0, 0)), (ANG, -5)],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  pedia="How should a town be laid out on the inner floor of a spinning wheel? In the summer of 1975 a design study "
        "held at the NASA Ames Research Center with Stanford University answered in detail. Its report, Space "
        "Settlements: A Design Study (NASA SP-413, 1977), planned a torus about 1.8 kilometres across, turning once "
        "a minute, for 10,000 people. It shared out the curved floor among homes, shops, schools, parks, offices and "
        "light industry, put the farms on separate decks, and asked how densely people could live there and still "
        "feel at ease, with sunlight brought in by a great mirror. Later designs such as Kalpana One (2007) kept the "
        "method: zone a habitat by spin, light and noise, and let every resident reach every use in a short walk.",
  strategy="For great orbital habitats: every specialist earns gold, anger falls in proportion to the crowd, and "
           "habitats far from home cost less. The Earth choice of the same age favours yields instead.",
  icon=('The curved inner floor of a spinning torus habitat, zoned in bands',
        'Inside a rotating torus habitat: the floor curves upward on both sides into the distance, divided into '
        'neat bands of terraced homes, small parks and a strip of fields, with a bright window strip overhead. '
        'Pale metal, leaf green and soft daylight white.'))

C(key='HABITAT_CLUSTERS', name='Orbital Megalopolis',   # review (decision 14): was 'Habitat Clusters' (the improvement 'Habitat Cluster'); Type stays
  era='STELLAR', tech='TECH_COLONY_ARCOLOGY', upkeep='EXTREME', anarchy=1,
  ai=4,
  eff=[(Y, (4, 8, 5)), (CO, (4, 4, 4, 0)), (CAPC, (0, 0, 5, 0)), (CM, -20), (DM, -10), (OAM, -10), (HE, 3), (H, 3),
       (LCH, 2), (SEC, (1, 1, 0, 0)), (ANG, -10), (BH, [('BUILDING_SKYSCRAPER', 2), ('BUILDING_ARCOLOGY', 2)])],
  flav=[('PRODUCTION', 3), ('GROWTH', 3), ('GOLD', 2)],
  pedia="Gerard O'Neill never imagined a space colony standing alone. In The High Frontier (1976) he described his "
        "largest design, Island Three, as a pair of cylinders turning in opposite directions, each about 32 "
        "kilometres long and several kilometres across, and he expected the colonies to multiply, each new one built by "
        "the ones before from lunar and asteroid material. Planners of the space age took the idea further: many "
        "habitats run as one city, one for heavy industry, one for farms, one for homes and schools, each tuned to "
        "its own spin, light and climate and linked to the others by short, cheap trips. A cluster spreads risk, "
        "lets each habitat do what it does best, and turns a swarm of settlements into one megalopolis in orbit.",
  strategy="The best city order on Earth and in space: the strongest yields and commerce, gold and research from "
           "every specialist, and calm in the greatest habitats.",
  icon=('Several cylinder habitats in a cluster linked by lit transfer lines',
        'A group of five long rotating cylinder habitats with window stripes, floating at different angles in black '
        'space, linked by thin glowing transfer lines and small craft, with a bright sun at one edge. Silver, deep '
        'black and warm sunlight gold.'))


# ---------------------------------------------------------------------------------------------------------------- technologies
def resolve(e):
    """(technology used, its new-grid column, its era, 'planned' / 'fallback' / 'default', note)"""
    if e['tech'] is None:
        return None, 0, 'PREHISTORIC', 'default', ''
    cols = G.columns()
    plan = G.plan_rows()
    eras = tech_eras()
    t = e['tech']
    if e.get('use_fallback') and e['fallback'] in cols:     # review r11-rev-c override (see the civic's comment)
        fb = e['fallback']
        return fb, cols[fb], (plan[fb]['era'] if fb in plan else eras.get(fb, '?')).upper(), 'fallback', e['use_fallback']
    if t in cols:                       # live (grid_after) or placed by the plan
        era = (plan[t]['era'] if t in plan else eras.get(t, '?')).upper()
        return t, cols.get(t), era, 'planned', ''
    fb = e['fallback']
    if not fb or fb not in cols:
        raise SystemExit('%s: planned %s is not placed and the fallback %s is not live' % (e['key'], t, fb))
    note = 'not in TECH_PLAN_R11.tsv yet' if t in G.draft_rows() else 'not in the plan nor the draft (dropped?)'
    return fb, cols[fb], (plan[fb]['era'] if fb in plan else eras.get(fb, '?')).upper(), 'fallback', '%s %s' % (t, note)


_eras = {}


def tech_eras():
    """live technology eras (names_existing_r11.tsv kind tech: tech_era)"""
    if not _eras:
        for r in G.tsv(os.path.join(G.R11, 'names_existing_r11.tsv')):
            if r.get('kind') == 'tech' and r.get('tech_era'):
                _eras[r['type']] = r['tech_era']
    return _eras


def ordered():
    """[(civic, tech, col, era, how, note)] - the default first, then by column (stable: table order on a tie)"""
    rows = [(e,) + resolve(e) for e in CIVICS]
    return [rows[0]] + sorted(rows[1:], key=lambda r: r[2])


# ---------------------------------------------------------------------------------------------------------------- writer
# live tag order of CIV4CivicInfos.xml (round 7's order.py; copied from gen_vp.py)
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript', 'iExpInBorderModifier',
         'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist', 'iTradeRoutes', 'bNoForeignTrade',
         'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion', 'bNoNonStateReligionSpread',
         'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iStateReligionUnitProductionModifier',
         'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'YieldModifiers', 'CapitalYieldModifiers',
         'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces',
         'SpecialistCommercePercentChanges', 'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iRevIdxLocal', 'iRevIdxNational',
         'iRevIdxSwitchTo', 'iRevReligiousFreedom', 'iRevLaborFreedom', 'iRevEnvironmentalProtection', 'iRevDemocracyLevel',
         'bCommunism', 'bCanDoElection', 'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier',
         'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers', 'BuildingProductionModifiers',
         'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges', 'iPopulationgrowthratepercentage',
         'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {  # tag -> (entry element, type element, value element)
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}


def xml_value(tag, v):
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def civic_tags(e, tech):
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', OPTION_NEW), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', tech or 'NONE')]
    if e['tech'] is None:
        assert not e['eff'] and not e['flav'] and e['upkeep'] is None and not e['anarchy'] and not e.get('ai')
        return d
    d.append(('iAnarchyLength', e['anarchy']))
    if e['upkeep']:
        d.append(('Upkeep', 'UPKEEP_' + e['upkeep']))
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += list(e['eff'])
    if e['flav']:
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def civic_xml(e, tech):
    out = ['\t\t<CivicInfo>']
    for tag, v in civic_tags(e, tech):
        emit(out, 3, tag, xml_value(tag, v))
    out.append('\t\t</CivicInfo>')
    return out


# ---------------------------------------------------------------------------------------------------------------- short forms
def short(tag, v):
    s = {H: '%+d happy', LCH: '%+d happy in the largest cities', DM: 'distance maintenance %+d',
         CM: 'city-count maintenance %+d', OAM: 'other-area maintenance %+d', HE: '%+d health',
         ANG: 'anger %+d percent of population'}
    if tag in s:
        return s[tag] % v
    if tag in YIELD3:
        return 'yields %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in COMM4:
        return {CO: 'commerce', CAPC: 'capital commerce', SEC: 'per specialist'}[tag] + \
            ' %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == BH:
        return '; '.join('%s %+d happy' % (t.split('_', 1)[1].replace('_', ' ').title(), n) for t, n in v)
    return '%s %s' % (tag, v)


def summary(e):
    if e['tech'] is None:
        return '(default: no effect, no upkeep)'
    parts = [short(k, v) for k, v in e['eff']]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


# ---------------------------------------------------------------------------------------------------------------- checks + main
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    problems = []
    seen = set()
    for e in CIVICS:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences (1-2)' % (k, sentences(e['strategy'])))
    if CIVICS[0]['tech'] is not None:
        problems.append('the first Urbanism civic must be the tech-less default')
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    rows = ordered()
    mod = os.path.join(IB, 'Modules', 'Horizons')
    txt = os.path.join(IB, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    write(os.path.join(mod, 'Horizons_IB_CIV4CivicOptionInfos.xml'), [
        "<?xml version='1.0' encoding='UTF-8'?>",
        '<!-- Horizons module, batch IB (round 11 "Grandeur"): the new civic category Urbanism -->',
        '<Civ4CivicOptionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
        '\t<CivicOptionInfos>', '\t\t<CivicOptionInfo>', '\t\t\t<Type>%s</Type>' % OPTION_NEW,
        '\t\t\t<Description>TXT_KEY_%s</Description>' % OPTION_NEW, '\t\t</CivicOptionInfo>', '\t</CivicOptionInfos>',
        '</Civ4CivicOptionInfos>'])

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch IB (round 11 "Grandeur"): the %d civics of the new category Urbanism (its default, '
           'Organic Growth, first; the others in technology-column order) -->' % len(CIVICS),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for r in rows:
        xml += civic_xml(r[0], r[1])
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_IB_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    text('TXT_KEY_' + OPTION_NEW, OPTION_NAME)
    text('TXT_KEY_CIVICOPTION_ABBR_' + OPTION_KEY, OPTION_ABBR)
    for r in rows:
        e = r[0]
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_IB_CIV4GameText.xml'), t)

    art = ['id\tkind\tsubject\tbrief']
    for r in rows:
        e = r[0]
        art.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                              'Civic button for "%s" (category Urbanism). %s One bold symbol, no text, readable at 48 pixels.'
                              % (e['name'], e['icon'][1]))))
    write(os.path.join(IB, 'art_IB.tsv'), art)

    tab = ['name\ttype\tbranch\tplan_era\ttech_used\tcol\ttech_era\thow\tupkeep\tanarchy\teffects']
    for e, tech, col, era, how, note in rows:
        tab.append('\t'.join((e['name'], 'CIVIC_HZ_' + e['key'], e['branch'], e['era'].title(), tech or 'NONE', str(col),
                              era.title(), how + (' (%s)' % note if note else ''), e['upkeep'] or '-', str(e['anarchy']),
                              summary(e))))
    write(os.path.join(HERE, 'table_IB.txt'), tab)

    print('civics %d (Urbanism); text keys %d; art rows %d; plan final: %s' % (
        len(CIVICS), 2 + 3 * len(CIVICS), len(art) - 1, G.plan_is_final()))
    for e, tech, col, era, how, note in rows:
        flag = '' if era.replace('GALACTIC', 'STELLAR') == e['era'] or e['tech'] is None else '  ERA %s (plan %s)' % (era, e['era'])
        print('  %-26s %-34s c%-4s %-9s %-8s pedia %3d w | %s%s' % (
            e['name'], tech or 'NONE', col, how, e['upkeep'] or '-', words(e['pedia']), summary(e)[:90], flag))
        if note:
            print('      %s: %s' % (how.upper(), note))
    print('written: Horizons_IB_CIV4CivicOptionInfos.xml, Horizons_IB_CIV4CivicInfos.xml, Horizons_IB_CIV4GameText.xml, '
          'art_IB.tsv, _work\\table_IB.txt')


if __name__ == '__main__':
    main()
