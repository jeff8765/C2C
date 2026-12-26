# -*- coding: ascii -*-
"""Generator for Horizons batch CT (round 8 "Crescendo"): the thread "the Tale" - literature and the written story.

    python gen_ct.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CT_CIV4BuildingInfos.xml          ordinary buildings, World Wonders, National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CT_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CT.tsv, art_CT.tsv, rehome_CT.tsv, gp_names_CT.tsv, hints_CT.json
Edit here and re-run; never hand-edit the generated files. notes_CT.md is written by hand.
Model: round 7's batch TK (gen_tk.py).
"""
import io, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CT))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# ---- switches
USE_TRADITION = True     # capstone carries PROMOTION_HZ_TRADITION_TALE (batch NT); off if NT is not installed

# ---- map categories
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # ROUND3_GUIDE: "orbital building"
LUNAR = ['MAPCATEGORY_LUNAR']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CT' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CT = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 (all map categories)."""
    return COST_BASE[int(PLAN_CT[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def pop_once(n):
    """reviewer 2026-11-15: one-time population gate (round-7 review finding 9) for a wonder whose happiness reaches
    other cities; iPrereqPopulation is continuous (CvCity::checkBuildings switches the building off)"""
    return ('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])]))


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


ENVOY = 'SPECIALIST_HZ_ENVOY'
EP, HI, TM, NO, FS, SF, DT = ('TECH_HZ_EPIC_POETRY', 'TECH_HZ_HISTORIOGRAPHY', 'TECH_HZ_TRANSLATION_MOVEMENT',
                              'TECH_HZ_THE_NOVEL', 'TECH_HZ_FOLKLORE_STUDIES', 'TECH_HZ_SCIENCE_FICTION',
                              'TECH_HZ_DEEP_TIME_ARCHIVES')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[EP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_RELIGION:2;FLAVOR_MILITARY:2', 'bGoodyTech:1',
    'Homer, Iliad I.1, trans. Samuel Butler, The Iliad of Homer (1898) (Project Gutenberg ebook 2199)',
    "An epic is a long poem about heroes and gods, made to be recited aloud, which writing turned into a fixed text "
    "that could be copied, studied and imitated. The oldest are the Sumerian poems about Bilgamesh, king of Uruk, some "
    "of which may go back to the Third Dynasty of Ur around 2100 BC; Babylonian poets wove them into the Epic of "
    "Gilgamesh, and the best copies of its standard version were found in the library of the Assyrian king "
    "Ashurbanipal at Nineveh. In Greece the Iliad and the Odyssey, attributed to Homer and composed perhaps in the "
    "eighth or seventh century BC, were performed by professional reciters at festivals and became the schoolbooks of "
    "the Greek world. In India the Mahabharata grew over centuries to more than 100,000 couplets, and the Ramayana, "
    "ascribed to the poet Valmiki, became a story retold across South and Southeast Asia. The epic grew up with "
    "Monarchy: its heroes were kings and princes, and kings paid for its copies. It set the standard every later poet "
    "had to answer - Virgil's Aeneid answers Homer - and it stands at the beginning of Literature.",
    '"Sing, O goddess, the anger of Achilles son of Peleus, that brought countless ills upon the Achaeans." - Homer',
    "Epic Poetry brings the Rhapsodes' Hall, where the great poems are performed for the city, and opens the way to "
    "Literature.",
    'A cracked clay tablet covered in neat rows of cuneiform wedges, one corner broken away. Clay ochre and dark brown, '
    'with a warm gold rim light.')
TECHS[HI] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3;FLAVOR_MILITARY:2', '',
    'Thucydides, History of the Peloponnesian War I.22, trans. Richard Crawley (1874) (Project Gutenberg ebook 7142)',
    "History as a written inquiry, a new branch of Literature, began when writers set out to find and test the causes "
    "of events instead of only listing kings and years. Herodotus of Halicarnassus, writing about 430 BC, called his "
    "account of the wars between the Greeks and Persia an inquiry, historie, and filled it with the Geography and the "
    "customs of the peoples he had visited. Thucydides of Athens, a general in the war he described, weighed his "
    "witnesses and wrote his history of the Peloponnesian War, as he said, as a possession for all time. In China Sima "
    "Qian, Grand Historian of the Han court, completed his Records of the Grand Historian before about 86 BC: some "
    "2,500 years of history in 130 chapters of annals, tables, treatises and lives, the model for the official "
    "histories of later dynasties. Polybius, Livy and Tacitus carried the craft on in the Roman world. "
    "Statesmen read history as a school of power: Machiavelli built his "
    "Discourses on the first ten books of Livy, and Thomas Hobbes translated Thucydides in 1629 before he wrote on the "
    "state, so that the study of history fed Political Philosophy.",
    '"In fine, I have written my work, not as an essay which is to win the applause of the moment, but as a possession '
    'for all time." - Thucydides',
    "Historiography opens the Annals Office, which keeps a city's memory, and the Office of the Grand Historian; it "
    "leads to Political Philosophy.",
    'An unrolled papyrus scroll with columns of dark script, a reed pen lying across it. Cream papyrus, sepia and black.')
TECHS[TM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_CULTURE:3;FLAVOR_GOLD:2', 'iGlobalForeignTradeModifier:5',
    'al-Kindi, On First Philosophy (9th century), trans. Alfred L. Ivry, Al-Kindi\'s Metaphysics (SUNY Press, 1974/1978), '
    'p. 58 (as given by Wikiquote, Al-Kindi)',
    "Between the eighth and the tenth centuries the Abbasid caliphs, their ministers and wealthy patrons in Baghdad paid "
    "scholars to put the learning of other peoples into Arabic: Greek philosophy, medicine, mathematics and astronomy, "
    "Persian lore and Indian arithmetic. Many translators were Syriac-speaking Christians. The most productive, Hunayn "
    "ibn Ishaq (809-873), travelled in search of Greek manuscripts, compared copies to find the true text and is said "
    "to have translated 129 works of the physician Galen. Paper, made in Baghdad from the 790s, made the copying cheap. After "
    "Castile took Toledo in 1085, its libraries and its Arabic-speaking Christians and Jews made the city the centre of "
    "a second movement that turned the Arabic works into Latin: Gerard of Cremona translated some eighty-seven books "
    "there, Ptolemy's Almagest among them, and Robert of Chester put al-Khwarizmi's algebra into Latin in 1145. "
    "Scholars trained in the new schools of Education read the results, and with the translations came the astronomy "
    "of the Islamic world and its instruments, among them the Astrolabe.",
    '"We ought not to be ashamed of appreciating the truth and of acquiring it wherever it comes from, even if it '
    'comes from races distant and nations different from us." - al-Kindi',
    "Translation Movement makes trade with foreign partners a little more profitable, brings the House of Interpreters "
    "and the Toledo School of Translators, and leads to the Astrolabe.",
    'An open book with flowing Arabic script on the left page and Latin letters on the right, a thin gold line crossing '
    'the spine between them. Parchment cream, deep blue and gold.')
TECHS[NO] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:7;FLAVOR_GOLD:2;FLAVOR_GROWTH:2', '',
    'Jane Austen, Northanger Abbey (1817), chapter 5 (Project Gutenberg ebook 121)',
    "A novel is a long story in prose about invented people, written to be read alone rather than recited. Long prose "
    "fictions had been written before - the Tale of Genji at the Japanese court in the early eleventh century - but the "
    "novel as a form for a large reading public grew with printing. In China the great vernacular novels were printed "
    "for city readers: the earliest surviving edition of Journey to the West was published in Nanjing in 1592. In Spain "
    "Miguel de Cervantes published Don Quixote in Madrid in 1605, the story of a reader driven mad by romances of "
    "chivalry. In England Daniel Defoe's Robinson Crusoe (1719) and Samuel Richardson's Pamela (1740) found readers "
    "among merchants, servants and women, at a time when the Reformation had taught believers to read for themselves. "
    "Novels let readers enter other lives, and some changed opinion: Harriet Beecher Stowe's Uncle Tom's Cabin (1852) "
    "sold 300,000 copies in the United States in its first year and fed the cause of the abolitionists, a force behind "
    "Emancipation.",
    '"...only some work in which the greatest powers of the mind are displayed, in which the most thorough knowledge of '
    'human nature... are conveyed to the world in the best-chosen language." - Jane Austen',
    "The Novel brings the Circulating Library and the Gazette Office, the Don Quixote wonder and the Acad&#233;mie "
    "fran&#231;aise, the crown of the Tale; it leads to Emancipation.",
    'A thick leather-bound book lying half open, a crimson ribbon bookmark hanging from its pages. Brown leather, cream '
    'paper and crimson.')
TECHS[FS] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_SCIENCE:2;FLAVOR_GROWTH:1', '',
    'William John Thoms (as "Ambrose Merton"), letter to The Athenaeum, 22 August 1846, as quoted by Stephen Winick, '
    'Library of Congress Folklife Today blog, 22 August 2014 (the original dash before "the Lore" is left out)',
    "In the second half of the eighteenth century scholars began to collect what ordinary people sang and told. Thomas "
    "Percy published old English and Scottish ballads in his Reliques of Ancient English Poetry in 1765, and Johann "
    "Gottfried Herder, who held that a people's spirit lived in its language and songs, gathered his Volkslieder in "
    "1778 and 1779. The brothers Jacob and Wilhelm Grimm asked friends and acquaintances in Kassel to tell them tales and "
    "published their Children's and Household Tales in 1812 and 1815. In Finland the district doctor Elias Lonnrot "
    "travelled through Finland and Russian Karelia gathering the songs of village singers and shaped them into the "
    "Kalevala of 1835, which became the national epic of a people that was not yet an independent state. In 1846 "
    "William Thoms proposed the English word folk-lore. Built on the collecting habits of Encyclopedism and the passions "
    "of Nationalism, the study of the people's speech and stories turned writers toward ordinary life as it was really "
    "lived, and so led on to Realism.",
    '"...it is more a Lore than a Literature, and would be most aptly described by a good Saxon compound, Folk-Lore, '
    'the Lore of the People." - William Thoms',
    "Folklore Studies brings the Folk Tale Archive and the Finnish Literature Society, which keep the stories of the "
    "people; it leads to Realism.",
    'A field collector\'s notebook lying open on a page of handwritten verses, a small sprig of birch leaves resting on '
    'it. Cream paper, ink black and fresh green.')
TECHS[SF] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_CULTURE:4;FLAVOR_PRODUCTION:1', '',
    'Hugo Gernsback, editorial in Amazing Stories vol. 1 no. 1 (April 1926), as quoted in The Encyclopedia of Science '
    'Fiction, entry "Definitions of SF" (sf-encyclopedia.com)',
    "Science fiction tells stories about what science and machines might make possible. Its usual starting point is "
    "Mary Shelley's Frankenstein, begun beside Lake Geneva in the cold, wet summer of 1816 and published in 1818, in "
    "which a student of natural philosophy makes a living man. Jules Verne made the genre popular with his "
    "extraordinary voyages, among them From the Earth to the Moon (1865), and H. G. Wells added the time machine and the "
    "invasion from Mars. Cheap magazines, the children of Journalism, carried such stories to millions, and in 1926 Hugo "
    "Gernsback launched Amazing Stories in New York, the first magazine given entirely to them. Stories of thinking "
    "machines followed the calculating engines of Mechanical Computation: Karel Capek's play R.U.R. (1920) gave the "
    "world the word robot. The genre had a real effect on engineering. Konstantin Tsiolkovsky was inspired by the "
    "fiction of Verne, Hermann Oberth read From the Earth to the Moon at the age of eleven, and Robert Goddard turned to "
    "spaceflight after reading The War of the Worlds at sixteen, so that the first serious work on Rocketry was done by "
    "readers.",
    '"By \'scientifiction\' I mean the Jules Verne, H. G. Wells and Edgar Allan Poe type of story - a charming romance '
    'intermingled with scientific fact and prophetic vision." - Hugo Gernsback',
    "Science Fiction brings the Pulp Magazine Press and the Villa Diodati, where the genre was born, and opens the road "
    "to Rocketry.",
    'A slim silver rocket rising out of the pages of an open magazine with a bright yellow cover. Silver, sunny yellow '
    'and deep blue.')
TECHS[DT] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_SCIENCE:5', '',
    'Carl Sagan, Cosmos (1980), chapter 11 "The Persistence of Memory", p. 282 (as given by Wikiquote, Carl Sagan)',
    "Most records last only as long as the people who look after them; a deep-time archive is made to be read by "
    "strangers thousands of years from now, with no one in between to copy it. Around the year 2000 this became a craft "
    "of its own. The Long Now Foundation's Rosetta Disk, a nickel disk three inches across, carries some 13,000 "
    "microscopic pages on about 1,500 languages and is meant to last two thousand years. In 2012 the Memory of Mankind "
    "project began to store texts and pictures fired onto ceramic tablets in the salt mine of Hallstatt in Austria, and "
    "in 2017 the Arctic World Archive opened in a steel vault deep in an old coal mine on Svalbard, keeping documents on "
    "silver-halide film. Laboratories wrote data into fused quartz glass with lasers, demonstrated at Southampton in "
    "2013, and into synthetic DNA with the same tools of gene synthesis that serve Designer Microbiology: a Harvard team "
    "stored a whole book in DNA in 2012. The habit of planning for readers ten thousand years away belongs to the Cosmic "
    "Perspective.",
    '"Books permit us to voyage through time, to tap the wisdom of our ancestors." - Carl Sagan',
    "Deep-Time Archives brings memory vaults for Earth, the orbital habitats and the Moon, and the Hall of the Ages of "
    "the Chronicle; it leads to the Cosmic Perspective.",
    'A thin round disc of clear quartz glass seen at a slight angle, faintly glowing rings of microscopic writing inside '
    'it. Pale quartz white and cyan glow on a dark navy ground.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Epic Poetry (Ancient, cost column 31)
B(key='HZ_RHAPSODES_HALL', kind='REG', name="Rhapsodes' Hall", tech=EP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))],
  props=[('EDUCATION', 2)], flav=[('CULTURE', 4), ('GROWTH', 1)],
  summary='+1 happiness, +2 culture, +2 education',
  pedia="A rhapsode, in Greek rhapsoidos, was a professional performer of epic poetry. The poet Pindar, in the fifth "
        "century BC, already explained the name in two ways, as a singer of stitched verse and as a singer with a "
        "staff, and rhapsodes were shown holding a staff as they recited Homer from memory. They travelled from city to "
        "city and competed for prizes at the great festivals; at the Panathenaea of Athens prizes were given for the "
        "recitation of Homer. Plato's dialogue Ion shows a famous rhapsode who has just won first prize at the festival "
        "of Asclepius at Epidaurus. He admits that he watches the faces of his audience closely, for if he makes them "
        "cry he will laugh when the time of payment comes. Through such performers the epic stayed alive as a show long "
        "after it had been written down, and every Greek knew its lines.",
  strategy="The great poems performed for the whole city make its people happier and add culture and learning. It never "
           "goes out of date.",
  icon='A Greek rhapsode in a long robe on a low stone platform, holding a tall staff and reciting with one arm '
       'raised. Terracotta, white and olive.',
  splash=None)

# ------------------------------------------------------------------ Historiography (Classical, cost column 37)
B(key='HZ_ANNALS_OFFICE', kind='REG', name='Annals Office', tech=HI, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_LIBRARY', 'BUILDING_SCHOOL_OF_SCRIBES']))],
  eff=[('CommerceChanges', commerce(0, 1, 2))],
  props=[('EDUCATION', 4)], flav=[('CULTURE', 3), ('SCIENCE', 2)],
  summary='+1 research, +2 culture, +4 education; needs a Library or a School of Scribes',
  pedia="Before history was written as a story it was kept as a list. In Rome the chief priest, the pontifex maximus, "
        "recorded the names of each year's magistrates and the notable public events, and posted a summary on a "
        "whitened board outside his official house. In the late second century BC the pontifex Publius Mucius Scaevola "
        "had the records published in eighty books, the Annales Maximi, which the early Roman historians mined for "
        "their dates. In China the Spring and Autumn Annals, the chronicle of the state of Lu from 722 to 481 BC, set "
        "down accessions, marriages, battles, eclipses and floods in entries of about ten characters each, and "
        "tradition held that Confucius himself had edited it. A city that keeps its annals knows its own past, and "
        "every later historian builds on such patient lists.",
  strategy="A city that writes down its own years gains culture, a little research and learning. It needs a Library or "
           "a School of Scribes, and the Office of the Grand Historian makes every Annals Office a source of pride.",
  icon='A wooden board painted white, covered with neat columns of names and dates in black, propped against a stone '
       'wall. White, black and warm stone.',
  splash=None)

B(key='HZ_GRAND_HISTORIAN', kind='WW', name='Office of the Grand Historian', tech=HI, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_once(5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ANNALS_OFFICE']))],
  eff=[('CommerceChanges', commerce(0, 2, 4))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_ANNALS_OFFICE', 1)]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3), ('EDUCATION', 5)], flav=[('CULTURE', 5), ('SCIENCE', 3)],
  nuke=True,
  summary='+2 research, +4 culture (doubles), +1 happy in every city with an Annals Office, Great Statesman points; '
          'needs pop 5 and an Annals Office',
  pedia="Under the Han emperors the taishi, the Grand Historian or Grand Scribe, kept the calendar, watched the heavens "
        "and guarded the records of the court. Sima Tan held the office and began a history of the world as the "
        "Chinese knew it; three years after his death in 110 BC his son Sima Qian succeeded him and took up the work. "
        "In 99 BC Sima Qian alone spoke in defence of the general Li Ling, whom Emperor Wu blamed for a defeat by the "
        "Xiongnu, and he was condemned. A death sentence could then be commuted by money or by castration; he chose "
        "castration so that he could finish the book, and lived on as a palace eunuch to complete it. His Records of "
        "the Grand Historian covered some 2,500 years in 130 chapters, and the official histories of later dynasties "
        "took it as their model.",
  strategy="The great history of the realm brings research, lasting culture and Great Statesmen, and every Annals "
           "Office you own makes its city happier. It needs an Annals Office.",
  icon='A tall stack of bound bamboo slips tied with red cord, a writing brush laid across the top. Bamboo gold, red '
       'and black ink.',
  splash='The archive hall of a Han palace in Chang\'an: a middle-aged scholar in dark robes and a black cap sits at a '
         'low table writing on bamboo slips by lamplight, bundles of slips and silk rolls stacked on shelves around '
         'him, a bronze armillary sphere in a corner. Deep red pillars, black lacquer, bamboo gold and soft lamplight.')

# ------------------------------------------------------------------ Translation Movement (Medieval, cost column 49)
B(key='HZ_HOUSE_OF_INTERPRETERS', kind='REG', name='House of Interpreters', tech=TM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 2)), ('iForeignTradeRouteModifier', 10),
       ('SpecialistCounts', specialists([(ENVOY, 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('GOLD', 3)],
  summary='+2 research, +10 percent foreign trade route yield, 1 Envoy slot, +3 education',
  pedia="Every state that dealt with foreigners needed people who could carry words across languages, and the larger "
        "states gave them an office of their own. In 1407, after the first voyage of Zheng He into the Indian Ocean, "
        "the Ming court founded a Bureau of Translators that handled the letters brought by foreign envoys and trained "
        "specialists in the languages of other peoples. At the Ottoman court the dragomans, the official "
        "interpreters, handled the empire's dealings with the Christian powers; the first imperial dragoman on record "
        "carried a treaty to Venice in 1479, and the dragoman of the imperial council became a man of real "
        "influence. In 1821 the Porte founded its own Translation Office, which became a ladder to the highest offices "
        "of the reforming nineteenth century. Interpreters were negotiators, informants and teachers of languages at "
        "once.",
  strategy="Interpreters open the city to foreign partners: more research, more profitable foreign trade, and a place "
           "for an Envoy.",
  icon='Two hands passing a sealed letter across a small table, one sleeve in Chinese silk and one in a European '
       'doublet. Ink blue, red seal and cream.',
  splash=None)

B(key='HZ_TOLEDO_TRANSLATORS', kind='WW', name='Toledo School of Translators', tech=TM, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[('iPrereqPopulation', 6),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_HOUSE_OF_INTERPRETERS']))],
  eff=[('CommerceModifiers', commerce(0, 10)), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([(ENVOY, 1)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('CULTURE', 3)],
  nuke=True,
  summary='+10 percent research, +3 culture (doubles), 1 Envoy slot, +10 education, Great Scientist points; needs '
          'pop 6 and a House of Interpreters',
  pedia="The Christian conquest of Toledo in 1085 gave Castile a city of great Arabic libraries, still home to "
        "Arabic-speaking Christians and to Jewish scholars. Archbishop Raymond of Toledo, who held the see from 1126 to "
        "1151, began organised translation in the cathedral library with a team of local Mozarabs, Jewish scholars and "
        "monks of Cluny. Scholars came from all over Latin Europe: Gerard of Cremona arrived to learn Arabic so that he "
        "could read Ptolemy's Almagest, and before his death in Toledo in 1187 he had translated some eighty-seven books "
        "of astronomy, mathematics, medicine and philosophy. In the thirteenth century King Alfonso X of Castile had "
        "works translated into Castilian instead of Latin, giving Spanish a learned prose. It was less a school than a "
        "succession of translators working in one city across two centuries, but through it the science of the Islamic "
        "world reached the universities of Europe.",
  strategy="The meeting place of Arabic, Hebrew and Latin learning raises research, culture and education, trains Great "
           "Scientists and has a place for an Envoy. It needs a House of Interpreters.",
  icon='The Gothic towers of Toledo cathedral above an open manuscript with Arabic and Latin columns side by side. '
       'Stone gold, ink blue and parchment.',
  splash='A vaulted scriptorium beside Toledo cathedral in the twelfth century: a Jewish scholar reads aloud from an '
         'Arabic manuscript while a tonsured Latin scholar writes at a slanted desk and a young Italian student '
         'compares an astronomical diagram; astrolabes and stacked codices on the tables, the Tagus gorge and the '
         'city walls seen through a horseshoe arch. Warm ochre stone, deep blue, gold leaf.')

# ------------------------------------------------------------------ The Novel (Renaissance, cost column 54)
B(key='HZ_CIRCULATING_LIBRARY', kind='REG', name='Circulating Library', tech=NO, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_BOOKS'), ('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  props=[('EDUCATION', 5)], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+1 happiness, +1 gold, +2 culture, +5 education; needs Books and a Library',
  pedia="A circulating library lent books to anyone who paid a subscription, by the year, the quarter or the volume. "
        "The poet and bookseller Allan Ramsay opened the first in Edinburgh in 1725, and James Leake opened the first "
        "in England in 1728; by the end of the century they were found in market towns, spas and seaside resorts. "
        "Novels were their staple and many of their readers were women, so that moralists blamed them for filling "
        "servants and daughters with romance. Their buying power shaped publishing itself: the great lending libraries "
        "of the nineteenth century, Charles Edward Mudie's above all, preferred novels in three expensive volumes that "
        "could be lent to three readers at once, and so kept the three-volume novel alive until the 1890s.",
  strategy="Lending novels for a fee makes the city happier and adds gold, culture and learning. It needs Books and a "
           "Library, and several are needed before the Acad&#233;mie fran&#231;aise can be founded.",
  icon='A bookseller\'s shelf of matching three-volume novels in marbled boards with a small paper ticket hanging from '
       'one spine. Marbled red and blue, cream and brown.',
  splash=None)

B(key='HZ_GAZETTE_OFFICE', kind='REG', name='Gazette Office', tech=NO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_PAPER')],
  eff=[('CommerceChanges', commerce(2, 0, 1, 2))],
  props=[], flav=[('GOLD', 3), ('CULTURE', 2)],
  summary='+2 gold, +1 culture, +2 espionage; needs Paper',
  pedia="The newspaper grew out of the handwritten newsletters that merchants and courts bought by subscription. In "
        "1605 Johann Carolus, a Strasbourg bookseller who had copied such letters by hand, began to print his news "
        "each week, and his Relation is recognised by the World Association of Newspapers as the first newspaper. In "
        "Paris Theophraste Renaudot published the first issue of his Gazette on 30 May 1631, and Cardinal Richelieu "
        "and King Louis XIII wrote for it themselves. In England the Oxford Gazette first appeared on 7 November 1665, "
        "while the court had fled the plague to Oxford, and as the London Gazette it is still published; Samuel Pepys "
        "thought the first issue very pretty, full of news and no folly in it. A gazette office gathered the posts, "
        "printed the week's news and sold it to anyone who could read.",
  strategy="Printed news brings gold and culture, and it tells you what is happening beyond your borders. It needs "
           "Paper.",
  icon='A folded single-sheet seventeenth-century newspaper with a bold black title block and dense columns of type, '
       'a quill beside it. Cream, black and a touch of red.',
  splash=None)

B(key='HZ_DON_QUIXOTE', kind='WW', name='Don Quixote', tech=NO, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_CIRCULATING_LIBRARY', 'BUILDING_BOOK_STORE']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(1) + [('iHappiness', 2),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_BOOK_STORE', (1, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=True,
  summary='+5 culture (doubles), +2 happiness, every Book Store +1 gold +1 culture, Great Artist points; needs pop 6 '
          'and a Circulating Library or a Book Store',
  pedia="Miguel de Cervantes, born in 1547, had been a soldier: he lost the use of his left hand at the Battle of "
        "Lepanto in 1571 and spent five years as a captive in Algiers before he was ransomed. In 1605, after years as "
        "a tax collector and a struggling writer, he published in Madrid The Ingenious Gentleman Don Quixote of La "
        "Mancha, the story of a country gentleman who has read so many romances of chivalry that he rides out as a "
        "knight errant, with the farmer Sancho Panza as his squire. Thomas Shelton's English translation appeared in "
        "1612, while Cervantes was still alive. When a rival writing as Avellaneda published a false sequel in 1614, "
        "Cervantes answered with his own second part in 1615, the year before his death. The book is often called the "
        "first modern novel.",
  strategy="The first great novel brings lasting culture, happiness and Great Artists, and every Book Store you own "
           "sells it. It needs a Circulating Library or a Book Store.",
  icon='A thin knight in battered armour on a bony horse, lance raised, beside a stout squire on a donkey, in black '
       'silhouette against a golden sky. Black, gold and dusty red.',
  splash='The plain of La Mancha at evening: a tall, gaunt knight in dented armour and a barber\'s basin for a helmet '
         'charges on his thin horse at a row of white windmills, while his short, round squire on a grey donkey '
         'throws up his hands behind him. Golden wheat stubble, white windmills, a wide red and gold sky.')

B(key='HZ_CAPSTONE_TALE', kind='NW', name='Acad&#233;mie fran&#231;aise', tech=NO, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_ANNALS_OFFICE', 3), ('BUILDING_HZ_CIRCULATING_LIBRARY', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ANNALS_OFFICE', (0, 1, 1)),
                                               ('BUILDING_HZ_CIRCULATING_LIBRARY', (1, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 10)], flav=[('CULTURE', 6), ('SCIENCE', 2)], nuke=False,
  capstone='TALE',
  summary='capstone: every Annals Office +1 research +1 culture, every Circulating Library +1 gold +1 culture; +4 '
          'culture, +10 education, Great Artist points, tradition promotion for units trained here; needs 3 Annals '
          'Offices and 2 Circulating Libraries',
  pedia="The Acad&#233;mie fran&#231;aise grew out of a circle of men of letters who met in Paris in the late 1620s and early "
        "1630s, among them guests of the salons of the Hotel de Rambouillet. Cardinal Richelieu, the king's chief "
        "minister, made himself its protector, and on 22 February 1635 King Louis XIII established it by letters "
        "patent, charging it to give exact rules to the French language and to make it capable of treating the arts "
        "and sciences. Its forty members, called the immortals, were to make a dictionary of the language: the first "
        "edition appeared in 1694, and the ninth was completed in 2024. Abolished during the Revolution, the Academy "
        "was restored by Napoleon as part of the Institut de France, and since 1805 it has met under the dome of the "
        "former College des Quatre-Nations by the Seine.",
  strategy="The academy that crowns the Tale makes every Annals Office and Circulating Library in your realm richer "
           "and trains Great Artists, and units trained in its city learn from the histories. It needs several of "
           "both buildings; a National Wonder that never goes out of date.",
  icon='A green and gold embroidered sprig of olive leaves crossed with a quill over an open dictionary. Olive green, '
       'gold and cream.',
  splash='The domed hall of the Institut de France by the Seine: forty academicians in dark green coats embroidered '
         'with gold olive leaves sit in tiered seats beneath the cupola while a new member reads his address of '
         'welcome; a great open dictionary lies on the table in front. Cream stone, green and gold, soft daylight '
         'from the lantern of the dome.')

# ------------------------------------------------------------------ Folklore Studies (Renaissance, cost column 60)
B(key='HZ_FOLK_TALE_ARCHIVE', kind='REG', name='Folk Tale Archive', tech=FS, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 1, 3))],
  props=[('EDUCATION', 3), ('TOURISM', 2)], flav=[('CULTURE', 4), ('SCIENCE', 1)],
  summary='+1 research, +3 culture, +3 education, +2 tourism',
  pedia="Once the Grimms had shown what could be gathered, collecting the people's tales became the work of "
        "institutions. William Thoms ran a column of folk-lore in the Athenaeum from 1846 and then in Notes and Queries, "
        "where some three thousand notes appeared under that heading. In 1927 Seamus O Duilearga founded the Folklore "
        "of Ireland Society, and in 1935 the Irish government set up the Irish Folklore Commission. Its collectors were "
        "told to go among the people as one of themselves; every item had to record the teller's name, age and home, "
        "and voices were recorded on wax cylinders. Its collection is kept today at University College Dublin as the "
        "National Folklore Collection. Archives like it keep the stories, songs, cures and customs that would "
        "otherwise die with the last people who knew them.",
  strategy="Collected tales and songs add culture, a little research, learning and visitors to the city, and they lead "
           "to the Finnish Literature Society.",
  icon='A grey card-index drawer pulled open, full of handwritten cards, a small wax recording cylinder lying on top. '
       'Grey, cream and amber.',
  splash=None)

B(key='HZ_FINNISH_LITERATURE_SOCIETY', kind='NW', name='Finnish Literature Society', tech=FS, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_FOLK_TALE_ARCHIVE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FOLK_TALE_ARCHIVE', (0, 0, 2))]))],
  gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 6)], flav=[('CULTURE', 5)], nuke=False,
  summary='+3 culture (doubles), every Folk Tale Archive +2 culture, +6 education, Great Artist points; needs a Folk '
          'Tale Archive',
  pedia="The Finnish Literature Society was founded in Helsinki on 16 February 1831, at the home of the university's "
        "lecturer in Finnish, to promote literature written in Finnish, then the language of farmers rather than of "
        "government or learning. The young doctor Elias Lonnrot kept the minutes of the founding meeting as its first "
        "secretary, and the society supported his collecting journeys among the singers of Finland and Karelia. Among "
        "its first publications was the Kalevala of 1835, followed by his collection of lyric songs, the Kanteletar, in "
        "1840. The epic gave the Finns, then subjects of the Russian emperor, a heroic past of their own and fed the "
        "movement that ended in Finland's independence in 1917. The society still publishes books, and its archive "
        "keeps the folk poetry and tales that generations of collectors have gathered since Lonnrot's day.",
  strategy="The society that gives a people its epic makes every Folk Tale Archive in the realm a richer source of "
           "culture and trains Great Artists. It needs a Folk Tale Archive. A National Wonder.",
  icon='The first edition of the Kalevala, a small brown book, lying on a kantele, the Finnish plucked zither. Brown, '
       'birch white and deep blue.',
  splash='A plain Helsinki study in the 1830s: young men in dark frock coats gather round a table where a lean doctor '
         'with a notebook reads aloud from pages of collected songs, a kantele hanging on the wall, snow on the '
         'window and a candle burning. Birch white, dark blue and warm candle gold.')

# ------------------------------------------------------------------ Science Fiction (Industrial, cost column 70)
B(key='HZ_PULP_MAGAZINE_PRESS', kind='REG', name='Pulp Magazine Press', tech=SF, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_PAPER')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 2, 1))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('GOLD', 2), ('CULTURE', 2)],
  summary='+1 happiness, +1 gold, +2 research, +1 culture, +3 education; needs Paper',
  pedia="Pulp magazines took their name from the cheap wood-pulp paper they were printed on. In 1896 Frank Munsey "
        "dropped all non-fiction from his magazine Argosy and printed it on pulp paper with untrimmed edges, about "
        "135,000 words an issue and no pictures, even on the cover; within six years its sales grew from a few thousand "
        "copies a month to over half a million. Hundreds of titles followed, sorted by kind: adventure, westerns, "
        "detectives, romance, and from 1926 magazines given wholly to science fiction, whose readers argued in the "
        "letter columns, wrote to one another and formed clubs of their own. The pulps paid their writers by the word "
        "and were published until the middle of the 1950s.",
  strategy="Cheap magazines of adventure and invention make the city happier and add gold and research. It needs "
           "Paper.",
  icon='A stack of cheap magazines with garish covers, the top one showing a silver rocket over a red planet. Lurid '
       'yellow, red and silver.',
  splash=None)

B(key='HZ_VILLA_DIODATI', kind='WW', name='Villa Diodati', tech=SF, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8), ('bFreshWater', 1),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_PULP_MAGAZINE_PRESS',
                                                          'BUILDING_HZ_CIRCULATING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 3, 5))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PULP_MAGAZINE_PRESS', (0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('SCIENCE', 4)], nuke=True,
  summary='+3 research, +5 culture (doubles), every Pulp Magazine Press +1 research, Great Artist points; needs pop 8, '
          'fresh water and a Pulp Magazine Press or a Circulating Library',
  pedia="The Villa Diodati stands above the shore of Lake Geneva at Cologny. Lord Byron rented it from June to November "
        "1816 and lived there with his physician, John Polidori; the poet Percy Bysshe Shelley and Mary Godwin, who "
        "married him that December, took a smaller house nearby. That year had no summer: the great eruption of Mount "
        "Tambora in the Dutch East Indies in April 1815 had cooled the world, and cold rain kept the friends indoors. "
        "In June 1816, after reading ghost stories together, Byron said that each of them should write one. Two lasting "
        "works came of it: Polidori's The Vampyre, the first modern vampire tale, and Mary Shelley's Frankenstein, "
        "published in 1818, in which a young scientist makes a living creature and flees from what he has made.",
  strategy="The house where science fiction was born brings research, lasting culture and Great Artists, and every "
           "Pulp Magazine Press you own inspires more research. It needs fresh water and a Pulp Magazine Press or a "
           "Circulating Library.",
  icon='A square pale villa with a columned balcony on a dark hillside above a stormy lake, one window lit, lightning '
       'in the clouds. Storm grey, pale yellow light, lake blue.',
  splash='A stormy night in June 1816 at the Villa Diodati above Lake Geneva: in a candlelit drawing room a group of '
         'young friends in Regency dress sit close around the fire, a young woman listening intently while a dark-'
         'haired lord reads from a book of ghost stories; through the tall windows lightning flashes over the lake and '
         'the mountains. Deep blue night, candle gold, white lightning.')

# ------------------------------------------------------------------ Deep-Time Archives (Nanotech, cost column 109)
B(key='HZ_GLASS_MEMORY_VAULT', kind='REG', name='Glass Memory Vault', tech=DT, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 8, 12))],
  props=[('EDUCATION', 6)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='+8 research, +12 culture, +6 education; needs power',
  pedia="Fused quartz glass is one of the most stable materials known: it does not rust, rot or take up water, and it "
        "survives heat that destroys paper, film and magnetic tape. In 2013 a research group at the University of "
        "Southampton showed that extremely short laser pulses could write data inside such glass as tiny structures, "
        "read back by their position, size and orientation; its developers call it five-dimensional optical storage "
        "and say a disc could keep its data for billions of years. Other archives use silver-halide film kept in "
        "permafrost, nickel etched with microscopic pages, or synthetic DNA. A city's memory vault copies its records, "
        "books and pictures into such media and stores them where flood, fire and war are unlikely to reach them.",
  strategy="A vault that keeps the city's memory for ages adds research, culture and learning. It needs power.",
  icon='A small clear glass disc held in a gloved hand, rings of glowing microscopic dots inside it. Clear glass, cyan '
       'and steel grey.',
  splash=None)

B(key='HZ_ORBITAL_MEMORY_VAULT', kind='REG', name='Orbital Memory Vault', tech=DT, adv='ADVISOR_CULTURE',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommercePerPopChanges', commerce(0, 10, 20))],
  props=[('EDUCATION', 6)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='orbital cities: +0.1 research and +0.2 culture per citizen, +6 education',
  pedia="A habitat in space is a fragile place to keep a civilisation's memory and a good place to keep a copy of it. "
        "An orbital memory vault sets its archive deep inside the habitat's radiation shielding, written in glass, "
        "nickel and DNA, and trades copies with Earth and with other habitats, so that no single disaster can erase "
        "what all of them know. Its keepers also record the habitat's own life, year by year, for the people who will "
        "be born there. The idea extends what the Rosetta Disk and the Arctic World Archive began on Earth.",
  strategy="An orbital city that keeps the memory of Sol gains research and culture that grow with its population.",
  icon='A shielded cylindrical vault inside the curved hull of a space habitat, rows of glowing glass discs on racks. '
       'Dark steel, cyan and white.',
  splash=None)

B(key='HZ_LUNAR_ARCHIVE', kind='REG', name='Lunar Archive', tech=DT, adv='ADVISOR_CULTURE',
  cats=LUNAR, sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 10, 15))],
  props=[('EDUCATION', 6), ('TOURISM', 3)], flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='lunar cities: +10 research, +15 culture, +6 education, +3 tourism',
  pedia="The Moon has no air, no rain and no life to disturb what is left on it, which makes it a natural place for an "
        "archive meant to last. In 2019 a Lunar Library of some 30 million pages, etched as microscopic images into "
        "twenty-five thin layers of nickel, travelled to the Moon aboard the Israeli lander Beresheet, which crashed as "
        "it landed; in 2024 another copy landed aboard the lander Odysseus. A lunar archive takes the idea further: "
        "copies of a whole civilisation's records, sealed in a vault cut into the rock or set inside a lava tube, where "
        "the temperature hardly changes from one century to the next.",
  strategy="A lunar city that keeps humanity's memory gains research, culture, learning and visitors.",
  icon='A low vault door set into a grey lunar hillside, a shaft of light falling on rows of metal discs inside. Grey, '
       'black and silver.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (rehome_check.py; see notes)
_NOTOOL = ('rehome_check.py cannot judge a round-8 technology (VERDICT: cannot be answered); proxy run with %s, a live '
           'technology at the same cost column %s: ')
REHOME = [
    ('BUILDING_HEROIC_EPIC', 'building', 'TECH_LITERATURE', EP,
     'The Heroic Epic IS the epic of the technology. ' + (_NOTOOL % ('TECH_LINGUISTICS', '31')) +
     'VERDICT: SAFE-EARLIER (column 34 -> 31; nothing stranded)'),
    ('BUILDING_HOUSE_OF_WISDOM', 'building', 'TECH_THEOLOGY', TM,
     'The Baghdad House of Wisdom is the emblem of the Abbasid translation movement. ' +
     (_NOTOOL % ('TECH_ALGEBRA', '49')) + 'VERDICT: SAFE-LATER (nothing stranded) (column 42 -> 49; its ObsoleteTech '
     'Scientific Method, column 55, stays later)'),
    ('BUILDING_HZ_ROSETTA_PROJECT', 'building', 'TECH_UNIVERSAL_TRANSLATOR', DT,
     'The Rosetta Project (the Rosetta Disk) is one of the deep-time archives the technology describes. ' +
     (_NOTOOL % ('TECH_DESIGNER_MICROBIOLOGY', '109')) + 'VERDICT: SAFE-LATER (nothing stranded) (column 108 -> 109; '
     'it still needs a Universal Translation Exchange)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_ARTIST', 'Sin-leqi-unninni', 'Babylonian scholar, between about 1300 and 1000 BC; editor of the Standard Babylonian Epic of Gilgamesh'),
    ('UNIT_ARTIST', 'Thucydides', 'Athenian general and historian, about 460 - about 400 BC; History of the Peloponnesian War'),
    ('UNIT_ARTIST', 'Sima Qian', 'Han historian, about 145 - about 86 BC; Records of the Grand Historian'),
    ('UNIT_SCIENTIST', 'Gerard of Cremona', 'Italian translator in Toledo, about 1114-1187; translated Ptolemy\'s Almagest and some 87 books from Arabic'),
    ('UNIT_ARTIST', 'Daniel Defoe', 'English writer and journalist, about 1660-1731; Robinson Crusoe (1719)'),
    ('UNIT_ARTIST', 'Thomas Percy', 'English bishop and collector, 1729-1811; Reliques of Ancient English Poetry (1765)'),
    ('UNIT_ARTIST', 'Jane Austen', 'English novelist, 1775-1817; Pride and Prejudice, Northanger Abbey'),
    ('UNIT_SCIENTIST', 'Jacob Grimm', 'German philologist and collector of tales, 1785-1863; Children\'s and Household Tales (1812)'),
    ('UNIT_ARTIST', 'Mary Shelley', 'English writer, 1797-1851; Frankenstein (1818)'),
    ('UNIT_ARTIST', 'Elias Lonnrot', 'Finnish physician and collector, 1802-1884; compiled the Kalevala (1835)'),
    ('UNIT_ARTIST', 'Harriet Beecher Stowe', 'American writer, 1811-1896; Uncle Tom\'s Cabin (1852)'),
    ('UNIT_ARTIST', 'Jules Verne', 'French novelist, 1828-1905; From the Earth to the Moon (1865)'),
]

HINTS = [
    "The Acad&#233;mie fran&#231;aise, the crown of the Tale, needs three Annals Offices and two Circulating Libraries, and it "
    "is one of the two capstones the Chronicle's Hall of the Ages asks for - build those libraries early.",
    "The Office of the Grand Historian makes every Annals Office a source of happiness, and the Villa Diodati adds "
    "research to every Pulp Magazine Press you own.",
]


# ====================================================================================== EMIT
def esc(s):
    """'&' becomes 'and', except in a numeric character entity (accented letters, ROUND8 rule 12)."""
    return re.sub(r'&(?!#\d+;)', 'and', s)


def plain(s):
    """ASCII spelling for tables a painter reads (art_CT.tsv): '&#233;' -> 'e'."""
    return re.sub(r'&#(\d+);', lambda m: unicodedata.normalize('NFKD', chr(int(m.group(1))))[0], s)


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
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
    if e.get('capstone') and USE_TRADITION:
        # ROUND8_GUIDE 4.3 / staging\NT\capstone_tag_NT.md: immediately before MapCategoryTypes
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
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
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
    return sorted(PLAN_CT, key=lambda x: float(PLAN_CT[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CT[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CT if t not in TECHS] + [t for t in TECHS if t not in PLAN_CT]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CT (round 8 "Crescendo", thread "the Tale"): literature and the written story - '
           '%d ordinary buildings, %d World Wonders, %d National Wonders (capstone: Academie francaise) -->' % (
               n['REG'], n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CT, 'Modules', 'Horizons', 'Horizons_CT_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CT_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CT, 'techs_CT.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CT[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', plain(e['name']), e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', plain(e['name']), e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CT, 'art_CT.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CT, 'rehome_CT.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CT, 'gp_names_CT.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CT, 'hints_CT.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
