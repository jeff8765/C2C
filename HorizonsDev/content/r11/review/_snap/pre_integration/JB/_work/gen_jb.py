# -*- coding: ascii -*-
"""Generator for Horizons batch JB (round 11 "Grandeur"): projects of all ages, Classical to Transhuman.

    python gen_jb.py

ONE table (PROJECTS below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JB_CIV4ProjectInfo.xml               the projects (PROJECT_HZ_<NAME>)
  XML\\GameText\\Modules\\Horizons\\Horizons_JB_CIV4GameText.xml     name, pedia, strategy of each project
  art_JB.tsv                                                      icon + splash per project (id hz_proj_<name>)
  _work\\table_jb.md                                               the design table pasted into notes_JB.md
Edit here and re-run; never hand-edit the generated files. notes_JB.md is written by hand.

Rules (PRIMER 4.13, ENGINE_FACTS_R8_ENDGAME 4b / 8d, ROUND11_GUIDE 4.2, batch JA of round 8):
  * iCost = 8 x the house cost table (content\\r8\\cost_levels_r8.tsv, rule_REG) at the technology's cost_col, read at
    EVERY run: a round-11 technology from content\\r11\\TECH_PLAN_R11.tsv, a live one from content\\r7\\cost_columns.tsv.
  * A project whose home is a `must` technology of TECH_DRAFT_R11.tsv names a LIVE fallback ('fallback'); while the
    plan does not hold the draft technology the generator uses the fallback (technology AND price) and prints
    "FALLBACK: <project> -> <tech>". No provisional prices.
  * effects only from the short list (PRIMER 4.13): iGlobal/iWorld Happiness and Health, the four maintenance
    modifiers, CommerceModifiers, iWorldTradeRoutes, iTechShare, AnyonePrereqProject, PrereqProjects,
    MapCategoryTypes. No BonusProductionModifiers, no yields, no building prerequisites, no bSpaceship, no victory tags.
  * element order: JA's proven shape, new tags placed where C2C_CIV4GameInfoSchema.xml puts them (AnyonePrereqProject
    after TechPrereq, iTechShare after iCost, iDistanceMaintenanceModifier after iGlobalMaintenanceModifier).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
JB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(JB))
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')

USE_STRATEGY = True          # JA decision 7 (coordinator 2026-11-14): the pedia's Strategy panel
COST_MULT_PROJECT = 8
EARTH = ['MAPCATEGORY_EARTH']
EARTH_SPACE = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']   # destiny projects' set (DS DV DK DC)


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


ALL_PLAN = dict((d['type'], d) for d in read_tsv(PLAN))              # rounds 7, 8 and 11 (round-7/8 pack techs too)
PLAN_ROWS = dict((t, d) for t, d in ALL_PLAN.items() if d.get('round') == '11')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT))
LIVE_COLS = {}
for _d in read_tsv(COLS):
    if _d.get('cost_col', '').strip():
        LIVE_COLS[_d['type']] = int(float(_d['cost_col']))
REG = {}
for _d in read_tsv(LEVELS):
    if _d.get('cost_col', '').strip() and _d.get('rule_REG', '').strip():
        REG.setdefault(int(_d['cost_col']), int(_d['rule_REG']))
GRID_X = dict((d['type'], float(d['x_new'])) for d in read_tsv(GRID) if d.get('x_new', '').strip())
FALLBACKS = []


def home(p):
    """the technology the project is generated on: the draft home if the plan holds it, else the live fallback"""
    t = p['tech']
    if t in DRAFT_ROWS and t not in PLAN_ROWS:
        fb = p.get('fallback')
        if not fb:
            raise SystemExit('%s: %s is not in the plan and has no fallback' % (p['name'], t))
        if (p['name'], fb) not in FALLBACKS:
            FALLBACKS.append((p['name'], fb))
        return fb
    return t


def cost_col(tech):
    if tech in ALL_PLAN:
        return int(ALL_PLAN[tech]['cost_col'])
    return LIVE_COLS[tech]


def project_cost(tech):
    return COST_MULT_PROJECT * REG[cost_col(tech)]


def tech_col(tech):
    if tech in ALL_PLAN:
        return float(ALL_PLAN[tech]['x_new'])
    return GRID_X.get(tech)


def P(**k):
    k.setdefault('scope', 'world')                  # world = iMaxGlobalInstances 1, team = iMaxTeamInstances 1
    k.setdefault('commerce', (0, 0, 0, 0))          # gold, research, culture, espionage (percent in every own city)
    for x in ('happy', 'health', 'world_happy', 'world_health', 'world_trade', 'maint', 'distance', 'ncities',
              'connected', 'techshare'):
        k.setdefault(x, 0)
    k.setdefault('anyone', None)                    # AnyonePrereqProject: a project ANYONE must have completed
    k.setdefault('needs', [])                       # PrereqProjects of the OWN team: [(PROJECT_..., n)]
    k.setdefault('cats', EARTH)
    k.setdefault('fallback', None)
    return k


# =====================================================================================================================
# THE TABLE (eras in order; `era` is the era of the technology, checked by verify_jb.py)
# =====================================================================================================================
PROJECTS = [
    # ------------------------------------------------------------------------------------------------- Classical
    P(name='PINAKES', title='Pinakes of Callimachus', tech='TECH_HZ_ACADEMIES', era='CLASSICAL',
      techshare=3, commerce=(0, 5, 0, 0),
      pedia=("In the third century BC the Library of Alexandria, founded by the Ptolemies beside their Museum, "
             "gathered more books than any collection before it, and somebody had to be able to find them again. The "
             "poet and scholar Callimachus of Cyrene, who worked at the court of Ptolemy II, compiled the Pinakes, the"
             " Tables: a survey of the eminent authors of every branch of learning and of what they wrote. In 120 "
             "books he sorted the authors into classes such as rhetoric, law, epic, tragedy, comedy, lyric poetry, "
             "history, medicine and philosophy, listed them in alphabetical order, and gave for each a short life, the"
             " titles of the works and their opening words. The Pinakes are lost and known only from what later "
             "writers quoted, but they set the pattern of the library catalogue and the work of reference, and later "
             "scholars of the library brought them up to date."),
      strategy=("A world project: your civilization receives any technology already known to several civilizations you "
                "have met, and every city gains a little research."),
      icon=("A small stack of three papyrus scrolls with hanging parchment tags, beside a narrow writing tablet showing "
            "neat columns of lines. Papyrus cream, red ink, Alexandrian blue ground."),
      splash=("A long hall of the Library of Alexandria about 250 BC: wooden pigeonhole shelves full of papyrus rolls with "
              "dangling labels, a scholar in a white himation seated at a table writing lists on a long sheet, slaves "
              "carrying baskets of new rolls up from the harbour; through a colonnade the Pharos lighthouse and the "
              "sea. Warm sandstone, papyrus cream, deep blue sea.")),

    P(name='QIN_MEASURES', title='Qin Unification of Measures', tech='TECH_CURRENCY', era='CLASSICAL',
      commerce=(10, 0, 0, 0), ncities=-5,
      pedia=("When the state of Qin completed the conquest of its rivals in 221 BC, its king took the title of First "
             "Emperor and set out to make one realm of the many. The units of length, volume and weight, which had "
             "differed from state to state, were made uniform; so were the coins, the bronze Ban Liang, and the length of the axles of carts, so that wheels could run in the same ruts on every "
             "road. Under the chancellor Li Si a single form of the written characters, the small seal script, "
             "replaced the regional variants. Historians still debate how far the reform reached in practice, and the "
             "dynasty itself fell in 206 BC, but the ideal it set, one measure and one writing for all of China, "
             "long outlived it."),
      strategy=("A world project that adds gold in all your cities and makes running many cities a little cheaper."),
      icon=("A round bronze coin with a square hole lying on a squat bronze measuring cup engraved with rows of seal "
            "characters. Bronze green and gold on a deep red ground."),
      splash=("A government granary courtyard in the Qin empire, 221 BC: officials in black robes and tall caps check "
              "grain poured into an inscribed bronze measuring vessel, a scribe brushes characters on bamboo slips, "
              "stacks of round coins with square holes on a low table, carts with matched wheels waiting at the gate. "
              "Ochre earth, black lacquer, bronze greens.")),

    P(name='EDICTS_OF_ASHOKA', title='Edicts of Ashoka', tech='TECH_HZ_PROVINCIAL_ADMINISTRATION', era='CLASSICAL',
      happy=1, commerce=(0, 0, 5, 0),
      pedia=("Ashoka, the third ruler of the Maurya dynasty, governed most of the Indian subcontinent in the third "
             "century BC. After his conquest of Kalinga, in which by his own account a hundred thousand people were "
             "killed and a hundred and fifty thousand carried away, he turned to dhamma, a code of right conduct, and had "
             "his messages to his people cut into rock faces and polished stone pillars from Afghanistan to the south "
             "of India. More than thirty edicts survive, most in Prakrit in the Brahmi script, some in Kharosthi, Greek "
             "and Aramaic. They ask for kindness to servants and slaves, obedience to parents, restraint in the killing "
             "of animals and honour for the faiths of others, and they tell of wells dug, trees planted and medical "
             "care provided for people and animals. Their script was deciphered by James Prinsep in 1837, and the lion "
             "capital of the pillar at Sarnath is today the emblem of India."),
      strategy=("A world project that makes every one of your cities happier and adds a little culture."),
      icon=("A polished sandstone pillar topped by a capital of four lions sitting back to back, a spoked wheel on the "
            "abacus below them. Sandstone gold on a deep green ground."),
      splash=("A roadside in Maurya India in the third century BC: a tall polished stone pillar crowned by a lion "
              "capital rises above a crowd of villagers, monks in ochre robes and travellers with ox carts; an official "
              "reads aloud from the lines of script carved on its shaft, while beside the road stand a new well and a "
              "row of young banyan trees. Warm afternoon light, ochre and green.")),

    # ------------------------------------------------------------------------------------------------- Medieval
    P(name='ASSIZE_OF_BREAD_AND_ALE', title='Assize of Bread and Ale', tech='TECH_GUILDS', era='MEDIEVAL', scope='team',
      health=1, commerce=(5, 0, 0, 0),
      pedia=("Bread and ale were the daily food of medieval England, and their price was a matter of public order. The"
             " Assize of Bread and Ale, a statute of the thirteenth century whose exact date is uncertain, tied the weight of"
             " the farthing loaf to the price of wheat in the market, and the price of ale to the price of grain: when"
             " corn was cheap the loaf grew heavier, when it was dear the loaf shrank, and the baker's allowance "
             "stayed fixed. Local officers weighed loaves and tasted ale, and bakers or brewers who gave short measure"
             " were fined, with harsher punishment for those who offended again and again. The assize was enforced by "
             "towns and manorial courts for centuries and outlived the Middle Ages by far: in London it was abolished "
             "only at the beginning of the nineteenth century. Its idea, that the necessities of life should be honest"
             " in weight and fair in price, lives on in every inspector of weights and measures."),
      strategy=("A team project: every civilization may regulate its own markets once. It makes your cities healthier "
                "and adds a little gold."),
      icon=("A round loaf of bread and a wooden ale tankard balanced on the two pans of a simple iron beam scale. Warm "
            "browns, golden crust, iron grey on a parchment ground."),
      splash=("A medieval English market street about 1300: an ale-taster and a town officer weigh loaves on a beam "
              "scale at a baker's open shop front while townsfolk watch, a brewster offers a jug of ale, a pillory "
              "stands in the square behind, half-timbered houses and a church tower. Daylight, earth tones, "
              "whitewash and timber.")),

    P(name='ALFONSINE_TABLES', title='Alfonsine Tables', tech='TECH_HZ_NAKED_EYE_OBSERVATORIES', fallback='TECH_ALGEBRA',
      era='MEDIEVAL', commerce=(0, 10, 0, 0), distance=-10,
      pedia=("Alfonso X of Castile, called the Wise, who came to the throne in 1252, had works of science translated "
             "and written in Castilian. For him the Jewish "
             "astronomers Judah ben Moses ha-Kohen and Isaac ibn Sid drew up tables for computing the positions of the"
             " Sun, the Moon and the planets, building on the earlier Toledan Tables. Only their Castilian "
             "instructions survive; the tables themselves are known from a Latin version"
             " made in Paris after 1320, which became the standard astronomical tables of Europe for some three "
             "centuries and was first printed in 1483. Calendars, almanacs and horoscopes were reckoned from"
             " them in every country of Latin Christendom. Copernicus still worked with them, and only the Prutenic "
             "Tables of 1551, computed from his theory, began to take their place."),
      strategy=("A world project that raises research in all your cities and lowers the cost of governing cities far "
                "from your palace."),
      icon=("An open book with a grid of numbered columns, a brass astrolabe lying across its pages and a small Castle "
            "emblem above. Brass gold, vellum cream, deep red ground; no readable digits."),
      splash=("Toledo about 1270: in a vaulted scriptorium with horseshoe arches, a Jewish astronomer and a Christian "
              "scribe work side by side over large sheets of tables, an astrolabe and an armillary sphere on the table, "
              "while through an open window the evening planets shine above the roofs and the Tagus gorge. Warm "
              "lamplight, ochre stone, deep blue sky.")),

    P(name='YONGLE_ENCYCLOPEDIA', title='Yongle Encyclopedia', tech='TECH_PAPER', era='MEDIEVAL',
      commerce=(5, 5, 10, 0),
      pedia=("In 1403 the Yongle Emperor of the Ming ordered his scholars to gather into one work everything written "
             "in China on the classics, history, philosophy and literature, and on astronomy, geography, medicine, "
             "religion and the arts. A first version was presented the next year; enlarged by more than two thousand "
             "scholars, the finished encyclopedia of 1408 filled 22,937 rolls in 11,095 volumes,"
             " with some 370 million characters. It copied whole books and long passages rather than summaries, and so"
             " preserved many works that were later lost everywhere else. Too vast to print, it was kept in "
             "manuscript, and a second copy was made between 1562 and 1567. The original vanished, and the copy was "
             "scattered, looted and burned in the wars of the following centuries: fewer than four hundred volumes "
             "survive today, in libraries around the world."),
      strategy=("A world project that raises culture, research and gold in all your cities, and opens the way to the "
                "great compilations of later ages."),
      icon=("A tall stack of thick yellow-silk-bound Chinese volumes tied with ribbons, a brush and an inkstone beside "
            "it. Imperial yellow, ink black and vermilion on a pale jade ground."),
      splash=("Nanjing, 1407: a long hall with red pillars where hundreds of scholars in Ming robes and black gauze caps "
              "copy texts at rows of low tables, piles of books and scrolls between them, an official checks a finished "
              "volume bound in yellow silk. Lantern light, red lacquer, yellow silk, ink black.")),

    # ------------------------------------------------------------------------------------------------- Renaissance
    P(name='GREGORIAN_CALENDAR', title='Gregorian Calendar Reform', tech='TECH_ASTRONOMY', era='RENAISSANCE',
      anyone='PROJECT_HZ_JULIAN_CALENDAR', happy=1, commerce=(5, 5, 0, 0),
      pedia=("By the sixteenth century the Julian calendar had drifted ten days from the Sun, so that the spring "
             "equinox, on which the date of Easter depends, fell around 11 March. Pope Gregory XIII appointed a "
             "commission, which built on a proposal of the physician Aloysius Lilius, and the Jesuit mathematician "
             "Christopher Clavius explained and defended the result. The papal bull Inter gravissimas of 24 February "
             "1582 dropped ten days, so that Thursday 4 October 1582 was followed by Friday 15 October, and kept the "
             "leap day every fourth year except in century years not divisible by 400. Spain, Portugal, the Polish-"
             "Lithuanian Commonwealth and much of Italy changed at once; Protestant and Orthodox lands followed "
             "slowly, Great Britain and its colonies in 1752, Russia in 1918 and Greece in 1923. The Gregorian "
             "calendar is now the civil calendar of nearly the whole world."),
      strategy=("A world project that needs the Julian Calendar Reform, built by anyone, first. It makes your cities "
                "happier and adds gold and research."),
      icon=("A calendar page with a column of days in which a block of ten squares is crossed out, the papal keys small "
            "above it and a golden sun beside. Parchment cream, red and gold on deep blue."),
      splash=("Rome, 1582: in a frescoed hall of the Vatican a cardinal hands a sealed bull to a crowd of officials, "
              "while a Jesuit mathematician in black points at a large painted wheel of months and moon phases; through "
              "the windows the dome of a basilica under scaffolding. Gold, crimson and black, soft Roman light.")),

    P(name='BILLS_OF_MORTALITY', title='London Bills of Mortality', tech='TECH_HZ_POLITICAL_ARITHMETIC',
      fallback='TECH_HZ_PROBABILITY', era='RENAISSANCE', health=1, commerce=(0, 10, 0, 0),
      pedia=("From the plague years of the 1590s, the parish clerks of London counted the burials and christenings of "
             "every week and printed them as the Bills of Mortality: so many dead in each parish, and of what. The "
             "searchers, generally elderly women, viewed each body and reported the cause, from plague and consumption"
             " to old age. In 1662 the London haberdasher John Graunt published his Natural and Political Observations"
             " upon the bills, the first attempt to find laws in such numbers. He estimated the population of London, "
             "compared the city with the country, and drew up a first "
             "rough table of how many children out of a hundred would live to each age, and his little book stands at "
             "the beginning of statistics and demography. The last "
             "weekly bill was printed in 1858, when national registration had long since taken its place."),
      strategy=("A world project that makes all your cities healthier and raises their research."),
      icon=("A printed broadsheet with a black mourning border and tidy columns of tally marks, a small skull and an "
            "hourglass at its head. Paper white, ink black, a touch of red."),
      splash=("London, 1665: in a parish clerk's panelled room a printer pulls fresh weekly bills from a hand press, a "
              "gentleman in a periwig and plain coat studies one at a window with a quill and a notebook of figures; "
              "outside, a narrow street of timber houses and a church spire. Muted browns, grey light, black ink.")),

    P(name='SIKU_QUANSHU', title='Siku Quanshu', tech='TECH_HZ_ENCYCLOPEDISM', era='RENAISSANCE',
      anyone='PROJECT_HZ_YONGLE_ENCYCLOPEDIA', commerce=(0, 5, 15, 0),
      pedia=("In 1772 the Qianlong Emperor of the Qing ordered a collection of the best writings of China in the four "
             "traditional branches of learning, the classics, histories, masters and literary collections: the Four "
             "Treasuries of its name. Under the chief editor Ji Yun more than three hundred and sixty scholars worked "
             "for a decade, and the libraries of the empire were searched for its books. "
             "The first set, finished in 1782, held about three and a "
             "half thousand works in 36,381 volumes, every page copied by hand by nearly four thousand copyists. "
             "Seven sets were made. The same search served a literary inquisition: books judged hostile "
             "to the dynasty were altered or destroyed, nearly three thousand titles in all. Four of the seven sets "
             "survive."),
      strategy=("A world project that needs the Yongle Encyclopedia, built by anyone, first. It raises culture "
                "strongly, and research a little, in all your cities."),
      icon=("A set of four bound Chinese volumes, their covers in four colours: green, red, blue and grey, in a "
            "wooden case. Muted silks, sandalwood brown on cream."),
      splash=("Beijing, 1782: inside a two-storey library pavilion of dark wood, tall cabinets hold rows of book cases "
              "whose covers shine green, red, blue and grey; scholars in Qing robes with long queues check volumes "
              "against a catalogue while a courtier watches. Deep wood tones, coloured silks, soft daylight.")),

    # ------------------------------------------------------------------------------------------------- Industrial
    P(name='BALMIS_EXPEDITION', title='Balmis Expedition', tech='TECH_HZ_VACCINATION', era='INDUSTRIAL',
      health=1, world_health=1, commerce=(0, 0, 5, 0),
      pedia=("In 1803 the Spanish crown sent the physician Francisco Javier de Balmis to carry Edward Jenner's new "
             "smallpox vaccine to its empire overseas. No vial could keep the cowpox matter alive across the Atlantic, "
             "so the vaccine travelled in children: twenty-two orphan boys sailed from A Coruna on the corvette Maria "
             "Pita on 30 November 1803, and two at a time they were vaccinated from the blisters of the last, arm to "
             "arm. Isabel Zendal, the rectoress of their orphanage, cared for them on the voyage. The expedition "
             "vaccinated in Puerto Rico, Venezuela, Cuba and Mexico and set up boards to keep the vaccine alive there; "
             "Balmis then crossed the Pacific with Mexican children to the Philippines and took the vaccine on to Macao "
             "and Canton, while his deputy Jose Salvany led a party through the Andes until his death in 1810. It is "
             "remembered as the first international health expedition."),
      strategy=("A world project that makes every city in the world a little healthier, yours more than others, and "
                "adds a little culture."),
      icon=("A small sailing corvette on blue waves, above it a child's arm with a small vaccination mark, framed by a "
            "laurel. Navy blue, white sails, warm skin tone, laurel green."),
      splash=("The deck of a small Spanish corvette at sea in 1804: a physician in a dark coat vaccinates a young boy's "
              "arm with a lancet while a woman in a plain dress holds him, other boys in simple shirts sit along the "
              "rail, sailors work the rigging under full sails. Bright Atlantic light, blues and white.")),

    P(name='CARTE_DU_CIEL', title='Carte du Ciel', tech='TECH_HZ_ASTROPHOTOGRAPHY', fallback='TECH_PHOTOGRAPHY',
      era='INDUSTRIAL', commerce=(5, 10, 5, 0),
      pedia=("Photography gave astronomers a way to record the sky as it was, star by star, and in April 1887 an "
             "international congress called by Admiral Amedee Mouchez, director of the Paris Observatory, set out to "
             "photograph all of it. Some twenty observatories in Europe, the Americas, Africa and Australia each took "
             "a zone of the sky and photographed it with telescopes of the same design. One series of plates, reaching"
             " faint stars, was to be printed as the Carte du Ciel, the map of the sky; a second, of shorter "
             "exposures, gave the Astrographic Catalogue, the measured positions of millions of brighter stars. The "
             "measuring, much of it done by teams of women at the observatories, took far longer than anyone had "
             "planned: the last plates were taken in 1950, the catalogue was published in full only in 1964, and the "
             "map was never completed. Yet the old plates became a treasure, for compared with modern surveys they "
             "show how the stars have moved."),
      strategy=("A world project that raises research, and a little gold and culture, in all your cities."),
      icon=("A square glass photographic plate speckled with white star points and a fine grid of lines, held in a brass "
            "frame. Black, silver white and brass."),
      splash=("An observatory dome open at night in 1890: a long twin-tubed astrographic telescope points at the Milky "
              "Way, an astronomer in a dark coat changes a plate holder; below, in a lamplit room, women measure glass "
              "plates on measuring machines and write in ledgers. Deep blue night, warm lamp light, brass.")),

    P(name='POLAR_YEAR', title='First International Polar Year', tech='TECH_HZ_POLAR_EXPLORATION',
      fallback='TECH_METEOROLOGY', era='INDUSTRIAL', health=1, commerce=(5, 10, 0, 0),
      pedia=("The Austrian naval officer Karl Weyprecht, back from the Arctic voyage that discovered Franz Josef Land,"
             " argued in 1875 that races for the pole taught science little, and that the polar regions should instead"
             " be watched from many fixed stations at the same time. He died in 1881, but his idea, carried forward by"
             " Georg von Neumayer, became the first International Polar Year of 1882 to 1883. Eleven nations manned "
             "twelve stations around the Arctic and two in the sub-Antarctic, and for a year they recorded the "
             "weather, the magnetic field and the aurora at agreed hours, so that the readings could be compared. The polar year was repeated in 1932 to 1933 and grew into the "
             "International Geophysical Year of 1957 to 1958."),
      strategy=("A world project that raises research, adds a little gold and makes your cities a little healthier."),
      icon=("A small wooden observation hut with a tall weather mast and anemometer cups on snow, a green aurora curtain "
            "above. Snow white, aurora green, timber brown on night blue."),
      splash=("An Arctic research station in the winter of 1882: low wooden huts half buried in snow, a magnetic "
              "observatory tent and a weather mast, men in fur parkas reading instruments by lantern light at an agreed "
              "hour, a ship frozen into the ice of a fjord behind, green and violet aurora overhead. Cold blues, warm "
              "lanterns.")),

    P(name='BATHYMETRIC_CHART', title='General Bathymetric Chart of the Oceans', tech='TECH_HZ_OCEANOGRAPHY',
      era='INDUSTRIAL', commerce=(10, 5, 0, 0), distance=-5,
      pedia=("At the end of the nineteenth century the depths of the ocean were known only from scattered soundings, "
             "taken by paying out a weighted line until it touched bottom. In 1903 an international group of "
             "geographers and oceanographers, under the leadership of Prince Albert I of Monaco, himself a pioneer of "
             "oceanography, set out to draw one map of the depths of all the oceans, with common names for the "
             "features of the seafloor. The first General Bathymetric Chart of the Oceans was printed in 1905, its "
             "contours drawn boldly across vast stretches where no line had ever been dropped. Five paper editions "
             "followed as the echo sounders of the twentieth century filled in the blanks, and the chart came under "
             "the joint care of the International Hydrographic Organization and UNESCO's Intergovernmental "
             "Oceanographic Commission. Its digital grid remains the reference map of the seafloor."),
      strategy=("A world project that adds gold and a little research in all your cities and makes far-flung cities "
                "cheaper to run. It opens the way to the complete map of the seafloor."),
      icon=("A sheet of an ocean chart with blue depth contours deepening from light to dark, a sounding lead on its "
            "line lying across it. Ocean blues on cream paper, lead grey."),
      splash=("A chart room in Monaco about 1905: cartographers in waistcoats colour large sheets of an ocean map in "
              "deepening blues on long tables, a bearded prince in a naval cap inspects one; through tall windows a "
              "white steam yacht in the harbour and the blue Mediterranean. Bright Riviera light, blues and creams.")),

    P(name='LABOUR_CONFERENCE', title='First International Labour Conference',
      tech='TECH_HZ_INTERNATIONAL_ORGANIZATIONS', era='INDUSTRIAL', happy=1, world_happy=1,
      pedia=("The peace treaties of 1919 created an International Labour Organisation, so that the conditions of work "
             "would no longer be left to each country alone. Its first "
             "conference opened in Washington on 29 October 1919, and for the first time delegates of governments, "
             "employers and workers sat side by side to make international law. Within a month it adopted six "
             "conventions: the eight-hour day and forty-eight-hour week in industry, measures against unemployment, "
             "protection for women before and after childbirth, limits on night work for women and for young people, "
             "and a minimum age for work in industry. States ratified them one by one over the decades "
             "that followed, and the conference became a yearly parliament of labour that has since adopted nearly two"
             " hundred conventions, from forced labour to the safety of seafarers."),
      strategy=("A world project that makes every city in the world happier, and yours more than others."),
      icon=("Three hands of different sleeves, a worker's, an employer's and an official's, joined over a round table "
            "with a small balance scale. Navy, white and gold on a deep red ground."),
      splash=("Washington, autumn 1919: a crowded conference hall with a long horseshoe table, delegates in dark suits "
              "and a few workers' representatives in plainer coats listening to a speaker, typists and interpreters at "
              "side tables, flags hanging in a row without readable emblems. Warm wood, dark suits, golden light.")),

    # ------------------------------------------------------------------------------------------------- Atomic
    P(name='MARSHALL_PLAN', title='Marshall Plan', tech='TECH_APPLIED_ECONOMICS', era='ATOMIC',
      world_happy=1, commerce=(15, 0, 0, 0),
      pedia=("On 5 June 1947 the United States Secretary of State George C. Marshall, speaking at Harvard, "
             "proposed American help for the recovery of Europe, two years after the war. Sixteen countries answered "
             "by drawing up a joint programme, and on 3 April 1948 President Truman signed the act that created the "
             "European Recovery Program. In four years it sent some thirteen billion dollars in grants and loans, much "
             "of it as food, fuel, raw materials and machinery; the local money that governments received for the "
             "goods was spent on railways, power stations, ports and housing. Western Europe's production recovered, "
             "and the habit of planning together, in the Organisation for European Economic "
             "Co-operation, prepared the way for European integration. The Soviet Union refused to take part and kept "
             "the states of Eastern Europe out."),
      strategy=("A world project that adds much gold in all your cities and makes every city in the world a little "
                "happier."),
      icon=("A wooden shipping crate stencilled with a plain star, from which spill a sheaf of wheat, a gear wheel and a "
            "lump of coal. Pale timber, wheat gold, steel grey on sky blue."),
      splash=("A war-damaged European harbour in 1948: a freighter unloads sacks of grain and crates of machinery onto "
              "the quay, dockers stack them beside a train of freight wagons, behind them half-ruined warehouses "
              "covered in scaffolding where builders are at work. Grey morning light turning golden, no readable "
              "lettering.")),

    P(name='GEORGETOWN_DEMONSTRATION', title='Georgetown Demonstration', tech='TECH_HZ_MACHINE_TRANSLATION',
      fallback='TECH_HZ_INFORMATION_THEORY', era='ATOMIC', commerce=(0, 10, 0, 15),
      pedia=("On 7 January 1954 a team from Georgetown University and the computer maker IBM showed the "
             "press a machine translating Russian into English. An operator who knew no Russian punched sentences in "
             "transliteration onto cards, and an IBM 701 computer printed English versions of more than sixty of them, "
             "on chemistry, politics, law and military affairs. The system knew only some 250 words and six rules of "
             "grammar, and its sentences had been chosen to suit it, but the demonstration made headlines around the "
             "world, and its makers spoke of machine translation as a problem that might be solved within three to "
             "five years. Money flowed into the field in the United States and in the Soviet Union, eager to read each "
             "other's science. Twelve years later the ALPAC report of 1966 judged that useful automatic translation "
             "was still far away, and funding collapsed; the goal set at Georgetown took the rest of the century and "
             "new statistical and neural methods to approach."),
      strategy=("A world project that raises espionage strongly, and research too, in all your cities."),
      icon=("A punched card with rows of small holes, with a speech bubble of Cyrillic-like strokes on one side and of "
            "Latin-like strokes on the other, no readable letters. Buff card, black, blue."),
      splash=("New York, January 1954: in a bright computer room, a large grey mainframe with tape drives and a "
              "printer; a woman operator feeds punched cards, men in suits and press photographers with flash cameras "
              "crowd around a printout. Cool white light, steel grey cabinets, black suits.")),

    P(name='SIXTH_BUDDHIST_COUNCIL', title='Sixth Buddhist Council', tech='TECH_HZ_SELF_DETERMINATION',
      fallback='TECH_MINORITY_RIGHTS', era='ATOMIC', happy=1, commerce=(0, 0, 15, 0),
      pedia=("The Theravada tradition remembers great councils at which monks recited together, and checked, the "
             "teachings of the Buddha: the first soon after his passing, the fifth at Mandalay in 1871. Six years "
             "after Burma regained its independence, its government under Prime Minister U Nu convened a sixth. It "
             "opened in Yangon on 17 May 1954, in the Great Cave, a vast hall built in the form of a cave beside the "
             "Kaba Aye Pagoda, and some 2,500 learned monks from eight countries "
             "took part. Over two years they recited and checked the whole Pali canon together. The council closed on the full moon of "
             "May 1956, reckoned as the two thousand five hundredth year since the Buddha's passing, and its edition "
             "of the canon is known as the Chattha Sangayana, the text of the Sixth Recitation."),
      strategy=("A world project that raises culture strongly in all your cities and makes them happier."),
      icon=("A palm-leaf manuscript bundle and a printed book side by side on a low lacquered stand, a golden stupa "
            "spire behind them. Gold, saffron, deep red lacquer."),
      splash=("Yangon, 1954: the interior of a great artificial cave hall, its rough stone vault lit by lamps, rows of "
              "monks in saffron and maroon robes seated on a long stepped platform reciting, lay people in white "
              "listening behind them, a golden pagoda glimpsed through the entrance. Warm gold, saffron, stone grey.")),

    # ------------------------------------------------------------------------------------------------- Information
    P(name='RINDERPEST_ERADICATION', title='Rinderpest Eradication', tech='TECH_HZ_LIVESTOCK_GENOMICS',
      fallback='TECH_GENETIC_BIOCHEMISTRY', era='INFORMATION', world_health=1, commerce=(10, 0, 0, 0),
      pedia=("Rinderpest, the cattle plague, is a viral disease of cattle, buffalo and many wild hoofed animals. For "
             "thousands of years it followed armies and traders across Eurasia, killing herds and leaving famine "
             "behind it. When it reached Africa it swept across the continent and"
             " killed most of the cattle in its path, with countless wild animals, and "
             "the herding peoples who lived from the herds starved. The veterinary scientist Walter "
             "Plowright developed a vaccine grown in tissue culture. From 1994 the Global Rinderpest "
             "Eradication Programme joined vaccination with careful surveillance and the trust of pastoral "
             "communities, who learned to recognise and report the disease. The last known case was found in Kenya in "
             "2001, and in 2011 the world declared rinderpest eradicated: the second disease, after smallpox, ever "
             "wiped out by human effort."),
      strategy=("A world project that adds gold in all your cities and makes every city in the world a little "
                "healthier."),
      icon=("The head of a long-horned cow above a small vaccine vial, inside a green laurel ring. Earth brown, white, "
            "green on a sky blue ground."),
      splash=("A dry savanna in East Africa about 1995: herders in bright cloths gather a herd of long-horned cattle at "
              "a wooden pen, a veterinary team kneels by a cool box giving vaccinations, a four-wheel drive vehicle and "
              "acacia trees behind, wildebeest grazing in the distance. Golden grass, red earth, blue sky; no "
              "logos.")),

    P(name='OTTAWA_TREATY', title='Ottawa Treaty', tech='TECH_DISASTER_ROBOTS', era='INFORMATION',
      world_happy=1, commerce=(0, 0, 10, 0),
      pedia=("Anti-personnel mines were laid by the tens of millions in the wars of the twentieth century, and they "
             "went on killing and maiming civilians, many of them children, long after the fighting had stopped. In "
             "1992 six non-governmental organisations founded the International Campaign to Ban Landmines; with the "
             "International Committee of the Red Cross and a group of like-minded governments it pressed for a ban "
             "outside the usual forums of disarmament, and in 1996 Canada challenged the world to sign a treaty within"
             " a year. The Convention on the Prohibition of the Use, Stockpiling, Production and Transfer of Anti-"
             "Personnel Mines and on their Destruction was adopted at Oslo on 18 September 1997, signed at Ottawa that"
             " December and entered into force on 1 March 1999. Its parties promised to destroy their stockpiles, "
             "clear their minefields and help survivors. Most of the world's states joined; several great military "
             "powers never did, and five states on the borders of Russia withdrew in 2025 and 2026."),
      strategy=("A world project that makes every city in the world happier and adds culture in all your own."),
      icon=("A pair of hands holding a young green sprout growing from cleared earth, a small red-and-white warning "
            "marker lying flat on the ground beside it. Green, earth brown, red and white."),
      splash=("A cleared field at the edge of a village: deminers in protective visors and blue vests work a marked "
              "lane with metal detectors, red-and-white warning posts at the edge, behind them farmers already "
              "ploughing land returned to use and children walking to school along a safe path. Soft morning light; "
              "no logos.")),

    P(name='SEABED_2030', title='Seabed 2030', tech='TECH_UNMANNED_NAVAL_VEHICLES', era='INFORMATION',
      anyone='PROJECT_HZ_BATHYMETRIC_CHART', distance=-5, commerce=(5, 15, 0, 0),
      pedia=("Long after the first chart of the ocean depths, most of the floor of Earth's ocean was still known only "
             "roughly, from satellite measurements of the shape of the sea surface. In the middle of the 2010s the programme of the General Bathymetric Chart of the Oceans"
             " and the Nippon Foundation set up Seabed 2030, with the aim of a complete and freely available map of "
             "the whole ocean floor by 2030. It does little surveying of its own: regional centres gather depth "
             "soundings from research ships, navies, cable layers, fishing boats, uncrewed survey craft and "
             "volunteers, and fit them into a single global grid. When it began, only about one part in seventeen of "
             "the seafloor had been mapped to modern standards; by 2025 more than a quarter had. The map serves "
             "tsunami warnings and climate models, the laying of cables, the safety of ships and the study of life on "
             "the seabed."),
      strategy=("A world project that needs the General Bathymetric Chart, built by anyone, first. It raises research "
                "strongly, adds gold and makes distant cities cheaper to run."),
      icon=("A seafloor relief in rainbow depth colours, mountains and trenches, seen at an angle, with a small uncrewed "
            "survey boat above it sending a fan of sonar lines down. Blues, greens, warm yellows."),
      splash=("The open ocean at dawn: a small orange uncrewed survey vessel and a research ship send fans of sonar "
              "beams into the water; below the surface the beams reveal a sharply coloured relief of seamounts and a "
              "deep trench, fading into dark unmapped blue at the edges. Dawn pink sky, ocean blues, rainbow relief.")),

    P(name='MARS_SAMPLE_RETURN', title='Mars Sample Return', tech='TECH_PLANETARY_EXPLORATION', era='INFORMATION',
      happy=1, commerce=(0, 15, 0, 0),
      pedia=("Meteorites from Mars have reached the Earth by chance, but no piece of Mars has ever been brought back "
             "on purpose from a known place. The American rover Perseverance, which landed in Jezero Crater on 18 "
             "February 2021, was built to begin the task: it drills cores from rocks laid down in an ancient lake and "
             "river delta and seals them in tubes, and from December 2022 it left ten of them on the crater floor as a"
             " reserve. A return campaign planned by NASA with the European Space Agency would gather "
             "the tubes, launch them into orbit around Mars in a small rocket and carry them home, so that "
             "laboratories with instruments far too large to fly could search them for signs of past life; its "
             "estimated cost climbed from about seven to some eleven billion dollars, and its plans were argued over "
             "for years. Whichever mission finally comes for them, the sealed tubes wait on Mars."),
      strategy=("A world project that raises research strongly in all your cities and makes them a little happier."),
      icon=("A small sealed metal sample tube with a red core inside, standing on red Martian soil with a pale sky "
            "behind. Rust red, titanium silver, butterscotch sky."),
      splash=("Jezero Crater on Mars: a six-wheeled rover beside a cluster of small sealed sample tubes lying on the "
              "red ground, a small rocket lander on the horizon, a dust-pale sky with a tiny blue Earth as an evening "
              "star. Rust reds, butterscotch sky, silver metal.")),

    # ------------------------------------------------------------------------------------------------- Nanotech
    P(name='HUMAN_CELL_ATLAS', title='Human Cell Atlas', tech='TECH_REGENERATIVE_MEDICINE', era='NANOTECH',
      health=1, commerce=(0, 15, 0, 0),
      pedia=("The human body is built of tens of trillions of cells, and for most of the history of biology they were "
             "sorted by what a microscope could show. Methods that read the genes switched on in single cells, one at "
             "a time, made a far finer map possible, and in 2016 scientists from many countries founded the Human Cell"
             " Atlas, an open consortium to chart every type of cell in the body: where it lies, what it does, and how"
             " it changes from the embryo to old age and in disease. More than three thousand six hundred researchers "
             "in over a hundred countries joined, sharing their data freely. In November 2024 more than forty of their"
             " studies were published together as first drafts of atlases of the body's organs and tissues. A complete"
             " atlas would do for medicine what the genome did for genetics: give a common map against which a sick "
             "cell can be compared with a healthy one."),
      strategy=("A world project that raises research strongly in all your cities and makes them healthier."),
      icon=("A human silhouette filled with a mosaic of small coloured cell shapes, like a map with regions. Soft "
            "pinks, blues and greens on white."),
      splash=("A bright laboratory of the near future: researchers at screens showing a glowing three-dimensional map "
              "of a human body built of millions of coloured dots, each a cell; robotic sequencers hum along one wall, "
              "a microscope image of tissue projected beside them. Clean white light, vivid data colours.")),

    P(name='EARTH_MICROBIOME', title='Earth Microbiome Project', tech='TECH_DESIGNER_MICROBIOLOGY', era='NANOTECH',
      world_health=1, commerce=(0, 15, 0, 0),
      pedia=("Most of the living things on Earth are too small to see: bacteria, archaea and other microbes in soil, "
             "water and air and in the bodies of plants and animals. The Earth Microbiome Project was founded in 2010 "
             "as a crowd-sourced effort: scientists everywhere were invited to send in samples from their own studies,"
             " which were collected, sequenced and analysed by the same standard methods, reading the DNA of the "
             "microbes they held, so that the results could be compared across the whole planet. Its first great "
             "analysis combined tens of thousands of samples from dozens of studies of soils, "
             "waters, sediments and the bodies of animals and plants, and showed how microbial communities are shaped "
             "by the places they live. Its open methods became a standard of the field and its catalogue a reference "
             "for the study of soils, crops, climate and health."),
      strategy=("A world project that raises research strongly in all your cities and makes every city in the world a "
                "little healthier."),
      icon=("A petri dish holding a small globe whose continents are made of coloured microbe colonies. Agar amber, "
            "bacterial blues, greens and pinks on white."),
      splash=("A montage of sampling sites joined into one scene: a scientist in waders takes soil from a riverbank, "
              "another fills a vial at a steaming hot spring, a diver collects a sponge, and in the centre rows of "
              "small sample tubes in a rack glow with coloured labels. Natural greens and blues, bright lab white.")),

    # ------------------------------------------------------------------------------------------------- Transhuman
    P(name='LASER_BROOM', title='Laser Broom', tech='TECH_HZ_ORBITAL_DEBRIS_REMEDIATION', era='TRANSHUMAN',
      cats=EARTH_SPACE, maint=-10, commerce=(15, 0, 0, 0),
      pedia=("Fragments of old rockets and satellites crowd the orbits near the Earth, and even a small piece, "
             "striking at several kilometres a second, can do great damage to a spacecraft. The pieces between about "
             "one and ten centimetres are the hardest problem: too small to track and capture one by one, too large to"
             " shield against. In the 1990s a study called ORION examined a remedy: a powerful pulsed laser on the "
             "ground, following each fragment as it passed overhead and vaporising a thin layer of its surface, so "
             "that the recoil of the vapour lowered its orbit until it fell into the atmosphere and burned up. Later "
             "studies proposed lasers in orbit that could sweep far more of the sky. The laser broom has remained a "
             "proposal; it would need trust and rules shared by every spacefaring nation, since a beam strong enough "
             "to nudge debris could also blind a satellite."),
      strategy=("A world project that adds much gold in all your cities and lowers their maintenance. It can be built "
                "on Earth or in space."),
      icon=("A thin green laser beam striking a small tumbling metal fragment against the curve of the Earth, the "
            "fragment trailing a puff of vapour. Black space, blue Earth, bright green beam."),
      splash=("Night on a high mountain: a large laser telescope dome fires a thin green beam into a starry sky, where "
              "far above the curve of the Earth a cloud of glinting debris fragments drifts; one fragment glows where "
              "the beam strikes it and begins to fall. Deep blue night, green beam, silver debris.")),

    P(name='LISA', title='Laser Interferometer Space Antenna', tech='TECH_UNIFICATION_PHYSICS', era='TRANSHUMAN',
      cats=EARTH_SPACE, commerce=(0, 20, 10, 0),
      pedia=("Gravitational waves, ripples in space-time foretold by Einstein's theory of gravity, can now be caught "
             "by detectors on the ground, but these hear only the higher notes; the "
             "slow waves of giant black holes at the hearts of galaxies, and of close pairs of stars in our own galaxy, "
             "need a detector millions of kilometres across. The Laser Interferometer Space Antenna is to be three "
             "spacecraft flying in a triangle with sides of 2.5 million kilometres, trailing the Earth around the Sun "
             "and exchanging laser beams to measure changes in their distance smaller than an atom. The LISA "
             "Pathfinder mission of 2015 to 2017 showed that test masses could be kept in almost perfect free fall. "
             "The European Space Agency adopted the mission in January 2024, with NASA as its partner, for launch in "
             "the 2030s."),
      strategy=("A world project that raises research strongly, and culture too, in all your cities. It can be built "
                "on Earth or in space."),
      icon=("Three small golden spacecraft at the corners of a large triangle of thin red laser lines, with faint "
            "ripple circles spreading behind. Black space, gold, red beams, blue ripples."),
      splash=("Deep space behind the Earth: three gold and white spacecraft far apart, joined by fine red laser beams "
              "into a huge triangle; beyond them two black holes spiral together, sending out rippling rings that bend "
              "the starlight. The small blue Earth and the bright Sun in the distance. Black, gold, red and blue.")),

    P(name='ENCELADUS_ORBILANDER', title='Enceladus Orbilander', tech='TECH_HZ_OCEAN_WORLDS', era='TRANSHUMAN',
      cats=EARTH_SPACE, happy=1, commerce=(0, 20, 5, 0),
      pedia=("In 2005 the Cassini spacecraft found jets of water vapour and ice grains rising from long cracks near "
             "the south pole of Enceladus, a small moon of Saturn, fed by an ocean beneath its icy crust. On later "
             "passes it flew through the plume and found salts, silica and organic molecules: an ocean with the "
             "chemistry that life might use, spraying samples of itself into space. The Enceladus Orbilander, a "
             "mission concept studied for NASA and published in 2020, would orbit the moon for about a year and a "
             "half, sampling the plume as it flew, and then land to study fresh plume material on the surface for "
             "about two years, searching for signs of life. In 2022 the decadal survey of planetary science in the "
             "United States ranked it second among the great flagship missions of the coming years, after an orbiter "
             "and probe for Uranus."),
      strategy=("A world project that raises research strongly in all your cities, adds a little culture and makes "
                "them happier. It can be built on Earth or in space."),
      icon=("A small white moon with blue tiger-stripe cracks at its pole and a fountain of ice spray, a tiny lander "
            "with legs descending toward it. White, ice blue, black space, Saturn's rings faint behind."),
      splash=("The south pole of Enceladus: a spindly lander with legs and a dish antenna rests on bright blue-white "
              "ice beside a long fissure from which a tall plume of glittering ice jets rises into black space, the "
              "huge ringed disc of Saturn low on the horizon. Ice blue, white, gold sunlight.")),
]


# =====================================================================================================================
# writers
# =====================================================================================================================
def ptype(p):
    return 'PROJECT_HZ_' + p['name']


def art_id(p):
    return 'hz_proj_' + p['name'].lower()


def button(p):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % art_id(p)


def movie(p):
    # house convention (PJ, JA, build_art.movie_suffix): ART_DEF_MOVIE_ + the Type without PROJECT_
    return 'ART_DEF_MOVIE_' + ptype(p)[len('PROJECT_'):]


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def project_xml(p):
    t = ptype(p)
    tech = home(p)
    o = []
    a = o.append
    a('\t\t<ProjectInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    if USE_STRATEGY:
        a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<MapCategoryTypes>')
    for c in p['cats']:
        a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % c)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<TechPrereq>%s</TechPrereq>' % tech)
    if p['anyone']:
        a('\t\t\t<AnyonePrereqProject>%s</AnyonePrereqProject>' % p['anyone'])
    if p['scope'] == 'world':
        a('\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>')
    elif p['scope'] == 'team':
        a('\t\t\t<iMaxTeamInstances>1</iMaxTeamInstances>')
    else:
        raise SystemExit('%s: scope must be world or team' % t)
    a('\t\t\t<iCost>%d</iCost>' % project_cost(tech))
    if p['techshare']:
        a('\t\t\t<iTechShare>%d</iTechShare>' % p['techshare'])
    if p['maint']:
        a('\t\t\t<iGlobalMaintenanceModifier>%d</iGlobalMaintenanceModifier>' % p['maint'])
    if p['distance']:
        a('\t\t\t<iDistanceMaintenanceModifier>%d</iDistanceMaintenanceModifier>' % p['distance'])
    if p['ncities']:
        a('\t\t\t<iNumCitiesMaintenanceModifier>%d</iNumCitiesMaintenanceModifier>' % p['ncities'])
    if p['connected']:
        a('\t\t\t<iConnectedCityMaintenanceModifier>%d</iConnectedCityMaintenanceModifier>' % p['connected'])
    if p['needs']:
        a('\t\t\t<PrereqProjects>')
        for pt, n in p['needs']:
            a('\t\t\t\t<PrereqProject>')
            a('\t\t\t\t\t<ProjectType>%s</ProjectType>' % pt)
            a('\t\t\t\t\t<iNeeded>%d</iNeeded>' % n)
            a('\t\t\t\t</PrereqProject>')
        a('\t\t\t</PrereqProjects>')
    if p['health']:
        a('\t\t\t<iGlobalHealth>%d</iGlobalHealth>' % p['health'])
    if p['happy']:
        a('\t\t\t<iGlobalHappiness>%d</iGlobalHappiness>' % p['happy'])
    if p['world_happy']:
        a('\t\t\t<iWorldHappiness>%d</iWorldHappiness>' % p['world_happy'])
    if p['world_health']:
        a('\t\t\t<iWorldHealth>%d</iWorldHealth>' % p['world_health'])
    if p['world_trade']:
        a('\t\t\t<iWorldTradeRoutes>%d</iWorldTradeRoutes>' % p['world_trade'])
    cm = trim(p['commerce'])
    if cm:
        a('\t\t\t<CommerceModifiers>')
        for v in cm:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceModifiers>')
    a('\t\t\t<MovieDefineTag>%s</MovieDefineTag>' % movie(p))
    a('\t\t\t<Button>%s</Button>' % button(p))
    a('\t\t</ProjectInfo>')
    return '\n'.join(o)


def projects_file():
    head = ("<?xml version='1.0' encoding='UTF-8'?>\n"
            "<!-- Horizons module, batch JB (round 11 \"Grandeur\"): projects of all ages. Generated by "
            "_work/gen_jb.py - do not edit by hand. -->\n"
            '<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">\n'
            '\t<ProjectInfos>\n')
    body = '\n'.join(project_xml(p) for p in PROJECTS)
    return head + body + '\n\t</ProjectInfos>\n</Civ4ProjectInfo>\n'


def text_entries():
    out = []
    for p in PROJECTS:
        t = ptype(p)
        out.append(('TXT_KEY_' + t, p['title']))
        out.append(('TXT_KEY_%s_PEDIA' % t, p['pedia']))
        if USE_STRATEGY:
            out.append(('TXT_KEY_%s_STRATEGY' % t, p['strategy']))
    return out


def text_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch JB (round 11 "Grandeur"): texts of the projects. Generated by _work/gen_jb.py '
         '- do not edit by hand. -->',
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        for ch in '&<>%':
            if ch in v:
                raise SystemExit('%s: character %r is not allowed in a text' % (k, ch))
        o.append('\t<TEXT>')
        o.append('\t\t<Tag>%s</Tag>' % k)
        o.append('\t\t<English>%s</English>' % v)
        o.append('\t</TEXT>')
    o.append('</Civ4GameText>')
    return '\n'.join(o) + '\n'


def art_file():
    o = ['id\tkind\tsubject\tbrief']
    for p in PROJECTS:
        o.append('%s\ticon\t%s (project)\t%s' % (art_id(p), p['title'], p['icon']))
        o.append('%s\tsplash\t%s (project)\t%s' % (art_id(p), p['title'], p['splash']))
    return '\n'.join(o) + '\n'


def effect_words(p):
    w = []
    for v, n in zip(p['commerce'], ('gold', 'research', 'culture', 'espionage')):
        if v:
            w.append('%+d percent %s' % (v, n))
    if p['happy']:
        w.append('%+d happiness' % p['happy'])
    if p['health']:
        w.append('%+d health' % p['health'])
    if p['maint']:
        w.append('%+d percent maintenance' % p['maint'])
    if p['distance']:
        w.append('%+d percent distance maintenance' % p['distance'])
    if p['ncities']:
        w.append('%+d percent number-of-cities maintenance' % p['ncities'])
    if p['connected']:
        w.append('%+d percent connected-city maintenance' % p['connected'])
    s = ', '.join(w) + ' in all own cities' if w else ''
    if p['techshare']:
        s += ('; ' if s else '') + 'tech share %d (a technology known by %d met teams)' % (p['techshare'], p['techshare'])
    if p['world_health']:
        s += ('; ' if s else '') + '%+d health in every city in the world' % p['world_health']
    if p['world_happy']:
        s += ('; ' if s else '') + '%+d happiness in every city in the world' % p['world_happy']
    if p['world_trade']:
        s += ('; ' if s else '') + '%+d trade route in every city in the world' % p['world_trade']
    return s


def table_md():
    o = ['| Type | name | technology (era, new-grid column, cost column) | iCost | scope | needs | effect |',
         '|---|---|---|---|---|---|---|']
    for p in PROJECTS:
        tech = home(p)
        note = '' if tech == p['tech'] else ' [fallback for %s]' % p['tech']
        needs = (p['anyone'] or '').replace('PROJECT_HZ_', 'anyone: ')
        o.append('| %s | %s | %s%s (%s, x%s, cost col %d) | %d | %s | %s | %s |'
                 % (ptype(p), p['title'], tech, note, p['era'], tech_col(tech), cost_col(tech), project_cost(tech),
                    p['scope'], needs, effect_words(p)))
    return '\n'.join(o) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')            # raises on any non-ASCII character
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    write(os.path.join(JB, 'Modules', 'Horizons', 'Horizons_JB_CIV4ProjectInfo.xml'), projects_file())
    write(os.path.join(JB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_JB_CIV4GameText.xml'), text_file())
    write(os.path.join(JB, 'art_JB.tsv'), art_file())
    write(os.path.join(HERE, 'table_jb.md'), table_md())
    for name, fb in FALLBACKS:
        print('FALLBACK: %s -> %s' % (name, fb))
    print('gen_jb: %d projects, %d text keys, %d art rows (USE_STRATEGY %s)'
          % (len(PROJECTS), len(text_entries()), 2 * len(PROJECTS), USE_STRATEGY))


if __name__ == '__main__':
    main()
