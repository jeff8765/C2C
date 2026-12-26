# -*- coding: ascii -*-
"""Generator for Horizons batch JT (round 14 "Cavalcade", Part I): the thread "the Tile" - roofs and roofing.

    python gen_jt.py          writes the XML, GameText, techs_JT.tsv, _work/art_JT.tsv; prints the list and own checks

ONE table (below) holds every name, number and text; emit_r14t.py (same folder) writes it. Prices come from
content/r14/tools/cost_r14.py at every run. Never hand-edit the generated files. Sources: notes_JT.md.
Model: HZ/staging/RK (gen_rk.py / emit_rk.py). No units, promotions, Python, tradition promotion (round 14).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_r14t as X  # noqa: E402
from emit_r14t import commerce, yields, blist, bonuses, gbec, amount, specialists, terrains, once  # noqa: E402,F401

BATCH = 'JT'
TITLE = 'the Tile'
TILES, TRUSS, LEAD, SLATE = 'TECH_HZ_ROOF_TILES', 'TECH_HZ_ROOF_TRUSSES', 'TECH_HZ_LEAD_ROOFING', 'TECH_HZ_SLATE_QUARRYING'
ORDER = [TILES, TRUSS, LEAD, SLATE]
NAMES = {TILES: 'Roof Tiles', TRUSS: 'Roof Trusses', LEAD: 'Lead Roofing', SLATE: 'Slate Quarrying'}


def tech_name(t):
    return NAMES[t]


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies (rows are the plan's; texts are ours)
TECHS = {}
TECHS[TILES] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:3;FLAVOR_CULTURE:2',
    qsrc='Luke 5:19, King James Version (1611); text as printed at kingjamesbibleonline.org/Luke-5-19/ (fetched '
         '2026-12-05)',
    pedia="A roof of fired clay does not rot, does not burn and sheds the rain for a lifetime. Builders in Greece were "
          "probably firing roof tiles before 2000 BC: the House of the Tiles at Lerna was covered with thousands of "
          "them. Between 700 and 650 BC fired tiles replaced thatch on temples of Apollo and Poseidon near Corinth, and "
          "within fifty years they were in use all round the eastern Mediterranean. The Greek and Roman roof joined two "
          "shapes: the flat tegula with raised edges, laid in rows, and the half-round imbrex over each joint, so that "
          "the rain ran down in channels to the gutter, while a row of antefixes closed the ends at the eaves. The "
          "Romans made tiles in great numbers, and the legions stamped theirs with their own marks, as the Twentieth "
          "Legion did in Britain. Clay roof tiles were also developed independently in China, where the roof became "
          "the crowning part of every building.",
    quote='"...they went upon the housetop, and let him down through the tiling with his couch into the midst before '
          'Jesus." - Luke 5:19',
    strategy="Roof Tiles brings the Tile Kiln, the Tiler's Yard and the Antefix Workshop: fewer fires, cheaper upkeep and "
             "a little culture.",
    icon='A curved red terracotta roof tile (imbrex) resting across two flat tiles with raised edges. Terracotta red, '
         'cream and shadow brown.')
TECHS[TRUSS] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_CULTURE:3',
    qsrc='Vitruvius, De Architectura, Book IV, ch. 2, sec. 1, trans. Morris Hicky Morgan, The Ten Books on Architecture '
         '(Harvard University Press, 1914), Project Gutenberg eBook 20239 (fetched 2026-12-05)',
    pedia="A roof wants to spread. Two rafters leaning against each other push outwards on the walls, and the wider the "
          "room, the harder they push. Builders learned to tie the feet of each pair together with a horizontal beam "
          "and to stiffen the triangle with posts and struts, so that the frame carried its own thrust and pressed "
          "straight down on the walls. Trussed roofs are thought to have appeared in Sicily as early as the sixth "
          "century BC, and under the Roman Empire they spanned more than thirty metres over temples, basilicas and "
          "later churches, about three times the width of the old roofs carried on posts and lintels. Vitruvius named "
          "the parts for Augustus: tie-beams, rafters, crossbeams, struts, ridgepole and purlins. The hall of the "
          "Basilica Ulpia in Trajan's Forum was roofed with trusses spanning about twenty-five metres, and Old Saint "
          "Peter's in Rome, built in the fourth century, was roofed the same way. Almost no ancient roof survives.",
    quote='"Under the roof, if the span is pretty large, are the crossbeams and struts; if it is of moderate extent, only '
          'the ridgepole..." - Vitruvius',
    strategy="Roof Trusses brings the Carpenter's Framing Yard, the Great Barn and the Basilica Ulpia, and opens the way "
             "to Architecture.",
    icon='A triangular timber roof truss with a tie beam, a king post and two struts, seen from the front. Oak brown, '
         'pale wood and sky blue.')
TECHS[LEAD] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:3;FLAVOR_CULTURE:3',
    qsrc='Vitruvius, De Architectura, Book VIII, ch. 6, sec. 11, trans. Morris Hicky Morgan, The Ten Books on '
         'Architecture (1914), Project Gutenberg eBook 20239 (fetched 2026-12-05)',
    pedia="Lead melts at a low heat, can be cast into broad sheets, bends to any shape and does not rust. The Romans "
          "already used it for conduits, drain pipes and baths and covered some roofs with it, and the Latin word for "
          "lead, plumbum, gave the plumber his name. In the Middle Ages anyone who worked in lead was a plumber: the "
          "accounts of the Palace of Westminster pay one Gilbert de Westminster, plumber, for covering the roof of a "
          "pantry with lead. Cathedrals, abbeys and castles were roofed with cast sheet lead, and timber spires such "
          "as the one over Notre-Dame de Paris were sheathed in it. The same craftsmen made the gutters, rainwater "
          "pipes and cisterns that kept water off the walls and stored it for the house. The metal had its price. "
          "Vitruvius had already seen the pallor of the plumbers, poisoned by the fumes of the melting pot, and advised "
          "that drinking water be carried in clay pipes rather than lead.",
    quote='"This we can exemplify from plumbers, since in them the natural colour of the body is replaced by a deep '
          'pallor." - Vitruvius',
    strategy="Lead Roofing brings the Plumbery, the Spire Wrights' Lodge, the Hospices de Beaune and the Roofers' "
             "Guildhall, the crowning institution of the Tile.",
    icon='A rolled-back sheet of dull grey lead on a roof ridge beside a plumber\'s mallet. Lead grey, slate blue and '
         'warm wood.')
TECHS[SLATE] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3',
    qsrc='Words put in the front windows of Bethesda during the Penrhyn strike of 1900-1903, as recorded in Wikipedia, '
         '"Penrhyn Quarry" (fetched 2026-12-05; reviewer re-fetched: "Many locals wrote ... in their front windows"); '
         'an epigraph from a primary document',
    pedia="Slate splits along its cleavage into thin, even sheets that last for generations on a roof. In Wales it was "
          "already used to roof the Roman fort of Segontium at Caernarfon, and in the sixteenth century small cargoes "
          "of slates went from Beaumaris and Caernarfon to Ireland. The industry grew slowly until the early "
          "eighteenth century and then very fast. Richard Pennant opened up the Penrhyn quarry near Bethesda in the "
          "1770s, and Penrhyn and Dinorwic became the two largest slate quarries in the world. In 1898 seventeen "
          "thousand men in Wales produced half a million tons of slate, the roofs of the terraced streets of "
          "industrial Britain and of towns far beyond it. Machines sawed and dressed the blocks, but splitting them "
          "into roofing slates resisted every machine and was done with mallet and chisel. The Penrhyn strike of 1900 "
          "to 1903, the longest dispute in British industrial history, began the decline. The slate landscape of "
          "northwest Wales became a World Heritage Site in 2021.",
    quote='"Nid oes bradwr yn y ty hwn." (There is no traitor in this house.) - written in the front windows of Bethesda '
          'during the Penrhyn strike, 1900-1903',
    strategy="Slate Quarrying brings the Slate Quarry, the Slater's Yard and the Roofing Tile Works, which replace the "
             "older roofing trades.",
    icon='A stack of thin blue-grey slates split from a block, a splitting chisel lying across them. Blue-grey, purple '
         'grey and iron black.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


KILN, YARD, ANTEFIX, FRAMING, BARN, PLUMB, SPIRE, QUARRY, SLATER, WORKS = (
    'BUILDING_HZ_TILE_KILN', 'BUILDING_HZ_TILERS_YARD', 'BUILDING_HZ_ANTEFIX_WORKSHOP',
    'BUILDING_HZ_CARPENTERS_FRAMING_YARD', 'BUILDING_HZ_GREAT_BARN', 'BUILDING_HZ_PLUMBERY',
    'BUILDING_HZ_SPIRE_WRIGHTS_LODGE', 'BUILDING_HZ_SLATE_QUARRY', 'BUILDING_HZ_SLATERS_YARD',
    'BUILDING_HZ_ROOFING_TILE_WORKS')
KILN_LINE = [KILN, WORKS]          # Tile Kiln is replaced by the Roofing Tile Works: gates list both (PRIMER 4.1)
YARD_LINE = [YARD, SLATER]         # Tiler's Yard is replaced by the Slater's Yard

# ------------------------------------------------------------------ Roof Tiles (Classical, column 46)
B(key='HZ_TILE_KILN', kind='REG', name='Tile Kiln', tech=TILES, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_CLAY')],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1))],
  once=[('FLAMMABILITY', -10)], props=[('AIR_POLLUTION', 1)], replaced_by=[WORKS],
  flav=[('PRODUCTION', 4), ('GOLD', 1)],
  summary='+2 production, +1 gold, flammability -10, air pollution 1; needs Clay; replaced by the Roofing Tile Works',
  pedia="A tile kiln fired the flat tegulae and the curved imbrices of a Roman roof. Wet clay was pressed into four-sided "
        "moulds, often shaped with a piece of wire, and the tiles were then baked in a kiln; over time the moulds "
        "grew more refined. The Romans brought tiled roofs to Britain after AD 43, and the earliest known tile works "
        "there lay near the Roman palace at Fishbourne. A dig in Merseyside in 1993 found more than three hundred "
        "kilograms of tile and kiln debris, some tiles stamped by the Twentieth Legion. Broken tiles were never "
        "wasted: the Romans crushed them into their mortar. A town with a tile kiln could put its houses under roofs "
        "that neither rotted nor caught fire.",
  strategy="A kiln for roof tiles adds production and a little gold to a city with clay and makes its houses less "
           "likely to burn. The Roofing Tile Works later replaces it.",
  icon='A squat round clay kiln with a fire-mouth glowing at its base and stacks of curved tiles drying beside it. '
       'Terracotta, ochre and ember orange.')

B(key='HZ_TILERS_YARD', kind='REG', name="Tiler's Yard", tech=TILES, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  eff=[('iMaintenanceModifier', -5), ('iHealth', 1)],
  once=[('FLAMMABILITY', -5)], replaced_by=[SLATER],
  flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='-5 percent maintenance, +1 health, flammability -5; replaced by the Slater\'s Yard',
  pedia="Tiles do not lay themselves. The tiler laid each tegula so that it overlapped the tile below and its narrow "
        "lower end nestled into the wide top of that tile, then set the half-round imbrices over the joints, "
        "so that the rain ran down the channels and nowhere else. A well-laid roof needed no sealant, but a slipped or "
        "cracked tile let water into the timbers, and a tiler's yard kept stocks of new and second-hand tiles, "
        "ladders and mortar for repairs. In London the tilers and bricklayers were organised as a craft by 1416 and "
        "received a royal charter in 1568. Dry houses are healthier houses, and a roof mended in time costs far "
        "less than a roof replaced.",
  strategy="A yard of roofers keeps the city's buildings dry, so they cost less to maintain and the people are "
           "healthier. The Slater's Yard later replaces it.",
  icon='A wooden ladder against a half-tiled roof with a stack of red tiles on a handcart below. Red tile, pale wood '
       'and sky blue.')

B(key='HZ_ANTEFIX_WORKSHOP', kind='REG', name='Antefix Workshop', tech=TILES, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(KILN_LINE))],
  eff=[('CommerceChanges', commerce(1, 0, 2))],
  props=[('TOURISM', 1)], flav=[('CULTURE', 4), ('GOLD', 1)],
  summary='+2 culture, +1 gold, tourism 1; needs a Tile Kiln or Roofing Tile Works',
  pedia="An antefix is the upright block that closes the end of each row of covering tiles along the eaves of a "
        "tiled roof and keeps out the weather; the word comes from the Latin antefigere, to fasten before. On grand "
        "buildings each antefix was carved in stone, often with the palmette ornament called the anthemion, but "
        "humbler ones were moulded in terracotta. Etruscan and Roman workshops pressed them with the heads of humans "
        "and mythological creatures, and the staring face of the Gorgon, with its petrifying eyes and sharp teeth, "
        "was a popular motif to ward off evil. "
        "On temple roofs maenads and satyrs were often set side by side, and one Roman antefix of the age of "
        "Augustus shows two billy goats butting heads.",
  strategy="Painted terracotta along the eaves adds culture and a little gold. It needs a tile kiln in the city, and "
           "two of them are needed for the Roofers' Guildhall.",
  icon='A painted terracotta antefix shaped like a palmette framing a staring Gorgon face. Terracotta red, black and '
       'cream.')

# ------------------------------------------------------------------ Roof Trusses (Classical, column 47)
B(key='HZ_CARPENTERS_FRAMING_YARD', kind='REG', name="Carpenter's Framing Yard", tech=TRUSS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_WOOD', 'BONUS_PRIME_TIMBER']))],
  eff=[('YieldChanges', yields(0, 1)), ('YieldModifiers', yields(0, 5))],
  once=[('FLAMMABILITY', 5)], flav=[('PRODUCTION', 5)],
  summary='+1 production, +5 percent production, flammability +5; needs Wood or Prime Timber',
  pedia="Before a great roof went up, it was built on the ground. In a framing yard the carpenters laid out each "
        "truss full size, cut its rafters, tie-beam, posts and struts to fit one another, and pegged the joints "
        "together to see that they closed. Hewn and sawn timbers were never quite alike, so every socket was made to "
        "measure for its own timber, and each piece had to be numbered, or scribed, before the frame was taken apart "
        "again. Then the numbered timbers were hauled up the walls and joined in the same order. This scribe "
        "carpentry was used throughout Europe from the twelfth century to the nineteenth and was carried to North "
        "America, where it remained common into the early nineteenth century.",
  strategy="A yard where trusses are framed and numbered on the ground adds production to a city with timber. Two of "
           "them are needed for the Roofers' Guildhall.",
  icon='A full-size timber truss lying flat on trestles in a yard, a carpenter cutting a numeral into it. Pale oak, '
       'wood brown and grass green.')

B(key='HZ_GREAT_BARN', kind='REG', name='Great Barn', tech=TRUSS, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  eff=[('iFoodKept', 10), ('CommerceChanges', commerce(1))],
  once=[('FLAMMABILITY', 5)], flav=[('GROWTH', 4), ('GOLD', 1)],
  summary='+10 percent food kept on growth, +1 gold, flammability +5',
  pedia="The great barns of medieval Europe were roofed halls for the harvest: tithe barns, where a tenth of every "
        "farmer's produce was gathered for the church, and the barns of monastic granges. Their aisled form, with rows "
        "of posts carrying a broad roof, developed in the twelfth and thirteenth centuries from royal halls and "
        "market halls, and behind it lay the Roman horreum. The barn at Great Coxwell in Oxfordshire, built about "
        "1292 for the Cistercian monks of Beaulieu Abbey, is forty-six metres long, with walls of Cotswold stone, "
        "timber posts and a timber roof frame under Stonesfield slate. After the dissolution of Beaulieu in 1538 the "
        "Crown sold the manor to a local landowner, and the barn has been in the care of the National Trust since 1956. Such barns held the grain of a "
        "whole estate and kept it dry through the winter.",
  strategy="A great roofed barn keeps part of the harvest when the city grows and adds a little gold.",
  icon='A long stone barn with a vast steep roof and a tall arched cart door in its side. Golden stone, grey slate '
       'and green field.')

B(key='HZ_BASILICA_ULPIA', kind='WW', name='Basilica Ulpia', tech=TRUSS, adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([FRAMING]))],
  eff=[('CommerceChanges', commerce(4, 0, 3)), ('CommerceModifiers', commerce(10)), ('iHappiness', 2),
       ('iTradeRoutes', 1)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('CRIME', -5), ('TOURISM', 2)],
  flav=[('GOLD', 5), ('CULTURE', 3)], nuke=False,
  summary='+4 gold, +3 culture, +10 percent gold, +2 happiness, +1 trade route, Great Statesman points, crime -5, '
          'tourism 2; needs pop 6 and a Carpenter\'s Framing Yard',
  pedia="The Basilica Ulpia, named for the emperor Marcus Ulpius Traianus, closed the great square of Trajan's Forum "
        "in Rome, which the architect Apollodorus of Damascus built after the conquest of Dacia; the forum was "
        "inaugurated in AD 112, and the hall was decorated with trophies of the Dacian wars. It was a hall for the courts, for business and for the presence of the emperor, and "
        "with 117 by 55 metres the largest basilica in Rome. A great central nave was flanked by four aisles, its "
        "columns and walls were of precious marble, and its timber trusses, spanning about twenty-five metres, "
        "carried a roof covered with gilded bronze tiles. An apse seems to have taken over the old Atrium "
        "Libertatis, where slaves were freed. Much of the political life of Rome moved to the new forum, and "
        "Constantine's builders took the basilica as a model.",
  strategy="Trajan's great hall of justice and business brings gold, culture, a trade route and Great Statesmen. It "
           "needs a Carpenter's Framing Yard in the city.",
  icon='A long colonnaded marble hall with a gilded tiled roof, a bronze chariot group above the central porch. '
       'White marble, gold and blue.',
  splash='Rome in the early second century: a vast marble hall with rows of grey granite columns on either side of a '
         'broad nave, sunlight falling through high windows onto magistrates, merchants and petitioners, while '
         'massive timber trusses carry a roof whose gilded bronze tiles flash in the sun outside. White marble, grey '
         'granite, gold and warm brown.')

# ------------------------------------------------------------------ Lead Roofing (Medieval, column 61)
B(key='HZ_PLUMBERY', kind='REG', name='Plumbery', tech=LEAD, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_LEAD_ORE', 'BONUS_LEAD_INGOTS']))],
  eff=[('YieldChanges', yields(0, 2)), ('iHealth', 2)],
  props=[('AIR_POLLUTION', 1), ('DISEASE', -2)], flav=[('GROWTH', 3), ('PRODUCTION', 3)],
  summary='+2 production, +2 health, disease -2, air pollution 1; needs Lead Ore or Lead Ingots',
  pedia="The plumbery was the workshop of the plumber, the worker in lead. Here the metal was melted and cast into "
        "sheets for roofs, rolled into pipes, and shaped into gutters, rainwater heads and cisterns. Plumbers covered the roofs of halls, churches and castles and "
        "kept them watertight, and the same shop laid the pipes that brought water into great houses and abbeys. "
        "The fumes of the melting pot were the price of the trade: already the Roman architect Vitruvius noticed the "
        "pallor of the plumbers and warned against carrying drinking water in lead, and lead poisoning remained a "
        "danger of the craft for centuries.",
  strategy="Casting sheet lead, gutters and cisterns adds production and health to a city with lead, at the cost of "
           "some smoke.",
  icon='A heavy grey lead cistern with a cast date and a rainwater head and downpipe above it. Lead grey, brick red '
       'and soot black.')

B(key='HZ_SPIRE_WRIGHTS_LODGE', kind='REG', name="Spire Wrights' Lodge", tech=LEAD, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iHappiness', 1)],
  props=[('TOURISM', 1)], flav=[('CULTURE', 4), ('RELIGION', 2)],
  summary='+3 culture, +1 happiness, tourism 1',
  pedia="The church spire grew in the twelfth century from a plain four-sided pyramid on top of a tower into the "
        "tall, slim and intricate needles of the late Middle Ages. Some were built of masonry, as at Salisbury, but "
        "many were frames of timber covered with lead, slates or shingles, like the spire over the crossing of "
        "Notre-Dame de Paris. Building one was work for specialists: carpenters who could frame a tall octagon high "
        "above the roofs and plumbers who could dress lead over every rib and finial and keep the water out of the "
        "joints. Small spires over a crossing or a roof ridge were called fleches, and a city proud of its skyline "
        "kept a lodge of such men busy with repairs.",
  strategy="Carpenters and plumbers who build and mend timber spires add culture and some happiness to a city.",
  icon='A slender lead-covered timber spire with a small cross at its tip, rising from a steep church roof. Silver '
       'grey, dark slate and pale sky.')

B(key='HZ_HOSPICES_DE_BEAUNE', kind='WW', name='Hospices de Beaune', tech=LEAD, adv='ADVISOR_GROWTH', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqOrBuildings', blist(YARD_LINE))],
  eff=[('CommerceChanges', commerce(3, 0, 2)), ('iHealth', 3), ('iHappiness', 2),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 2)]))],
  props=[('DISEASE', -10), ('TOURISM', 2)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=True,
  summary='+3 gold, +2 culture, +3 health, +2 happiness, 2 Doctor slots, disease -10, tourism 2; needs pop 7 and a '
          'Tiler\'s Yard or Slater\'s Yard',
  pedia="On 4 August 1443, a few years after the Hundred Years' War had been closed at Arras and while bands of "
        "ecorcheurs still roamed the land, Nicolas Rolin, chancellor of Burgundy, and his wife Guigone de Salins "
        "founded a hospital for the poor at Beaune. The Hotel-Dieu was consecrated on 31 December 1452 and remained "
        "a hospital until 1971. Its buildings stand round a stone courtyard, and three of them wear roofs of glazed "
        "tiles in four colours, red, brown, yellow and green, laid in interlacing patterns; the hospital counts among "
        "the finest Burgundian buildings of its century. The Room of the Poor, fifty metres long under a painted timber vault shaped like an "
        "upturned boat, held two rows of curtained beds within sight of the chapel. Vineyards given over the "
        "centuries still support the charity through a wine auction held since 1859.",
  strategy="The great hospital of the poor brings health, happiness, doctors and gold. It needs a Tiler's Yard or "
           "Slater's Yard in the city.",
  icon='A steep hospital roof of glazed tiles in red, yellow, green and brown diamond patterns with dormer windows. '
       'Red, gold, green and brown.',
  splash='The stone courtyard of the Hotel-Dieu at Beaune in the fifteenth century: half-timbered galleries on two '
         'floors and a soaring roof of glazed tiles in red, yellow, green and brown laid in bold diamond patterns, '
         'pierced by pointed dormers with iron finials, while nursing sisters in white cross the court beside a '
         'well. Glazed red, gold, green, brown and pale stone.')

B(key='HZ_CAPSTONE_TILE', kind='NW', name="Roofers' Guildhall", tech=LEAD, adv='ADVISOR_ECONOMY', capstone='TILE',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(ANTEFIX, 2), (FRAMING, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('GlobalBuildingExtraCommerces', gbec([(ANTEFIX, (0, 0, 2)), (FRAMING, (2,)), (SPIRE, (0, 0, 1))]))],
  flav=[('PRODUCTION', 4), ('CULTURE', 3), ('GOLD', 2)],
  summary='capstone: every Antefix Workshop +2 culture, every Carpenter\'s Framing Yard +2 gold, every Spire Wrights\' Lodge +1 culture; needs 2 Antefix Workshops and 2 Carpenter\'s Framing Yards (not scaled by map size)',
  pedia="Roofing was the work of several crafts: tilers and slaters who laid the covering, carpenters who framed the "
        "roof beneath it, and plumbers who cast its lead. In the towns of Europe each trade organised itself to "
        "guard its skills, its prices and its members. In London the tilers and bricklayers formed a craft by 1416 "
        "and were incorporated by royal charter in 1568, and after the Great Fire of 1666 the rebuilding of the City "
        "in brick drew craftsmen from all over England. In France the compagnons, journeymen of the building trades "
        "whose fellowships reach back to the Middle Ages, travelled the country on their Tour de France, working "
        "under compagnons in one town after another until they presented a masterpiece to the board of their "
        "trade.",
  strategy="The hall of the roofing trades strengthens every Antefix Workshop and Carpenter's Framing Yard you own. "
           "It needs two of each in your empire.",
  icon='A timber-framed guildhall front with a steep tiled roof and a carved trowel and hammer over its door. Oak '
       'brown, red tile and cream plaster.',
  splash='A guildhall in a late medieval town: tilers, slaters, carpenters and plumbers in leather aprons gather at '
         'long tables beneath a richly carved open timber roof, a model truss and samples of tile, slate and lead '
         'laid out before the masters, banners of the crafts on the walls. Oak brown, red tile, slate blue and '
         'candle gold.')

# ------------------------------------------------------------------ Slate Quarrying (Renaissance, column 79)
B(key='HZ_SLATE_QUARRY', kind='REG', name='Slate Quarry', tech=SLATE, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_HILL', 'TERRAIN_PEAK']))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+3 production, +2 gold, air pollution 1; needs hills or peaks near the city',
  pedia="A slate quarry cuts into the hillside for the fine rock that splits along its cleavage. At Penrhyn near Bethesda the main pit grew nearly a mile "
        "long and twelve hundred feet deep and employed almost three thousand men at the end of the nineteenth "
        "century. From 1799 Penrhyn was worked in galleries, huge terraces nine to twenty-one metres high. In the 1850s John "
        "Whitehead Greaves, a quarry owner at Blaenau Ffestiniog, introduced machines to saw the blocks and to dress the split slates. The splitting itself stayed with "
        "skilled men working with mallet and chisel. Only a small part of the rock became roofing slate; the rest "
        "piled up in the great tips that still shape the valleys.",
  strategy="Quarrying roofing slate in the hills adds production and gold to a city with hills or peaks nearby.",
  icon='A stepped grey quarry face cut into a mountainside with tiny terraces and a winding incline. Slate grey, '
       'purple-blue and moss green.')

B(key='HZ_SLATERS_YARD', kind='REG', name="Slater's Yard", tech=SLATE, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  eff=[('iMaintenanceModifier', -10), ('iHealth', 2)],
  once=[('FLAMMABILITY', -15)], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='-10 percent maintenance, +2 health, flammability -15; replaces the Tiler\'s Yard',
  pedia="Slates are hung, not laid: each one is fixed with nails or hooks so that it covers the joint of the course "
        "below. Splitting a block into roofing slates takes great skill, and so does dressing and fixing them. In England and Wales the slates are usually double "
        "nailed to battens, in Scotland nailed straight onto sarking boards, and the nails were traditionally of "
        "copper. A slate roof does not burn, is light enough for a cheap frame and lasts for generations, and in "
        "the nineteenth century it covered street after street of new terraced houses. The slater's yard held the "
        "stocks, ladders and scaffolds for a whole quarter.",
  strategy="Slaters keep a whole quarter under roofs that neither leak nor burn, so buildings cost less to maintain "
           "and people are healthier. It replaces the Tiler's Yard.",
  icon='A low wooden dressing bench with a grey slate being trimmed square by a broad slater\'s knife, scaffold poles '
       'standing behind it. Blue-grey, copper and pale wood.')

B(key='HZ_ROOFING_TILE_WORKS', kind='REG', name='Roofing Tile Works', tech=SLATE, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_CLAY')],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(2))],
  once=[('FLAMMABILITY', -15)], props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+4 production, +2 gold, flammability -15, air pollution 2; needs Clay; replaces the Tile Kiln',
  pedia="From the 1840s a new kind of roof tile appeared: the interlocking tile, with ridges and grooves along its "
        "edges that hook into its neighbours, so that a roof needs fewer tiles and keeps the wind out better. Such "
        "tiles cannot be shaped by hand; they are pressed from prepared clay in a tile press. Many profiles were made, "
        "among them the Marseille and Ludowici patterns, and in 1860 the missionary Georg Plebst opened the first tile "
        "factory at Mangalore in India, whose tiles later followed the Ludowici pattern. A roofing tile works was a factory of the industrial age, with "
        "clay pits, presses, drying sheds and kilns.",
  strategy="A factory of pressed interlocking tiles adds production and gold to a city with clay and cuts the risk "
           "of fire. It replaces the Tile Kiln.",
  icon='A heavy iron tile press stamping an orange interlocking roof tile, a factory chimney behind. Orange, iron '
       'black and brick red.')


def summary_table():
    for e in SPEC:
        print('  %-3s %-34s %-24s %5d  %s' % (e['kind'], e['key'], e['tech'], X.price(e['kind'], e['tech']), e['summary']))


def main():
    X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d techs' % (len(SPEC), len(ORDER)))
    summary_table()
    probs = X.check(sys.modules[__name__])
    for p in probs:
        print('CHECK:', p)
    print('own checks: %d problem(s)' % len(probs))


if __name__ == '__main__':
    sys.modules.setdefault('gen_jt', sys.modules[__name__])
    main()
