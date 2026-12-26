# -*- coding: utf-8 -*-
"""gen_za.py - single source of truth for Horizons batch ZA (round 7 "Tapestry": stories of the threads TL TH TN TC TK
TQ TM).

21 true stories (random event triggers, three choices each), three per thread, each tied to ONE technology of the
thread (TECH_HZ_*, content/r7/TECH_PLAN_R7.tsv) and spread over the thread's eras.  Writes, relative to the batch
folder (the parent of this _work folder):
    Modules/Horizons/Horizons_ZA_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZA_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZA_CIV4GameText.xml
    art_ZA.tsv, notes_ZA.md

Pattern: staging/AV/_work/gen_av.py (round 6), with the round-7 rules of ROUND7_GUIDE.md "Stories":
  * Type EVENTTRIGGER_HZ_ZA_E<nn>_<NAME>, choices EVENT_HZ_ZA_E<nn>_<NAME>_1..3, <nn> = era number of the technology
    (read from the plan, never typed by hand);
  * iWeight -1, PythonCanDo hzTapestryStoryTurn (batch TX's stateless pacer, HzTapestry.storyTurn), not recurring,
    iPercentGamesActive 100;
  * AndPreReqs = exactly the one TECH_HZ_* technology; ObsoleteTechs = the gateway two eras later (none for the last
    two eras);
  * bPickCity 1 + iMinPopulation by era (the city is drawn at random among the player's cities that are large enough,
    CvPlayer::pickTriggerCity 22971-22999 with iCityFoodWeight 0); stories of the sea also need a coast plot among the
    picked city's 37 plots (iNumPlotsRequired 1 + TerrainsRequired TERRAIN_COAST, no bOwnPlot); no building of any
    kind is required;
  * every choice is a city event (bPickCity 1) on the picked city: gold, culture, permanent +1 happy / health,
    festival turns, one free specialist; one choice costs nothing; never iTechPercent, iFood, plot changes.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_za.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
PLAN = os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')
BATCH = 'ZA'
THREADS = ['TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM']
THREAD_NAMES = {'TL': 'the Loom', 'TH': 'the Hearth', 'TN': 'the Tally', 'TC': 'the Chart', 'TK': 'the Hour',
                'TQ': 'the Keel', 'TM': 'the Remedy'}
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzTapestryStoryTurn'
COAST = 'TERRAIN_COAST'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# The picked city: drawn among the player's cities with at least this many citizens (by era number).
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Envelope per era number (round-4 QA envelope, gen_qa.py 731-732; Nanotech / Transhuman kept well inside QA's
# "F" row of 24000 gold / 8000 culture).  A gold COST is at most half the era's gain.
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
FOOD, PROD, COMM = 'YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, DOCTOR, SPY = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER',
    'SPECIALIST_DOCTOR', 'SPECIALIST_SPY')


def read_plan():
    with open(PLAN, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    return dict((r['type'].strip(), r) for r in rows if r.get('type'))


PLANROWS = read_plan()
STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent +1, city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the
    city).  No effect at all = the free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, events, art, coast=False):
    p = PLANROWS[tech]
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=ERAS.index(p['era'].strip().upper()), title=title,
                        people=people, source=source, news=news, text=text, events=events, art=art, coast=coast))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ TL the Loom
story('TL', 'TECH_HZ_DYEING', 'MUREX_PURPLE', 'The dog with the purple mouth',
      'Phoenician dyers of Tyre and Sidon',
      'Julius Pollux, Onomasticon 1.45-49 (2nd century AD): Heracles\' dog bites a murex on the shore, its mouth is '
      'stained purple, and the nymph Tyros asks for a robe of that colour; Tyrian purple from murex snails (Bolinus '
      'brandaris, Hexaplex trunculus), thousands of snails for a little dye, notorious stench, shell mounds at Sidon '
      '(Wikipedia, Hercules\'s Dog Discovers Purple Dye; World History Encyclopedia, Tyrian Purple).',
      'The dyers of the %s1_civ_adjective city of %s2_city have found a sea snail that stains cloth purple.',
      'A shepherd\'s dog on the beach below %s2_city cracked a sea snail in its jaws and came home with its mouth '
      'stained purple. Now the dyers gather the snails by the basket, break them open and steep them in vats for '
      'days. The colour does not fade in sun or washing, but the stink hangs over the whole town, and it takes '
      'thousands of snails to dye one robe. The Greeks told how the dog of Heracles found the purple of Tyre like '
      'this, and the empty shells piled up at Sidon in hills.',
      [ev('Keep the purple for the robes of rulers and priests.', culture=150),
       ev('Sell purple cloth to every merchant who can pay.', gold=80, rgold=40),
       ev('Move the dye vats outside the walls, downwind.', health=1)],
      'A Phoenician dye works on a rocky shore: a brown dog with a vivid purple-stained muzzle beside a basket of '
      'spiny murex shells; behind, stone vats and dyed cloth drying on lines in deep purple; a heap of broken shells. '
      'Warm sandstone, sea blue, the one strong colour is the purple.',
      coast=True)

story('TL', 'TECH_HZ_JACQUARD_LOOM', 'BURNED_LOOM', 'The loom they burned',
      'the silk weavers (canuts) of Lyon',
      'Britannica and Wikipedia, Joseph Marie Jacquard: punched-card loom patented 1804; Lyon weavers burned looms '
      'put into production and attacked Jacquard; imperial decree of 15 April 1805 (a bonus of 50 francs per loom '
      'for six years) and a pension of 3,000 francs from the city (napoleon.org biography); about 11,000 in use in '
      'France by 1812 (figure disputed, so the popup says "thousands"); statue in Lyon on the site where his loom '
      'was destroyed.',
      'Silk weavers of the %s1_civ_adjective city of %s2_city have burned a loom that reads punched cards.',
      'An inventor of %s2_city has built a loom that weaves the richest silk patterns by itself, following a chain of '
      'punched cards, so that the boy who pulled the cords of the old draw loom is no longer needed. The '
      'weavers fear for their bread. They have dragged the machine into the square, broken it up and burned it. In '
      'Lyon Joseph-Marie Jacquard\'s loom met this fate, yet within a few years thousands of them were at work in '
      'France, and the city later raised his statue where his loom had been destroyed.',
      [ev('Pay the inventor a pension and a fee for every loom.', gold=-600, spec=(ENGINEER, 1)),
       ev('Let the weavers keep their old draw looms for now.', happyturns=6),
       ev('Set up the card looms in a new workshop and sell the silk.', gold=1200, rgold=400)],
      'A town square in early 19th-century Lyon: a wooden Jacquard loom, recognisable by the long chain of '
      'punched cards hanging from its top, broken and burning on a bonfire; angry weavers in aprons around it, '
      'tall silk-weavers\' houses with big windows behind. Firelight orange, grey stone, a few bright silk threads.')

story('TL', 'TECH_HZ_SYNTHETIC_FIBERS', 'NYLON_QUEUE', 'The stocking queue',
      'shoppers of Pittsburgh',
      'Wikipedia, Nylon riots; Smithsonian Magazine, Stocking Series part 1 (2012): June 1946 in Pittsburgh some '
      '40,000 people queued (estimates 30,000-40,000) for 13,000 pairs (10,000-13,000), fights in the line; nylon '
      'went to parachutes in the war; the advertising line "made from coal, air and water".',
      'Forty thousand shoppers in the %s1_civ_adjective city of %s2_city are queueing for thirteen thousand pairs of stockings.',
      'A shop in %s2_city announced a sale of stockings knitted from the new synthetic fibre, a thread made, as the '
      'advertisements say, from coal, air and water, and sheerer than silk. Before dawn the queue stretched for more '
      'than a mile. Forty thousand people are in it and thirteen thousand pairs are on the shelves, and the first '
      'fights have broken out. In Pittsburgh in June 1946, after the war years in which nylon went into parachutes, '
      'such a queue made the news across the country.',
      [ev('One pair to a customer, and keep the queue moving.', happyturns=6),
       ev('Build a second mill and sell to everyone.', gold=1500, rgold=700),
       ev('Put the first pair in the city museum.', culture=1000)],
      'A 1940s city street: a queue of women in coats and hats stretching round the block to a hosiery shop window '
      'with a sign of a single stocking; a policeman at the door, a scuffle in the line. Muted 1940s colours, the '
      'sheer stocking in the window lit.')

# ------------------------------------------------------------------ TH the Hearth
story('TH', 'TECH_HZ_OIL_PRESSING', 'THALES_PRESSES', 'The philosopher who hired every press',
      'the olive growers of Miletus and Chios',
      'Aristotle, Politics 1.11, 1259a: Thales, mocked for his poverty, foresaw a great olive crop from the stars '
      'while it was still winter, paid small deposits on all the olive presses of Miletus and Chios, and at harvest '
      'let them at his own price, to show that philosophers can be rich if they wish; Aristotle adds that the trick '
      'is a monopoly anyone can use.',
      'A stargazer of the %s1_civ_adjective city of %s2_city has hired every olive press in the district.',
      'People in %s2_city laughed at the stargazer: if his learning were worth anything, why was he poor? This '
      'winter, reading the sky, he foresaw a great olive harvest, and while nobody wanted them he put small deposits '
      'on every olive press in the district. Now the olives are in, everyone needs a press at once, and he names his '
      'price. Aristotle tells this of Thales of Miletus, who wished to show that a philosopher could easily be rich if '
      'he cared to be.',
      [ev('Pay his price. The oil must be pressed.', gold=-50, health=1),
       ev('Make him let the presses at a fair rent.', happyturns=5),
       ev('Ask him to teach the young what else the stars can tell.', spec=(SCIENTIST, 1))],
      'An olive press yard in ancient Ionia: a lean bearded philosopher in a plain cloak sitting calmly on the beam '
      'of a stone olive press, a wax tablet in his lap, while a crowd of farmers with baskets of black olives argue '
      'with him. Silver-green olive leaves, white stone, golden oil running into a jar.')

story('TH', 'TECH_HZ_COFFEEHOUSES', 'COFFEEHOUSE_BAN', 'The proclamation against coffeehouses',
      'the coffeehouse keepers and customers of London',
      'A Proclamation for the Suppression of Coffee-Houses, Charles II, dated 29 December 1675, effective 10 January '
      '1676 ("the great resort of idle and disaffected persons", where "false, malitious and scandalous reports are '
      'devised and spread abroad"); after protest by merchants and some ministers a further proclamation of 8 '
      'January 1676 gave keepers leave to trade until June and the matter was dropped (Markman Ellis, The Coffee '
      'House, 2004; Grub Street Project R226464).',
      'The ruler of the %s1_civ_adjective people has ordered every coffeehouse in %s2_city closed, and the city is in uproar.',
      'In the coffeehouses of %s2_city anyone with a penny for a dish of coffee may sit all afternoon, read the '
      'newsletters and argue about the government, and the government has noticed. A proclamation orders every '
      'coffeehouse closed within twelve days, as haunts of idle and disaffected people where false reports are '
      'spread. Merchants, lawyers and even ministers protest. In London Charles II issued such a proclamation on 29 '
      'December 1675, and within days he backed down before it ever took effect.',
      [ev('Withdraw the proclamation, and let them talk.', happy=1),
       ev('License the coffeehouses and tax every dish.', gold=600, rgold=300),
       ev('Let them stay open, and send informers to listen.', spec=(SPY, 1))],
      'A crowded 17th-century London coffeehouse: long wooden tables, men in periwigs reading newsletters, a '
      'serving boy with a tall coffee pot, and a town crier at the door reading a printed royal proclamation while '
      'the customers laugh or protest. Dark wood, candlelight, white clay pipes.')

story('TH', 'TECH_HZ_CELLULAR_AGRICULTURE', 'LAB_BURGER', 'A burger from a dish',
      'food scientists and tasters in London',
      'Reuters / BBC / The Guardian, 5 August 2013: the first cultured beef burger, about 20,000 strips of muscle '
      'grown from cow stem cells at Maastricht University, cooked and tasted live in London; it cost about '
      '250,000 euros (215,000 pounds); tasters said it was "close to meat" but not as juicy.',
      'Food critics in the %s1_civ_adjective city of %s2_city have tasted a burger grown from cells in a laboratory.',
      'Before the cameras in %s2_city a cook has fried a burger that no slaughtered animal went into: about twenty '
      'thousand thin strips of muscle, each grown in a dish from a few cells taken from a living cow. It took years '
      'and cost a fortune. The tasters chewed carefully and said it was close to meat, but not as juicy. In London on '
      '5 August 2013 the first cultured beef burger was cooked and tasted just like this; it had cost about '
      '250,000 euros.',
      [ev('Fund the research until it is cheap.', gold=-1500, spec=(SCIENTIST, 1)),
       ev('Serve it at the city fair and let everyone taste.', culture=2000),
       ev('Thank the cook. Beef is cheap enough.')],
      'A television studio kitchen: a single small burger patty sizzling in a frying pan under bright lights, beside '
      'it a laboratory petri dish holding thin pink strands of grown muscle; two tasters with forks, cameras in '
      'the background. Clean white and steel, the warm brown of the burger as the focus.')

# ------------------------------------------------------------------ TN the Tally
story('TN', 'TECH_HZ_POSITIONAL_NOTATION', 'NUMERALS_BANNED', 'Numbers too easy to forge',
      'the money changers of Florence',
      'Statutes of the Arte del Cambio of Florence, 1299: members forbidden to use the Hindu-Arabic figures in '
      'their books and to write amounts in Roman numerals or in words; no reason is given in the statute, the usual '
      'explanation being that the new figures were easy to alter (Cajori, A History of Mathematics, 1893; cairn.info '
      'article citing the Statuti dell\'Arte del Cambio, 1955 edition, which dates the prohibition 1299-1316).',
      'The money changers\' guild of the %s1_civ_adjective city of %s2_city has banned the new numerals from its ledgers.',
      'The merchants of %s2_city have learned from eastern traders to reckon with nine signs and a zero, and sums '
      'that took an hour on the counting board now take minutes on paper. But the money changers\' guild has '
      'forbidden its members to write the new figures in their books. A zero, people say, is easily turned into a '
      'six or a nine, so accounts must be kept in the old numerals or written out in words. The money changers of '
      'Florence made just such a rule in 1299.',
      [ev('Obey the guild. Keep the books in words.'),
       ev('Open a reckoning school for merchants\' sons.', gold=-100, spec=(MERCHANT, 1)),
       ev('Let every merchant use the new figures.', gold=250, rgold=100)],
      'A medieval Italian counting house: a money changer at a green cloth-covered table with coins and a heavy '
      'ledger, angrily crossing out a column of Hindu-Arabic figures with a quill while a young clerk looks on; a '
      'guild notice nailed to the wall. Deep green, gold coins, parchment.')

story('TN', 'TECH_HZ_LOGARITHMS', 'BRIGGS_NAPIER', 'A quarter of an hour of silence',
      'Henry Briggs of Gresham College and John Napier of Merchiston',
      'William Lilly, History of his Life and Times, from the account of John Marr: Briggs came to Merchiston in '
      '1615 "where almost one quarter of an hour was spent, each beholding other with admiration, before one word '
      'was spoken" (quoted in MacTutor, Henry Briggs); Napier\'s Mirifici Logarithmorum Canonis Descriptio, 1614; '
      'Briggs computed logarithms to base ten (Arithmetica Logarithmica, 1624).',
      'A professor of the %s1_civ_adjective city of %s2_city has ridden for days to meet the inventor of logarithms.',
      'A professor of geometry from %s2_city read a little book of tables that turns multiplying into adding, and '
      'could not rest until he had met its author. After days on the road he reached the inventor\'s castle. When '
      'they met, it is told, almost a quarter of an hour passed, each beholding the other with admiration, before '
      'one word was spoken. In 1615 Henry Briggs travelled from London to Edinburgh to meet John Napier so, and went '
      'on to compute the tables to base ten.',
      [ev('Print the new tables for every navigator and astronomer.', culture=600),
       ev('Give the professor a chair and students.', spec=(SCIENTIST, 1)),
       ev('Sell the tables to every ship\'s master in port.', gold=600, rgold=300)],
      'A stone hall of a Scottish tower house, 1615: two men in black doublets and white ruffs standing face to '
      'face in silent amazement, one just arrived in a travelling cloak, a small printed book of number tables open '
      'on the table between them. Grey stone, candlelight, black and white.')

story('TN', 'TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY', 'SECRET_KEYS', 'The secret that could not be told',
      'the mathematicians of GCHQ',
      'Wikipedia, James H. Ellis; Bruce Schneier, The Secret Story of Non-Secret Encryption (1998): Ellis\'s '
      'classified report on non-secret encryption, January 1970; Clifford Cocks\'s scheme of 1973 (essentially '
      'RSA); Malcolm Williamson\'s key exchange of 1974 (essentially Diffie-Hellman); Diffie and Hellman published '
      'in 1976, Rivest, Shamir and Adleman in 1977; GCHQ disclosed its work in December 1997. Living people are not '
      'named in the popup.',
      'Code makers of the %s1_civ_adjective city of %s2_city have solved a great problem, and may tell no one.',
      'Every cipher ever used needs a key that both sides hold, and the key must be carried in secret. Now the '
      'code makers of the signals bureau at %s2_city have shown that it can be done otherwise: a lock that anyone '
      'can close with a public key, and only the holder of a private key can open. The work is classified. In '
      'Britain, mathematicians of GCHQ found this between 1970 and 1974 and kept silent while others published it '
      'in 1976 and 1977; their part was revealed only in 1997.',
      [ev('Keep it secret. Our own codes come first.', spec=(SPY, 1)),
       ev('Let every bank and merchant use it.', gold=1500, rgold=700),
       ev('Honour the code makers, quietly, behind closed doors.', happyturns=5)],
      'A 1970s government office: a mathematician at a cluttered desk with a blackboard of modular arithmetic '
      'behind him, a red CLASSIFIED stamp on the folder in front of him, and a padlock with two different keys, one '
      'brass and open to all, one hidden in his hand. Grey-green office, chalk white, one red stamp.')

# ------------------------------------------------------------------ TC the Chart
story('TC', 'TECH_HZ_WAYFINDING', 'THREE_RAVENS', 'Three ravens',
      'the Norse seafarers of the Faroes and Norway',
      'Landnamabok (Sturlubok, ch. 2): Floki Vilgerdarson sailed from the Faroes with three ravens; the first flew '
      'back toward the Faroes, the second flew up and returned to the ship, the third flew on toward the land and '
      'they followed it; he was called Hrafna-Floki, Raven-Floki (Wikipedia, Hrafna-Floki Vilgerdarson).',
      'Seafarers of the %s1_civ_adjective city of %s2_city have sailed to find a land over the sea with three ravens aboard.',
      'Seafarers from %s2_city have heard of a land far over the open sea, and set out to find it with three ravens '
      'in a cage. Out of sight of land they let the first go: it flew back the way they had come. The second circled '
      'the ship and came back to the deck. The third flew on ahead and did not return, and they followed it to a new '
      'shore. The Book of Settlements tells how Floki Vilgerdarson reached Iceland so, and he was called Raven-Floki '
      'ever after.',
      [ev('Make a song of the captain and his ravens.', culture=150),
       ev('Bring back fish and timber from the new shore.', gold=80, rgold=40),
       ev('Feed the ravens, and let them go free.')],
      'A Norse ship with a square sail on a grey northern sea, no land in sight; a man at the prow releasing a '
      'black raven from his hands, the bird flying ahead toward a faint line of snowy mountains on the horizon. '
      'Slate grey sea, black raven, pale gold dawn light.',
      coast=True)

story('TC', 'TECH_HZ_GEODESY', 'SHRUNKEN_KINGDOM', 'The kingdom that shrank',
      'the astronomers of the Paris Academy of Sciences',
      'Paris Observatory (bibnum.obspm.fr, La Hire and the map of France): Jean Picard and Philippe de La Hire fixed '
      'the coasts of France by astronomical observation in 1679-1682; the corrected outline, laid over Sanson\'s, '
      'took a large area from the kingdom; La Hire presented it to the Academy in 1684, printed 1693. The king\'s '
      'complaint is an anecdote with no primary source found, so the popup says "is said to".',
      'Surveyors of the %s1_civ_adjective academy at %s2_city have redrawn the coast, and the realm has shrunk.',
      'The astronomers of %s2_city have measured the coast afresh, fixing every headland by the stars and by '
      'chains of triangles, and laid their outline over the old map. Almost everywhere the true coast lies inside '
      'the old one: on paper the realm has lost whole districts to the sea. When Jean Picard and Philippe de La Hire '
      'showed Louis XIV their corrected map of France in the 1680s, the king is said to have complained that their '
      'work had cost him more of his kingdom than his enemies had.',
      [ev('Accept the true map. Better small and right.', culture=600),
       ev('Send the surveyors to measure the whole country.', gold=-300, spec=(ENGINEER, 1)),
       ev('Hang both maps in the palace, and say nothing.')],
      'A 17th-century map of France on a table, the old coastline drawn in faded brown and a new, smaller coastline '
      'inked boldly over it in black; two astronomers with dividers and a quadrant beside a displeased king in a '
      'long curled wig. Parchment, ink black, royal blue and gold.')

story('TC', 'TECH_HZ_PULSAR_NAVIGATION', 'PULSAR_FIX', 'Lighthouses among the stars',
      'navigators of the outer Solar System',
      'NASA, SEXTANT (Station Explorer for X-ray Timing and Navigation Technology) on NICER aboard the ISS, November '
      '2017: first fully autonomous, real-time X-ray pulsar navigation in space, using four millisecond pulsars, '
      'position error below about 10 km within hours (Mitchell et al. 2018; NASA NTRS 20190032282). Signals take '
      'over an hour to cross from Earth to beyond Saturn (Saturn is 1.2-1.5 light-hours from Earth).',
      'A ship of the %s1_civ_adjective city of %s2_city has found its way beyond Saturn by the ticking of dead stars.',
      'A freighter bound out from %s2_city has lost its radio fix far beyond Saturn, where signals from home take '
      'more than an hour to arrive. Its navigator turned an X-ray telescope on four millisecond pulsars, the cores '
      'of dead stars that flash hundreds of times a second as steadily as good clocks, and from the arrival times '
      'of their pulses worked out where the ship was. In November 2017 the SEXTANT experiment on the International '
      'Space Station first did this by itself, to within about ten kilometres.',
      [ev('Fit a pulsar receiver on every ship.', gold=-4000, spec=(ENGINEER, 1)),
       ev('Publish the pulsar timing charts for every crew.', culture=5000),
       ev('Give the navigator a hero\'s welcome home.', happyturns=8)],
      'Deep space beyond Saturn (a small ringed planet far behind): a plain cylindrical cargo ship with a small '
      'X-ray telescope tube; thin coloured lines run from it to four tiny flashing points of light among the stars. '
      'Black space, cold blue-white pulsar flashes, warm amber ship lights.')

# ------------------------------------------------------------------ TK the Hour
story('TK', 'TECH_HZ_WATER_CLOCKS', 'STOP_THE_WATER', 'Stop the water',
      'the jurors and speakers of the Athenian courts',
      'Aristotle, Constitution of the Athenians 67: the length of speeches in court is measured by water clocks '
      '(klepsydrai) with small outlet tubes; the official in charge stops the tube while a law, a deposition or a '
      'treaty is read; equal water for both sides; a court water clock of about 400 BC was found in the Athenian '
      'Agora (Hesperia; American School of Classical Studies). The speakers\' call to stop the water is the formula '
      '"epilabe to hydor" in the Attic orators.',
      'The judges of the %s1_civ_adjective city of %s2_city now time every speech in court with a water clock.',
      'Trials in %s2_city used to last as long as the loudest speaker could talk. Now a clay jar of water stands '
      'before the judges, with a little spout near the bottom, and each side may speak only while its water runs '
      'out. When a law or a witness statement is read aloud, an official puts his finger over the spout, so that '
      'time is not charged to the speaker. Aristotle describes such water clocks in the law courts of Athens, where '
      'speakers would call out to stop the water.',
      [ev('Give every case the same measure of water.', happy=1),
       ev('Charge a fee for each jar of water used in court.', gold=60, rgold=40),
       ev('Set a water clock in the market so all may know the hour.', culture=150)],
      'An ancient Greek law court: a red-and-black painted clay jar on a stand with water running from a small bronze '
      'spout into a jar below, an official holding his finger ready over the spout, a speaker in a himation '
      'gesturing to rows of jurors. Terracotta red, white marble, clear water.')

story('TK', 'TECH_HZ_PENDULUM_CLOCK', 'CATHEDRAL_LAMP', 'The lamp in the cathedral',
      'Galileo Galilei, then a medical student at Pisa',
      'Vincenzo Viviani, Racconto istorico della vita di Galileo (written 1654-59, printed 1717): as a student at '
      'Pisa Galileo watched a lamp swinging in the cathedral and found its swings isochronous, timing them by his '
      'pulse; Antonio Favaro showed that the lamp now shown there was hung later (Museo Galileo); Galileo wrote of '
      'isochronism in 1602; Christiaan Huygens designed the first pendulum clock in 1656 (patented 1657).',
      'A young student of the %s1_civ_adjective city of %s2_city has timed a swinging lamp by his own pulse.',
      'During a long service in the cathedral of %s2_city a young medical student stopped listening and watched a '
      'lamp swinging on its chain. Whether it swung wide or hardly at all, each swing seemed to take the same time. '
      'He checked it against his own pulse, and he was right: a pendulum keeps time. So Vincenzo Viviani tells of his '
      'teacher Galileo in the cathedral of Pisa. The lamp shown there today was hung later, and Christiaan Huygens '
      'designed the first pendulum clock in 1656.',
      [ev('Have a clock built on his principle for the town hall.', gold=-300, culture=600),
       ev('Send him back to his medicine books.'),
       ev('Let him teach mathematics instead.', spec=(SCIENTIST, 1))],
      'The dim nave of an Italian Romanesque cathedral with striped marble arches: a bronze oil lamp swinging on a '
      'long chain, and a young man in a dark student\'s gown with two fingers on his wrist, counting his pulse as he '
      'watches it. Black and white marble, warm lamplight, gold mosaic glints.')

story('TK', 'TECH_HZ_STANDARD_TIME', 'TWO_NOONS', 'The day of two noons',
      'railway men, jewellers and townspeople of North America',
      'Library of Congress, In Custodia Legis (November 2024), and Union Pacific Railroad Museum: on 18 November 1883 '
      'the railways of the United States and Canada adopted standard time in zones; clocks were reset at noon by '
      'telegraph signals from observatories, so many towns heard noon twice (the Day of Two Noons); Congress made '
      'standard time law only in the Standard Time Act of 1918.',
      'The clocks of the %s1_civ_adjective city of %s2_city struck noon twice today: the railways have brought standard time.',
      'Until today every town along the line kept its own time by the sun, and a railway timetable needed dozens of '
      'local times. At noon today the jeweller of %s2_city stopped his clock, waited for the telegraph signal from the '
      'observatory, and set it back by some minutes to the new railway time, and the bells rang noon twice. On 18 '
      'November 1883 the railways of the United States and Canada went over to standard time zones like this, though '
      'the law adopted them only in 1918.',
      [ev('Set every public clock by the railway.', gold=900, rgold=500),
       ev('Keep the sun\'s time on the old church clock beside it.', culture=800),
       ev('Ring the bells, and make it a holiday.', happyturns=6)],
      'A small American railway town street in 1883: a crowd of townspeople with pocket watches gathered under a '
      'big station clock showing noon, a jeweller on a ladder moving the hands back, a telegraph wire overhead and a '
      'steam locomotive waiting at the platform. Brick red, black iron, brass watch faces.')

# ------------------------------------------------------------------ TQ the Keel
story('TQ', 'TECH_HZ_MONSOON_SAILING', 'CASTAWAY_PILOT', 'The castaway who knew the way',
      'Greek, Egyptian and Indian sailors of the Red Sea',
      'Strabo, Geography 2.3.4, after Posidonius: the guards of the Arabian Gulf brought an Indian found half dead, '
      'alone on a stranded ship, to Ptolemy VIII (Euergetes II); taught Greek, he offered to guide a voyage to '
      'India, and Eudoxus of Cyzicus sailed with him (about 118 BC) and came back with perfumes and precious stones, '
      'which the king took; Strabo doubted the tale (Wikipedia, Eudoxus of Cyzicus).',
      'A half-drowned sailor from a far country has offered to guide ships of the %s1_civ_adjective city of %s2_city over the open sea.',
      'Coast guards near %s2_city have found a foreign sailor alone and half dead on a stranded ship. When he had '
      'learned enough of our language, he told how his ship had lost its way, and offered to guide our ships back '
      'across the open sea to his own country, with the summer wind behind them and the winter wind to bring them '
      'home. Strabo tells how such an Indian castaway guided Eudoxus of Cyzicus to India, and how Eudoxus came home '
      'with perfumes and precious stones, which the king took for himself.',
      [ev('Send a ship with him, and trade for spices.', gold=200, rgold=50),
       ev('Write down all he knows of the winds.', culture=250),
       ev('Feed him well, and let him rest.', happyturns=4)],
      'A sunlit Red Sea shore in Ptolemaic Egypt: soldiers in Greek helmets carrying a thin, exhausted Indian sailor '
      'in a white dhoti from a battered stranded ship with a stitched-plank hull; behind them the open blue sea. '
      'Sand gold, turquoise water, white linen.',
      coast=True)

story('TQ', 'TECH_HZ_FULL_RIGGED_SHIPS', 'CAPE_BOJADOR', 'Beyond the cape of no return',
      'the Portuguese captains of Prince Henry',
      'Gomes Eanes de Zurara, Chronicle of the Discovery and Conquest of Guinea, ch. 8-9: sailors held that beyond '
      'Cape Bojador there were no people, shallow seas and currents so fierce that no ship could return; Gil Eanes '
      'turned back in 1433, was sent again by Prince Henry and passed the cape in 1434, bringing back plants called '
      'Saint Mary\'s roses as proof (Wikipedia, Gil Eanes; Project Gutenberg 35764).',
      'A ship of the %s1_civ_adjective city of %s2_city has passed the cape that sailors swore could not be passed.',
      'For years the captains of %s2_city turned back at the same cape. Beyond it, sailors swore, there were no '
      'people, the sea was shallow and the currents so fierce that no ship that passed could ever return. Last '
      'year one more captain turned back. This year he was sent again, held his course, and passed it. Beyond '
      'lay only more coast and calm water, and he brought home a handful of wild plants to prove it. So Gil Eanes '
      'passed Cape Bojador in 1434.',
      [ev('Send ships further down the coast to trade.', gold=700, rgold=300),
       ev('Plant the wild roses in the palace garden.', culture=600),
       ev('Teach every pilot the way past the cape.', spec=(SCIENTIST, 1))],
      'A small 15th-century Portuguese ship with a lateen sail standing far out from a low yellow desert cape with '
      'breaking surf; on deck the captain holds up a sprig of small wild roses. Ochre cape, Atlantic blue, white '
      'surf, red cross on the sail.',
      coast=True)

story('TQ', 'TECH_HZ_OCEANOGRAPHY', 'BATHYBIUS', 'The slime that was never alive',
      'the scientists of the Challenger expedition',
      'Wikipedia, Bathybius haeckelii: Thomas Huxley named the "slime" in 1868 (after Haeckel); the Challenger '
      'expedition (1872-76) never found it in fresh samples; the ship\'s chemist John Young Buchanan showed in 1875 '
      'that it was calcium sulfate precipitated from seawater by the preserving alcohol; Huxley published a '
      'retraction in Nature; Haeckel held out until 1883.',
      'The chemist of a %s1_civ_adjective survey ship from %s2_city has found that the famous deep-sea slime is not alive.',
      'Years ago naturalists of %s2_city found a jelly in mud from the deep sea floor and declared it the simplest '
      'life on Earth, a living slime spread over the bottom of every ocean. Our survey ship has dredged the deep '
      'hundreds of times and never found it in fresh mud. Now the ship\'s chemist has made it in a jar: pour the '
      'alcohol used to keep the samples into seawater, and the jelly appears. In 1875 John Young Buchanan of the '
      'Challenger showed this of Bathybius, and Thomas Huxley, who had named it, admitted his mistake.',
      [ev('Publish the result, mistake and all.', culture=1000),
       ev('Sell the deep soundings to the cable companies.', gold=1200, rgold=600),
       ev('Let the naturalists keep their slime a little longer.')],
      'The laboratory cabin of a Victorian steam-and-sail research ship: a bearded chemist holding up a glass jar '
      'in which a cloudy white jelly has formed, sample bottles of grey deep-sea mud on shelves, a porthole showing '
      'the open ocean. Brass, mahogany, the milky jelly lit by a lamp.',
      coast=True)

# ------------------------------------------------------------------ TM the Remedy
story('TM', 'TECH_HZ_SURGERY', 'NEW_NOSE', 'A new nose',
      'the surgeons of ancient India',
      'Sushruta Samhita, Sutrasthana 16: the defect is measured with a leaf, a flap of the same shape is cut from '
      'the cheek and left attached by a pedicle, then sewn over the nose with two small tubes in the nostrils; '
      'nose cutting was a punishment; the forehead flap that grew from this method is still called the Indian flap '
      '(Hektoen International, Sushruta; Google Arts and Culture, Susruta Samhita).',
      'A surgeon of the %s1_civ_adjective city of %s2_city has given a man a new nose.',
      'A man of %s2_city lost his nose, cut off as a punishment, and has lived in shame ever since. Now a surgeon '
      'has measured the wound with a leaf, cut a flap of skin of the same shape from his cheek, leaving it joined at '
      'one end so that it stays alive, and sewn it over the wound, with two little tubes so that he can breathe. The '
      'Sushruta Samhita, the old Indian book of surgery, describes this operation, and the forehead flap that grew '
      'from it is still called the Indian flap.',
      [ev('Let the surgeon teach his art to pupils.', spec=(DOCTOR, 1)),
       ev('Honour the surgeon before the whole city.', culture=150),
       ev('Pay the surgeon to treat all the wounded of the city.', gold=-40, health=1)],
      'An ancient Indian surgeon in white cloth kneeling beside a seated patient, holding a large green leaf up to '
      'the patient\'s face as a pattern, with bronze instruments laid out on a cloth and a small oil lamp. Warm '
      'ochre walls, white cotton, green leaf.')

story('TM', 'TECH_HZ_GERM_THEORY', 'WASH_HANDS', 'Wash your hands',
      'the doctors and mothers of the Vienna General Hospital',
      'Wikipedia, Ignaz Semmelweis; Science History Institute: in the First Obstetric Clinic in Vienna, served by '
      'doctors and students who also did autopsies, puerperal fever killed many more mothers than in the midwives\' '
      'clinic; after his colleague Kolletschka died of a dissection wound (March 1847) Semmelweis ordered washing '
      'in chlorinated lime (May 1847); mortality fell from about 18 percent (April 1847) to about 2 percent and '
      'below; his colleagues largely rejected the finding.',
      'A doctor of the %s1_civ_adjective city of %s2_city says that physicians themselves carry childbed fever.',
      'In the lying-in hospital of %s2_city one ward loses far more mothers to childbed fever than the other. The '
      'difference, a young doctor has noticed, is that the first is served by doctors and students who come straight '
      'from dissecting the dead. He has made them all wash their hands in chlorinated lime, and deaths have fallen '
      'from almost one mother in five to about one in fifty. His seniors refuse to believe him. In Vienna in 1847 '
      'Ignaz Semmelweis did exactly this, and for years he was not believed.',
      [ev('Order every doctor to wash before each patient.', health=1),
       ev('Publish his figures for every physician to read.', culture=1000),
       ev('Give him a ward of his own, and students.', gold=-500, spec=(DOCTOR, 1))],
      'A 19th-century hospital ward in Vienna: a young doctor in a dark frock coat scrubbing his hands in a white '
      'basin of chlorine water while older doctors in top hats watch with folded arms; rows of iron beds with '
      'mothers behind. Pale green walls, white linen, the basin as the bright centre.')

story('TM', 'TECH_HZ_CONNECTOMICS', 'CUBIC_MILLIMETRE', 'Half a grain of rice',
      'a patient, surgeons and neuroscientists',
      'Shapson-Coe et al., A petavoxel fragment of human cerebral cortex reconstructed at nanoscale resolution, '
      'Science 384, 10 May 2024 (Harvard and Google): about one cubic millimetre of temporal cortex removed to reach '
      'an epileptic focus, cut into about 5,000 slices for the electron microscope; about 57,000 cells and 150 '
      'million synapses; 1.4 petabytes; Google Research blog: "roughly the size of half a grain of rice". A human '
      'brain is about 1.2 million cubic millimetres.',
      'Scientists of the %s1_civ_adjective city of %s2_city have mapped every cell and connection in a speck of human brain.',
      'A patient of %s2_city who needed surgery for epilepsy let the scientists keep a speck of brain that the '
      'surgeons had to remove on the way: one cubic millimetre, about half a grain of rice. Cut into five thousand '
      'slices and photographed under the electron microscope, it held some 57,000 cells and 150 million '
      'connections, and the pictures filled 1.4 petabytes. A whole brain is about a million times larger. Scientists '
      'at Harvard and Google published such a map of human cortex in 2024.',
      [ev('Fund the mapping of a whole brain.', gold=-3000, spec=(SCIENTIST, 1)),
       ev('Open the map to every scientist in the world.', culture=4000),
       ev('Thank the patient, and keep the name private.', happyturns=5)],
      'A dark laboratory screen filling the picture with a glowing 3D reconstruction of neurons from a tiny cube '
      'of brain: tangled branching cells in many bright colours; in the foreground a gloved hand holds a small '
      'resin block with a speck of tissue. Black background, neon colours, one pale-gold resin block.')


# ====================================================================================== ORDER
# File order = pacing rank within each era (all three story batches together, by trigger index): era first, then the
# thread order of the guide's table.
STORIES.sort(key=lambda s: (s['era'], THREADS.index(s['thread'])))


# ====================================================================================== EMITTERS
def tname(s):
    return 'E%02d_%s' % (s['era'], s['name'])


def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def etype(s, i):
    return 'EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def art_id(s):
    return 'hz_%s_%s' % (BATCH.lower(), s['name'].lower())


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_1' % (BATCH, tname(s))


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def obsolete(s):
    n = s['era'] + 2
    return [GATEWAYS[n]] if n < len(GATEWAYS) else []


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
    if s['coast']:
        a('\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>')
        a('\t\t\t<TerrainsRequired>')
        a('\t\t\t\t<TerrainType>%s</TerrainType>' % COAST)
        a('\t\t\t</TerrainsRequired>')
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


def build():
    gen = 'Generated by HorizonsDev/staging/ZA/_work/gen_za.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZA (round 7 Tapestry): stories of the threads TL TH TN TC TK TQ TM, one true episode per trigger, each tied to one round-7 technology. iWeight -1, paced by the PythonCanDo hook %s of batch TX (a story may fire only on its own turn slot within its era: game turn modulo (8 x stories of the era) == 8 x its rank in the era, rank = trigger index order of all story batches): KEEP THE FILE ORDER. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZA (round 7 Tapestry): the three choices of each story (city effects on the picked city). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s %s: %s (%s, %s) -->' % (s['thread'], THREAD_NAMES[s['thread']], s['title'], s['tech'],
                                                ERAS[s['era']].title())
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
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
    """Coarse kind of a choice, for the 'three different kinds' rule."""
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
    """Costs nothing at all and is always applicable (ROUND5_GUIDE rule 9): no gold cost, no culture."""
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
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            problems.append('%s: world news should name the civilization and the city in 8-30 words' % k)
    if WEIGHT != -1 or HOOK != 'hzTapestryStoryTurn':
        problems.append('iWeight -1 and the pacer hzTapestryStoryTurn are required')
    names = [s['name'] for s in STORIES]
    if len(set(names)) != len(names):
        problems.append('duplicate story name')
    per_thread = collections.defaultdict(list)
    for s in STORIES:
        per_thread[s['thread']].append(s)
    for th in THREADS:
        got = per_thread.get(th, [])
        if len(got) != 3:
            problems.append('thread %s has %d stories (want 3)' % (th, len(got)))
        elif len(set(x['era'] for x in got)) != 3:
            problems.append('thread %s: the three stories are not in three different eras' % th)
    if set(per_thread) - set(THREADS):
        problems.append('stories of threads outside ZA: %s' % sorted(set(per_thread) - set(THREADS)))
    for s in STORIES:
        nm = s['name']
        p = PLANROWS.get(s['tech'])
        if p is None or p['thread'].strip() != s['thread']:
            problems.append('%s: %s is not a technology of thread %s in the plan' % (nm, s['tech'], s['thread']))
        if len(s['events']) != 3:
            problems.append('%s: %d choices (want 3)' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing' % nm)
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}:
                problems.append('%s_%d: unknown effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold differ in sign' % (nm, i))
            gain = max(0, (e.get('gold') or 0)) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[era]:
                problems.append('%s_%d: gold gain %d above the era envelope' % (nm, i, gain))
            if (e.get('gold') or 0) < 0 and -e['gold'] > GOLD_GAIN_MAX[era] // 2:
                problems.append('%s_%d: gold cost above half the era envelope' % (nm, i))
            if (e.get('gold') or 0) < 0 and not any(e.get(k) for k in ('culture', 'happy', 'health', 'happyturns', 'spec')):
                problems.append('%s_%d: a gold cost that buys nothing' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[era]:
                problems.append('%s_%d: culture above the era envelope' % (nm, i))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and e['spec'][1] != 1:
                problems.append('%s_%d: more than one free specialist' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        for x in (s['title'], s['people'], s['source'], s['art']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        if not (20 <= words(s['art']) <= 90):
            problems.append('%s: art brief has %d words (want 20-90)' % (nm, words(s['art'])))
    return problems


def describe(e):
    parts = []
    if e.get('gold'):
        g = e['gold']
        parts.append(('gold %d-%d' % (g, g + (e.get('rgold') or 0))) if g > 0 else ('costs %d gold' % -g))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('happy'):
        parts.append('+1 happy')
    if e.get('health'):
        parts.append('+1 health')
    if e.get('happyturns'):
        parts.append('%d festival turns' % e['happyturns'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').title())
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Thread | Technology (era) | Story | City | Choices (free one marked *) | People | Source |',
            '|---|---|---|---|---|---|---|']
    for s in STORIES:
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events'])
        rows.append('| %s | %s (%s; until %s) | %s | %s | %s | %s | %s |' % (
            s['thread'], s['tech'][len('TECH_HZ_'):], ERAS[s['era']].title(),
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['people'], s['source']))
    return '\n'.join(rows)


NOTES_HEAD = '''# Batch ZA - stories of the Loom, the Hearth, the Tally, the Chart, the Hour, the Keel and the Remedy (round 7 "Tapestry")

Generated by `_work/gen_za.py` (the one table: every name, number, text, source and art brief); checked by
`_work/verify_za.py`. Do not hand-edit the XML, the art file or this file.

## What it is

21 random event triggers `EVENTTRIGGER_HZ_ZA_E<nn>_<NAME>`, three per thread (TL TH TN TC TK TQ TM), each with three
choices `EVENT_HZ_ZA_E<nn>_<NAME>_1..3` (63 events, 105 text keys). Each tells one true episode of the thread's craft
as if it happened now to the player's people, then says in one sentence where and when it really happened. Each
needs exactly ONE round-7 technology of its thread; `<nn>` is that technology's era number taken from
`content\\r7\\TECH_PLAN_R7.tsv` by the generator.

## Engine pattern (ROUND7_GUIDE "Stories"; line numbers of `HZ\\engine\\c2c\\Sources`, read 2026-11-14)

* Firing: `iPercentGamesActive 100`, `iWeight -1` (tested every turn outside the random roll, `CvPlayer::doEvents`),
  not recurring (fires once per civilization), `<PythonCanDo>hzTapestryStoryTurn</PythonCanDo>` - batch TX's
  stateless pacer (`staging\\TX\\Python\\Contrib\\HzTapestry.py` `storyTurn`, read 2026-11-14: it parses `<nn>` from
  the Type prefix `EVENTTRIGGER_HZ_Z`, period 8 x stories of the era, slot 8 x rank). A False from PythonCanDo
  deletes the trigger data at once (`CvPlayer::initTriggeredData`, ENGINE_FACTS_R6 C11), so waiting for the slot
  leaks nothing.
* Window: `AndPreReqs` = the one `TECH_HZ_*`; `ObsoleteTechs` = the gateway two eras later
  (`TECH_<ERA+2>_LIFESTYLE`, Nanotech -> `TECH_GALACTIC_LIFESTYLE`, Transhuman never), as the validator's
  `hz_r7.GATEWAYS`. `verify_za.py` reads the WOVEN tree (tech_graph.tsv + weave/out/core_patch_techs.json + the
  plan): for 19 stories the gateway requires the story's technology, so the story cannot be skipped; for two it
  does not (Surgery is not needed for Medieval Lifestyle, Geodesy not for Atomic Lifestyle - each leads only to
  side branches), so a civilization that leaves that technology until two eras later never hears the story.
  Accepted: that is what the guide's obsolescence rule intends.
* The city: `bPickCity 1` + `iMinPopulation` (Ancient 3, Classical 4, Medieval 5, Renaissance 6, Industrial 8,
  Atomic 10, Information 12, Nanotech and Transhuman 14). `CvPlayer::pickTriggerCity` (`CvPlayer.cpp` 22971-22999)
  keeps the cities whose `CvCity::getTriggerValue` (`CvCity.cpp` 18494-18504) is not MIN_INT, i.e. that pass
  `CvCity::isEventTriggerPossible` (population test at 18415-18431); with `iCityFoodWeight` 0 every such city has
  value 0 and one is drawn at random. No building of any kind is required (none of another round-7 batch, as the
  guide demands).
* Stories of the sea (Murex purple, Three ravens, Castaway pilot, Cape Bojador, Bathybius) also need one
  `TERRAIN_COAST` plot among the picked city's 37 plots (`iNumPlotsRequired 1` + `TerrainsRequired`, no `bOwnPlot`;
  ENGINE_FACTS_R6 C9: only the picked city's plots are searched; none -> no event that turn, tried again later).
  No choice has a plot effect, so the coast plot only places the story. Every trigger has `bShowPlot 0` (as core
  sets on triggers without a plot): the popup does not jump the camera to the city tile or to an arbitrary coast
  plot.
* Choices are city events (`bPickCity 1` on each EventInfo), on the picked city: `iGold` (+ `iRandomGold`, same
  sign, `bGameSpeedScale 1`), `iCulture`, `iHappy` / `iHealth` +1 (permanent, safe on a trigger that fires once),
  `iHappyTurns`, one `FreeSpecialistCounts` entry (DOCTOR for the surgeons, SPY for informers and code makers,
  otherwise SCIENTIST, ENGINEER, MERCHANT). Never `iTechPercent`, `iFood`, `BuildingExtra*`, plot, feature, bonus
  or route changes, buildings, units, follow-ups or Python.
* Every trigger has a choice that costs nothing and can always be applied (no gold cost, no culture, no tech, no
  population; ROUND5_GUIDE rule 9) - an always-available choice keeps a -1 trigger from re-firing.
* Magnitudes: round-4 QA envelope by era (gold gain Ancient 120, Classical 250, Medieval 350, Renaissance 1000,
  Industrial 1800, Atomic 2500, Information 5000; Nanotech 8000 and Transhuman 12000, inside QA's 24000 for the far
  future), culture likewise (200 ... 3000; Nanotech 4000, Transhuman 6000), a gold cost at most half the envelope and
  always paired with a lasting gain, permanent happy / health +1, one specialist, festival up to 8 turns.

## Art

`art_ZA.tsv`: one `event` row per trigger, id `hz_za_<name>` = the file name of the trigger's `EventArt`
(`Art/Event_Images/Horizons/hz_za_<name>.dds`), with a painter's brief.

## Stories (thread, technology, city, choices, people, sources)

'''

NOTES_TAIL = '''

## Decisions

* Which three technologies: one early, one middle, one late in each thread, chosen where a true, datable episode
  of the technology changing somebody's life exists and nobody in the pack has told it yet. Avoided because the pack
  already tells them: Perkin's mauve (QA), Harrison and the Longitude Prize (EL, SR), variolation (EL), Jenner (SB
  Healing 4), Snow's pump (EL), Fleming (EL), Eratosthenes, al-Idrisi, Mercator and the Great Arc (SB The Map), the
  Ideal X container ship (SB Silk Road 5), Zheng He (SB), the pilgrim road (EE). Checked against every event text of
  the live mod and of every staged batch (all GameText keys containing EVENT) by keyword.
* Titles were checked against `names_existing_r7.tsv` (kinds `eventtrigger-title` and `event`) by `verify_za.py`.
* Living people are not named (the GCHQ mathematicians, the cultured-burger team, the H01 authors, the SEXTANT
  team); institutions are (GCHQ, Harvard, Google as the research partner named in the paper).
* Every popup tells the story as happening now in the picked city and closes with one sentence of the real history,
  as round 6's stories do. Legends and late accounts are marked as such: Heracles' dog ("the Greeks told"), Thales
  ("Aristotle tells"), Briggs and Napier ("it is told", Lilly's second-hand account), Galileo's lamp (Viviani's
  account, with Favaro's correction that the present lamp is later), the king's complaint about the map ("is said").

## Doubts

* Louis XIV's complaint about the shrunken map is widely repeated but I found no primary source; the popup says
  "is said to have complained" and gives no quotation. The survey itself (Picard and La Hire, presented 1684) is
  documented by the Paris Observatory.
* Jacquard: that the Lyon weavers burned his looms and attacked him is in Britannica; the role of the Conseil des
  prud'hommes in breaking a loom in public rests on 19th-century accounts, so the popup says only that the weavers
  burned it. The 1812 figure of 11,000 looms is disputed, so the popup says "thousands".
* Florence 1299: the statute gives no reason; the forgery explanation is the usual one and the popup says "people
  say". One source dates the prohibition 1299-1316.
* Coffeehouses: whether the proclamation of 8 January 1676 revoked or only postponed the ban differs between
  sources; the popup says only that the king backed down before it took effect (both readings agree on that).
* Eudoxus: Strabo himself doubted the tale (from Posidonius); the popup says "Strabo tells".
* Semmelweis: "almost one in five" is the April 1847 monthly rate (18.3 percent), "about one in fifty" the later
  monthly rates (about 2 percent); averages over longer periods are lower (about 10.7 to 2 percent).
* Sushruta: whether the original method used a cheek flap or a forehead flap is debated; the popup follows the
  text's cheek flap and says the forehead flap grew from it.
* Pulsar navigation: "to within about ten kilometres" is the reported real-time error of SEXTANT; the worst-axis goal
  and the RSS figure differ a little. The freighter beyond Saturn is the round's hard-science-fiction framing.
* Day of Two Noons: the jeweller is framing; dozens of local railway times is the usual figure.
* Coast stories pick only cities with a coast plot within reach; a civilization without one never hears them.
* The pacer reads the trigger index across all three story batches; the rank order inside an era therefore depends
  on module load order (ZA before ZB before ZC if loaded alphabetically). Nothing in this batch depends on that order.
'''


def write_notes():
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(NOTES_HEAD + table() + '\n' + NOTES_TAIL)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
