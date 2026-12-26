# -*- coding: ascii -*-
"""Generator for Horizons batch JE (round 14 "Cavalcade", Part I thread "the Desk": offices and clerical work).

    python gen_je.py

ONE table (TECHS and SPEC below) holds every name, number and text of the batch. It writes (through emit_th5.py):
  Modules\\Horizons\\Horizons_JE_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JE_CIV4GameText.xml   buildings + the four texts of the 4 technologies
  techs_JE.tsv, _work\\art_JE.tsv, _work\\table_je.md
Technology rows (Type, cell, prerequisites, cost) are the plan's (content\\r14\\plan\\techs_r14.tsv); prices come from
content\\r14\\tools\\cost_r14.py at every run. Edit here and re-run; never hand-edit the generated files.
Model: HZ\\staging\\RK (_work\\gen_rk.py, emit_rk.py). notes_JE.md is by hand.
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_th5 import commerce, yields, blist, gbec, amount, specialists, culture_doubling  # noqa: E402
import emit_th5 as X  # noqa: E402

BATCH = 'JE'
TITLE = 'the Desk'
OUT = os.path.dirname(HERE)
EARTH = ['MAPCATEGORY_EARTH']

DOC, VF, OM, TW = ('TECH_HZ_DOCUMENT_COPYING', 'TECH_HZ_VERTICAL_FILING', 'TECH_HZ_OFFICE_MANAGEMENT',
                   'TECH_HZ_TELEWORK')
ORDER = [DOC, VF, OM, TW]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
TECHS = {}
TECHS[DOC] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:5;FLAVOR_SCIENCE:2', eff='',
    qsrc='Herman Melville, "Bartleby, the Scrivener. A Story of Wall-Street", Putnam\'s Monthly Magazine, 1853; '
         'verified verbatim by the reviewer in Project Gutenberg eBook 11231 (read 2026-12-05). Replaces the '
         'author\'s Watt patent title, whose full wording could not be checked in a primary printing',
    pedia="A merchant house or a government office lived by its letters, and it had to keep a copy of every one it "
          "sent. For centuries copies were written out a second time by hand, or made with clumsy sets of linked "
          "pens, and scriveners earned their living by fair copies of deeds and contracts. In London the writers, "
          "bookbinders and booksellers who kept stalls by the walls of St Paul's Cathedral and sold writing "
          "materials had formed a guild of stationers in 1403. In 1779 James Watt began to experiment with "
          "another way: the ink of a freshly written letter was transferred, under a press, to the back of a thin "
          "sheet of moistened paper, and the copy could be read through it against the light. He worked out the "
          "ink, the paper and the press, and his patent was accepted in February 1780; with Matthew Boulton and "
          "James Keir he founded James Watt and Co. to sell the method, which was used in offices into the "
          "twentieth century. In 1806 Ralph Wedgwood patented carbon paper, which made a copy while the original "
          "was being written.",
    quote='"At first Bartleby did an extraordinary quantity of writing. As if long famishing for something to copy, he '
          'seemed to gorge himself on my documents." - Herman Melville, Bartleby, the Scrivener, 1853',
    strat="Document Copying brings the Scrivener's Office, the Copying Room, the Stationer's Shop and Somerset House, "
          "the first offices of the Desk.",
    icon='A handwritten letter and beside it its faint mirror-image copy on a thin translucent sheet, a quill lying '
         'across both. Cream paper, brown ink and pale grey.')
TECHS[VF] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:2', eff='',
    qsrc='Arthur Conan Doyle, "A Scandal in Bohemia", The Strand Magazine, July 1891 (in The Adventures of Sherlock '
         'Holmes, 1892), part I; verified verbatim by the reviewer in Project Gutenberg eBook 1661 (read 2026-12-05). '
         'The reviewer\'s Dewey 1876 line moved away because batch NX quotes the same preface',
    pedia="Before the filing cabinet an office kept its papers folded in envelopes and pushed into walls of "
          "pigeonholes, impaled on spikes, or pressed in box files, bellows files and flat files. As railways, "
          "banks, insurance companies and shops grew in the nineteenth century they needed clerks in great numbers "
          "to handle orders, accounts and files, and a way to find one letter again among a million. The loose "
          "card, filed in order and moved when new knowledge came, is said to go back to the naturalist Carl "
          "Linnaeus, who refined his slips into index cards in the 1760s; librarians took it up for their "
          "catalogues. Vertical filing stood papers on edge in folders inside deep drawers, with tabbed guides "
          "between them, so that a new paper could be slipped in anywhere and a whole run lifted out. Who invented "
          "it is still argued, but the Library Bureau, an American firm founded in 1876, was selling vertical "
          "filing cabinets by 1900 and filed a patent for one in 1902. Paperwork could now grow with the firm, and "
          "the filing cabinet became the furniture of every office.",
    quote='"...he had adopted a system of docketing all paragraphs concerning men and things, so that it was '
          'difficult to name a subject or a person on which he could not at once furnish information." - Arthur '
          'Conan Doyle, 1891',
    strat="Vertical Filing brings the Clerical Office, the Filing Registry, the Duplicating Room and the Larkin "
          "Administration Building.",
    icon='A tall grey steel filing cabinet with one drawer pulled open, tabbed paper folders standing upright inside. '
         'Steel grey, manila yellow and white.')
TECHS[OM] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:6;FLAVOR_GROWTH:2', eff='',
    qsrc='Frederick Winslow Taylor, The Principles of Scientific Management (New York: Harper and Brothers, 1911), '
         'Introduction - verified verbatim in Project Gutenberg eBook 6435 (read 2026-12-05). Moved here by the '
         'reviewer from Vertical Filing; replaces Parkinson 1955, known only second-hand (Wikiquote)',
    pedia="Frederick Winslow Taylor had timed the work of machinists and labourers; his followers turned the same "
          "methods on the office. William Henry Leffingwell, born in 1876 and trained as a stenographer, applied "
          "scientific management to clerical work in books such as Making the Office Pay (1918) and Office "
          "Management, Principles and Practice (1925), and he founded the National Office Management "
          "Association. Desks stood in strict rows, work passed from desk to desk, and letters were dictated to "
          "typists gathered in a pool that served any manager without a secretary of his own. After the Second "
          "World War the office was rethought again. In 1958 two brothers who ran a planning firm near Hamburg "
          "devised the office landscape: one open floor for every rank, "
          "desks grouped by the paths that work took between them, with curved screens and large potted plants in "
          "place of walls. Panelled cubicles had replaced the landscape by the mid-1970s, but the idea that an "
          "office is a plan to be managed remained.",
    quote='"In the past the man has been first; in the future the system must be first." - Frederick Winslow Taylor, '
          'The Principles of Scientific Management, 1911',
    strat="Office Management brings the Stenographers' Bureau, the Office Tower, the Records Centre and the Central "
          "Records Office, the crowning institution of the Desk.",
    icon='A bird\'s-eye view of an open office floor, clusters of small desks among round green potted plants and '
         'curved screens. Beige, green and grey.')
TECHS[TW] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:4;FLAVOR_GROWTH:3;FLAVOR_SCIENCE:2', eff='',
    qsrc='E. M. Forster, "The Machine Stops", The Oxford and Cambridge Review, November 1909, part I "The Air-Ship"; '
         'verified verbatim by the reviewer in the Wikisource transcription (The_Machine_Stops/Chapter_I, read '
         '2026-12-05)',
    pedia="In the early 1970s it became possible to link satellite offices to a firm's central computer through "
          "simple terminals on ordinary telephone lines, and in 1973 an American engineer coined the words "
          "telecommuting and telework for work that travels by wire while the worker stays near home. For decades "
          "the idea grew slowly: branch offices in the suburbs, workers with a terminal and later a personal "
          "computer at the kitchen table, and from 2005 the coworking movement, which began in San Francisco and "
          "rented desks in shared rooms to people of many firms. Then in 2020 the closures of the COVID-19 "
          "pandemic moved white-collar workers around the world into their homes almost at once; a study of that "
          "year estimated that 93 in every hundred of the world's workers lived in countries with some kind of "
          "workplace closure. Many went back to their offices, but not every day. The office no longer had to be "
          "the only place where office work was done, and the daily journey to it no longer had to be made by "
          "everyone at the same hour.",
    quote='"The room, though it contained nothing, was in touch with all that she cared for in the world." - E. M. '
          'Forster, The Machine Stops, 1909',
    strat="Telework brings the Telework Hub, an office near home that eases the traffic of a great city.",
    icon='A laptop computer open on a small wooden table by a window, a cup beside it, a city skyline far away '
         'outside. Warm wood, blue screen glow and grey city.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


SCRIV, COPYR, STAT, CLER, FILE, DUPL, STENO, TOWER, RECS, HUB = (
    'BUILDING_HZ_SCRIVENERS_OFFICE', 'BUILDING_HZ_COPYING_ROOM', 'BUILDING_HZ_STATIONERS_SHOP',
    'BUILDING_HZ_CLERICAL_OFFICE', 'BUILDING_HZ_FILING_REGISTRY', 'BUILDING_HZ_DUPLICATING_ROOM',
    'BUILDING_HZ_STENOGRAPHERS_BUREAU', 'BUILDING_HZ_OFFICE_TOWER', 'BUILDING_HZ_RECORDS_CENTRE',
    'BUILDING_HZ_TELEWORK_HUB')
COURT = 'BUILDING_COURTHOUSE'        # live, never obsolete (Ancient, TECH_CODE_OF_LAWS)
MERCHANT = 'SPECIALIST_MERCHANT'

# chains inside the thread (a replaced building yields nothing; whatever requires a chain member lists the chain):
#   Scrivener's Office -> Clerical Office -> Office Tower;  Copying Room -> Duplicating Room;
#   Filing Registry -> Records Centre
CHAIN_CLERK = [SCRIV, CLER, TOWER]
CHAIN_COPY = [COPYR, DUPL]
CHAIN_FILE = [FILE, RECS]

# ------------------------------------------------------------------ Document Copying (Renaissance, cost_col 60)
B(key='HZ_SCRIVENERS_OFFICE', kind='REG', name="Scrivener's Office", tech=DOC, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist([COURT])), ('ReplacementBuildings', blist([CLER]))],
  eff=[('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 10)],
  props=[], flav=[('GOLD', 4)],
  summary='+3 gold, +10 percent trade route yield; needs a Courthouse; replaced by the Clerical Office',
  pedia="A scrivener was a professional writer who prepared deeds, contracts, mortgages and letters for a fee. The "
        "trade grew up in the Middle Ages, when few people could write, and its members did the secretarial, "
        "administrative and notarial work of towns, in the lower ranks of the law; in England and Wales some of "
        "them became scrivener notaries. A scrivener's office was a room of high desks and ledgers where clerks "
        "wrote fair copies in the set hands of the trade, such as secretary hand and court hand. Merchants paid for "
        "the speed and the neatness of their letters and bills, and a town relied on the office for the papers that "
        "made a bargain binding. Public writers who fill in forms and write letters for those who cannot still work "
        "in France and in many countries where fewer people read.",
  strategy="Fair copies of deeds and letters add gold and make a city's trade pay better. It needs a Courthouse and "
           "gives way to the Clerical Office.",
  icon='A tall slanted wooden writing desk with a quill in an inkwell and a long sheet of handwritten parchment '
       'hanging over its edge. Dark wood, parchment and black ink.')

B(key='HZ_COPYING_ROOM', kind='REG', name='Copying Room', tech=DOC, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('ReplacementBuildings', blist([DUPL]))],
  eff=[('iMaintenanceModifier', -5)],
  props=[('CRIME', -4)], flav=[('GOLD', 3)],
  summary='-5 percent maintenance, crime -4; replaced by the Duplicating Room',
  pedia="In a well-run counting house no letter left without its copy. After 1780 the copy was no longer written "
        "out twice: a clerk laid the freshly written letter against a sheet of thin, moistened paper, screwed down "
        "the press and lifted out a copy that could be read through the thin sheet, the method James Watt had "
        "patented that year and his firm, James Watt and Co., brought into use. The copies were kept in order, so "
        "that a dispute about an order, a price or a debt could be settled by turning to the right page. The copying "
        "room saved the time of writing everything twice, kept the firm's memory in one place, and left little "
        "room for a careless or dishonest clerk to say that a letter had said something it had not. Copying presses "
        "stood in offices well into the twentieth century.",
  strategy="Pressed copies of every letter lower the cost of running a city and make fraud harder. It gives way to "
           "the Duplicating Room.",
  icon='A heavy cast-iron copying press with a screw and a crossbar handle, a thick bound book of thin pages under '
       'its plate. Black iron, gold trim and cream paper.')

B(key='HZ_STATIONERS_SHOP', kind='REG', name="Stationer's Shop", tech=DOC, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_PAPER')],
  eff=[('YieldChanges', yields(0, 0, 1)), ('CommerceChanges', commerce(2, 0, 1))],
  props=[], flav=[('GOLD', 3), ('CULTURE', 1)],
  summary='+1 commerce, +2 gold, +1 culture; needs Paper',
  pedia="A stationer sold paper, pens, ink and ruled account books. The name goes back to the stationarii of "
        "medieval towns, who worked at a fixed stall instead of travelling; in London the writers of texts, "
        "illuminators, bookbinders and booksellers who kept their stalls beside the walls of St Paul's Cathedral "
        "formed a guild of stationers in 1403, and the booksellers among them also sold writing materials. After "
        "printing came, the Stationers' Company received a royal charter in 1557 and kept a register in which a "
        "member claimed the sole right to print a text, the right to copy that the law of copyright later gave to "
        "authors. The ordinary stationer's shop kept a town's offices, schools and households supplied with quires "
        "of paper, letter books, ledgers and ink, and later with typewriter ribbons and carbon paper.",
  strategy="A shop of paper, ink and ruled books adds commerce, gold and a little culture to a city with paper. "
           "Two of them are needed for the Central Records Office.",
  icon='A small shop window full of stacked paper reams, bottles of ink and bound ledgers under a striped awning. '
       'Cream, deep blue and red.')

B(key='HZ_SOMERSET_HOUSE', kind='WW', name='Somerset House', tech=DOC, adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqOrBuildings', blist(CHAIN_COPY))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(6, 0, 4)), ('CommerceModifiers', commerce(10))]
      + culture_doubling() + [('iMaintenanceModifier', -15)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 2)],
  flav=[('GOLD', 6), ('CULTURE', 3)], nuke=False,
  summary='+6 gold, +10 percent gold, +4 culture (doubles), +1 happy, -15 percent maintenance, Great Statesman '
          'points, tourism 2; needs pop 8 and a Copying Room (or a Duplicating Room)',
  pedia="Eighteenth-century critics complained that London had no great public buildings, and "
        "in 1775 Parliament passed an act to clear the old palace of Somerset House on the Strand and to build on "
        "its site offices for the departments of state, among them the Salt Office, the Stamp Office, the Tax "
        "Office, the Navy Office and the Victualling Office. Sir William Chambers, the King's architect, "
        "designed a single courtyard of 300 by 200 feet ringed by blocks of six storeys, with a river front 500 "
        "feet wide. Building began in 1776 and the work was judged complete in 1801, at a cost of 462,323 pounds. "
        "Large vaults for public documents ran under the courtyard, the Navy Board moved into its riverside rooms "
        "in 1789, and the Royal Academy, the Royal Society and the Society of Antiquaries took the North Wing. It "
        "was one of the first great buildings designed from the start as government offices.",
  strategy="The great courtyard of public offices adds gold and culture, lowers the cost of running the city and "
           "brings Great Statesmen. It needs a Copying Room or a Duplicating Room in the city.",
  icon='A long pale neoclassical palace front with a central dome and arched water gates along a river terrace. '
       'Portland stone white, river grey and blue sky.',
  splash='London around 1790 seen from the Thames: the long pale stone river front of Somerset House on its arched '
         'terrace, with a small dome and columns at the centre; sailing barges and rowing boats on the water, clerks '
         'and naval officers on the terrace above. Stone white, river green-grey and soft blue sky.')

# ------------------------------------------------------------------ Vertical Filing (Industrial, cost_col 70)
B(key='HZ_CLERICAL_OFFICE', kind='REG', name='Clerical Office', tech=VF, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([SCRIV])), ('ReplacementBuildings', blist([TOWER]))],
  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(10)),
       ('SpecialistCounts', specialists([(MERCHANT, 1)]))],
  props=[], flav=[('GOLD', 5)],
  summary="+3 gold, +10 percent gold, 1 Merchant slot; upgrades from the Scrivener's Office; replaced by the Office "
          "Tower",
  pedia="As railways, banks, insurance companies and shops grew through the nineteenth century they needed more and "
        "more clerks to handle orders, accounts and files, and the clerks needed rooms built for them. The "
        "Brunswick Building in Liverpool, finished in 1841, is counted the first purpose-built office block. In a "
        "clerical office the clerks sat at rows of desks, each with a share of the firm's correspondence or its "
        "books, and the typewriter, the copying press and the card index stood beside them. By the end of the "
        "century larger office buildings were often built around glass-roofed courts that let light and air into "
        "the middle of the block. Women came into these rooms in growing numbers as typists and clerks, and the "
        "office became one of the great employers of the industrial city.",
  strategy="Rows of clerks raise a city's gold and make room for a merchant. It is built on a Scrivener's Office and "
           "gives way to the Office Tower.",
  icon='Rows of small wooden desks with black typewriters under tall arched windows, seen from the end of a long '
       'hall. Brown wood, black and pale window light.')

B(key='HZ_FILING_REGISTRY', kind='REG', name='Filing Registry', tech=VF, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist([COURT])), ('ReplacementBuildings', blist([RECS]))],
  eff=[('iMaintenanceModifier', -5), ('CommerceChanges', commerce(0, 3))],
  props=[('CRIME', -3), ('EDUCATION', 2)], flav=[('GOLD', 3), ('SCIENCE', 2)],
  summary='-5 percent maintenance, +3 research, crime -3, education 2; needs a Courthouse; replaced by the Records '
          'Centre',
  pedia="A filing registry is the room where an office keeps its papers so that they can be found again. Before "
        "filing cabinets, letters were folded into envelopes and pushed into pigeonholes, impaled on spikes or "
        "pressed in box files and bellows files. Vertical filing stood them on edge in folders inside deep drawers "
        "with tabbed guides between them, so that a new paper could be slipped in anywhere, and trays of cards "
        "served as the index, a method said to go back to Carl Linnaeus, who refined his notes into index cards "
        "in the 1760s. A registry clerk received every paper, gave it a number and a file, and lent files out only "
        "against a signature. A good registry let a firm or a ministry answer a question about a letter of many "
        "years before, and made it hard for a paper to disappear quietly.",
  strategy="Numbered files and a card index lower the cost of running a city, add research and make fraud harder. "
           "It needs a Courthouse and gives way to the Records Centre.",
  icon='A long wooden card-index tray with hundreds of upright cards and a brass handle, one card lifted out. '
       'Golden wood, white cards and brass.')

B(key='HZ_DUPLICATING_ROOM', kind='REG', name='Duplicating Room', tech=VF, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([COPYR]))],
  eff=[('iMaintenanceModifier', -8)],
  props=[('CRIME', -5), ('EDUCATION', 3)], flav=[('GOLD', 3), ('SCIENCE', 1)],
  summary='-8 percent maintenance, crime -5, education 3; upgrades from the Copying Room',
  pedia="Offices that needed dozens of copies of a circular, a price list or a form turned to stencils. In 1876 "
        "Thomas Edison patented autographic printing: an electric pen that pricked a stencil and a flat press that "
        "forced ink through it. In 1887 Albert Blake Dick of Chicago licensed Edison's patents and first used the "
        "word mimeograph, and by 1900 duplicators inked through a stencil wrapped on one drum or two. Stencils "
        "could now be cut on a typewriter, and a duplicating room held the machines, cabinets of stencils and reams "
        "of paper. Its operators ran off the notices, minutes, forms and newsletters of offices, schools and "
        "churches until, from the late 1960s, the photocopier gradually took their place.",
  strategy="Stencil duplicators spread notices and forms cheaply, lowering the cost of running a city, adding to its "
           "education and making fraud harder. It is built on a Copying Room.",
  icon='A hand-cranked stencil duplicator with a big inked drum and a stack of freshly printed sheets fanning out. '
       'Dark green metal, black ink and white paper.')

B(key='HZ_LARKIN_ADMINISTRATION_BUILDING', kind='WW', name='Larkin Administration Building', tech=VF,
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([CLER, TOWER]))],
  eff=[('CommerceChanges', commerce(6, 2)), ('CommerceModifiers', commerce(10)),
       ('GlobalBuildingExtraCommerces', gbec([(CLER, (2,)), (TOWER, (2,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 2)],
  flav=[('GOLD', 7), ('SCIENCE', 1)], nuke=False,
  summary='+6 gold, +2 research, +10 percent gold, every Clerical Office and Office Tower +2 gold, Great Merchant '
          'points, tourism 2; needs pop 10 and a Clerical Office (or an Office Tower)',
  pedia="The Larkin Soap Company of Buffalo, New York, founded in 1875, sold soap and then household goods straight "
        "to its customers by mail, and its orders and records needed a building of their own. Darwin D. Martin, "
        "the company's secretary, sought out Frank Lloyd Wright, who drew the plans in 1903 and 1904; it was his "
        "first commercial design, and it was completed in 1906. Behind dark red brick walls the offices stood on "
        "galleries around tall light courts, where about 1,800 workers, most of them women, handled the mail "
        "from the states east of the Mississippi, and customer records on cards filled built-in cabinets. The "
        "building had central air conditioning, built-in furniture and wall-hung toilets, rare things in 1906. The "
        "company declined, sold the building for back taxes, and in 1950 it was demolished, its rubble used as fill.",
  strategy="Wright's great office of clerks brings gold, research and Great Merchants, and every Clerical Office and "
           "Office Tower you own earns more. It needs a Clerical Office or an Office Tower in the city.",
  icon='A massive dark red brick office block with tall square corner towers and a flat roof, sculpted globes on '
       'its piers. Dark brick red, cream stone and grey sky.',
  splash='Inside a tall office court around 1906: galleries of white-painted balconies rise four storeys on every '
         'side under a glass roof, rows of women clerks at metal desks with typewriters and card files fill the '
         'floor and the galleries, and daylight falls in long shafts. Cream, brick red, steel grey and soft gold '
         'light.')

# ------------------------------------------------------------------ Office Management (Atomic, cost_col 85)
B(key='HZ_STENOGRAPHERS_BUREAU', kind='REG', name="Stenographers' Bureau", tech=OM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 0, 3)), ('CommerceChanges', commerce(2)),
       ('SpecialistCounts', specialists([(MERCHANT, 1)]))],
  props=[], flav=[('GOLD', 4), ('GROWTH', 1)],
  summary='+3 commerce, +2 gold, +1 happy, 1 Merchant slot',
  pedia="Shorthand let a writer keep up with speech. Isaac Pitman first presented his phonetic system in 1837: it "
        "wrote sounds rather than letters, telling a light sound such as p from a heavy one such as b by the "
        "thickness of the stroke, and each vowel by a dot or a dash set at the beginning, middle or end of its "
        "consonant. In the offices of the following century a manager dictated his letters to a stenographer, who "
        "took them down in shorthand and typed them out clean. Large firms gathered their typists and stenographers "
        "into a pool that served any manager without a secretary of his own, typing from handwriting, from "
        "shorthand notes or from recordings. The work gave many young women a paid place in the city, and the "
        "pools shrank once managers began to write their own letters.",
  strategy="A pool of stenographers and typists adds commerce, gold, a merchant's place and some contentment. Two of "
           "them are needed for the Central Records Office.",
  icon='A shorthand notebook open on a desk, its page covered in flowing curved strokes, a pencil lying across it. '
       'White page, graphite grey and pale blue.')

B(key='HZ_OFFICE_TOWER', kind='REG', name='Office Tower', tech=OM, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist([CLER]))],
  eff=[('CommerceChanges', commerce(4)), ('CommerceModifiers', commerce(15)), ('YieldModifiers', yields(0, 0, 5))],
  props=[], flav=[('GOLD', 6)],
  summary='+4 gold, +15 percent gold, +5 percent commerce; needs power; upgrades from the Clerical Office',
  pedia="The tall office building was the child of the steel frame, the lift and electric light. The first "
        "steel-framed skyscraper, the Home Insurance Building in Chicago, rose ten storeys in 1885, and in 1896 the "
        "architect Louis Sullivan published an essay on how the tall office building should be designed as art. In "
        "the twentieth century office towers were wrapped in curtain walls of glass hung on the frame, and their "
        "deep floors were lit, heated and cooled by machines. Managers learned to plan a whole floor at a time: "
        "strict rows of desks, then after 1958 the open office landscape, then by the mid-1970s seas of panelled "
        "cubicles. A single tower could hold the head office of a firm that traded across a continent, and the "
        "towers of a city's business district show where its money is counted.",
  strategy="A powered tower of managed office floors raises a city's gold and commerce. It is built on a Clerical "
           "Office.",
  icon='A tall slim glass-and-steel office tower with a grid of lit windows rising into a dusk sky. Glass blue, '
       'steel grey and warm window yellow.')

B(key='HZ_RECORDS_CENTRE', kind='REG', name='Records Centre', tech=OM, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([FILE]))],
  eff=[('iMaintenanceModifier', -10), ('CommerceChanges', commerce(0, 4))],
  props=[('CRIME', -4), ('EDUCATION', 3)], flav=[('GOLD', 4), ('SCIENCE', 2)],
  summary='-10 percent maintenance, +4 research, crime -4, education 3; upgrades from the Filing Registry',
  pedia="An office keeps more paper every year than it needs. Records management treats each record as having a "
        "life cycle, from its creation or receipt to its final disposition, and a records centre takes in the "
        "inactive ones: papers no longer needed for current business that may not yet be destroyed. Each kind of "
        "record follows a retention schedule that says how long it must be kept for the law, the auditors and the "
        "historians; at the end it is destroyed or handed to an archive for good. From the 1920s microfilm let "
        "offices keep whole runs of documents on reels, and one roll of 35 mm film can carry several hundred "
        "newspaper pages. A good records centre frees the costly floors of an office building for people instead "
        "of boxes, and can still find any paper the law asks for.",
  strategy="Retention schedules and microfilm lower the cost of running a city considerably and add research. It is "
           "built on a Filing Registry.",
  icon='Tall grey metal shelves of identical cardboard archive boxes, a small reel of microfilm in front. Cardboard '
       'brown, steel grey and black film.')

# capstone: Central Records Office - needs 2 Stationer's Shops and 2 Stenographers' Bureaus (never replaced, never
# obsolete); no wonder among its prerequisites, so investment = its own iCost (cost_r14 / capstone_plan)
B(key='HZ_CAPSTONE_DESK', kind='NW', name='Central Records Office', tech=OM, adv='ADVISOR_ECONOMY', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(STAT, 2), (STENO, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3370 + 2 x 580 + 2 x 1685 = 7900,
  # bar 1.5 x 5.24 x 7.900 = 62.1; per-copy rewards tripled
  eff=[('CommerceChanges', commerce(2, 3)), ('iMaintenanceModifier', -10),
       ('GlobalBuildingExtraCommerces', gbec([(STAT, (3,)), (STENO, (3,)), (RECS, (0, 3)), (TOWER, (3,))]))],
  gp=None, props=[('EDUCATION', 4)], flav=[('GOLD', 5), ('SCIENCE', 2)],
  summary="capstone: every Stationer's Shop, Stenographers' Bureau and Office Tower +3 gold, every Records Centre +3 "
          "research; +2 gold, +3 research, -10 percent maintenance, education 4; needs 2 Stationer's Shops and 2 "
          "Stenographers' Bureaus (not scaled by map size)",
  pedia="A state that governs by paper must keep its papers. In England the Public Record Office Act of 1838 placed "
        "the national records under the Master of the Rolls, a senior judge, and gathered them from scattered "
        "towers and offices into one keeping. Its first home was the medieval Rolls Chapel on Chancery Lane in "
        "London, and between 1851 and 1858 Sir James Pennethorne built a purpose-built repository beside it; until "
        "1852 even scholars had no right to consult the records freely. Great firms and ministries kept their own "
        "central registries on the same pattern: every paper numbered, entered in a register, filed, and found "
        "again when it was needed. In 2003 the Public Record Office was merged into the National Archives of the "
        "United Kingdom.",
  strategy="The central registry of a state strengthens every stationer, stenographers' pool, office tower and "
           "records centre you own. It needs two Stationer's Shops and two Stenographers' Bureaus in your empire.",
  icon='A heavy round brass seal stamp beside a tall ledger with a numbered spine, on a dark green leather desk. '
       'Brass gold, dark green and cream.',
  splash='A long Victorian record repository: cast-iron galleries of shelves filled with bound volumes and bundled '
         'rolls rise under skylights, a clerk in a frock coat carries a ledger along a narrow walkway while another '
         'writes at a high desk below. Iron black, vellum cream, oak brown and grey daylight.')

# ------------------------------------------------------------------ Telework (Atomic, cost_col 85)
B(key='HZ_TELEWORK_HUB', kind='REG', name='Telework Hub', tech=TW, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 0, 4)), ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', -6)], flav=[('GOLD', 4), ('GROWTH', 2)],
  summary='+4 commerce, +2 gold, +1 happy, air pollution -6; needs power',
  pedia="A telework hub is an office near where people live, rented by the desk, the day or the month, so that "
        "workers can avoid the long journey to a distant headquarters without working at the kitchen table. Its "
        "forerunners were the satellite offices of the 1970s, linked to a firm's central computer by telephone "
        "line. The coworking movement, shared offices where freelancers and the staff of many firms work side by "
        "side, began in San Francisco in 2005 and spread around the world. After the workplace closures of the "
        "COVID-19 pandemic in 2020 many employers let their staff divide the week between home, office and such "
        "hubs. Every worker who does not travel at the rush hour takes a car off the road or a seat out of a "
        "crowded train, and the hub keeps money in the neighbourhood where its users live.",
  strategy="Desks near home add commerce and gold, make people happier and take traffic off the roads, cleaning the "
           "air of a powered city.",
  icon='A bright room of shared long tables with laptops and plants, seen through a big street-level shop window. '
       'Warm wood, green and soft white.')

if __name__ == '__main__':
    X.main(sys.modules[__name__])
