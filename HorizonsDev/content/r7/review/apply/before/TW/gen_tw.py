# -*- coding: ascii -*-
"""Generator for Horizons batch TW (round 7 "Tapestry"): the thread "the Word" - signals, books, press, networks.

    python gen_tw.py

ONE table (TECHS, SPEC, REHOME, GP, HINTS below) holds every name, number and text of the batch. It writes:
  ..\\Modules\\Horizons\\Horizons_TW_CIV4BuildingInfos.xml
  ..\\XML\\GameText\\Modules\\Horizons\\Horizons_TW_CIV4GameText.xml   (technologies and buildings)
  ..\\techs_TW.tsv  ..\\art_TW.tsv  ..\\rehome_TW.tsv  ..\\gp_names_TW.tsv  ..\\hints_TW.json
Edit here, then re-run; never hand-edit the generated files. Checks: verify_tw.py, tools\\hz_validate.py.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TW = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TW))
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
BATCH = 'TW'


def plan_rows():
    """TECH_PLAN_R7.tsv: Type -> row (the authoritative plan: era, cost_col ...)."""
    p = os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    out = {}
    for ln_ in lines[1:]:
        if ln_.strip():
            d = dict(zip(head, ln_.split('\t')))
            out[d['type']] = d
    return out


PLAN = plan_rows()


def cost_col(tech):
    if tech in PLAN:
        return int(PLAN[tech]['cost_col'])
    return R['techs'][tech]['x']


def earth_cost(tech, kind):
    """The mod's cost table at the technology's cost_col: ordinary x1, National Wonder x2, World Wonder x6."""
    return COST_BASE[cost_col(tech)] * {'REG': 1, 'NW': 2, 'WW': 6}[kind]


EARTH = ['MAPCATEGORY_EARTH']
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']


# ------------------------------------------------------------------ XML value helpers (QF / FW pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                          # PrereqBonuses: any one of these, CONTINUOUS requirement
    return ('raw', [('Bonus', b) for b in items])


def amount(pairs):                            # PrereqAmountBuildings: N of building X in the empire (scales with map size)
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def gbec(pairs):                              # GlobalBuildingExtraCommerces
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def free_spec(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def flammability(n):
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', n)])])


def culture(n):
    """Wonder culture that doubles after 1000 years, as most core Earth wonders do."""
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# ====================================================================================== TECHNOLOGIES
# type suffix -> advisor, flavours, effect ('' = none), quote, quote_source, pedia, strategy, icon brief
TECHS = []


def T(**k):
    TECHS.append(k)


T(key='SIGNALING', adv='ADVISOR_MILITARY', flav='FLAVOR_MILITARY:3;FLAVOR_CULTURE:2;FLAVOR_GROWTH:2', eff='bGoodyTech:1',
  quote='"Hephaestus, from Ida speeding forth his brilliant blaze. Beacon passed beacon on to us by courier-flame." - Aeschylus, Agamemnon',
  qsrc='Aeschylus, Agamemnon lines 281-282 (458 BC), translated by Herbert Weir Smyth, Loeb Classical Library 1926 (Perseus text)',
  pedia='Long before writing, people sent messages farther than a voice could carry. A fire on a hilltop by night or a column '
        'of smoke by day could warn a whole valley of raiders within minutes, and drums and horns spoke across forest and '
        'steppe. A code agreed in advance turned these simple signals into messages. In the Agamemnon of Aeschylus, staged in '
        '458 BC, a chain of beacons carries the news of the fall of Troy across the Aegean in a single night. Han China '
        'manned beacon towers along its northern walls, the Greek writers Aeneas Tacticus and Polybius described signalling '
        'with fires and torches, and the talking drums of West Africa imitated the tones of speech itself. Signaling grew '
        'out of the mastery of fire and the rhythms of music; it made coordinated warfare possible, and its descendants are '
        'the semaphore, the telegraph and the radio.',
  strat='Opens the Signal Drums, which warn a city of raiders, and leads on to organised warfare.',
  icon='A single signal fire burning on a stone cairn, a column of grey smoke rising from it. Orange flame, grey smoke, '
       'dark brown stone, on a pale dusk sky.')

T(key='TOKENS_AND_SEALS', adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:4;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:2', eff='bGoodyTech:1',
  quote='"And he said, What pledge shall I give thee? And she said, Thy signet, and thy bracelets, and thy staff that is in '
        'thine hand." - Genesis 38:18',
  qsrc='The Bible, Genesis 38:18, King James Version (1611)',
  pedia='Across the Near East, farmers of the first villages kept count of grain and animals with small clay tokens: cones, '
        'spheres, discs and cylinders, each shape standing for a measure of a good. In the cities of the fourth millennium '
        'BC, such as Uruk and Susa, tokens were sealed inside hollow clay balls called bullae and marked on the outside, so '
        'that a delivery could be checked without breaking the envelope. Officials rolled carved cylinder seals across the '
        'wet clay of envelopes, jar stoppers and storeroom doors, so that every package carried the mark of the person '
        'answerable for it. Many scholars think that scribes soon pressed the signs straight onto flat tablets and dropped '
        'the tokens altogether. Tokens and seals grew out of trade and standard measures; they gave the world bookkeeping, '
        'the signature and the written pledge, and they stand at the very beginning of writing.',
  strat='Opens the Sealed Storehouse, which curbs theft and adds gold, and the Eanna Archive; it is a step on the road to '
        'Writing.',
  icon='A stone cylinder seal lying beside the strip of clay it has just rolled out, showing a row of small figures. '
       'Grey-green stone, reddish-brown clay.')

T(key='THE_CODEX', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4;FLAVOR_RELIGION:2', eff='',
  quote='"You who are anxious that my books should be with you everywhere, and desire to have them as companions on a long '
        'journey, buy a copy of which the parchment leaves are compressed into a small compass." - Martial',
  qsrc='Martial, Epigrams I.2 (about AD 85-86), anonymous translation in Bohn\'s Classical Library (1897)',
  pedia='For thousands of years a long book meant a scroll, a roll of papyrus that had to be unwound to be read and rewound '
        'afterwards. The Romans bound wax tablets together as notebooks, and in the first century AD they began to make '
        'books of folded sheets of parchment sewn at the spine. In the 80s AD the poet Martial praised pocket editions of '
        'his epigrams in this new form, small enough to carry on a journey. Christians took up the codex early for their '
        'scriptures, and by the fourth century it had overtaken the scroll; great Bibles such as the Codex Sinaiticus date '
        'from that time. The codex was cheaper, because both sides of each leaf were written, as well as sturdier and '
        'easier to carry, and a reader could open it at any page. Growing out of calligraphy, the bound book made the '
        'illuminated manuscript and the art of the page possible, and its form survives in every printed book.',
  strat='Opens the Parchment Maker and the Bindery, early sources of research and education, and Saint Catherine\'s '
        'Library.',
  icon='A thick closed book with wooden boards covered in brown leather, two brass clasps and raised bands on the spine. '
       'Brown, brass yellow and cream page edges.')

T(key='WOODBLOCK_PRINTING', adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3;FLAVOR_RELIGION:3', eff='',
  quote='"Reverently made for universal free distribution by Wang Jie on behalf of his two parents." - Colophon of the '
        'Diamond Sutra, 868',
  qsrc='Colophon of the printed Diamond Sutra from Dunhuang, dated to 868 (British Library Or.8210/P.2); English as given '
       'by the British Library and the International Dunhuang Programme',
  pedia='Printing began in East Asia. Chinese craftsmen had long carved seals; by the seventh or eighth century, under the '
        'Tang dynasty, they were cutting whole pages of text in reverse into wooden blocks, inking them and pressing sheets '
        'of paper onto them. Buddhist monasteries, which earned merit by spreading the scriptures, were the first great '
        'printers: a Korean dharani sutra printed before 751 survives from the Bulguksa temple, and the Diamond Sutra found '
        'at Dunhuang, dated 868, is the oldest complete printed book that carries a date. Under the Song dynasty printed '
        'books became common, from the classics to calendars and paper money, and in the 1040s Bi Sheng made movable type '
        'of baked clay. In Europe woodcut playing cards, devotional prints and small block books appeared in the fifteenth '
        'century. Woodblock printing grew out of paper and the monasteries, and it opened the way to education for many '
        'and to the printing press.',
  strat='Opens the Block Printing House, a strong source of culture and education before the printing press, and the '
        'Tripitaka Koreana.',
  icon='A rectangular wooden printing block seen from above, with rows of carved characters standing in relief and a '
       'black ink brush lying across it. Pale wood, black ink.')

T(key='SEMAPHORE_LINES', adv='ADVISOR_MILITARY', flav='FLAVOR_MILITARY:3;FLAVOR_ESPIONAGE:4;FLAVOR_SCIENCE:2', eff='',
  quote='"If you succeed, you will soon bask in glory." - First test message of the Chappe telegraph, Brulon, 1791',
  qsrc='Test message sent by the Chappe brothers between Brulon and Parce, 2 March 1791 ("Si vous reussissez, vous serez '
       'bientot couverts de gloire"); English as in the standard histories of the optical telegraph',
  pedia='In 1791 Claude Chappe and his brothers sent a test message between two villages of western France with signal '
        'panels and synchronised clocks. The French Revolutionary government, at war on every frontier, adopted the '
        'invention, and in the summer of 1794 a line of fifteen towers linked Paris with Lille. On each tower a beam with '
        'two movable arms, worked by ropes from the room below, could show dozens of distinct positions; operators with '
        'telescopes read the next tower and repeated what they saw, and a code book turned the positions into words. A '
        'message crossed the line in minutes instead of days. At its height the French network had 556 stations covering '
        'more than 4,800 kilometres, while Sweden, Britain and other states built lines of their own. Semaphore lines grew '
        'out of the nationalism and wars of the age, served governments rather than the public, and gave way to the '
        'electric telegraph around the middle of the nineteenth century.',
  strat='Opens the Semaphore Tower, a source of espionage, and the Chappe Telegraph Line, which eases war weariness across '
        'the empire; it leads to the electric telegraph.',
  icon='A Chappe semaphore: a dark wooden mast with a long crossbeam and two short arms angled at its ends, against a '
       'blue sky. Black wood, sky blue, a touch of white cloud.')

T(key='TYPEWRITER', adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:2', eff='',
  quote='"I am trying t to get the hang of this new f fangled writing machine, but am not making a shining success of '
        'it." - Mark Twain',
  qsrc='Mark Twain, typed letter to Orion Clemens, Hartford, 9 December 1874 (Vassar College; Mark Twain Project Online '
       'UCCL 01162); the typing slips are his',
  pedia='Inventors had built writing machines since the eighteenth century, but the first to sell in numbers came from '
        'Milwaukee, where the printer Christopher Latham Sholes, with Carlos Glidden and Samuel Soule, patented a '
        '"Type-Writer" in 1868. The gunmakers E. Remington and Sons of Ilion, New York, began to manufacture it in 1873 and '
        'put it on sale in 1874. Its keyboard, arranged so that the typebars jammed less often, became the QWERTY layout '
        'still used today, and the Remington No. 2 of 1878 typed both capitals and small letters. The machine gave clean, '
        'fast, uniform copy, and with carbon paper several copies at once. Offices grew around it, and typing became one '
        'of the first trades to open paid office work to large numbers of women. The typewriter grew out of the precise, '
        'interchangeable parts of factory mass production, the road to the assembly line, and it made modern management possible: the memo, the form and the '
        'file.',
  strat='Opens the Typing Pool, which lowers a city\'s upkeep, and Stationers\' Hall, the National Wonder that crowns '
        'the thread of the Word.',
  icon='An early typewriter seen from the front: a black frame with round white keys in rows and a curved bank of '
       'typebars. Black, white and gold lettering.')

T(key='PACKET_SWITCHING', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_GOLD:2;FLAVOR_MILITARY:2', eff='',
  quote='"In a few years, men will be able to communicate more effectively through a machine than face to face." - '
        'J. C. R. Licklider and Robert W. Taylor',
  qsrc='J. C. R. Licklider and Robert W. Taylor, "The Computer as a Communication Device", Science and Technology, '
       'April 1968, opening sentence',
  pedia='The telephone network held a circuit open for the whole of a call, which wasted lines and could be cut by a single '
        'broken link. In the early 1960s Paul Baran at the RAND Corporation, looking for a communications network that '
        'could survive a nuclear attack, proposed cutting messages into small blocks that would find their own way through '
        'a mesh of nodes. In 1965 Donald Davies at the National Physical Laboratory in Britain reached the same idea on his '
        'own and named the blocks packets. The ARPANET, paid for by the United States Defense Department, sent its first '
        'message from the University of California at Los Angeles to the Stanford Research Institute on 29 October 1969, '
        'and by the end of that year it joined four sites. Packet switching grew out of the time-shared computers of the '
        'age, which it set talking to one another; it made computer networks possible, and in time the Internet.',
  strat='Opens the Packet Exchange and the ARPANET, which raises research in every city; it leads to computer networks.',
  icon='A small white envelope-shaped data packet travelling along a glowing line between three connected nodes. Deep '
       'blue background, white and green.')

T(key='HYPERTEXT', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4;FLAVOR_GOLD:3', eff='',
  quote='"Wholly new forms of encyclopedias will appear, ready made with a mesh of associative trails running through '
        'them, ready to be dropped into the memex and there amplified." - Vannevar Bush',
  qsrc='Vannevar Bush, "As We May Think", The Atlantic Monthly, July 1945, section 8',
  pedia='In 1945 the American engineer Vannevar Bush imagined the memex, a desk at which a reader could tie any document to '
        'any other and follow the trails again later. In the 1960s the word hypertext was coined for text that branches '
        'and links, and in 1968 Douglas Engelbart showed linked documents on a screen, worked with a mouse. Hypertext '
        'systems spread in the 1980s, but each lived on its own computer. In March 1989 a proposal written at CERN, the '
        'European physics laboratory near Geneva, joined hypertext to the Internet: pages marked up in a simple language, '
        'each with its own address, fetched by a browser from servers anywhere in the world. The World Wide Web went '
        'public in 1991, CERN released its software free of charge in 1993, and graphical browsers carried it into homes '
        'within a few years. The Web spread over the fast fibre-optic lines of the age, and it made the communication networks of the '
        'modern world possible.',
  strat='Opens the Web Publishing House, a source of culture and gold in networked cities, and leads to communication '
        'networks.',
  icon='A page of text with one underlined blue word from which a curved arrow leaps to a second page. White pages, '
       'blue link, grey text lines.')

T(key='INTERPLANETARY_INTERNET', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', eff='',
  quote='"This is the first step in creating a totally new space communications capability, an interplanetary '
        'Internet." - Adrian Hooke',
  qsrc='Adrian Hooke (NASA, space networking architecture), NASA/JPL news release on the Deep Impact Network '
       'experiment, 18 November 2008',
  pedia='The Internet assumes that a path runs from end to end and that an answer comes back within a fraction of a '
        'second. Between planets neither holds: light needs between about three and twenty-two minutes to cross from '
        'Earth to Mars, and for days around a solar conjunction the Sun blocks the link altogether. In 1998 a team at the '
        'Jet Propulsion Laboratory began to design an interplanetary internet, and the work became delay-tolerant '
        'networking, in which every node stores a bundle of data until the next hop opens and then passes it on. NASA '
        'tested the protocol in 2008 on the EPOXI spacecraft, about 32 million kilometres from Earth, and later on the '
        'International Space Station. Built to industrial scale, such a network ties relay orbiters, ground stations and '
        'colonies on many worlds into one system with a common address space. It grows out of mesh networks and the '
        'industry of several worlds, and it makes an economy spread across the Solar System possible.',
  strat='Opens the Deep Space Ground Station on Earth and the Bundle Relay Station in space cities, both sources of '
        'research.',
  icon='A large white dish antenna pointing up at a small red planet, with a thin dotted line of light between them. '
       'White, black space, rust red.')


# ====================================================================================== BUILDINGS
# key = Type without BUILDING_; kind REG / NW / WW; gates / eff = ordered (tag, value) lists
SPEC = []


def B(**k):
    SPEC.append(k)


# ---------------------------------------------------------------------- Signaling (Prehistoric)
B(key='HZ_SIGNAL_DRUMS', kind='REG', name='Signal Drums', tech='TECH_HZ_SIGNALING', adv='ADVISOR_MILITARY',
  obsolete='TECH_TELEGRAPH',
  gates=[('Bonus', 'BONUS_PERCUSSION_INSTRUMENTS')],
  eff=[('iDefense', 5), ('CommerceChanges', commerce(0, 0, 1, 1))],
  extra=[], props=[], flav=[('MILITARY', 2), ('CULTURE', 2)], conquest=70,
  pedia='Drums carry farther than any voice, through forest where no fire can be seen. In West Africa the talking drums, '
        'such as the atumpan of the Akan and the dundun of the Yoruba, imitate the rising and falling tones of speech, so '
        'that a skilled drummer can send whole phrases, names and proverbs from village to village. In the forests of the '
        'Congo basin hollowed slit drums of wood were beaten to send news across the river, and log drums and gongs '
        'played the same part in the Pacific and Southeast Asia. Drums announced deaths and festivals, called people to '
        'assemblies and warned of raiders or fire. A village with good drummers learned of danger long before it arrived '
        'and knew the news of its neighbours every day.',
  strat='A cheap early building for a city with percussion instruments: it warns of raiders, adds a little defence, '
        'culture and intelligence, and lasts until the electric telegraph.',
  icon='A large carved wooden talking drum with laced leather cords, two curved drumsticks crossed before it. Warm '
       'brown wood, tan hide, ochre.')

# ---------------------------------------------------------------------- Tokens and Seals (Ancient)
B(key='HZ_SEALED_STOREHOUSE', kind='REG', name='Sealed Storehouse', tech='TECH_HZ_TOKENS_AND_SEALS', adv='ADVISOR_ECONOMY',
  obsolete='TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING',
  gates=[('PrereqBonuses', bonus_or(['BONUS_CLAY', 'BONUS_FINE_CLAY'])),
         ('PrereqOrBuildings', blist(['BUILDING_STORAGE_PIT', 'BUILDING_GRANARY', 'BUILDING_MODERN_GRANARY']))],
  eff=[('CommerceChanges', commerce(2))], extra=[], props=[('CRIME', -3)], flav=[('GOLD', 3)], conquest=70,
  pedia='Before locks were common, a storeroom was guarded by a lump of clay. The door was tied shut with cord, the knot '
        'was covered with wet clay, and an official pressed or rolled his seal across it, so that a broken sealing showed '
        'at once that someone had gone in. Jars, baskets and sacks were closed the same way. At Arslantepe in eastern '
        'Anatolia archaeologists found thousands of discarded clay sealings from the storerooms of a palace of the late '
        'fourth millennium BC, kept after opening as a record of who had taken what. At Uruk and Susa the same practice '
        'went hand in hand with clay tokens and the first written accounts. The sealed storehouse made the steward '
        'answerable and the thief visible.',
  strat='Adds gold and lowers crime in a city with a granary or storage pit; it fades once double-entry bookkeeping '
        'arrives.',
  icon='A low mud-brick storeroom door tied shut with cord, a lump of clay with a seal impression over the knot, sealed '
       'jars beside it. Mud brown, ochre, grey-green.')

# ---------------------------------------------------------------------- The Codex (Classical)
B(key='HZ_PARCHMENT_MAKER', kind='REG', name='Parchment Maker', tech='TECH_HZ_THE_CODEX', adv='ADVISOR_SCIENCE',
  obsolete='TECH_PRINTING_PRESS',
  gates=[('Bonus', 'BONUS_HIDE'),
         ('PrereqOrBuildings', blist(['BUILDING_BARTER_POST', 'BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']))],
  eff=[('CommerceChanges', commerce(1, 1, 1)), ('iHealth', -1)], extra=[], props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 3), ('GOLD', 2)], conquest=70,
  pedia='Parchment is skin, but not leather. The hide of a calf, sheep or goat is soaked in lime, stretched on a frame, '
        'scraped thin with a curved knife and dried under tension, which gives a smooth, tough sheet that takes ink on '
        'both sides and lasts for centuries. Pliny the Elder, citing Varro, told how a king of Egypt banned the export of '
        'papyrus and the rival library of Pergamon turned to skins instead, and the word parchment comes from the name of '
        'that city, although skins had been written on long before. The finest calfskin was called vellum. A large Bible '
        'could take the skins of a whole flock, so a parchment maker beside a city was a sign of a wealthy church, court '
        'or school.',
  strat='An early source of research, gold and education for a city with hides; paper and the printing press make it '
        'obsolete.',
  icon='A cream-coloured skin stretched on a square wooden frame with cords, a curved crescent knife hanging beside it. '
       'Cream, honey brown, steel grey.')

B(key='HZ_BINDERY', kind='REG', name='Bindery', tech='TECH_HZ_THE_CODEX', adv='ADVISOR_SCIENCE',
  gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_PARCHMENT_MAKER', 'BUILDING_PAPER_MAKER', 'BUILDING_FACTORY_PAPER',
                                      'BUILDING_ELECTRONIC_PAPER_MAKER']))],
  eff=[('CommerceChanges', commerce(0, 2, 1))], extra=[], props=[('EDUCATION', 4)], flav=[('SCIENCE', 4), ('CULTURE', 2)],
  conquest=70,
  pedia='A codex is only as good as its binding. Binders folded sheets into gatherings, sewed them through the fold onto '
        'cords or thongs and fixed boards of wood to front and back, covered with leather. Coptic craftsmen in Egypt were '
        'binding books this way by the fourth century, and the codices buried at Nag Hammadi at about that time still '
        'have their leather covers. The St Cuthbert Gospel, bound in decorated red leather in the early eighth century and '
        'laid in the saint\'s coffin, is the oldest European book whose original binding survives intact. Later binders '
        'worked for monasteries, universities and booksellers, adding clasps, tooling and gold, and the craft lives on '
        'wherever books are made by hand.',
  strat='A lasting source of research and education that never goes out of date; Stationers\' Hall needs several of them '
        'and makes each one better.',
  icon='A bookbinder\'s sewing frame with a half-sewn stack of folded sheets on its cords, a finished leather-bound book '
       'beside it. Warm brown, cream, red leather.')

B(key='HZ_ST_CATHERINES_LIBRARY', kind='WW', name="Saint Catherine's Library", tech='TECH_HZ_THE_CODEX',
  adv='ADVISOR_SCIENCE',
  gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BINDERY']))],
  eff=culture(4) + [('FreeSpecialistCounts', free_spec([('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_PRIEST', 1)]))],
  extra=[], gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)],
  flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  pedia='At the foot of Mount Sinai the Byzantine emperor Justinian built a walled monastery between 548 and 565, and monks '
        'have lived there ever since. Remote and protected by its walls, the monastery kept its books, in Greek, Syriac, '
        'Arabic, Georgian and Slavonic, so that its library is counted the oldest continuously operating library in the '
        'world and its collection of early codices is second only to the Vatican\'s. Most of the Codex Sinaiticus, a Greek '
        'Bible of the fourth century, lay there until 1859. In 1892 Agnes Smith Lewis found, beneath the text of a later book, '
        'a palimpsest of the Gospels in Syriac, one of the oldest known. The monastery has been a World Heritage Site '
        'since 2002.',
  strat='Gives a free scholar and a free monk, a great deal of education and a Great Scientist now and then; build it in '
        'a city with a Bindery.',
  icon='The fortified granite walls of a desert monastery at the foot of a bare red mountain, a bell tower rising inside. '
       'Sandstone, granite grey, deep blue sky.',
  splash='The walled Byzantine monastery of St Catherine in a narrow valley below the red granite slopes of Mount Sinai at '
         'morning. Inside, a vaulted library room with wooden shelves of bound codices and a monk turning the pages of a '
         'large parchment Bible.')

# ---------------------------------------------------------------------- Woodblock Printing (Medieval)
B(key='HZ_BLOCK_PRINTING_HOUSE', kind='REG', name='Block Printing House', tech='TECH_HZ_WOODBLOCK_PRINTING',
  adv='ADVISOR_CULTURE', obsolete='TECH_INDUSTRIALISM',
  gates=[('Bonus', 'BONUS_PAPER'), ('PrereqBonuses', bonus_or(['BONUS_WOOD', 'BONUS_PRIME_TIMBER', 'BONUS_BAMBOO']))],
  eff=[('CommerceChanges', commerce(0, 1, 3))], extra=[], props=[('EDUCATION', 5)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  conquest=70,
  pedia='A block printer\'s shop needed calligraphers, carvers, printers and a steady supply of paper. The text was written '
        'on thin paper and pasted face down on a smoothed block of pear or jujube wood; carvers cut away everything but '
        'the reversed characters, which were left standing in relief. The printer brushed ink over the block, laid a sheet '
        'on top and rubbed its back with a dry brush, pulling a great many impressions in a day. The printed sheets were '
        'folded and sewn into thread-bound books. Blocks were stored and printed again for generations, so a shop\'s stock '
        'of blocks was its capital. In Song China such shops gathered in towns like Jianyang in Fujian, which sold cheap '
        'editions across the empire.',
  strat='Brings culture, research and education to a city with paper and wood well before the printing press.',
  icon='A craftsman rubbing a sheet of paper laid over an inked wooden block with a flat brush, stacks of printed sheets '
       'beside him. Pale wood, black ink, cream paper.')

B(key='HZ_TRIPITAKA_KOREANA', kind='WW', name='Tripitaka Koreana', tech='TECH_HZ_WOODBLOCK_PRINTING',
  adv='ADVISOR_CULTURE',
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BLOCK_PRINTING_HOUSE']))],
  eff=culture(6) + [('GlobalCommerceModifiers', commerce(0, 0, 3))],
  extra=[], gp=('UNIT_PROPHET', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 7), ('RELIGION', 2)], nuke=True,
  pedia='In 1232 Mongol invaders burned the woodblocks of the Buddhist canon that the Korean kingdom of Goryeo had carved '
        'in the eleventh century. From 1237, with the court in refuge on Ganghwa Island, the kingdom carved the whole '
        'canon again, as an act of devotion and a plea for protection, and finished in about twelve years. The new set '
        'has more than 81,000 blocks of seasoned wood, each carved on both sides with the text in reverse, so carefully '
        'that scholars have found very few errors. Since 1398 the blocks have been kept at Haeinsa temple on Mount Gaya, '
        'in fifteenth-century halls whose ventilation and earthen floors have preserved the wood ever since. The halls '
        'became a World Heritage Site in 1995, and the blocks were added to the Memory of the World register in 2007.',
  strat='A great source of culture that also raises culture a little in every city; it needs a Block Printing House.',
  icon='Long wooden racks in a dim hall, filled with thousands of dark wooden printing blocks stacked on edge. Dark '
       'wood, warm lamplight, grey plaster.',
  splash='The long wooden depository halls of Haeinsa temple among pine-covered Korean mountains, with slatted windows. '
         'Inside, endless racks of dark carved woodblocks, and a monk lifting one block to read the reversed characters.')

# ---------------------------------------------------------------------- Tokens and Seals wonder (Ancient)
B(key='HZ_EANNA_ARCHIVE', kind='WW', name='Eanna Archive', tech='TECH_HZ_TOKENS_AND_SEALS', adv='ADVISOR_ECONOMY',
  obsolete='TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING',
  gates=[('iPrereqPopulation', 3), ('PrereqOrBuildings', blist(['BUILDING_HZ_SEALED_STOREHOUSE', 'BUILDING_SEAL_MAKER']))],
  eff=culture(3) + [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SEALED_STOREHOUSE', (1, 1)),
                                                            ('BUILDING_SEAL_MAKER', (1,))]))],
  extra=[], gp=('UNIT_MERCHANT', 2), props=[('EDUCATION', 5), ('TOURISM', 3)], flav=[('GOLD', 5), ('CULTURE', 3)],
  nuke=True,
  pedia='Eanna, the House of Heaven, was the sacred precinct of the goddess Inanna at Uruk in southern Mesopotamia, the '
        'largest city of the fourth millennium BC. German excavators working there from the late 1920s found among the '
        'foundations of its temples thousands of clay tablets from about 3300 to 3000 BC, the oldest large body of writing '
        'known. Almost all of them are accounts: rations of barley and beer for workers, herds of sheep and goats, fields '
        'and textiles, written in pictographic signs and numbers. A few are lists of words, copied to train scribes. '
        'Beside them lay cylinder seals, clay sealings and the bullae of the older token system. The archive shows writing '
        'born not from poetry or prayer but from the bookkeeping of a great temple household.',
  strat='Makes every Sealed Storehouse and Seal Maker you own more profitable and brings Great Merchants; build it where a '
        'storehouse or seal maker already stands.',
  icon='A small clay tablet covered in pictographic signs and round number marks, a cylinder seal lying on it. Reddish '
       'clay, dark grey stone.',
  splash='The great mud-brick temple terraces of Uruk at sunset, with tall columns covered in coloured clay cones. In a '
         'storeroom below, scribes press reeds into wet clay tablets while an official rolls a cylinder seal across a '
         'jar stopper.')

# ---------------------------------------------------------------------- Semaphore Lines (Renaissance)
B(key='HZ_SEMAPHORE_TOWER', kind='REG', name='Semaphore Tower', tech='TECH_HZ_SEMAPHORE_LINES', adv='ADVISOR_MILITARY',
  obsolete='TECH_RADIO',
  gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 0, 3)), ('iEspionageDefense', 5)], extra=[], props=[],
  flav=[('ESPIONAGE', 3), ('MILITARY', 2)], conquest=70,
  pedia='A Chappe station was a small stone house with a mast on its roof. At the top of the mast pivoted a long beam, the '
        'regulator, with a shorter arm at each end, all worked by cranks and ropes from the room below. Two operators kept '
        'watch through telescopes on the stations to either side, copied each position their neighbour showed and repeated '
        'it for the next. They did not know what the messages meant; only the officials at the ends of the line held the '
        'code books. On the first line the towers stood about fifteen kilometres apart on hills and church towers, and '
        'fog or darkness stopped all traffic. Several restored towers can still be visited in France.',
  strat='Brings espionage points and protects the city against enemy spies until radio makes it obsolete; several of '
        'them let you build the Chappe Telegraph Line.',
  icon='A small stone tower house on a hill with a tall mast on its roof carrying a crossbeam and two angled black arms. '
       'Grey stone, black wood, green hill.')

B(key='HZ_CHAPPE_TELEGRAPH_LINE', kind='WW', name='Chappe Telegraph Line', tech='TECH_HZ_SEMAPHORE_LINES',
  adv='ADVISOR_MILITARY',
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SEMAPHORE_TOWER'])),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_SEMAPHORE_TOWER', 3)]))],
  eff=culture(3) + [('iGlobalWarWearinessModifier', -25)],
  extra=[], gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('MILITARY', 4), ('ESPIONAGE', 3)], nuke=True,
  pedia='The first line of Claude Chappe\'s optical telegraph ran from Paris to Lille, the base of the armies on the '
        'northern frontier: fifteen stations over about two hundred kilometres, finished in the summer of 1794. On 15 '
        'August 1794 it brought the Convention the news that Le Quesnoy had been retaken from the Austrians, on the day '
        'it happened. The network then grew line by line until it joined the chief cities of France, and under Napoleon '
        'it reached into Italy, Germany and the Low Countries. Messages of state, news of battles and orders to prefects '
        'travelled along it, never private letters, and a law of 1837 made signalling at a distance a monopoly of the '
        'French state. The electric telegraph replaced it in the 1850s.',
  strat='Lowers war weariness in every city, because news from the front travels fast and under the state\'s control; it '
        'needs several Semaphore Towers in your empire.',
  icon='A row of semaphore towers on successive hilltops fading into the distance, the nearest with its arms raised. '
       'Grey stone, black arms, pale blue sky.',
  splash='A line of Chappe semaphore towers marching across the green hills of northern France in 1794, their black arms '
         'all set to the same position. In the foreground an operator in a tricolour cockade looks through a brass '
         'telescope while a second works the cranks.')

# ---------------------------------------------------------------------- Typewriter (Industrial)
B(key='HZ_TYPING_POOL', kind='REG', name='Typing Pool', tech='TECH_HZ_TYPEWRITER', adv='ADVISOR_ECONOMY',
  obsolete='TECH_PERSONAL_COMPUTERS',
  gates=[('Bonus', 'BONUS_TYPEWRITERS'), ('PrereqOrBuildings', blist(['BUILDING_OFFICIUM', 'BUILDING_MODERN_OFFICES']))],
  eff=[('CommerceChanges', commerce(2)), ('iMaintenanceModifier', -5)], extra=[], props=[],
  flav=[('GOLD', 4), ('PRODUCTION', 1)], conquest=75,
  pedia='As typewriters spread through offices in the 1880s and 1890s, large firms and government departments gathered '
        'their typists into one room. Letters were dictated to stenographers in shorthand, later onto wax cylinders, and '
        'returned from the pool typed, with carbon copies for the files. The pool turned correspondence into a production '
        'line, supervised and timed, and it employed mostly young women, for whom typing schools offered a respectable, '
        'paid career. Insurance companies, mail-order houses and ministries kept pools of dozens or hundreds of typists. '
        'The typing pool shrank in the late twentieth century, when personal computers and word processors let every '
        'office worker type their own letters.',
  strat='Lowers the upkeep of a city with offices and adds a little gold, until personal computers take its place.',
  icon='Rows of desks with black typewriters seen from above, sheets of white paper in each machine. Black, white and '
       'warm brown wood.')

B(key='HZ_STATIONERS_HALL', kind='NW', name="Stationers' Hall", tech='TECH_HZ_TYPEWRITER', adv='ADVISOR_CULTURE',
  gates=[('iPrereqPopulation', 5),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_BINDERY', 3), ('BUILDING_HZ_BLOCK_PRINTING_HOUSE', 2),
                                           ('BUILDING_HZ_TYPING_POOL', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_BINDERY', (0, 1, 1)),
                                              ('BUILDING_HZ_BLOCK_PRINTING_HOUSE', (0, 0, 2)),
                                              ('BUILDING_HZ_TYPING_POOL', (2,)),
                                              ('BUILDING_PRINTERS_WORKSHOP', (0, 0, 1))]))],
  extra=[], gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 5)], flav=[('CULTURE', 5), ('GOLD', 3)], nuke=False,
  pedia='In 1403 the City of London approved a guild of the men who wrote, bound and sold books, the stationers. A royal '
        'charter of 1557 gave the Company of Stationers control of printing in England: a new book was entered in the '
        'register kept at Stationers\' Hall, and for centuries the words Entered at Stationers\' Hall were the printed '
        'proof of a copyright. The Company bought a house near Ludgate Hill early in the seventeenth century; the Great '
        'Fire of 1666 destroyed it, and the hall was rebuilt by 1674. In 1937 the Company joined with the Newspaper '
        'Makers, and as the Stationers and Newspaper Makers it remains the livery company of writers, printers, '
        'publishers and the press.',
  strat='The capstone of the Word: it needs Binderies, Block Printing Houses and Typing Pools in your empire and adds '
        'research, culture or gold to every one of them, and culture to every Printer\'s Workshop.',
  icon='The stone front of a London livery hall with tall round-headed windows and a carved coat of arms over the door. '
       'Portland stone white, dark blue, gold.',
  splash='The panelled great hall of the Stationers\' Company in London, with carved oak screens, banners and tall windows. '
         'Members in gowns stand around a table where a clerk writes the title of a new book into a large leather register.')

# ---------------------------------------------------------------------- Packet Switching (Atomic)
B(key='HZ_PACKET_EXCHANGE', kind='REG', name='Packet Exchange', tech='TECH_HZ_PACKET_SWITCHING', adv='ADVISOR_SCIENCE',
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),
         ('PrereqOrBuildings', blist(['BUILDING_TELEPHONE_NETWORK', 'BUILDING_COMPUTER_NETWORK']))],
  eff=[('CommerceChanges', commerce(0, 5)), ('iTradeRoutes', 1)], extra=[], props=[('EDUCATION', 5)],
  flav=[('SCIENCE', 5), ('GOLD', 2)], conquest=75,
  pedia='Each node of a packet-switched network is a small computer that does nothing but forward traffic. On the ARPANET '
        'it was called an Interface Message Processor: a ruggedised minicomputer, built by the firm Bolt Beranek and '
        'Newman, which took messages from its host computers, cut them into packets, stored each one and passed it on to '
        'a neighbouring node, choosing the route from tables it updated itself as lines failed or filled up. Telephone '
        'companies later built public packet networks on the same principle, and the X.25 standard of 1976 let them '
        'interconnect. The exchange halls of these networks, rows of racks joined by leased lines, are the ancestors of '
        'the routers that carry Internet traffic today.',
  strat='Adds research, education and a trade route to a powered city with a telephone or computer network.',
  icon='A tall grey equipment cabinet with blinking lights and many cables running out of its top. Grey steel, green '
       'and amber lights.')

B(key='HZ_ARPANET', kind='WW', name='ARPANET', tech='TECH_HZ_PACKET_SWITCHING', adv='ADVISOR_SCIENCE',
  gates=[('iPrereqPopulation', 7), ('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_PACKET_EXCHANGE']))],
  eff=[('CommerceChanges', commerce(0, 10, 2)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('GlobalCommerceModifiers', commerce(0, 5))],
  extra=[], gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 8)], nuke=True,
  pedia='In 1966 the Advanced Research Projects Agency of the United States Defense Department decided to link the '
        'computers of the research centres it paid for, so that they could share scarce machines and programs. Bolt '
        'Beranek and Newman built the packet switches, and on 29 October 1969 a student at the University of California, '
        'Los Angeles, began to log in to a computer at the Stanford Research Institute: the system crashed after two '
        'letters, LO, and the full login worked about an hour later. By December four sites were joined, electronic mail '
        'appeared on the network in 1971, and in 1973 it crossed the sea to Norway and Britain. On 1 January 1983 the '
        'ARPANET changed over to the TCP/IP protocols, the day often counted as the birth of the Internet, and the network '
        'itself was retired in 1990.',
  strat='Raises research in every city of your empire and brings Great Scientists; it needs a Packet Exchange and a '
        'large, powered city.',
  icon='A small map of four dots, labelled only by colour, joined by straight lines into a simple network. White lines, '
       'deep blue background, four bright nodes.',
  splash='A university computer room of 1969 with a large blue-grey refrigerator-sized packet switch, a teleprinter and '
         'young programmers in shirtsleeves. On the wall, a hand-drawn diagram of four circles joined by lines.')

# ---------------------------------------------------------------------- Hypertext (Information)
B(key='HZ_WEB_PUBLISHING_HOUSE', kind='REG', name='Web Publishing House', tech='TECH_HZ_HYPERTEXT', adv='ADVISOR_CULTURE',
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'),
         ('PrereqOrBuildings', blist(['BUILDING_COMPUTER_NETWORK', 'BUILDING_HZ_PACKET_EXCHANGE']))],
  eff=[('CommerceChanges', commerce(2, 0, 6))], extra=[], props=[('EDUCATION', 5)],
  flav=[('CULTURE', 5), ('GOLD', 2)], conquest=75,
  pedia='Once anyone with a server could publish to the whole world, publishing on the web became a trade of its own. '
        'Newspapers, museums, universities and companies set up web departments in the mid-1990s: designers laid out '
        'pages in the hypertext markup language, editors kept them current and administrators kept the servers running. '
        'Small studios built sites for others, and magazines appeared that had no printed edition at all. Everything '
        'rested on the link, since any page could point to any other, and readers moved through a city\'s news, shops '
        'and archives by following them. A web publishing house is the printing shop of the hypertext age, and like the '
        'printers before it, it makes a city a place where words are made and sold.',
  strat='Adds culture, gold and education to a powered city that already has a computer network or a packet exchange.',
  icon='A computer monitor showing a web page with a picture, text columns and blue links, a stack of printed pages '
       'beside it. Blue, white, light grey.')

# ---------------------------------------------------------------------- Interplanetary Internet (Nanotech)
B(key='HZ_DEEP_SPACE_GROUND_STATION', kind='REG', name='Deep Space Ground Station', tech='TECH_HZ_INTERPLANETARY_INTERNET',
  adv='ADVISOR_SCIENCE',
  gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 12))], extra=[], props=[('EDUCATION', 5)], flav=[('SCIENCE', 6)], conquest=75,
  pedia='Talking to spacecraft across the Solar System needs very large dish antennas, receivers cooled close to absolute '
        'zero, and stations spread round the Earth so that one of them can always see any point in the sky. NASA\'s Deep '
        'Space Network, begun in 1958, does this with three complexes, at Goldstone in California, near Madrid and near '
        'Canberra, each with an antenna seventy metres across. In an interplanetary internet such stations become '
        'gateways: they hold the bundles of data that arrive from orbiters and colonies until the next link opens, pass '
        'them into the networks of Earth, and send commands, mail and news back out along the slow roads of light.',
  strat='A solid source of research for a powered city on Earth once the planets are linked.',
  icon='A huge white parabolic dish antenna on a steel mount, tilted up at a starry sky. White, steel grey, night blue.')

B(key='HZ_BUNDLE_RELAY_STATION', kind='REG', name='Bundle Relay Station', tech='TECH_HZ_INTERPLANETARY_INTERNET',
  adv='ADVISOR_SCIENCE', space=True, cost=5055, cats=SOL_WIDE,
  gates=[],
  eff=[('CommerceChanges', commerce(0, 12)), ('iHappiness', 1)], extra=[], props=[], flav=[('SCIENCE', 6)], conquest=66,
  pedia='A bundle relay station is a node of the delay-tolerant network built into a space city: a cluster of high-gain '
        'antennas and laser terminals with storage enough for weeks of traffic. When the link to Earth or to a '
        'neighbouring colony is open, it forwards every waiting bundle; when a planet or the Sun stands in the way, it '
        'keeps them and waits, as the protocol first worked out at the Jet Propulsion Laboratory intends. Mail, research '
        'data, music and news from home arrive minutes or hours late, but they arrive, and a remote colony never falls '
        'silent.',
  strat='Gives a space city research and a little contentment by keeping it in touch with the rest of the Solar System.',
  icon='A boxy relay satellite with two dish antennas and a small laser terminal, one dish pointing at a distant blue '
       'dot. White, gold foil, black space.')


# ====================================================================================== RE-HOMES (proposals)
REHOME = [
    ('BUILDING_SMOKE_SIGNALS', 'building', 'TECH_FIRE_MAKING', 'TECH_HZ_SIGNALING',
     'Smoke signals are the very subject of Signaling (smoke, fire, drum and horn signals); Signaling sits right after '
     'Fire Making. rehome_check.py: column 10 -> 11, nothing stranded. VERDICT: SAFE-LATER'),
    ('BUILDING_SEAL_MAKER', 'building', 'TECH_MAIL', 'TECH_HZ_TOKENS_AND_SEALS',
     'The seal maker is the craftsman of Tokens and Seals; seals are Mesopotamian, far older than the postal service of '
     'Mail. rehome_check.py: column 33 -> 25.5. VERDICT: SAFE-EARLIER'),
    ('BUILDING_FACTORY_TYPEWRITERS', 'building', 'TECH_MACHINE_TOOLS', 'TECH_HZ_TYPEWRITER',
     'A typewriter factory is exactly the subject of Typewriter; its AND requirement Journalism stays. rehome_check.py: '
     'column 64 -> 66, Typewriters bonus available from 66 instead of 64, 0 newly stranded. VERDICT: SAFE-LATER'),
    ('BUILDING_HZ_WORLD_WIDE_WEB', 'building', 'TECH_KNOWLEDGE_MANAGEMENT', 'TECH_HZ_HYPERTEXT',
     'The World Wide Web IS hypertext for everyone (1989-91), the plan\'s own note for Hypertext; named in the thread '
     'brief. rehome_check.py: column 89 -> 87.5. VERDICT: SAFE-EARLIER'),
]

# ====================================================================================== GREAT PEOPLE NAMES
GP = [
    ('UNIT_GREAT_GENERAL', 'Aeneas Tacticus', 'Greek writer on siege defence, 4th century BC; described fire signals and a water-clock signalling device'),
    ('UNIT_MERCHANT', 'William Caxton', 'about 1422-1492; English mercer who set up the first printing press in England, at Westminster in 1476'),
    ('UNIT_GREAT_STATESMAN', 'Feng Dao', '882-954; chief minister of several Five Dynasties courts who had the Confucian classics printed from woodblocks (932-953)'),
    ('UNIT_GREAT_ENGINEER', 'Wang Zhen', 'fl. 1290-1333; Yuan official who made wooden movable type and a revolving type table, described in his Nong Shu (1313)'),
    ('UNIT_MERCHANT', 'Aldus Manutius', 'about 1450-1515; Venetian printer-publisher of the Aldine Press, pocket octavo editions and italic type'),
    ('UNIT_GREAT_ENGINEER', 'Claude Chappe', '1763-1805; inventor of the French optical semaphore telegraph, first line Paris-Lille 1794'),
    ('UNIT_GREAT_ENGINEER', 'Christopher Latham Sholes', '1819-1890; Milwaukee printer, principal inventor of the Sholes and Glidden typewriter and the QWERTY keyboard'),
    ('UNIT_SCIENTIST', 'Vannevar Bush', '1890-1974; American engineer whose essay As We May Think (1945) described the memex, forerunner of hypertext'),
    ('UNIT_SCIENTIST', 'J. C. R. Licklider', '1915-1990; psychologist and ARPA research director whose 1963 memo on an Intergalactic Computer Network set the ARPANET in motion'),
    ('UNIT_SCIENTIST', 'Paul Baran', '1926-2011; RAND engineer, On Distributed Communications (1964), message-block switching'),
    ('UNIT_SCIENTIST', 'Donald Davies', '1924-2000; National Physical Laboratory, coined the word packet (1965) and built the NPL network'),
]

HINTS = [
    'The Bindery never goes out of date, and Stationers\' Hall, the capstone of the Word, needs several of them and adds '
    'research and culture to every one you own.',
    'Semaphore Towers bring espionage points and guard against spies, and with several of them in your empire you can '
    'build the Chappe Telegraph Line, which lowers war weariness in every city.',
]


# ====================================================================================== emit
def esc(s):
    return s.replace('&', 'and')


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


def cost_of(e):
    return e['cost'] if e.get('space') else earth_cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = e.get('space', False)
    kind = e['kind']
    L = [('Type', t)]
    if kind == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif kind == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if kind != 'REG':
        L += [('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1)]
    L.append(('PrereqTech', e['tech']))
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    if kind == 'REG':
        sizes = (1, 1, 1, 1) if space else (2, 1, 1, 1)
    else:
        sizes = (2, 0, 1, 1)
    L += [('iCost', cost_of(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    L += e.get('extra', [])
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if kind != 'REG':
        L.append(('iAsset', 10))
    L.append(('Flavors', flavors(e['flav'])))
    if kind == 'WW':
        L.append(('iConquestProb', 100))
    elif kind == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', e.get('conquest', 70)))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e.get('props'):
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    problems = []
    for x in TECHS:
        for f in ('quote', 'pedia', 'strat', 'icon'):
            s = x[f]
            if any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&[]\t\n'):
                problems.append('TECH %s %s: bad character' % (x['key'], f))
    for e in SPEC:
        for f in ('name', 'pedia', 'strat', 'icon', 'splash'):
            s = e.get(f, '')
            if any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&[]\t\n'):
                problems.append('%s %s: bad character' % (e['key'], f))
    print('technologies %d' % len(TECHS))
    for x in TECHS:
        t = 'TECH_HZ_' + x['key']
        print('  %-34s cc %-3s pedia %3d w  quote %3d ch  strat %2d w  %s' % (
            t, PLAN[t]['cost_col'], words(x['pedia']), len(x['quote']), words(x['strat']), x['eff'] or '-'))
    print('buildings %d (REG %d, WW %d, NW %d)' % (len(SPEC), sum(1 for e in SPEC if e['kind'] == 'REG'),
                                                   sum(1 for e in SPEC if e['kind'] == 'WW'),
                                                   sum(1 for e in SPEC if e['kind'] == 'NW')))
    for e in SPEC:
        print('  %-3s %-32s %-34s %6d  pedia %3d w  strat %2d w' % (
            e['kind'], e['key'], e['tech'], cost_of(e), words(e['pedia']), words(e['strat'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # building XML
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TW (round 7 "Tapestry"): the Word - signals, books, press and networks: %d buildings, '
           '%d World Wonders and the capstone National Wonder -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TW, 'Modules', 'Horizons', 'Horizons_TW_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # game text: technologies first, then buildings
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def entry(k, v):
        return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    for x in TECHS:
        t = 'TECH_HZ_' + x['key']
        base = 'TXT_KEY_' + t
        txt += entry(base, PLAN[t]['name'])
        txt += entry(base + '_PEDIA', x['pedia'])
        txt += entry(base + '_QUOTE', x['quote'])
        txt += entry(base + '_STRATEGY', x['strat'])
    for e in SPEC:
        base = 'TXT_KEY_BUILDING_' + e['key']
        txt += entry(base, e['name'])
        txt += entry(base + '_PEDIA', e['pedia'])
        txt += entry(base + '_STRATEGY', e['strat'])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TW, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TW_CIV4GameText.xml'), '\n'.join(txt))

    # techs_TW.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for x in TECHS:
        rows.append('\t'.join(('TECH_HZ_' + x['key'], x['adv'], x['flav'], x['eff'], x['qsrc'])))
    write(os.path.join(TW, 'techs_TW.tsv'), '\n'.join(rows) + '\n')

    # art_TW.tsv
    rows = ['id\tkind\tsubject\tbrief']
    for x in TECHS:
        t = 'TECH_HZ_' + x['key']
        rows.append('\t'.join(('hz_tech_' + x['key'].lower(), 'icon', 'technology: ' + PLAN[t]['name'],
                               x['icon'] + ' One bold emblem that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        label = {'REG': 'building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]
        rows.append('\t'.join((i, 'icon', '%s: %s' % (label, e['name']),
                               e['icon'] + ' Button: one bold subject, readable at 64 pixels; no text.')))
        if e['kind'] != 'REG':
            rows.append('\t'.join((i, 'splash', '%s: %s' % (label, e['name']),
                                   e['splash'] + ' Same painting as the icon, 720x480 splash; no text.')))
    write(os.path.join(TW, 'art_TW.tsv'), '\n'.join(rows) + '\n')

    # rehome_TW.tsv
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TW, 'rehome_TW.tsv'), '\n'.join(rows) + '\n')

    # gp_names_TW.tsv
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TW, 'gp_names_TW.tsv'), '\n'.join(rows) + '\n')

    # hints_TW.json
    write(os.path.join(TW, 'hints_TW.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: building XML, game text, techs_TW.tsv, art_TW.tsv (%d rows), rehome_TW.tsv, gp_names_TW.tsv, '
          'hints_TW.json' % (len(TECHS) + len(SPEC) + sum(1 for e in SPEC if e['kind'] != 'REG')))


if __name__ == '__main__':
    main()
