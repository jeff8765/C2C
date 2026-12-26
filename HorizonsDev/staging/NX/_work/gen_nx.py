# -*- coding: ascii -*-
"""Generator for Horizons batch NX (round 14 "Cavalcade"): the thread "the Index" - information science.

    python gen_nx.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_NX_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_NX_CIV4GameText.xml   buildings and the four texts of the 3 technologies
  techs_NX.tsv, art_NX.tsv
Prices come from content\\r14\\tools\\cost_r14.py (house rule at the cost_col of plan\\techs_r14.tsv or of the live
tech) at every run. Edit here and re-run; never hand-edit the generated files. notes_NX.md is by hand.
Pattern: HZ\\staging\\RK\\_work\\gen_rk.py (round 11), without units, promotions or Python (round 14 has none).
"""
import io, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BATCH_DIR = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(BATCH_DIR))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only: prices)

BATCH, TITLE, SUBJECT = 'NX', 'the Index', 'information science'
EARTH = ['MAPCATEGORY_EARTH']
PLAN = os.path.join(R14, 'plan', 'techs_r14.tsv')


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ALL = dict((d['type'], d) for d in read_tsv(PLAN))
PLAN_MINE = [d['type'] for d in read_tsv(PLAN) if d['thread'] == BATCH]


def tech_name(t):
    if t in PLAN_ALL:
        return PLAN_ALL[t]['name']
    return cost_r14.refs()['techs'][t]['desc']


def cost(e):
    p = cost_r14.price(e['kind'], e['tech'])
    if p is None:
        raise KeyError('no price for %s' % e['tech'])
    return int(p)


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


SCI = 'SPECIALIST_SCIENTIST'
DEC, IRT, LKD = 'TECH_HZ_DECIMAL_CLASSIFICATION', 'TECH_HZ_INFORMATION_RETRIEVAL', 'TECH_HZ_LINKED_DATA'
ORDER = [DEC, IRT, LKD]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[DEC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:3', '',
    'Melvil Dewey, A Classification and Subject Index for Cataloguing and Arranging the Books and Pamphlets of a '
    'Library (Amherst, Mass., 1876), preface - verbatim in the Project Gutenberg text, eBook 12513 (fetched 2026-12-05)',
    "A library is only as useful as its means of finding a book. In 1873, working in the library of Amherst College in "
    "Massachusetts, the young librarian Melvil Dewey worked out a scheme that divided all knowledge into ten classes, "
    "each into ten divisions and each of those into ten sections, so that a short number told where a book belonged. "
    "He published it as a pamphlet in 1876. Books now stood by subject rather than in fixed places, and an alphabetical "
    "index of subjects led the reader to the right number. In Brussels the Belgian bibliographers Paul Otlet and Henri La "
    "Fontaine began in 1895 a universal repertory of everything published, written on index cards, and with Dewey's "
    "permission they expanded his numbers into the Universal Decimal Classification, first printed in 1905. The card "
    "catalogue, the classified shelf and the trained librarian spread together, and the classification of 1876, much "
    "revised, was in use in some 200,000 libraries in more than 135 countries by 2009.",
    '"The system was devised for cataloguing and indexing purposes, but it was found on trial to be equally valuable '
    'for numbering and arranging books and pamphlets on the shelves." - Melvil Dewey',
    "Decimal Classification brings the card catalogue, the classified reading room, the library school and the first "
    "great index of the world's medical literature.",
    'An open wooden drawer of index cards with brass handle and label holder, a few cards fanned up. Oak brown, cream '
    'and brass.')
TECHS[IRT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GOLD:2', '',
    'Samuel Johnson in April 1775, in James Boswell, The Life of Samuel Johnson (1791); verified verbatim by the '
    'reviewer in Project Gutenberg eBook 1564 (Osgood ed., read 2026-12-05). Replaces the author\'s Mooers law, '
    'whose 1960 wording could not be seen in a primary printing (journal and its 1996 reprint refused the fetch)',
    "By the middle of the twentieth century the stream of scientific papers had outgrown every card file. The American "
    "computer scientist Calvin Mooers coined the term information retrieval in a conference paper of March 1950 and "
    "built a mechanical system of superimposed codes for finding documents, Zatocoding. Vannevar Bush had imagined a desk that would find any "
    "document for its reader in 1945; in the 1950s and 1960s the work became a science. At the College of Aeronautics "
    "at Cranfield in England, Cyril Cleverdon ran experiments that measured how well different indexing systems found "
    "the right papers, and their results, published in 1962, caused long debate and gave the field a way of testing "
    "itself. Gerard Salton formed a large research group at Cornell, computers began to search inverted files of "
    "words, and in 1964 Eugene Garfield's Institute for Scientific Information launched the Science Citation Index, "
    "which followed each paper forward to the later papers that cited it. Large commercial search services came into "
    "use early in the 1970s.",
    '"Knowledge is of two kinds. We know a subject ourselves, or we know where we can find information upon it." '
    '- Samuel Johnson, 1775, in Boswell\'s Life of Johnson',
    "Information Retrieval brings the documentation centre, the citation index, the online catalogue, the National "
    "Union Catalog and the National Bibliographic Centre, the crown of the thread.",
    'A tall grey computer cabinet with two reels of magnetic tape, a printed list of references curling from a slot '
    'below. Steel grey, black and white paper.')
TECHS[LKD] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GOLD:3', '',
    'Vannevar Bush, "As We May Think", The Atlantic Monthly, July 1945, section 8 - verbatim from the text kept by '
    'the W3C at w3.org/History/1945/vbush/vbush.txt (fetched 2026-12-05)',
    "Catalogues and databases had grown up apart, each with its own names for the same things, and a question that "
    "crossed two of them needed a person to translate. In 1998 a consortium of researchers studying the genomes of the "
    "fruit fly, the mouse and baker's yeast began the Gene Ontology, a shared vocabulary of defined terms for what "
    "genes do, so that the databases of each organism could be compared directly; by 2019 it held nearly 45,000 terms. "
    "In a design note of 2006 for the World Wide Web Consortium, the Web's inventor set out four principles of linked "
    "data: give every thing a name on the web, make the name something one can look up, return useful information in "
    "open standard formats when it is looked up, and refer to other things by their web names in turn. Libraries, "
    "museums, governments and scientists began to publish their records so, and databases that had never been "
    "designed together could answer each other's questions.",
    '"Wholly new forms of encyclopedias will appear, ready-made with a mesh of associative trails running through '
    'them..." - Vannevar Bush, As We May Think, 1945',
    "Linked Data brings the Linked Data Registry and the Knowledge Graph Institute, research buildings for powered "
    "cities.",
    'A cluster of glowing round nodes joined by thin lines into a net, one node larger and brighter at the centre. '
    'Deep blue, cyan and white.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


CARD, ROOM, BIBL, LSCH, ABST, DOCC, CITE, OPAC, LDRG, KGI = (
    'BUILDING_HZ_CARD_CATALOGUE_HALL', 'BUILDING_HZ_CLASSIFIED_READING_ROOM', 'BUILDING_HZ_BIBLIOGRAPHIC_INSTITUTE',
    'BUILDING_HZ_LIBRARY_SCHOOL', 'BUILDING_HZ_ABSTRACTING_SERVICE', 'BUILDING_HZ_DOCUMENTATION_CENTRE',
    'BUILDING_HZ_CITATION_INDEX_OFFICE', 'BUILDING_HZ_ONLINE_CATALOGUE_CENTRE', 'BUILDING_HZ_LINKED_DATA_REGISTRY',
    'BUILDING_HZ_KNOWLEDGE_GRAPH_INSTITUTE')
LIB = ['BUILDING_LIBRARY']        # live, never obsolete, never replaced (Regular_CIV4BuildingInfos.xml + XR merge)
HOSP = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC']   # live; both replaced only at Picotechnology

# ------------------------------------------------------------------ Decimal Classification (Atomic, cost_col 85)
B(key='HZ_CARD_CATALOGUE_HALL', kind='REG', name='Card Catalogue Hall', tech=DEC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 4, 1))], props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  replaced_by=[OPAC],
  summary='+4 research, +1 culture, education 3; needs a Library; replaced by the Online Catalogue Centre',
  pedia="A card catalogue kept one card for every book, filed in long cabinets of small drawers: one sequence by "
        "author, another by title, a third by subject, each card carrying the call number that told the reader where "
        "the book stood. Cards could be added and refiled without rewriting a single bound page, so the catalogue grew "
        "with the collection. From October 1901 the Library of Congress sold printed copies of its own catalogue cards "
        "to other libraries, and the small card of standard size became the same in libraries across the United "
        "States and far beyond. The Library of Congress printed its last catalogue card in 1997, after the cabinets "
        "had given way to screens.",
  strategy="A hall of catalogue drawers beside the library adds research and a little culture. It is replaced by the "
           "Online Catalogue Centre, which keeps all of its effects.",
  icon='A tall wooden cabinet of many small square drawers with brass handles, one drawer pulled out. Oak brown and '
       'brass.',
  splash=None)

B(key='HZ_CLASSIFIED_READING_ROOM', kind='REG', name='Classified Reading Room', tech=DEC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 3, 1)), ('iHappiness', 1)], props=[('EDUCATION', 6)],
  flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+3 research, +1 culture, +1 happiness, education 6; needs a Library',
  pedia="In the older libraries a reader asked at a desk and waited while an attendant fetched the book from a closed "
        "store. A classification by subject made it possible to open the shelves: books on one subject stood together, "
        "and the books on the nearest subjects stood beside them, so that a reader who found one useful book found its "
        "neighbours as well. Dewey wrote in 1876 that his scheme, devised for catalogues, had proved just as useful for "
        "arranging books on the shelves. Public libraries of the late nineteenth and twentieth centuries built reading "
        "rooms lined with open shelves in subject order, where anyone might browse, sit and read.",
  strategy="Open shelves in subject order add research, education and a little contentment to a city with a library. "
           "Two of them are needed for the National Bibliographic Centre.",
  icon='A long reading table with green-shaded lamps before open bookshelves rising to a gallery. Green, dark wood and '
       'warm lamp light.',
  splash=None)

B(key='HZ_BIBLIOGRAPHIC_INSTITUTE', kind='REG', name='Bibliographic Institute', tech=DEC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 4, 2))], props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 2)],
  replaced_by=[DOCC],
  summary='+4 research, +2 culture, education 3; needs a Library; replaced by the Documentation Centre',
  pedia="In 1895 two Belgian bibliographers, Paul Otlet and Henri La Fontaine, set out in Brussels to record everything ever "
        "published on index cards, one card for each item, filed by subject. Their Universal Bibliographic Repertory "
        "held 400,000 entries by the end of its first year and later more than fifteen million. From 1896 it answered "
        "questions sent by post for a fee, mailing back copies of the cards that matched. To arrange the cards Otlet "
        "and La Fontaine expanded Dewey's numbers into the Universal Decimal Classification. Their institute became "
        "the centre of an international movement for documentation, and its card files can still be seen at the "
        "Mundaneum in Mons, Belgium.",
  strategy="An institute that lists everything printed adds research and culture to a city with a library. It is "
           "replaced by the Documentation Centre, which keeps all of its effects.",
  icon='A wall of small steel card-file drawers stacked floor to ceiling, a ladder leaning against it. Steel grey, '
       'cream and black.',
  splash=None)

B(key='HZ_LIBRARY_SCHOOL', kind='REG', name='Library School', tech=DEC, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 2, 1)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+2 research, +1 culture, 1 Scientist slot, education 6; needs a Library',
  pedia="Librarianship was long learned on the job. In 1887 Melvil Dewey opened the School of Library Economy at "
        "Columbia College in New York, considered the first library school in the world; two years later it moved to "
        "Albany as the New York State Library School. Its students learned cataloguing, classification, reference work "
        "and the running of a library as a profession. The school, back at Columbia from 1926 as the School "
        "of Library Service, granted mostly master's degrees in library science from 1948 and closed in 1992. Library schools followed in other states and countries, and their graduates staffed the "
        "public, university and special libraries of the twentieth century.",
  strategy="A school for librarians adds education, some research and a place for a scientist to a city with a "
           "library. Two of them are needed for the National Bibliographic Centre.",
  icon='A stately brick college doorway with an arched window above, a small stack of books on the step. Brick red, '
       'white stone and navy.',
  splash=None)

B(key='HZ_ABSTRACTING_SERVICE', kind='REG', name='Abstracting Service', tech=DEC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 2)), ('CommerceModifiers', commerce(0, 5))], props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 5)], replaced_by=[CITE],
  summary='+2 research, +5 percent research, education 2; needs a Library; replaced by the Citation Index Office',
  pedia="An abstracting service reads the papers of a science as they appear and publishes a short summary of each, "
        "indexed by subject and author, so that a researcher can survey a year of work in an evening. Abstracts of "
        "chemistry had appeared in the journal of the American Chemical Society since 1897; in January 1907 the "
        "society began a separate journal, Chemical Abstracts, edited by William A. Noyes, and its first year carried "
        "more than ten thousand abstracts. Physics, biology, engineering and medicine gained services of their own. "
        "Their editors relied on thousands of specialists who each read the journals of one field.",
  strategy="A service that sums up every paper in a paragraph raises research a little and makes all research faster. "
           "It is replaced by the Citation Index Office, which keeps all of its effects.",
  icon='A thick bound volume lying open, its pages packed with short numbered paragraphs, a magnifying glass on it. '
       'Dark red binding, cream pages and brass.',
  splash=None)

B(key='HZ_INDEX_MEDICUS', kind='WW', name='Index Medicus', tech=DEC, adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([ABST, CITE]))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 12)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HOSPITAL', (0, 2)), ('BUILDING_MEDICAL_CLINIC', (0, 2)),
                                              ('BUILDING_HEALTHCARE_MEGACOMPLEX', (0, 2))]))],  # review: the live successor too
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 8)], flav=[('SCIENCE', 6), ('GROWTH', 3)], nuke=True,
  summary='+3 health, +12 research, +10 percent research, every Hospital, Medical Clinic and Healthcare Megacomplex +2 '
          'research, Great Doctor points, education 8; needs pop 10 and an Abstracting Service or Citation Index Office',
  pedia="John Shaw Billings, an army surgeon who ran the Library of the Surgeon General's Office in Washington, began "
        "Index Medicus in January 1879: a monthly list of the new articles in the medical journals of the world, "
        "arranged by subject. It was compiled with Robert Fletcher and appeared monthly until 1926, with a gap from "
        "1899 to 1902. The American Medical Association published it from 1927, with a pause from 1933 to 1936 in the "
        "Depression, and from 1960 the National Library of Medicine, which had grown out of Billings's library. Its subject headings "
        "became the Medical Subject Headings, and in the 1960s its indexing moved onto computers as MEDLARS. The last "
        "printed issue came out in December 2004, after 125 years.",
  strategy="The great index of the world's medical journals brings health, research and Great Doctors, and every "
           "Hospital, Medical Clinic and Healthcare Megacomplex you own learns more. It needs an Abstracting Service or Citation Index Office "
           "in the city.",
  icon='A tall stack of thick grey-bound monthly volumes beside a doctor\'s stethoscope. Grey-blue, cream and silver.',
  splash='The library of the Surgeon General in Washington around 1880: a bearded army surgeon in a dark frock coat '
         'stands at a high desk covered with medical journals in many languages while clerks copy titles onto slips '
         'of paper, and tall shelves of bound volumes rise behind them under gas lamps. Dark wood, navy blue, cream '
         'paper and lamp gold.')

# ------------------------------------------------------------------ Information Retrieval (Atomic, cost_col 85)
B(key='HZ_DOCUMENTATION_CENTRE', kind='REG', name='Documentation Centre', tech=IRT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 6, 2))], props=[('EDUCATION', 4)],
  flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='+2 production, +6 research, +2 culture, education 4; needs a Library; replaces the Bibliographic Institute',
  pedia="After the Second World War governments, universities and industries set up documentation centres to collect "
        "the reports, patents, standards and papers of a field and to find them for whoever asked. Unlike a library "
        "that waited for readers, a documentation centre went looking: its staff indexed each document by subject, "
        "kept files of who needed what, and answered a factory's question with a list of the reports that bore on "
        "it. The movement went back to Otlet and La Fontaine's institute in Brussels, which became the International "
        "Federation for Documentation, and Otlet set out its ideas in his Traite de documentation of 1934.",
  strategy="A centre that finds the right reports for industry and science adds research, culture and some "
           "production. It replaces the Bibliographic Institute and keeps all of its effects.",
  icon='An office counter piled with grey report folders, a clerk\'s hand passing one across beneath a ceiling fan. '
       'Grey, khaki and white.',
  splash=None)

B(key='HZ_CITATION_INDEX_OFFICE', kind='REG', name='Citation Index Office', tech=IRT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 4)), ('CommerceModifiers', commerce(0, 10))], gp=('UNIT_SCIENTIST', 1),
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 6)],
  summary='+4 research, +10 percent research, Great Scientist points, education 3; needs a Library; replaces the '
          'Abstracting Service',
  pedia="A subject index tells a researcher what was written before; a citation index tells what came after. Eugene "
        "Garfield, a chemist turned information scientist, built his Institute for Scientific Information on "
        "that idea and launched the Science Citation Index in 1964. Clerks and computers recorded the "
        "references at the foot of every paper in thousands of journals, so that a reader could start from one paper "
        "and follow it forward to every later paper that cited it, across the walls between the sciences. Counting "
        "citations soon became a way of measuring the influence of papers, journals and scientists.",
  strategy="An office that traces each paper forward through those who cite it speeds research and brings Great "
           "Scientists. It replaces the Abstracting Service and keeps all of its effects.",
  icon='A sheet of paper at the centre with many thin arrows pointing to it from smaller sheets around. White, black '
       'and red.',
  splash=None)

B(key='HZ_ONLINE_CATALOGUE_CENTRE', kind='REG', name='Online Catalogue Centre', tech=IRT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 6, 1)), ('iMaintenanceModifier', -10)], props=[('EDUCATION', 4)],
  flav=[('SCIENCE', 5), ('GOLD', 2)],
  summary='+6 research, +1 culture, -10 percent maintenance, education 4; needs power and a Library; replaces the Card '
          'Catalogue Hall',
  pedia="In 1971 the library of Ohio University became the first in the world to catalogue its books online, on a "
        "computer shared with other libraries, so that one library catalogued a book and others copied its record. In 1975 Ohio State "
        "University opened one of the first large-scale online catalogues, and the Dallas Public Library followed in "
        "1978. Readers searched at terminals by author, title or subject, and the card cabinets were closed one by "
        "one. An online catalogue could show at once whether a copy was on the shelf "
        "or on loan, and in time readers could search it from their homes.",
  strategy="A catalogue on terminals adds research and a little culture and makes the city cheaper to run. It replaces "
           "the Card Catalogue Hall and keeps all of its effects; it needs power.",
  icon='A boxy green-screen computer terminal on a library desk, its glowing lines of text the only light. Beige, '
       'phosphor green and black.',
  splash=None)

B(key='HZ_NATIONAL_UNION_CATALOG', kind='WW', name='National Union Catalog', tech=IRT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 12), ('PrereqOrBuildings', blist([CARD, OPAC]))],
  eff=[('CommerceChanges', commerce(0, 14, 4)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_LIBRARY', (0, 2)), (OPAC, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  summary='+14 research, +4 culture, +10 percent research, every Library and Online Catalogue Centre +2 research, '
          'Great Scientist points, education 10; needs pop 12 and a Card Catalogue Hall or Online Catalogue Centre',
  pedia="In 1901 the Library of Congress began a union catalogue: a file of cards that recorded which American "
        "libraries held a copy of each important book, and it grew to more than eleven million cards. In the 1960s it "
        "was decided to print every record of a book published before 1956 in one alphabetical sequence. From 1968 to "
        "1981 the London publisher Mansell issued about five volumes of some six hundred pages each month, photographed "
        "from the cards of the Library of Congress and of major American and Canadian libraries. The finished National "
        "Union Catalog, Pre-1956 Imprints, runs to 754 volumes and more than 528,000 pages, fills about forty metres of "
        "shelf and weighs some three tons.",
  strategy="The great catalogue of where every book can be found brings research, culture and Great Scientists, and "
           "every Library and Online Catalogue Centre you own grows more useful. It needs a Card Catalogue Hall or "
           "Online Catalogue Centre in the city.",
  icon='A very long row of identical tall dark-green folio volumes receding along a shelf. Dark green, gold lettering '
       'bands and wood.',
  splash='A vast reference room in the 1970s: an aisle of steel shelving holds an endless row of identical dark green '
         'folio volumes, and a librarian on a rolling step stool lifts one down while readers at a long table turn the '
         'huge pages under fluorescent light. Dark green, gold, grey steel and pale light.')

B(key='HZ_CAPSTONE_INDEX', kind='NW', name='National Bibliographic Centre', tech=IRT, adv='ADVISOR_SCIENCE',
  capstone='INDEX', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(ROOM, 2), (LSCH, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3370 + 2 x 1685 + 2 x 1685 = 10110,
  # bar 1.5 x 5.24 x 10.110 = 79.5; per-copy rewards x4 (Reading Room also +1 culture)
  eff=[('CommerceChanges', commerce(0, 6, 3)),
       ('GlobalBuildingExtraCommerces', gbec([(ROOM, (0, 4, 1)), (LSCH, (0, 4)), (DOCC, (0, 4))]))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='capstone: every Classified Reading Room +4 research +1 culture, every Library School and Documentation '
          'Centre +4 research; +6 research, '
          '+3 culture, education 8; needs 2 Classified Reading Rooms and 2 Library Schools (not scaled by map size)',
  pedia="A national bibliography is the list of everything a country publishes. In Leipzig the booksellers' "
        "association and the Kingdom of Saxony founded the Deutsche Buecherei in October 1912 to collect every "
        "German-language publication from the following year on. The British National Bibliography issued its first "
        "weekly list on 4 January 1950, with twenty-five entries; its weekly issues later carried thousands. Such "
        "centres take in the copies that publishers must deposit by law, catalogue each one once and pass the record "
        "to every library in the land, the work the Library of Congress had begun with its printed cards in 1901.",
  strategy="The national centre that catalogues every new book once for the whole country strengthens every reading "
           "room, library school and documentation centre you own. It needs two Classified Reading Rooms and two "
           "Library Schools in your empire.",
  icon='A round seal-like plaque bearing an open book over a small globe, on a dark blue field. Navy, gold and white.',
  splash='The receiving hall of a great national library in the mid twentieth century: postal sacks of new books are '
         'emptied onto long tables, cataloguers in cardigans type cards beside them, and trolleys of finished books '
         'roll toward tall stacks under high windows. Navy, cream, brown wood and daylight.')

# ------------------------------------------------------------------ Linked Data (Information, cost_col 90)
B(key='HZ_LINKED_DATA_REGISTRY', kind='REG', name='Linked Data Registry', tech=LKD, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(3, 2)), ('CommerceModifiers', commerce(0, 10))], props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 5), ('GOLD', 3)],
  summary='+3 gold, +2 research, +10 percent research, education 3; needs power',
  pedia="A registry of identifiers gives each thing one name that never changes and that anyone can look up: a book, "
        "a person, a place, a gene, a chemical, a journal article. Libraries keep authority files that tell apart two "
        "authors of the same name; museums, archives, statistical offices and scientific databases publish their own. "
        "Following the linked data principles of 2006, each identifier is a web address that returns a "
        "description in a standard form, with links to the identifiers of related things, so that records kept by "
        "different bodies can be joined without being copied.",
  strategy="One lasting name for each thing speeds research and earns some gold in a powered city.",
  icon='A large luggage-tag shape with a short barcode and a chain link threaded through its hole. White, black and '
       'cyan.',
  splash=None)

B(key='HZ_KNOWLEDGE_GRAPH_INSTITUTE', kind='REG', name='Knowledge Graph Institute', tech=LKD, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(LIB))],
  eff=[('CommerceChanges', commerce(0, 7, 3))], props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='+7 research, +3 culture, education 4; needs power and a Library',
  pedia="A knowledge graph stores facts as links between named things: this gene makes that protein, this author "
        "wrote that book, this town lies in that province. Shared vocabularies such as the Gene Ontology, begun in 1998 "
        "by researchers working on the fly, the mouse and yeast, let graphs built by different groups use the same "
        "terms. An institute that builds and keeps such a graph gathers the records of libraries, museums and "
        "laboratories, checks them against one another and lets a computer answer questions no single collection "
        "could, such as which letters in one archive mention specimens kept in another.",
  strategy="Collections that answer each other add research and culture to a powered city with a library.",
  icon='A sphere made of linked dots and lines like a molecule model, standing on a book. Cyan, white and dark '
       'navy.',
  splash=None)


# ====================================================================================== WRITE
def main():
    import emit_nx as X
    if sorted(TECHS) != sorted(PLAN_MINE):
        sys.exit('techs not matching the plan: %s / %s' % (sorted(TECHS), sorted(PLAN_MINE)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-36s %-31s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_nx', sys.modules[__name__])
    main()
