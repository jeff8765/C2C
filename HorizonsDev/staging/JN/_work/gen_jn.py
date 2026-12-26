# -*- coding: ascii -*-
"""Generator for Horizons batch JN (round 14 "Cavalcade", Part I thread "the Field Note": anthropology and ethnography).

    python gen_jn.py

ONE table (TECHS and SPEC below) holds every name, number and text of the batch. It writes (through emit_th5.py):
  Modules\\Horizons\\Horizons_JN_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JN_CIV4GameText.xml   buildings + the four texts of the 4 technologies
  techs_JN.tsv, _work\\art_JN.tsv, _work\\table_jn.md
Technology rows are the plan's (content\\r14\\plan\\techs_r14.tsv); prices from content\\r14\\tools\\cost_r14.py.
Edit here and re-run; never hand-edit the generated files. Model: HZ\\staging\\RK. notes_JN.md is by hand.
Living peoples are written of in a museum-label tone; what was taken and what was returned is said plainly.
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_th5 import commerce, yields, blist, gbec, amount, specialists, culture_doubling  # noqa: E402
import emit_th5 as X  # noqa: E402

BATCH = 'JN'
TITLE = 'the Field Note'
OUT = os.path.dirname(HERE)
EARTH = ['MAPCATEGORY_EARTH']

ETH, PO, REP, CCS = ('TECH_HZ_ETHNOGRAPHY', 'TECH_HZ_PARTICIPANT_OBSERVATION', 'TECH_HZ_CULTURAL_REPATRIATION',
                     'TECH_HZ_CROSS_CULTURAL_SURVEY')
ORDER = [ETH, PO, REP, CCS]


def ucprod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)]) for u, n in pairs])


def ucxp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
TECHS = {}
TECHS[ETH] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4', eff='',
    qsrc='Herodotus, Histories III.38, trans. G. C. Macaulay, The History of Herodotus (London: Macmillan, 1890), '
         'vol. I - verified verbatim in the Project Gutenberg text, ebook 2707 (gutenberg.org/cache/epub/2707/'
         'pg2707.txt, read 2026-12-05); the quotation begins mid-sentence',
    pedia="Describing other peoples is as old as history. Herodotus' Histories, written in the fifth century BC, is "
          "the usual starting point, and Tacitus wrote ethnographies in his Germania and his Agricola. As a discipline of its own "
          "ethnography took shape in the eighteenth century: the historian Gerhard Friedrich Mueller developed the "
          "idea on the Second Kamchatka Expedition of 1733 to 1743, and scholars at the University of Goettingen "
          "took the word into their teaching of world history. The nineteenth century gave it learned societies "
          "and questionnaires. A society was founded in Paris in 1839, another in New York in 1842, and the "
          "Ethnological Society of London in 1843, as an offshoot of the Aborigines' Protection Society; from 1874 "
          "the manual Notes and Queries on Anthropology helped travellers and other non-specialists to observe "
          "accurately and to send home the information the new science wanted. Museums of ethnography filled with "
          "objects sent home by officials, travellers, scholars and missionaries, much of it gathered under "
          "colonial rule: a knowledge of peoples, and a debt to them, that later generations had to face.",
    quote='"...each race of men, after examining them all, would select those of his own people; thus all think that '
          'their own customs are by far the best." - Herodotus, Histories, Book III',
    strat="Ethnography brings the Ethnographic Museum, the Ethnological Society, the Expedition Outfitter and the "
          "Pitt Rivers Museum.",
    icon='An open field notebook with handwritten notes and a small ink sketch of a carved canoe prow, a pencil '
         'beside it. Cream paper, sepia ink and leather brown.')
TECHS[PO] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:3', eff='',
    qsrc='Bronislaw Malinowski, Argonauts of the Western Pacific (London: Routledge, 1922), Introduction, section IX - '
         'verified verbatim in the Project Gutenberg text, ebook 55822 (gutenberg.org/cache/epub/55822/pg55822.txt, '
         'read 2026-12-05); "native" is the author\'s own word of 1922',
    pedia="Many nineteenth-century scholars wrote from reports that travellers and residents sent home. Some went "
          "further: Frank Hamilton Cushing studied the Zuni from among them in the later nineteenth century, and "
          "Franz Boas lived and worked closely with the Inuit of Baffin Island in 1883. Bronislaw "
          "Malinowski, a Polish student at the London School of Economics, made the long stay a method. He worked "
          "in Papua from August 1914 and then on the Trobriand Islands in two long expeditions, from May 1915 to "
          "May 1916 and from October 1917 to October 1918, camping in the villages rather than in a trader's or "
          "missionary's compound. His Argonauts of the Western Pacific (1922) described the Kula, a ceremonial "
          "exchange that linked a ring of islands, and taught that the ethnographer must share daily life for "
          "months and learn to see it as the people themselves see it. Margaret Mead, E. E. Evans-Pritchard and "
          "many others followed, and in 1937 the Musee de l'Homme opened in Paris as a museum and a laboratory of "
          "humankind.",
    quote='"This goal is, briefly, to grasp the native\'s point of view, his relation to life, to realise his vision '
          'of his world." - Bronislaw Malinowski, Argonauts of the Western Pacific, 1922',
    strat="Participant Observation brings the Field Station, the Phonogram Archive, the Department of Anthropology "
          "and the Musee de l'Homme.",
    icon='A small canvas tent pitched among palm-thatched houses on a beach, a folding table and a notebook in front '
         'of it. Canvas white, palm green and sand.')
TECHS[REP] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:6;FLAVOR_GROWTH:2', eff='',
    qsrc='Native American Graves Protection and Repatriation Act, Pub. L. 101-601 of 16 November 1990, section 7(a)(1) '
         '(25 U.S.C. 3005(a)(1)); statute text verified by the reviewer at law.cornell.edu/uscode/text/25/3005, read '
         '2026-12-05 - an epigraph from the statute. Replaces the author\'s "dignity and respect" line, known only '
         'second-hand through an NPS web page',
    pedia="Many of the objects and human remains in the great museums of Europe and North America were taken in war, "
          "under colonial rule or from graves, without the consent of the peoples they belonged to. In the late "
          "twentieth century those peoples asked for them back, and some states made it law. In Canada, masks and "
          "regalia surrendered after a Kwakwaka'wakw potlatch at Village Island in 1921, when the ceremony was "
          "banned, were returned by the national museum to new cultural centres at Cape Mudge and Alert Bay, and "
          "by the Royal Ontario Museum in 1988. In the United States the Native American Graves Protection and "
          "Repatriation Act of 1990 set out how museums and federal agencies return human remains, funerary and "
          "sacred objects and objects of cultural patrimony to lineal descendants, tribes and Native Hawaiian "
          "organisations. A French report of 2018 on the restitution of African heritage carried the debate to "
          "Europe, and in 2022 the Horniman Museum in London transferred 72 Nigerian objects to Nigerian ownership. "
          "Museums increasingly decide together with the communities concerned what is kept, shown or returned.",
    quote='"...shall expeditiously return such remains and associated funerary objects." - Native American Graves '
          'Protection and Repatriation Act, United States, 1990',
    strat="Cultural Repatriation brings the Museum of World Cultures and the Community Heritage Centre.",
    icon='A carved wooden mask with painted eyes being lifted from a museum crate by two pairs of hands. Red, black '
         'and natural cedar.')
TECHS[CCS] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:2', eff='',
    qsrc='Edward Burnett Tylor, Primitive Culture (London: John Murray, 1871), vol. I, chapter I; verified verbatim by '
         'the reviewer in Project Gutenberg eBook 70458 (read 2026-12-05). Replaces the author\'s Benedict 1934 '
         'line, known only from Wikiquote (no free primary printing reachable)',
    pedia="A single ethnography describes one people; a science of culture needs to compare many. In 1935, at the "
          "Institute of Human Relations of Yale University, George Peter Murdock and a small group of researchers "
          "began to design a system that would find information on a broad range of societies quickly. They called "
          "it the Cross-Cultural Survey. They first wrote an Outline of Cultural Materials, a classification of "
          "subjects, and an Outline of World Cultures, and then indexed the books and reports of ethnographers by "
          "subject, page by page. In 1949 the work became the Human Relations Area Files, a consortium "
          "incorporated in Connecticut by Harvard, Yale and the universities of Oklahoma, Pennsylvania and "
          "Washington, joined within the year by Chicago, North Carolina and Southern California. Until 1958 the "
          "files were copied onto paper slips of 5 by 8 inches and filed by culture and subject; microfiche "
          "followed, then in 1993 a full-text collection on CD-ROM, and later an online edition. A researcher could "
          "now ask in how many of the world's societies a custom was found, and test why.",
    quote='"The condition of culture among the various societies of mankind... is a subject apt for the study of laws '
          'of human thought and action." - Edward B. Tylor, Primitive Culture, 1871',
    strat="Cross-Cultural Survey brings the Area Files Centre, the Ethnographic Film Unit and the Institute of "
          "Ethnology, the crowning institution of the Field Note.",
    icon='A wooden drawer of index slips with coloured tabs, a world map pinned to the wall behind it. Golden wood, '
         'white slips and map blue.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


EMUS, ESOC, OUTF, FST, PHON, DEPT, AREA, FILM, MWC, CHC = (
    'BUILDING_HZ_ETHNOGRAPHIC_MUSEUM', 'BUILDING_HZ_ETHNOLOGICAL_SOCIETY', 'BUILDING_HZ_EXPEDITION_OUTFITTER',
    'BUILDING_HZ_FIELD_STATION', 'BUILDING_HZ_PHONOGRAM_ARCHIVE', 'BUILDING_HZ_DEPARTMENT_OF_ANTHROPOLOGY',
    'BUILDING_HZ_AREA_FILES_CENTRE', 'BUILDING_HZ_ETHNOGRAPHIC_FILM_UNIT', 'BUILDING_HZ_MUSEUM_OF_WORLD_CULTURES',
    'BUILDING_HZ_COMMUNITY_HERITAGE_CENTRE')
MUSEUM, UNIV = 'BUILDING_MUSEUM', 'BUILDING_UNIVERSITY'     # live, never obsolete, never replaced (checked)
# chain inside the thread: Ethnographic Museum -> Museum of World Cultures
CHAIN_MUS = [EMUS, MWC]

# ------------------------------------------------------------------ Ethnography (Industrial, cost_col 68)
B(key='HZ_ETHNOGRAPHIC_MUSEUM', kind='REG', name='Ethnographic Museum', tech=ETH, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist([MUSEUM])), ('ReplacementBuildings', blist([MWC]))],
  eff=[('CommerceChanges', commerce(0, 2, 3))],
  props=[('TOURISM', 3), ('EDUCATION', 2)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+2 research, +3 culture, tourism 3, education 2; needs a Museum; replaced by the Museum of World Cultures',
  pedia="An ethnographic museum set out the tools, clothes, boats, instruments and sacred things of the world's "
        "peoples in glass cases. Many great cities founded one in the nineteenth century. In Berlin the founder of "
        "the royal ethnological museum, Adolf Bastian, built it up through a network of traders, collectors, "
        "colonial officers and civil servants; its Africa collection held about 7,000 objects at the time of the "
        "Berlin Conference of 1884 to 1885 and grew by some 50,000 during the colonial era. Such museums showed "
        "their visitors that other peoples had arts, sciences and histories of their own, and their stores became "
        "the archives of anthropology. They also kept, often without saying so, the record of how each thing had "
        "been acquired, and their curators now study that record with the peoples concerned.",
  strategy="Cases of the world's peoples add research, culture and visitors to a city with a Museum. It gives way "
           "to the Museum of World Cultures.",
  icon='A tall glass display case holding a feathered headdress, a carved paddle and a woven basket. Dark wood '
       'frame, glass reflections and warm colours.')

B(key='HZ_ETHNOLOGICAL_SOCIETY', kind='REG', name='Ethnological Society', tech=ETH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 3))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+3 research, Great Scientist points, education 3',
  pedia="The learned societies of the nineteenth century gave the study of peoples its meetings, its papers and its "
        "questions. The Societe ethnologique de Paris was founded in 1839 by William Frederic Edwards, the "
        "Ethnological Society of New York in 1842, and the Ethnological Society of London in 1843 as an offshoot "
        "of the Aborigines' Protection Society, a campaigning body founded by Quakers. Thomas Hodgkin of that "
        "society had led the committee that drew up an ethnological questionnaire for the British Association in "
        "1841. In 1871 the London society merged with its breakaway rival, the Anthropological Society of London, "
        "in what is now the Royal Anthropological Institute. Notes and Queries on Anthropology, a manual of "
        "questions for travellers and non-specialists, first appeared in 1874 and ran to six editions until 1951.",
  strategy="Papers, questionnaires and meetings add research and Great Scientists. Two Ethnological Societies are "
           "needed for the Institute of Ethnology.",
  icon='A wood-panelled lecture room seen from the back: rows of chairs facing a lectern and a large painted map. '
       'Dark wood, green baize and gold.')

B(key='HZ_EXPEDITION_OUTFITTER', kind='REG', name='Expedition Outfitter', tech=ETH, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(2)),
       ('UnitCombatFreeExperiences', ucxp([('UNITCOMBAT_EXPLORER', 3)])),
       ('UnitCombatProdModifiers', ucprod([('UNITCOMBAT_EXPLORER', 25)]))],
  props=[], flav=[('GOLD', 2), ('SCIENCE', 1)],
  summary='+2 gold; explorer units built 25 percent faster and with 3 experience',
  pedia="Fieldwork began with packing. An expedition of the late nineteenth century carried notebooks and a copy of "
        "Notes and Queries on Anthropology, first published in 1874 to tell travellers what to observe and record, "
        "together with instruments, cameras, later phonographs and boxes of blank wax cylinders, medicines, tents "
        "and trade goods. An outfitter supplied and packed it in crates for ships, carts and porters. However well "
        "supplied, a researcher depended on the people he came to: Franz Boas, on Baffin Island in 1883, lived and "
        "worked closely with the Inuit. Malinowski later advised keeping the stores in a base "
        "some way off and living in the village itself, a refuge in sickness but not a home. Good outfitting bought "
        "time in the field, and time was what fieldwork needed most.",
  strategy="Crates of stores and instruments make explorers quicker to equip and better trained, and add a little "
           "gold from the trade.",
  icon='A stack of wooden crates and a brass-cornered trunk with a coiled rope and a folded tent on top. Pine yellow, '
       'brass and canvas.')

B(key='HZ_PITT_RIVERS_MUSEUM', kind='WW', name='Pitt Rivers Museum', tech=ETH, adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 9), ('PrereqOrBuildings', blist(CHAIN_MUS))],
  eff=[('CommerceChanges', commerce(0, 5, 6)), ('CommerceModifiers', commerce(0, 10))] + culture_doubling()
      + [('GlobalBuildingExtraCommerces', gbec([(EMUS, (0, 1, 1)), (MWC, (0, 1, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 4)],
  flav=[('CULTURE', 5), ('SCIENCE', 5)], nuke=True,
  summary='+5 research, +6 culture (doubles), +10 percent research, every Ethnographic Museum and Museum of World '
          'Cultures +1 research +1 culture, Great Scientist points, education 8, tourism 4; needs pop 9 and an '
          'Ethnographic Museum (or a Museum of World Cultures)',
  pedia="In 1884 the soldier and collector Augustus Pitt Rivers gave his collection of about 22,000 objects to the "
        "University of Oxford, on condition that a permanent lecturer in anthropology be appointed. A new building "
        "was added behind the University Museum of Natural History, and Henry Balfour became the first curator. "
        "Pitt Rivers had the collection arranged by type, according to how objects were used rather than where or "
        "when they were made, to show what he believed was a progress of design from simple to complex; that "
        "theory is no longer held, but his deed of gift kept the crowded typological displays. The collection has "
        "grown to more than 600,000 items, nearly all given by colonial officials, travellers, scholars and "
        "missionaries. In 2020 the museum removed human remains, among them shrunken heads, from display, and it "
        "works with the communities of origin on the records and on repatriation.",
  strategy="The crowded cases of Oxford bring research, lasting culture, Great Scientists and visitors, and every "
           "ethnographic museum you own gains. It needs an Ethnographic Museum or a Museum of World Cultures in the "
           "city.",
  icon='A tall Victorian glass-roofed hall crowded with display cases, a carved totem pole rising in the middle. '
       'Dark wood, cast iron grey and pale daylight.',
  splash='Inside a lofty Victorian museum court: a glass roof on iron columns, galleries of dark wooden cases packed '
         'with masks, boats, weapons and baskets arranged by kind, a very tall carved wooden pole standing in the '
         'centre, a few visitors with lanterns of light from the roof. Dark wood, iron grey, cream and soft gold.')

# ------------------------------------------------------------------ Participant Observation (Atomic, cost_col 76)
B(key='HZ_FIELD_STATION', kind='REG', name='Field Station', tech=PO, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 3, 2))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+3 research, +2 culture, education 3',
  pedia="A field station is a base where researchers live for months or years beside the people they study. "
        "Malinowski described the conditions in 1922: the ethnographer should cut himself off from the company of "
        "other Europeans and live in as close contact with the people as possible, which could really only be done "
        "by camping in their villages, keeping the stores at a base some way off. Later stations were houses, "
        "rented or built with the agreement of the community, with a room for notes and recordings, a store for "
        "film and medicines, and often a local assistant who was also a teacher and an interpreter. The best "
        "stations were used by one researcher after another, so that a community and its scholars came to know "
        "each other over generations.",
  strategy="Living beside the people one studies adds research, culture and education.",
  icon='A small house on stilts with a palm-leaf roof and a veranda where a folding desk and a lamp stand. Palm '
       'brown, green and lamp gold.')

B(key='HZ_PHONOGRAM_ARCHIVE', kind='REG', name='Phonogram Archive', tech=PO, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 3))],
  props=[('EDUCATION', 2), ('TOURISM', 1)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+2 research, +3 culture, education 2, tourism 1',
  pedia="The phonograph let a researcher take home a song exactly as it was sung. From the 1890s expeditions carried "
        "recorders and blank wax cylinders, and archives were founded to keep, copy and study what came back. The "
        "Berlin Phonogramm-Archiv holds cylinder recordings made between 1893 and 1954, more than 16,000 original "
        "wax cylinders of music and speech from all over the world, and in 1999 they were inscribed in the UNESCO "
        "Memory of the World register. After the Second World War tape replaced the cylinder, and sound archives grew beside the cylinders: in Berlin the Phonogramm-Archiv and the later Sound Archive together hold more "
        "than 150,000 recordings, spanning more than a century, among the largest archives of their kind.",
  strategy="Songs and speech on wax cylinders add culture, research and a few visitors.",
  icon='A brass phonograph with a big flared horn beside a row of brown wax cylinders in cardboard tubes. Brass '
       'gold, wax brown and black.')

B(key='HZ_DEPARTMENT_OF_ANTHROPOLOGY', kind='REG', name='Department of Anthropology', tech=PO, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist([UNIV]))],
  eff=[('CommerceChanges', commerce(0, 3)), ('CommerceModifiers', commerce(0, 5))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5)],
  summary='+3 research, +5 percent research, education 5; needs a University',
  pedia="Anthropology became a university subject at the turn of the twentieth century. Franz Boas, who had lived "
        "among the Inuit of Baffin Island in 1883 and emigrated to the United States in 1887, became professor of "
        "anthropology at Columbia University in 1899 and stayed there for the rest of his career. He taught that "
        "cultures cannot be ranked as higher or lower, that every people sees the world through its own culture, "
        "and that race does not explain behaviour, and many of his students went on to found anthropology departments of their own. At Oxford the gift of "
        "the Pitt Rivers collection in 1884 came with the condition of a permanent lecturer, and Edward Burnett "
        "Tylor became Reader in Anthropology in 1885; at the London School of Economics Malinowski drew large "
        "numbers of students. A department brings together teaching, collections and fieldwork.",
  strategy="The taught discipline adds research and education to a city with a University. Two Departments of "
           "Anthropology are needed for the Institute of Ethnology.",
  icon='A university lecture hall with a blackboard covered in a kinship diagram of circles and triangles. Black '
       'slate, white chalk and dark wood.')

B(key='HZ_MUSEE_DE_LHOMME', kind='WW', name="Musee de l'Homme", tech=PO, adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([DEPT]))],
  eff=[('CommerceChanges', commerce(0, 8, 6, 4)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(FST, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 8), ('TOURISM', 3)],
  flav=[('SCIENCE', 6), ('CULTURE', 4)], nuke=True,
  summary='+8 research, +6 culture, +4 espionage, +10 percent research, every Field Station +2 research, Great '
          'Scientist points, education 8, tourism 3; needs pop 10 and a Department of Anthropology',
  pedia="In 1928 the physician and anthropologist Paul Rivet became director of the old ethnographic museum of the "
        "Trocadero in Paris. When the Trocadero palace was demolished in 1935 and replaced by the Palais de "
        "Chaillot for the World's Fair of 1937, Rivet opened the Musee de l'Homme in its Passy wing: a museum and a "
        "research laboratory together, where biology, society and culture were studied side by side, in keeping "
        "with his view that humanity is one and indivisible, in space and in time. In 1940, as German tanks "
        "entered Paris, he had Kipling's poem If pinned to the museum door, and members of its staff, Rivet among "
        "them, formed one of the first resistance groups. Most of its ethnographic collections went to the new "
        "Musee du quai Branly, opened in 2006. The museum reopened in 2015 after renovation, and in 2025 France "
        "committed to returning three Sakalava skulls from it to Madagascar.",
  strategy="Rivet's museum-laboratory brings research, culture, Great Scientists and a network that resists "
           "occupation, and every Field Station you own gains. It needs a Department of Anthropology in the city.",
  icon='A long curved pale stone palace wing with tall pillars and gilded inscriptions, facing a terrace of '
       'fountains. Pale stone, bronze gold and blue.',
  splash='Paris in 1937 from the Trocadero gardens: the long curved pale stone wings of the Palais de Chaillot with '
         'tall square pillars, fountains in front, the Eiffel Tower across the river, and visitors in 1930s dress '
         'climbing the steps to the museum. Pale stone, fountain blue, bronze gold and summer green.')

# ------------------------------------------------------------------ Cross-Cultural Survey (Atomic, cost_col 85)
B(key='HZ_AREA_FILES_CENTRE', kind='REG', name='Area Files Centre', tech=CCS, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 4, 0, 2)), ('CommerceModifiers', commerce(0, 10))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('ESPIONAGE', 1)],
  summary='+4 research, +2 espionage, +10 percent research, education 4',
  pedia="An area files centre holds a copy of the Human Relations Area Files or a collection like them: the "
        "ethnographies of hundreds of societies, cut up by subject and filed so that a researcher can read "
        "everything written about, say, old age or marriage in sixty societies in an afternoon. Until 1958 the "
        "files came as paper slips of 5 by 8 inches, each marked with its culture and its subject code from the "
        "Outline of Cultural Materials; from 1958 they came on microfiche in yearly instalments, and from 1993 as "
        "searchable text. The method made comparison quick, and it also made its limits plain: a file is only as "
        "good as the books it copies, and every society is described by whoever happened to write about it. "
        "An online edition followed in 1997.",
  strategy="Every culture coded and compared adds research, a research bonus and some knowledge of foreign ways.",
  icon='Rows of tall grey steel cabinets with small labelled drawers, one drawer open showing coloured slips. Steel '
       'grey, white and red tabs.')

B(key='HZ_ETHNOGRAPHIC_FILM_UNIT', kind='REG', name='Ethnographic Film Unit', tech=CCS, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 4))],
  props=[('EDUCATION', 3), ('TOURISM', 2)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+2 research, +4 culture, education 3, tourism 2',
  pedia="Anthropologists filmed almost as soon as there was film. Felix-Louis Regnault published his studies of "
        "filmed movement in 1895, Alfred Cort Haddon took a cine camera on the Cambridge expedition to the Torres "
        "Strait in 1898, and on Haddon's advice Walter Baldwin Spencer recorded about 7,000 feet of film in "
        "Aboriginal Australia. Robert Flaherty's Nanook of the North (1922), filmed in northern Quebec, showed Inuit life to the "
        "cinemas of the world, though several of its scenes were staged. In the 1930s Gregory Bateson "
        "and Margaret Mead filmed ritual in Bali and New Guinea, and in France in the 1950s Jean Rouch let the "
        "camera take part in events instead of hiding from them. A film unit kept cameras, sound recorders and an "
        "editing room, and its archive kept daily life that no notebook could hold.",
  strategy="Daily life filmed and kept adds culture, education and some research.",
  icon='A wooden tripod with an old hand-cranked film camera, a film reel leaning against one leg. Brown wood, black '
       'and silver.')

# capstone: Institute of Ethnology - needs 2 Ethnological Societies and 2 Departments of Anthropology (never
# replaced, never obsolete); no wonder among its prerequisites (investment = own iCost)
B(key='HZ_CAPSTONE_FIELD_NOTE', kind='NW', name='Institute of Ethnology', tech=CCS, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(ESOC, 2), (DEPT, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3370 + 2 x 800 + 2 x 1130 = 7230,
  # bar 1.5 x 5.24 x 7.230 = 56.8; per-copy rewards raised (research x2, culture x4), flat research 4 -> 6
  eff=[('CommerceChanges', commerce(0, 6, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(ESOC, (0, 2)), (DEPT, (0, 2)), (AREA, (0, 2)), (FILM, (0, 0, 4))]))],
  gp=None, props=[('EDUCATION', 6)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='capstone: every Ethnological Society, Department of Anthropology and Area Files Centre +2 research, every '
          'Ethnographic Film Unit +4 culture; +6 research, +2 culture, education 6; needs 2 Ethnological Societies '
          'and 2 Departments of Anthropology (not scaled by map size)',
  pedia="Two institutions gave the science of peoples a research house of its own. In 1879 an act of Congress "
        "set up the Bureau of Ethnology, later the Bureau of American Ethnology, to move records on the Indians "
        "of North America from the Department of the Interior to the Smithsonian Institution; its first "
        "director, John Wesley Powell, set out to organize anthropological research in America, with fieldwork, "
        "language studies and a long series of annual reports. Frank Hamilton Cushing, James Mooney and Matilda "
        "Coxe Stevenson were on its staff, and Franz Boas was among its collaborators; in 1965 it merged into the "
        "Smithsonian's anthropology department, and since 1968 its records have been kept in the National "
        "Anthropological Archives. In Paris, Lucien Levy-Bruhl, Marcel Mauss and Paul Rivet founded the "
        "Institut d'ethnologie in the mid-1920s, a university institute for the science of peoples.",
  strategy="The research house of the science of peoples strengthens every society, department, area files centre "
           "and film unit you own. It needs two Ethnological Societies and two Departments of Anthropology in your "
           "empire.",
  icon='A heavy leather-bound register lying open on a lectern, a small carved figure and a microphone beside it. '
       'Leather brown, cream and brass.',
  splash='A reading room of a research institute around 1930: long tables with green lamps, scholars and students '
         'bent over notebooks and photographs, tall shelves of journals and boxes of field notes, a world map and '
         'a few carved objects in a glass case at the end. Dark wood, green lamp light, cream paper and gold.')

# ------------------------------------------------------------------ Cultural Repatriation (Atomic, cost_col 85)
B(key='HZ_MUSEUM_OF_WORLD_CULTURES', kind='REG', name='Museum of World Cultures', tech=REP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([EMUS]))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 2, 4)), ('CommerceModifiers', commerce(0, 0, 15))],
  props=[('TOURISM', 4), ('EDUCATION', 3)], flav=[('CULTURE', 6)],
  summary='+1 happy, +2 research, +4 culture, +15 percent culture, tourism 4, education 3; upgrades from the '
          'Ethnographic Museum',
  pedia="A museum of world cultures is the ethnographic museum remade. Its collections are often the same, but they "
        "are shown with the consent and the voices of the peoples they came from: labels written with community "
        "experts, objects that may be borrowed back for ceremonies, rooms where some things are seen only by those "
        "entitled to see them, and an open account of how each piece was acquired. Human remains are taken off "
        "display, as the Pitt Rivers Museum did in 2020, and returned where they are asked for, as the law of the "
        "United States has required of museums and federal agencies since 1990. Many such museums have taken new "
        "names to mark the change, and they now lend, borrow and research together with museums in the countries "
        "of origin.",
  strategy="Collections shown with their owners' consent make a city happier and add much culture and many "
           "visitors. It is built on an Ethnographic Museum.",
  icon='A bright modern museum gallery with a single carved figure on a plinth and people of many ages looking at '
       'it. White walls, warm wood and earth red.')

B(key='HZ_COMMUNITY_HERITAGE_CENTRE', kind='REG', name='Community Heritage Centre', tech=REP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 3))],
  props=[('CRIME', -3), ('EDUCATION', 2)], flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+2 happy, +3 culture, crime -3, education 2',
  pedia="A community heritage centre keeps a people's own things at home, under its own care. The U'mista Cultural "
        "Centre at Alert Bay in British Columbia is one of the best known. In 1921 the Canadian authorities arrested "
        "forty-five Kwakwaka'wakw people for a potlatch, a ceremony then forbidden by law, and the masks and "
        "regalia given up were shipped to museums in Ottawa and Toronto or sold. The ban was dropped from the "
        "Indian Act in 1951, and the people fought for decades for the return of their regalia. The U'mista "
        "Cultural Society was incorporated in 1974, the national museum agreed to return its part of the "
        "collection, the centre opened in November 1980, and the Royal Ontario Museum returned its share in 1988. "
        "Most of the regalia has come home, shown at U'mista and at the Nuyumbalees Museum at Cape Mudge.",
  strategy="Returned things kept at home make a city happier, add culture and steady its streets.",
  icon='A long cedar plank house front painted with a bold black and red formline design, a carved pole beside the '
       'door. Cedar brown, black and red.')

if __name__ == '__main__':
    X.main(sys.modules[__name__])
