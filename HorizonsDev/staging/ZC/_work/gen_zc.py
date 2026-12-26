# -*- coding: utf-8 -*-
"""gen_zc.py - single source of truth for Horizons batch ZC (round 7 "Tapestry": stories of six threads).

Eighteen true stories (random event triggers, three choices each), three for each of the threads TW (the Word),
TU (the Lamp), TB (the Naturalist), TE (the Engine), TO (the Orbit) and TD (the Deep).  Each story requires ONE
technology of its thread (TECH_HZ_*, content/r7/TECH_PLAN_R7.tsv) and tells the moment that technology changed
somebody's life, as if it happened now to the player's people.  Writes, relative to the batch folder (the parent of
this _work folder):
    Modules/Horizons/Horizons_ZC_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZC_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZC_CIV4GameText.xml
    art_ZC.tsv, notes_ZC.md

Pattern (ROUND7_GUIDE.md "Stories"; derived from staging/AV/_work/gen_av.py, round 6):
  * Type EVENTTRIGGER_HZ_ZC_E<nn>_<NAME>, <nn> = era number of the story's technology (the pacer reads it);
    choices EVENT_HZ_ZC_E<nn>_<NAME>_1..3;
  * iWeight -1, not recurring, PythonCanDo hzTapestryStoryTurn (batch TX's stateless pacer: a story fires only on
    its own turn slot, game turn % (8 x stories of its era) == 8 x its rank in the era);
  * AndPreReqs = the one technology; ObsoleteTechs = the gateway technology two eras later (none for eras 09, 10);
  * bPickCity 1 + iMinPopulation (by era); the space stories (threads TO, TD) also require one of the LIVE colony
    core buildings (BUILDING_SPACE_COLONY_*, auto-built, never obsolete, never replaced), so that they happen in a
    space city; nothing of another round-7 batch is named;
  * every choice is a city event (bPickCity 1): gold (game-speed scaled), culture, permanent happy / health,
    festival turns, one free specialist; never iTechPercent, iFood, BuildingExtra*, chains, quests or Python;
  * every story has one choice that costs nothing (no gold cost, no culture - culture can be refused at the ceiling).
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_zc.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BATCH = 'ZC'
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzTapestryStoryTurn'
THREADS = collections.OrderedDict([('TW', 'the Word'), ('TU', 'the Lamp'), ('TB', 'the Naturalist'),
                                   ('TE', 'the Engine'), ('TO', 'the Orbit'), ('TD', 'the Deep')])
ERA_NAMES = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information',
             'Nanotech', 'Transhuman', 'Stellar']
# gateway technology of each era (tools/hz_r7.py GATEWAYS); a story of era n is obsolete with GATEWAY[n + 2]
GATEWAY = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
           'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
           'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
           'TECH_GALACTIC_LIFESTYLE']
# Envelope per era.  Eras 00-07: the round-4 QA / round-6 AV table.  Eras 08-10: QA's future column (gold 24,000,
# culture 8,000) rising toward round 6's AW space stories (gold 25,000-75,000, culture 10,000-15,000, happy 5, two great
# specialists), kept below AW because these stories are not tied to a wonder.
GOLD_GAIN_MAX = [60, 120, 250, 350, 1000, 1800, 2500, 5000, 24000, 30000, 40000]
CULTURE_MAX = [120, 200, 300, 300, 800, 1000, 1500, 3000, 8000, 10000, 12000]
PERM_MAX = [1, 1, 1, 1, 1, 1, 2, 2, 3, 3, 3]            # permanent iHappy / iHealth
FESTIVAL_MAX = [10, 10, 10, 10, 10, 10, 10, 10, 15, 15, 15]
GREAT_SPEC_FROM = 8                                      # a free GREAT specialist only from Nanotech on (space cities:
                                                         # great-person units would be stuck there, ENGINE_FACTS_R6)
MIN_POP = [2, 3, 4, 5, 6, 7, 8, 10, 10, 10, 12]          # iMinPopulation of the picked city, by era
# LIVE colony cores (Pepper2000 P2K_CIV4BuildingInfos.xml; bAutoBuild, no ObsoleteTech, no replacement)
LUNAR, MARTIAN, VENUS, TITAN = ('BUILDING_SPACE_COLONY_LUNAR_BASE', 'BUILDING_SPACE_COLONY_MARTIAN',
                                'BUILDING_SPACE_COLONY_VENUS', 'BUILDING_SPACE_COLONY_TITAN_BASE')
CISLUNAR, DEEP = 'BUILDING_SPACE_COLONY_CISLUNAR', 'BUILDING_SPACE_COLONY_DEEP_SPACE'
ALL_SPACE = [CISLUNAR, DEEP, LUNAR, MARTIAN, VENUS, TITAN]
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = ('SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST',
                                                 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')
G_SCIENTIST, G_ENGINEER = 'SPECIALIST_GREAT_SCIENTIST', 'SPECIALIST_GREAT_ENGINEER'

STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent, city), happyturns, spec=(specialist, 1) (permanent free specialist in the city).
    A choice without gold cost and without culture is a free choice (always applicable)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, era, name, title, people, source, news, text, events, art, space=None):
    STORIES.append(dict(thread=thread, tech=tech, era=era, name=name, title=title, people=people, source=source,
                        news=news, text=text, events=events, art=art, space=space or []))


# ====================================================================================== DATA (the one table)
# thread, technology (TECH_PLAN_R7.tsv), era number of that technology, NAME, title, people, source, news, popup
# body, three choices, art (subject, brief), colony cores for space stories.
# ------------------------------------------------------------------ TW - the Word
story('TW', 'TECH_HZ_TOKENS_AND_SEALS', 1, 'CLAY_ENVELOPE', 'The marks on the envelope',
      'merchants and temple clerks of Susa and Uruk',
      'Hollow clay balls (bullae, "envelopes") holding counting tokens, 4th millennium BC, from Susa, Uruk and other '
      'sites of Mesopotamia and Iran; some bear impressions of the tokens on the outside and cylinder-seal impressions; '
      'the widely held (if debated) view that such impressed marks led to the impressed numerical tablets and so to '
      'writing (Louvre and British Museum collections; Schmandt-Besserat, Before Writing, 1992).',
      'A clerk of the %s1_civ_adjective city of %s2_city has found how to read a sealed count without breaking the seal.',
      'A merchant of %s2_city sends his oil downriver with a sealed ball of clay, and inside it rattle small clay '
      'tokens, one for each jar, so that the buyer can check the count. But to check it he must break the ball. Now a '
      'clerk has pressed every token into the soft outside before sealing it in, and the count can be read without '
      'breaking anything. Clay envelopes like this, more than five thousand years old, have been found at Susa and '
      'Uruk, and many scholars think marks pressed into clay this way led to writing.',
      [ev('Press the marks on every envelope in the warehouse.', gold=80, rgold=40),
       ev('Teach the clerks to press the marks on flat tablets instead.', spec=(SCIENTIST, 1)),
       ev('Break the balls as we always have. Trust is in the breaking.')],
      ('A hollow clay envelope with its tokens',
       'A cracked-open ball of sun-dried clay the size of a fist, small clay tokens (cones, discs, spheres) spilling '
       'from it onto a reed mat, and on the outside of the ball the neat impressions of the same tokens and the roll '
       'of a cylinder seal. Warm ochre clay, a clerk\'s hand holding a stylus, a mud-brick storeroom with oil jars '
       'behind.'))

story('TW', 'TECH_HZ_SEMAPHORE_LINES', 4, 'TELEGRAPH_ERRORS', 'Errors on the line',
      'the operators of the optical telegraph; bond traders of Bordeaux',
      'Francois and Joseph Blanc (often called twins), bankers and bond speculators of Bordeaux, bribed operators at a '
      'station near Tours on the Paris-Bordeaux Chappe line (1834-36) to add pre-arranged deliberate errors to '
      'official messages (the news reached Tours by mail-coach parcels), so that an observer near Bordeaux learned how '
      'government bonds had moved in Paris days before the newspapers; found out in 1836 and let go, since no law '
      'covered misuse of the telegraph (only the bribery could be charged); France then made such misuse a crime '
      '(year not confirmed) (Tom Standage, The Victorian Internet, 1998; Wikipedia, Semaphore '
      'line; contemporary trial reports).',
      'Officials of the %s1_civ_adjective telegraph at %s2_city have found out why the messages from the capital are full of errors.',
      'Officials of the optical telegraph at %s2_city have noticed something odd. For two years the messages from the '
      'capital have arrived with small errors in the signals, always on the days when government bonds moved. Two bankers had bribed an operator up the line, and their man near the end '
      'of it read the errors through a spyglass and knew the market days before the newspapers did. The Blanc '
      'brothers, bankers of Bordeaux, did this on the Chappe line in 1834-36, and no law forbade it.',
      [ev('Make misuse of the telegraph a crime from now on.', happy=1),
       ev('Open the line to merchants who pay for their messages.', gold=600, rgold=300),
       ev('Hire the bribed operator to make the codes safe.', spec=(ENGINEER, 1))],
      ('The semaphore tower and the spyglass',
       'A Chappe optical telegraph tower on a hilltop: a stone hut with a tall mast and a crossbar with two black '
       'pivoting arms set in a signal position against a pale sky. In the foreground a man in a top hat in the 1830s '
       'style hides behind a hedge, looking up at it through a brass spyglass, a notebook of bond prices in his hand.'))

story('TW', 'TECH_HZ_PACKET_SWITCHING', 6, 'LO', 'Lo',
      'the student programmers of UCLA and the Stanford Research Institute',
      'First message on the ARPANET, 29 October 1969, about 10.30 pm: from the SDS Sigma 7 at UCLA to the SDS 940 '
      'at SRI, typed by a UCLA student programmer while a colleague at SRI confirmed each letter by telephone; the SRI '
      'system crashed after "L" and "O" of "LOGIN"; the full login worked about an hour later (UCLA Internet history '
      'pages; Computer History Museum; Kleinrock\'s log entry "Talked to SRI host to host").',
      'A student at a university in the %s1_civ_adjective city of %s2_city has sent the first message over a network of packets. It was two letters long.',
      'At half past ten at night a student at a university in %s2_city sat down to log in to a computer at a '
      'laboratory hundreds of miles away, over the new network of packets, with a colleague on the telephone to '
      'check each letter. He typed L. Did you get the L? Yes. He typed O. Got the O. He typed G, and the far '
      'computer crashed. On 29 October 1969 the first message of the ARPANET, from UCLA to SRI, was just this: lo. '
      'An hour later the login went through.',
      [ev('Fix the bug and try again.', spec=(ENGINEER, 1)),
       ev('Lo, as in lo and behold. Put it in the history books.', culture=1200),
       ev('Sell time on the network to other universities.', gold=1500, rgold=700)],
      ('The first two letters',
       'A late-1960s computer room at night: a teletype terminal on a desk, a long-haired student in shirtsleeves '
       'with a telephone receiver tucked against his shoulder, and on the paper roll of the terminal the two '
       'printed letters L and O. Grey cabinets of a minicomputer with blinking lamps behind; warm desk lamp, cold '
       'fluorescent light.'))

# ------------------------------------------------------------------ TU - the Lamp
story('TU', 'TECH_HZ_SCRIBAL_SCHOOLS', 1, 'SCHOOLDAYS', 'The teacher comes to dinner',
      'the pupils and teachers of the Sumerian tablet house (edubba)',
      'The Sumerian composition "Schooldays" (Edubba A, ETCSL 5.1.1), copied by scribal pupils in the Old Babylonian '
      'period (about 1800 BC): a schoolboy is caned by several school officials for his faults; his father invites '
      'the teacher home, seats him in the seat of honour, dresses him in a new garment, gives him a gift and puts a '
      'ring on his hand; the teacher then praises the boy. Translated by Samuel Noah Kramer (1949), retold in History '
      'Begins at Sumer.',
      'A schoolboy of the tablet house in the %s1_civ_adjective city of %s2_city has found a way to stop the beatings.',
      'A schoolboy of the tablet house in %s2_city comes home in tears. He was late, his tablet was untidy, he spoke '
      'without leave, and for each fault somebody caned him. His father listens, then invites the teacher home, '
      'seats him in the place of honour, dresses him in a new garment and puts a ring on his hand. Next morning the '
      'teacher has nothing but praise for the boy. A Sumerian school story, copied by pupils nearly four thousand '
      'years ago, tells exactly this.',
      [ev('Invite the teacher to dinner, with a ring for his finger.', gold=-40, spec=(SCIENTIST, 1)),
       ev('Tell the boy to come on time and keep his tablet tidy.'),
       ev('Hold a feast for every pupil who finishes his tablets.', happyturns=5)],
      ('The teacher in the seat of honour',
       'A Sumerian house courtyard at evening: a stern bald teacher in a fringed wool robe seated on a high chair of '
       'honour, the father slipping a gold ring onto his finger, a new folded garment beside him. A small boy with '
       'a clay tablet under his arm peeks from behind a pillar, half grinning. Mud-brick walls, oil lamp, warm '
       'browns and blues.'))

story('TU', 'TECH_HZ_ENCYCLOPEDISM', 4, 'HIDDEN_MANUSCRIPTS', 'The censor hides the books',
      'the editors and writers of the Encyclopedie',
      'Malesherbes, director of the book trade (directeur de la Librairie, 1750-63), warned Diderot of an impending '
      'police seizure of the Encyclopedie papers and, when Diderot despaired of hiding them, offered to keep them in '
      'his own house (Mme de Vandeul, Memoires pour servir a l\'histoire de la vie et des ouvrages de Diderot; Arthur '
      'M. Wilson, Diderot, 1972; the episode is usually dated to 1752).',
      'The papers of the great %s1_civ_adjective encyclopedia have been saved from the police of %s2_city by the very man who censors books.',
      'Word reaches %s2_city that the police will seize the papers of the great encyclopedia tomorrow: thousands of '
      'articles, engravings and proofs, years of work by a hundred writers. Its editor is in despair. Where can so '
      'much paper be hidden? The answer comes from the official whose task is to censor books: send it all to my '
      'house, nobody will look for it there. In the 1750s Malesherbes, director of the book trade of France, did '
      'this for Diderot and the Encyclopedie.',
      [ev('Hide the papers in the censor\'s house.', culture=600),
       ev('Let the police take them. The law is the law.'),
       ev('Print the next volumes abroad and sell them by subscription.', gold=600, rgold=300)],
      ('The censor\'s house full of papers',
       'An elegant 18th-century Paris salon at night, candlelit: servants carry bundles of manuscripts, engraved '
       'plates and printed proofs tied with string into a gentleman\'s study, stacking them to the ceiling. A '
       'powdered-wig official in dark coat holds the door open with a conspiratorial smile; a worried writer in a '
       'plain coat clutches one last bundle.'))

story('TU', 'TECH_HZ_OPEN_KNOWLEDGE', 7, 'BERMUDA_RULE', 'The Bermuda rule',
      'the sequencing centres of the Human Genome Project',
      'The Bermuda Principles, agreed at the first International Strategy Meeting on Human Genome Sequencing, '
      'Bermuda, 25-28 February 1996: sequence assemblies of more than 1,000 bases released automatically, within '
      'about 24 hours, into public databases, free for all (Human Genome Project Information Archive; Wellcome '
      'Sanger Institute; Nature 1996 news).',
      'The genome laboratories of the %s1_civ_adjective city of %s2_city will give away every day\'s work by the next day.',
      'The heads of the great genome laboratories have met on an island near %s2_city and made a pact. Every stretch '
      'of human DNA any of them reads will go into the public databases within twenty-four hours, free for anyone, '
      'with no waiting and no private rights. Investors are furious. The scientists say the human genome belongs to '
      'everybody. In February 1996 the sequencing centres of the Human Genome Project agreed to just this rule in '
      'Bermuda, and it changed how science shares its data.',
      [ev('Publish every sequence within the day.', spec=(SCIENTIST, 1)),
       ev('Sell early access to the drug companies first.', gold=3000, rgold=1500),
       ev('Hold free public lectures on the human code.', culture=2500)],
      ('The genome on the island',
       'A sunlit conference room with tall windows over a turquoise Bermuda bay; scientists in shirtsleeves around '
       'a table, one writing on a whiteboard the words 24 HOURS above a strand of DNA letters (A C G T). Long '
       'printouts of sequence spill off the table. Bright, airy, hopeful.'))

# ------------------------------------------------------------------ TB - the Naturalist
story('TB', 'TECH_HZ_NATURAL_HISTORY', 2, 'CATFISH_FATHER', 'The catfish father',
      'the river fishermen of western Greece',
      'Aristotle, History of Animals (book 9): the male glanis guards the eggs and young for forty or fifty days and '
      'drives off small fish; later naturalists, who knew only the wels (Silurus glanis), doubted it; Louis Agassiz, '
      'sent specimens from the Achelous river of Greece, recognised a distinct species in 1857 (his name for it is now '
      'a synonym; the valid name is Silurus aristotelis Garman 1890, Aristotle\'s catfish, endemic to the Acheloos '
      'drainage), confirming the account (Agassiz, Proceedings of '
      'the American Academy 1857; Armand Marie Leroi, The Lagoon, 2014).',
      'The fishermen of the %s1_civ_adjective city of %s2_city have told a philosopher about a fish that minds its children.',
      'The fishermen of %s2_city tell a visiting philosopher about a catfish of their river. The female lays her '
      'eggs and swims away, but the male stays to guard them for forty or fifty days, driving off every small fish '
      'that comes to eat them. The philosopher writes it down. Aristotle recorded just this of the glanis, and for '
      'two thousand years scholars who knew only the catfish of other rivers thought he had been fooled. Then Louis '
      'Agassiz received fish from a river in Greece, and Aristotle was right.',
      [ev('Write it down exactly as the fishermen tell it.', culture=200),
       ev('Leave the nests alone in the breeding season.', health=1),
       ev('Catch the guarding males. They will not leave the nest.', gold=150, rgold=80)],
      ('The catfish guarding its nest',
       'Underwater in a clear Greek river: a big whiskered catfish hovering over a nest of pale eggs among water '
       'plants, a cloud of small silver fish kept at bay. Above the surface, blurred, a bearded scholar in a Greek '
       'tunic leans out of a fishing boat with a wax tablet, beside a fisherman pointing down.'))

story('TB', 'TECH_HZ_PLATE_TECTONICS', 6, 'RIFT_VALLEY', 'The crack in the ridge',
      'the ocean-floor mappers of the Lamont Geological Observatory',
      'Marie Tharp, plotting echo-sounding profiles at Lamont Geological Observatory in 1952-53, found a rift valley '
      'along the crest of the Mid-Atlantic Ridge; Bruce Heezen at first dismissed it as "girl talk"; when the '
      'earthquake epicentres plotted by Howard Foster were found to lie along the rift, Heezen was convinced; their '
      'physiographic diagram of the North Atlantic appeared in 1957 (Columbia Climate School / Lamont; Library of '
      'Congress, Marie Tharp maps; Tharp, "Connect the dots", 1999).',
      'A map-maker of the %s1_civ_adjective city of %s2_city says the floor of the ocean is splitting apart.',
      'A map-maker in %s2_city, plotting thousands of echo soundings across the ocean, has found a deep valley '
      'running down the very crest of the mid-ocean ridge, as if the sea floor were splitting apart. Her colleague '
      'calls it girl talk: continents do not move. Then another assistant plots the earthquakes of the ocean, and '
      'they fall into the same valley. Marie Tharp found the rift of the Mid-Atlantic Ridge this way in 1952, Bruce '
      'Heezen came round to it, and their maps of the sea floor changed geology.',
      [ev('Publish her map of the ocean floor.', culture=1500),
       ev('Send the survey ships out to check her valley.', spec=(SCIENTIST, 1)),
       ev('Sell the soundings to the cable companies.', gold=2000, rgold=500)],
      ('The rift on the drafting table',
       'A 1950s office: a woman at a large drafting table, pencil in hand, inking a long hand-drawn profile of '
       'mountains on the ocean floor, a deep V-shaped notch in the middle of the ridge. Paper echo-sounding charts '
       'are pinned on the wall; a man in a tie leans in sceptically. Blues and browns of an ocean-floor map.'))

story('TB', 'TECH_HZ_CARBON_CAPTURE', 8, 'STONE_FROM_AIR', 'Stone from the air',
      'the carbon engineers of a basalt land',
      'CarbFix pilot injection at the Hellisheidi geothermal plant, Iceland (2012): carbon dioxide dissolved in water '
      'and injected into basalt; more than 95 percent mineralised into carbonate within less than two years, where '
      'centuries to millennia had been expected (Matter et al., Science 352, 1312-1314, 2016).',
      'The carbon engineers of the %s1_civ_adjective city of %s2_city have turned air into stone in under two years.',
      'Engineers of %s2_city have been dissolving captured carbon dioxide in water and pumping it down into the '
      'basalt under the city. Everyone expected it to take centuries to turn to stone. Now the drill cores have come '
      'up, and the dark rock is veined with white carbonate: nearly all of the gas has become stone in less than two '
      'years. At Hellisheidi in Iceland the CarbFix project found just this, and published it in 2016.',
      [ev('Pump more down. The rock can hold it.', health=2),
       ev('Sell the buried carbon as credits.', gold=16000, rgold=8000),
       ev('Put a core of the white rock in the museum.', culture=6000)],
      ('White stone in black basalt',
       'A drill core of black basalt split lengthwise on a lab bench, its holes and cracks filled with bright white '
       'carbonate crystals; a gloved hand holds it to the light. Behind, through a window, a steaming geothermal '
       'plant and pipes on a dark lava field under a grey northern sky.'),
      space=None)

# ------------------------------------------------------------------ TE - the Engine
story('TE', 'TECH_HZ_ATMOSPHERIC_ENGINE', 4, 'ENGINE_BOY', 'The boy who went to play',
      'the colliers and engine-men of the Black Country',
      'Thomas Newcomen\'s atmospheric engine of 1712 at the Conygree coal works, Tipton, near Dudley Castle; the story '
      'of Humphrey Potter, a "cock boy" who opened and shut the cocks of an early engine by hand and tied them to the '
      'beam with cords (the "Potter cord", dated 1713 in the retellings) so that the engine worked itself while he '
      'played, is a common legend (mentioned by J. T. Desaguliers, A Course of Experimental Philosophy, vol. 2, 1744, '
      'and spread by 19th-century popular books); self-acting plug-tree valve gear was very likely established '
      'practice before 1715 (Wikipedia, Newcomen atmospheric engine; L. T. C. Rolt, Thomas Newcomen, 1963).',
      'An engine boy of the %s1_civ_adjective city of %s2_city has taught the fire engine to work its own valves.',
      'The new fire engine at the coal pit of %s2_city pumps the water out of the mine, stroke after stroke, and a '
      'boy stands beside it all day to open and shut its cocks by hand. Today he was found playing in the yard while '
      'the engine worked on alone: he had tied cords from the cocks to the great rocking beam, so that it worked '
      'them itself. So goes the story of Humphrey Potter and one of Thomas Newcomen\'s first engines.',
      [ev('Make the boy an engine-wright.', spec=(ENGINEER, 1)),
       ev('Fit cords and rods to every engine in the pits.', gold=600, rgold=300),
       ev('Tell the story in the coffeehouses of the capital.', culture=500)],
      ('The engine boy at play',
       'A brick engine house beside a coal pit, early 18th century: the great wooden beam of a Newcomen engine '
       'rocking, cords running from it down to the valve handles. In the muddy yard a ragged boy plays marbles, '
       'grinning, while a stout engine-man in a leather apron stares open-mouthed from the doorway. Smoke, brick red, '
       'grey sky.'))

story('TE', 'TECH_HZ_VOLTAIC_PILE', 5, 'POTASSIUM', 'The new metal',
      'the chemists of the Royal Institution',
      'Humphry Davy isolated potassium by electrolysis of slightly moist potash with a large voltaic battery at the '
      'Royal Institution, London, on 6 October 1807, and sodium a few days later; his cousin and assistant Edmund '
      'Davy recorded that "he bounded about the room in ecstatic delight" (John Davy, Memoirs of the Life of Sir '
      'Humphry Davy, 1836; Royal Institution history pages).',
      'A chemist of the %s1_civ_adjective city of %s2_city has torn a new metal out of potash with a battery.',
      'In the laboratory at %s2_city a young chemist has passed the current of a great battery of hundreds of plates '
      'through a lump of damp potash. Tiny bright globules like quicksilver appeared at the wire, and some burst into '
      'flame: a new metal, never seen before. His cousin, who assists him, says he bounded about the room in ecstatic '
      'delight. Humphry Davy isolated potassium at the Royal Institution in London in October 1807, and sodium a few '
      'days later.',
      [ev('Let him lecture on it to a full hall.', culture=900),
       ev('Build him an even bigger battery.', spec=(SCIENTIST, 1)),
       ev('Sell tickets to see the burning metal.', gold=900, rgold=400)],
      ('Davy\'s globules of fire',
       'A Regency laboratory: a long trough battery of copper and zinc plates, wires leading to a small dish where '
       'silver globules flare with lilac flames. A young man with curly hair, sleeves rolled, leaps with joy, arms '
       'up; a younger assistant laughs behind him. Candlelight, copper and green glass, dark wood.'))

story('TE', 'TECH_HZ_GRID_STORAGE', 7, 'KETTLE_SURGE', 'The kettle surge',
      'the grid controllers of a television nation',
      'TV pickup: the demand surge when millions switch on kettles at the end of a broadcast; the largest in Britain, '
      'about 2,800 MW, followed the penalty shoot-out of the England v West Germany World Cup semi-final on 4 July '
      '1990; pumped storage meets such surges first; Dinorwig (Electric Mountain, Snowdonia, opened 1984, about 1,700 '
      'MW) can deliver about 1,320 MW within 12 seconds (Wikipedia, TV pickup and Dinorwig Power Station; National '
      'Grid; First Hydro Company).',
      'Millions of kettles went on at once in the %s1_civ_adjective lands round %s2_city, and a mountain kept the lights on.',
      'The great match has ended on penalties, and in the grid control room of %s2_city the engineers watch the '
      'dials: in the next minutes millions of people will put the kettle on at once. Inside a mountain nearby lies a '
      'power station, with a lake above it and a lake below. At the signal its gates open, and within seconds the '
      'falling water meets the surge. After a World Cup semi-final in July 1990 the British grid met a surge of '
      'about 2,800 megawatts, with stations like this one ready to answer it.',
      [ev('Open the gates and keep the lights on.', happyturns=6),
       ev('Sell the stored power at the peak price.', gold=3000, rgold=1500),
       ev('Open the hall inside the mountain to visitors.', culture=2500)],
      ('The mountain that holds the lights',
       'Cutaway of a mountain at night: a lake on top, a lake at the foot, and inside the rock a vast lit cavern '
       'with spinning turbines and great pipes. Beyond, a valley town where every window lights up at once and '
       'tiny kettles steam on the window sills. Deep blues, warm window yellows.'))

# ------------------------------------------------------------------ TO - the Orbit (space)
story('TO', 'TECH_HZ_IN_SITU_RESOURCES', 8, 'MOONDUST', 'Dust that smells of gunpowder',
      'the oxygen miners of the Moon',
      'Oxygen makes up roughly 40-45 percent of lunar regolith by mass (NASA ISRU studies); Apollo astronauts reported '
      'that lunar dust carried into the cabin smelled like spent gunpowder; on Apollo 17 dust clogged suit joints and '
      'abraded boot and suit layers (Apollo 17 Technical Crew Debriefing, 1973; NASA, "The Mysterious Smell of '
      'Moondust", 2006; J. R. Gaier, The Effects of Lunar Dust on EVA Systems, NASA TM-2005-213610).',
      'The oxygen works of the %s1_civ_adjective colony of %s2_city are winning breath from the Moon, and losing to its dust.',
      'The oxygen works of %s2_city roast lunar soil and pull oxygen out of it: nearly half the weight of the '
      'regolith is oxygen locked in its minerals. But the dust fights back. Never smoothed by wind or water, its '
      'grains are as sharp as broken glass; they cling to every suit, grind every seal, and in the airlocks they '
      'smell of spent gunpowder. The Apollo crews noticed the same smell, and on the last landing the dust wore '
      'through layers of the boots.',
      [ev('Build suit-ports, so the suits never come inside.', gold=-6000, health=2),
       ev('Melt the paths and landing pads into glass.', spec=(G_ENGINEER, 1)),
       ev('Sell the oxygen to every ship that fuels here.', gold=16000, rgold=8000)],
      ('Moondust in the airlock',
       'Inside a cramped lunar airlock lit by white work lamps: a suited miner, helmet off, sniffs a gloved hand '
       'coated in fine grey dust and wrinkles her nose; dust drifts in the air and coats the seals. Through a small '
       'window, a glowing regolith furnace and the black lunar sky with the Earth low on the horizon.'),
      space=[LUNAR])

story('TO', 'TECH_HZ_SPACE_TETHERS', 8, 'PARTED_TETHER', 'Nineteen kilometres of line',
      'the tether crews of near-Earth space',
      'Tethered Satellite System reflight (TSS-1R), Space Shuttle Columbia mission STS-75 (launched 22 February 1996): '
      'the conducting tether broke after a little over 19 km of its planned 20.7 km deployment, when pinholes in the '
      'insulation let the current arc and melt it; the satellite stayed in orbit for weeks with the tether attached '
      '(NASA TSS-1R Mission Failure Investigation Board report, 1996). Braided multi-strand tethers that survive '
      'single cuts were proposed by Robert Forward and Robert Hoyt (the Hoytether, 1990s).',
      'A tether of the %s1_civ_adjective crews of %s2_city has parted, and its satellite has flown away.',
      'The tether crews of %s2_city were paying out a new conducting line, the satellite at its end rising away from '
      'them, when at nineteen kilometres the line went slack: it had parted near the ship. A flaw in the insulation let the '
      'current arc, and the arc burned the line through. Freed, the satellite flew off on an orbit of its own, the cut '
      'line trailing behind it. In February 1996 a space shuttle crew watched exactly this happen near the end of a '
      'twenty-kilometre deployment.',
      [ev('Track the runaway satellite and learn from its flight.', spec=(G_SCIENTIST, 1)),
       ev('Rebuild with a braided line no single cut can sever.', gold=-8000, happy=2),
       ev('Broadcast the footage of the runaway satellite.', culture=6000)],
      ('The parted tether',
       'Low Earth orbit, the blue curve of Earth below: a white spherical satellite tumbling away, a long thin '
       'bright line trailing from it and ending in a frayed, scorched tip. From the bottom corner the end of a reel '
       'arm on a station, its spool stopped. Black space, crisp sunlight.'),
      space=[CISLUNAR, DEEP, LUNAR, MARTIAN])

story('TO', 'TECH_HZ_COMET_HARVESTING', 9, 'COMET_PERFUME', 'The perfume of the comet',
      'the ice harvesters of the outer system',
      'Rosetta\'s ROSINA mass spectrometer found in the coma of comet 67P/Churyumov-Gerasimenko (2014) hydrogen '
      'sulfide, ammonia, hydrogen cyanide, formaldehyde, methanol and other molecules; the team described the '
      'resulting "perfume" as rotten eggs, horse stable, bitter almonds and alcohol (ESA Rosetta blog, "The perfume '
      'of 67P/C-G", 23 October 2014, checked). The heavy-water (D/H) ratio first reported as about three times '
      'Earth\'s (2014) was revised to nearly terrestrial by a 2024 reanalysis (Science Advances 10(46), 2024), so the '
      'popup does not mention it.',
      'The ice harvesters of the %s1_civ_adjective city of %s2_city have found out what a comet smells like.',
      'The harvesters of %s2_city have begun to mine a comet, and the analysers have read out what its ice gives '
      'off as it warms: hydrogen sulfide, ammonia, hydrogen cyanide, formaldehyde, methanol. If a nose could smell '
      'it, it would smell of rotten eggs, a horse stable, bitter almonds and a whiff of alcohol. Under the stink lies '
      'clean water ice, enough for generations. The Rosetta probe sniffed comet 67P in 2014 and found this very '
      'mixture.',
      [ev('Scrub out the poisons and fill the reservoirs.', health=3),
       ev('Sell the ammonia and the carbon to the farms sunward.', gold=20000, rgold=10000),
       ev('Bottle the smell for the museum. Visitors will hold their noses.', culture=8000)],
      ('The comet that stinks',
       'A dark, dusty two-lobed comet nucleus with jets of gas in low sunlight; harvesting rigs with tanks and '
       'drills clamped to its cliffs. In the foreground a technician in a helmet looks at a readout listing H2S, '
       'NH3, HCN, wrinkling her nose behind the visor with a wry look. Greys, cold blues, one warm work light.'),
      space=[DEEP, CISLUNAR])

# ------------------------------------------------------------------ TD - the Deep (space)
story('TD', 'TECH_HZ_OCEAN_WORLDS', 9, 'LAST_DIVE', 'The probe must not fall on the sea',
      'the mission controllers of the outer moons',
      'Planetary protection: Galileo was deliberately plunged into Jupiter on 21 September 2003 so that it could never '
      'crash on and contaminate Europa; Cassini was plunged into Saturn on 15 September 2017 to protect Enceladus and '
      'Titan, sending data to the end (NASA JPL mission pages; COSPAR planetary protection policy).',
      'The %s1_civ_adjective controllers of %s2_city must decide where their old probe will end, now that its fuel is gone.',
      'The probe that %s2_city sent to the ocean moon has done its work, and its fuel is nearly gone. Left to drift, '
      'it might one day crash through the ice and carry the microbes of its builders into a sea that may hold life of '
      'its own. The rule is old and strict: no living stowaway on a world that might be alive. In 2003 Galileo was '
      'steered into Jupiter to spare Europa, and in 2017 Cassini dived into Saturn to spare Enceladus and Titan.',
      [ev('Steer it into the giant planet, sending data to the end.', spec=(G_SCIENTIST, 1)),
       ev('Bake every future lander clean, whatever it costs.', gold=-12000, happy=3),
       ev('Broadcast its last plunge to every colony.', culture=10000)],
      ('The last plunge',
       'A small spacecraft with a big dish antenna falling into the banded cloud tops of a gas giant, glowing faintly '
       'at its leading edge as it meets the atmosphere. Far behind, small and white, an ice moon streaked with brown '
       'cracks. Deep blacks, cream and orange bands, a thin trail of fire.'),
      space=[DEEP, TITAN])

story('TD', 'TECH_HZ_CLOSED_ECOSYSTEMS', 9, 'BREATHING_CONCRETE', 'The concrete that breathed',
      'the crew of a sealed biosphere',
      'Biosphere 2, Oracle, Arizona: first closure 26 September 1991 to 26 September 1993, eight crew; oxygen fell '
      'from 20.9 to about 14.5 percent over some sixteen months, because soil microbes in the rich soils consumed it '
      'and the carbon dioxide they made was taken up by the exposed concrete; oxygen was injected in January 1993 '
      '(Severinghaus et al., Nature 371, 1994; University of Arizona Biosphere 2).',
      'The air is running out in the sealed biosphere of the %s1_civ_adjective city of %s2_city.',
      'The sealed biosphere hall of %s2_city was meant to live for years on its own light, plants and people. After '
      'sixteen months its air is failing: the oxygen has fallen from twenty-one parts in a hundred to under fifteen, '
      'and the crew are tired and short of breath. The microbes of the rich soil eat oxygen, and the bare concrete '
      'walls soak up the carbon dioxide they make. Biosphere 2 in Arizona met exactly this in 1993.',
      [ev('Pump in oxygen from outside and carry on.', health=2),
       ev('Seal the concrete and plan a better second run.', gold=-10000, spec=(G_SCIENTIST, 1)),
       ev('Open the doors. The crew has done enough.', happyturns=10)],
      ('The breathless biosphere',
       'Inside a vast glass-and-steel biosphere hall with a small rainforest and a farm plot: a crew member in a '
       'jumpsuit sits exhausted against a bare grey concrete wall, a gauge in her hand reading low oxygen. Others '
       'tend wilting crops. Through the glass panes, the black sky of space and a distant sun.'),
      space=ALL_SPACE)

story('TD', 'TECH_HZ_GRAVITATIONAL_LENSING', 10, 'POOR_GUYS_IDEA', 'The poor guy\'s idea',
      'the astronomers of the solar lens',
      'Albert Einstein, "Lens-like action of a star by the deviation of light in the gravitational field", Science 84 '
      '(1936), written at the urging of Rudi W. Mandl, a Czech-born engineer and amateur scientist; the paper '
      'judged there was "no great chance of observing this phenomenon"; Mandl, trained as an electrical engineer, was '
      'working as a busboy and dishwasher in Washington when he met Einstein on 17 April 1936 (Science News, "The '
      'amateur who helped Einstein see the light"; Renn, Sauer and Stachel, Science 275, 1997: Einstein published to '
      'help "the poor guy" Mandl); Von R. Eshleman (1979) proposed using the '
      'Sun as a gravitational lens from beyond about 550 AU (Science 205, 1979).',
      'Archivists of the %s1_civ_adjective city of %s2_city have found how an amateur once talked a great physicist into writing about star lenses.',
      'Archivists of %s2_city, preparing for the first light of the telescope that waits at the focus of the Sun, '
      'far beyond the planets, have found one of the old papers its idea rests on. An engineer with no university post '
      'had pestered the greatest physicist of his day to work out how a star\'s gravity could act as a lens. The '
      'physicist worked it out, doubted it could ever be seen, and published it mostly to please the poor guy. Einstein '
      'published it in 1936, at the urging of Rudi Mandl; the Sun itself was first proposed as such a telescope in 1979.',
      [ev('Name the telescope after the amateur.', culture=12000),
       ev('Print the old letter beside the first image.', happy=3),
       ev('Turn the lens on the planets of the nearest stars.', spec=(G_SCIENTIST, 1))],
      ('The amateur\'s letter and the lens',
       'A split scene: on the left an old typewritten letter and a 1936 journal page on a desk under a lamp; on the '
       'right, far out in black space, a thin telescope with the Sun a tiny bright star behind it and a ring of '
       'bent starlight (an Einstein ring) glowing around the Sun. Sepia paper against deep black and gold.'))


# ====================================================================================== EMITTERS
def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_E%02d_%s' % (BATCH, s['era'], s['name'])


def etype(s, i):
    return 'EVENT_HZ_%s_E%02d_%s_%d' % (BATCH, s['era'], s['name'], i)


def art_id(s):
    return ('hz_%s_%s' % (BATCH, s['name'])).lower()


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_%s_E%02d_%s' % (BATCH, s['era'], s['name'])


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_E%02d_%s_1' % (BATCH, s['era'], s['name'])


def k_desc(s, i):
    return 'TXT_KEY_' + etype(s, i)


def obsolete(s):
    n = s['era'] + 2
    return [GATEWAY[n]] if n < len(GATEWAY) else []


def emit_trigger(s):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(s))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(s))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(s))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(s))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % WEIGHT)
    a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % MIN_POP[s['era']])
    if s['space']:
        a('\t\t\t<BuildingsRequired>')
        for b in s['space']:
            a('\t\t\t\t<Building>%s</Building>' % b)
        a('\t\t\t</BuildingsRequired>')
        a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'])
    a('\t\t\t</AndPreReqs>')
    obs = obsolete(s)
    if obs:
        a('\t\t\t<ObsoleteTechs>')
        for x in obs:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t\t<PythonCanDo>%s</PythonCanDo>' % HOOK)
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(s, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(s, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(s, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('spec'):
        sp, n = e['spec']
        a('\t\t\t<FreeSpecialistCounts>')
        a('\t\t\t\t<FreeSpecialistCount>')
        a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
        a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
        a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news', s))
        out.append((k_text(s), s['text'], 'body', s))
        for i, e in enumerate(s['events'], 1):
            out.append((k_desc(s, i), e['desc'], 'button', s))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def ordered():
    """File order: by era, then thread order of THREADS (the pacer ranks the stories of one era by trigger index)."""
    th = list(THREADS)
    return sorted(STORIES, key=lambda s: (s['era'], th.index(s['thread'])))


def build():
    gen = 'Generated by HorizonsDev/staging/ZC/_work/gen_zc.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZC (round 7 Tapestry): stories of the threads TW, TU, TB, TE, TO and TD, three '
            'each, one technology each. iWeight -1, paced by the PythonCanDo hook %s of batch TX (a story fires only on '
            'its own turn slot within the stories of its era; rank = trigger index order): keep the file order. %s -->'
            % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZC (round 7 Tapestry): the three choices of each story (city effects on the '
           'picked city). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    era = None
    for s in ordered():
        if s['era'] != era:
            era = s['era']
            c = '\t\t<!-- era %02d, %s -->' % (era, ERA_NAMES[era])
            trig.append(c)
            evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in ordered():
        subj, brief = s['art']
        art.append('%s\tevent\t%s\t%s Event popup picture of %s, 256x256, no text in the picture. File: '
                   'Art/Event_Images/Horizons/%s.dds' % (art_id(s), subj, brief, ttype(s), art_id(s)))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (50, 105)
EFFECT_KEYS = ('gold', 'rgold', 'culture', 'happy', 'health', 'happyturns', 'spec')


def words(x):
    return len(x.split())


def kind_of(e):
    if e.get('culture'):
        return 'culture'
    if e.get('spec'):
        return 'specialist'
    if (e.get('gold') or 0) > 0:
        return 'gold'
    if e.get('happy') or e.get('health'):
        return 'happy/health'
    if e.get('happyturns'):
        return 'festival'
    if not any(e.get(k) for k in EFFECT_KEYS):
        return 'nothing'
    return 'other'


def is_free(e):
    return (e.get('gold') or 0) >= 0 and (e.get('rgold') or 0) >= 0 and not e.get('culture')


def check():
    problems = []
    seen = set()
    for k, eng, kind, s in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (BODY_WORDS[0] <= n <= BODY_WORDS[1]):
            problems.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or n > 30):
            problems.append('%s: world news should name the civilization and the city, at most 30 words' % k)
    per = collections.Counter((s['thread']) for s in STORIES)
    for th in THREADS:
        if per[th] != 3:
            problems.append('thread %s has %d stories (want 3)' % (th, per[th]))
        eras = sorted(s['era'] for s in STORIES if s['thread'] == th)
        if len(set(eras)) < 2:
            problems.append('thread %s: stories not spread over the eras (%s)' % (th, eras))
        techs = [s['tech'] for s in STORIES if s['thread'] == th]
        if len(set(techs)) != len(techs):
            problems.append('thread %s: two stories on one technology' % th)
    names = [s['name'] for s in STORIES]
    if len(set(names)) != len(names):
        problems.append('duplicate story NAME')
    for s in STORIES:
        nm = '%s_E%02d_%s' % (s['thread'], s['era'], s['name'])
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', s['name']):
            problems.append('%s: NAME not upper-case ASCII with underscores' % nm)
        if len(s['events']) != 3:
            problems.append('%s: %d choices (want 3)' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing' % nm)
        if s['thread'] in ('TO', 'TD') and s['era'] != 10 and not s['space']:
            problems.append('%s: a space story without a colony core' % nm)
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold differ in sign' % (nm, i))
            gain = max(0, e.get('gold') or 0) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[era]:
                problems.append('%s_%d: gold gain %d above the era envelope %d' % (nm, i, gain, GOLD_GAIN_MAX[era]))
            if (e.get('gold') or 0) < 0 and -e['gold'] > GOLD_GAIN_MAX[era] // 2:
                problems.append('%s_%d: gold cost above half the era envelope' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[era]:
                problems.append('%s_%d: culture above the era envelope' % (nm, i))
            for x in ('happy', 'health'):
                if not (0 <= (e.get(x) or 0) <= PERM_MAX[era]):
                    problems.append('%s_%d: %s outside 0..%d' % (nm, i, x, PERM_MAX[era]))
            if (e.get('happyturns') or 0) > FESTIVAL_MAX[era]:
                problems.append('%s_%d: too many festival turns' % (nm, i))
            if e.get('spec'):
                if e['spec'][1] != 1:
                    problems.append('%s_%d: more than one free specialist' % (nm, i))
                if 'GREAT' in e['spec'][0] and era < GREAT_SPEC_FROM:
                    problems.append('%s_%d: a free great specialist before Nanotech' % (nm, i))
            for k in e:
                if k not in EFFECT_KEYS + ('desc', 'aivalue'):
                    problems.append('%s_%d: unknown effect %s' % (nm, i, k))
        for x in (s['title'], s['people'], s['source']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        for x in s['art']:
            if '\t' in x or '\n' in x:
                problems.append('%s: tab or newline in the art brief' % nm)
    return problems


def describe(e):
    parts = []
    if e.get('gold'):
        g = e['gold']
        parts.append(('gold %d-%d' % (g, g + (e.get('rgold') or 0))) if g > 0 else ('costs %d gold' % -g))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('happy'):
        parts.append('+%d happy' % e['happy'])
    if e.get('health'):
        parts.append('+%d health' % e['health'])
    if e.get('happyturns'):
        parts.append('%d festival turns' % e['happyturns'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').replace('_', ' ').title())
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Thread | Technology | Era | Story (trigger) | Choices (free one marked *) | City | People | Source |',
            '|---|---|---|---|---|---|---|---|']
    for s in ordered():
        city = 'pop %d+' % MIN_POP[s['era']]
        if s['space']:
            city += ', ' + ' / '.join(b.replace('BUILDING_SPACE_COLONY_', '').lower() for b in s['space'])
        rows.append('| %s | %s | %02d %s | %s (`%s`) | %s | %s | %s | %s |' % (
            s['thread'], s['tech'], s['era'], ERA_NAMES[s['era']], s['title'], ttype(s),
            ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events']),
            city, s['people'], s['source']))
    return '\n'.join(rows)


def write_notes():
    head = open(os.path.join(HERE, 'notes_head_zc.md'), encoding='ascii').read()
    tail = open(os.path.join(HERE, 'notes_tail_zc.md'), encoding='ascii').read()
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(head.rstrip('\n') + '\n\n' + table() + '\n\n' + tail.lstrip('\n'))


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
