# -*- coding: ascii -*-
"""Generator for Horizons batch TN (round 7 "Tapestry"): the Tally - number and computation.

    python gen_tn.py

ONE table (TECHS, SPEC, GP, HINTS, REHOME below) holds every name, number and text of the batch. The script writes:
    staging/TN/Modules/Horizons/Horizons_TN_CIV4BuildingInfos.xml
    staging/TN/XML/GameText/Modules/Horizons/Horizons_TN_CIV4GameText.xml   (buildings AND technologies)
    staging/TN/techs_TN.tsv, art_TN.tsv, rehome_TN.tsv, gp_names_TN.tsv, hints_TN.json
Edit here, then re-run; never hand-edit the generated files. Costs come from the mod's cost table
(survey/house_cost_rule.txt via tools/hz_refs.json 'cost_base') at the technology's frozen cost column
(content/r7/cost_columns.tsv), x1 ordinary, x2 National Wonder, x6 World Wonder.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TN = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TN))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
COSTCOL = {}
for _line in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    _p = _line.split('\t')
    if len(_p) >= 3:
        COSTCOL[_p[0]] = (int(_p[1]), float(_p[2]))

EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def cost(tech, kind):
    return COST_BASE[COSTCOL[tech][0]] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (QF / FW pattern)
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
    return ('raw', [('BuildingType', 'BUILDING_' + b) for b in items])


def bonus_or(items):                          # PrereqBonuses: an OR list, CONTINUOUS requirement
    return ('raw', [('Bonus', 'BONUS_' + b) for b in items])


def gbec(pairs):                              # GlobalBuildingExtraCommerces
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', 'BUILDING_' + b), ('CommerceChanges', commerce(*c))])
                    for b, c in pairs])


def techcom(pairs):                           # TechCommerceChanges: hundredths, positional gold/research/culture/espionage
    return ('raw', [('TechCommerceChange', [('TechType', t), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for t, c in pairs])


def specs(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def freespecs(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iFreeSpecialistCount', n)])
                    for s, n in pairs])


def amount(pairs):                            # PrereqAmountBuildings
    return ('raw', [('PrereqBuilding', [('BuildingType', 'BUILDING_' + b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def freebonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', 'BONUS_' + b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(g, r, c):
    return [('CommerceChanges', commerce(g, r, c)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# ====================================================================================== the technologies
# key = TECH_HZ_<key>; name = the plan's display name (binding); effect = '' or ONE whitelist 'tag:value'
TECHS = []


def T(**k):
    TECHS.append(k)


T(key='ABACUS', name='Abacus', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:4;FLAVOR_SCIENCE:3', effect='bGoodyTech:1',
  quote='"Those are in truth exactly like counters on a reckoning-board. For these at the will of the reckoner are now '
        'worth a copper and now worth a talent." - Polybius',
  quote_source='Polybius, Histories 5.26.13 (on courtiers), 2nd century BC; tr. W. R. Paton, Loeb Classical Library 1922 '
               '(LacusCurtius text); "for those" capitalised at the start',
  pedia="Long before anyone wrote a sum on paper, merchants and officials reckoned with loose counters on a ruled board. "
        "Each line stood for units, tens or hundreds, and a pebble was worth whatever line it lay on: the Latin word for "
        "such a pebble, calculus, gave us the word calculate. The oldest counting board that survives, a marble slab "
        "found on the Greek island of Salamis in 1846, dates from around 300 BC. Romans carried small hand abaci with "
        "beads that slid in grooves, and Chinese reckoners laid out bamboo counting rods in columns from the Warring "
        "States period onward; the bead suanpan, and later its Japanese cousin the soroban, grew from that tradition. "
        "The idea was the same everywhere: let the place of a counter carry its value, so that adding and carrying "
        "become a matter of moving beads. Grown out of the clay tokens of the first accountants, the abacus served "
        "shopkeepers and treasuries for two thousand years and taught the mind to think in places, the step that leads "
        "on to Mathematics.",
  strategy="Brings the Counting Board, a cheap source of gold and honest reckoning for any market town, and opens the way "
           "to Mathematics. It may also be found in a tribal village.")

T(key='POSITIONAL_NOTATION', name='Positional Notation', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_GOLD:3',
  effect='iGlobalTradeModifier:5',
  quote='"The nine Indian figures are: 9 8 7 6 5 4 3 2 1. With these nine figures and with sign 0 which the Arabs call '
        'zephir any number whatsoever is written." - Leonardo of Pisa',
  quote_source='Leonardo of Pisa (Fibonacci), Liber Abaci, 1202, opening of chapter 1; tr. L. E. Sigler, Springer 2002, as '
               'quoted in A. F. Horadam\'s review, Fibonacci Quarterly 42.1 (2004)',
  pedia="Positional notation lets a handful of signs write any number: the same 3 means three, thirty or three hundred "
        "according to its place, and a sign for nothing, zero, holds an empty place open. Babylonian scribes wrote "
        "numbers by place in base sixty, and Chinese reckoners left a blank for zero among their counting rods, but the "
        "system the world now uses was completed in India. The Aryabhatiya of about 499 states that from place to "
        "place each is ten times the preceding; Brahmagupta, writing about 628, set down rules for calculating with "
        "zero as a number; and a temple inscription at Gwalior dated 876 shows zero written as a small circle. About "
        "825 the Persian scholar al-Khwarizmi wrote a book on calculating with the Hindu numerals, and its Latin "
        "translations turned his name into the word algorithm. In 1202 Leonardo of Pisa, a merchant's son schooled in "
        "North Africa, brought the nine figures and zero to the traders of Italy. Written arithmetic made Algebra "
        "practical and gave Banking accounts that anyone could check.",
  strategy="Written arithmetic speeds up every trade route a little and opens the Abacus School and the Liber Abaci; it "
           "leads on to Algebra and Banking.")

T(key='LOGARITHMS', name='Logarithms', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:2', effect='',
  quote='"Napper, lord of Markinston, hath set my head and hands a work with his new and admirable logarithms." - '
        'Henry Briggs',
  quote_source='Henry Briggs, letter of 10 March 1615 to a friend, quoted in the MacTutor biography of John '
               'Napier (St Andrews)',
  pedia="A logarithm turns multiplication into addition. In 1614 John Napier, laird of Merchiston near Edinburgh, "
        "published his Description of the Wonderful Canon of Logarithms, the fruit of some twenty years of calculation: "
        "with his tables a calculator could replace the product of two large numbers by a sum looked up in a book. The "
        "Swiss clockmaker Jost Burgi had approached the same idea, but Napier published first. Henry Briggs, professor "
        "of geometry at Gresham College in London, travelled to Edinburgh to see Napier in 1615 and again in 1616, and "
        "the two agreed that the tables should be built on ten; Briggs's base-ten logarithms, printed from 1617, "
        "became the common logarithms used for three and a half centuries. Kepler dedicated his ephemeris of 1620 to "
        "Napier. Edmund Gunter put a logarithmic scale on a ruler in 1620, and William Oughtred slid two such scales "
        "against each other to make the slide rule. Astronomy, navigation and surveying leaned on the tables, and the "
        "curves and series studied with them led straight into the Calculus.",
  strategy="Opens the Mathematical Instrument Maker and the Computing Office, Napier's Bones among the wonders, and the "
           "road from the Scientific Method to the Calculus.")

T(key='PROBABILITY', name='Probability', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:4;FLAVOR_SCIENCE:4', effect='',
  quote='"The theory of probabilities is basically just common sense reduced to calculus." - Pierre-Simon Laplace',
  quote_source='Laplace, Essai philosophique sur les probabilites, 1814 ("la theorie des probabilites n\'est, au fond, que '
               'le bon sens reduit au calcul"), English as on Wikiquote; the opening clause "One sees, from this Essay, '
               'that" is left out',
  pedia="Probability became mathematics at a gaming table. About 1654 the Chevalier de Mere, Antoine Gombaud, asked Blaise "
        "Pascal how the stakes of an unfinished game should be divided between the players, and Pascal worked out the "
        "answer in letters with Pierre de Fermat. Their reasoning about what a chance is worth turned guesswork into "
        "calculation, and in 1657 Christiaan Huygens wrote it up as the first treatise on the subject. Within a few "
        "years the same reasoning was turned on life and death: in 1662 John Graunt, a London haberdasher, drew the "
        "first table of survival by age from the city's weekly Bills of Mortality, and in 1693 Edmond Halley used such "
        "a table to show what a life annuity should cost. Jacob Bernoulli's Art of Conjecturing, printed in 1713 after "
        "his death, proved the first form of the law of large numbers: over many trials, chance settles into steady "
        "proportions. Insurers, lottery offices and governments took note, and the counting of whole populations grew "
        "into Statistics.",
  strategy="Opens the Lottery Office and the Actuary's Office, two ways to steadier finances, and the Pascaline; it leads "
           "on to Statistics.")

T(key='MECHANICAL_COMPUTATION', name='Mechanical Computation', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', effect='',
  quote='"The Analytical Engine has no pretensions whatever to originate anything. It can do whatever we know how to '
        'order it to perform." - Ada Lovelace',
  quote_source='Ada Lovelace, Note G to her translation of L. F. Menabrea, Sketch of the Analytical Engine, Taylor\'s '
               'Scientific Memoirs vol. 3, 1843 (text at fourmilab.ch/babbage/sketch.html); replaces Note A, which TL '
               'uses for the Jacquard Loom',
  pedia="Pascal and Leibniz had built calculating machines in the seventeenth century, but they were delicate "
        "curiosities; the nineteenth century made calculation an industry. In 1822 Charles Babbage announced a "
        "difference engine that would compute mathematical tables by machinery and print them, free of the slips of "
        "tired human computers. The government paid for its construction, but only a working section was finished. His "
        "Analytical Engine, never built, was to be programmed with punched cards borrowed from the Jacquard loom, and in "
        "1843 Ada Lovelace explained that such an engine might act on symbols of any kind, not only on numbers. "
        "Meanwhile the arithmometer of Thomas de Colmar, patented in 1820 and made in Paris from 1851, became the first "
        "calculating machine sturdy enough for daily office work, and it was sold all over the world. For the United "
        "States census of 1890 Herman Hollerith's electric tabulators counted the population from punched cards. "
        "Tabulators, card punches and sorters filled the offices of the next half century and led on to the cipher "
        "machines of Encryption Machines.",
  strategy="Brings the Calculating Machine Works, the Tabulation Firm and the Difference Engine, and with them a big step "
           "in research; it leads to Encryption Machines.")

T(key='INFORMATION_THEORY', name='Information Theory', advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:6;FLAVOR_ESPIONAGE:2',
  effect='',
  quote='"The fundamental problem of communication is that of reproducing at one point either exactly or approximately a '
        'message selected at another point." - Claude Shannon',
  quote_source='Claude E. Shannon, A Mathematical Theory of Communication, Bell System Technical Journal, 1948, '
               'introduction',
  pedia="In 1948 Claude Shannon, a mathematician at the Bell Telephone Laboratories, published A Mathematical Theory of "
        "Communication. He treated a message as one choice among many possible ones and measured information by the "
        "logarithm of their number; counted in base two, the unit became the bit, a name suggested by his colleague "
        "John Tukey. Shannon showed that every channel, whether a wire, a radio band or a magnetic tape, has a "
        "capacity, and that below that limit messages can be sent with as few errors as one wishes if they are coded "
        "cleverly enough. The theory grew out of wartime work on cryptography and from the new computing machines, "
        "and it told engineers what was possible before they knew how to achieve it. Richard Hamming's "
        "error-correcting codes of 1950, data compression, the modem and the radio links to distant spacecraft all "
        "followed from it. Information theory gave Computer Science its basic unit and the telephone network its "
        "arithmetic.",
  strategy="Brings the Signal Laboratory and the Mathematical Laboratory, the National Wonder that crowns this line of "
           "buildings; it leads to Computer Science.")

T(key='PUBLIC_KEY_CRYPTOGRAPHY', name='Public-Key Cryptography', advisor='ADVISOR_SCIENCE',
  flavors='FLAVOR_ESPIONAGE:5;FLAVOR_GOLD:3;FLAVOR_SCIENCE:3', effect='',
  quote='"Can the reader say what two numbers multiplied together will produce the number 8,616,460,799? I think it '
        'unlikely that anyone but myself will ever know." - William Stanley Jevons',
  quote_source='W. Stanley Jevons, The Principles of Science, 1874 (quoted on Wikipedia, William Stanley Jevons, '
               '"Jevons\'s number")',
  pedia="For thousands of years every cipher had the same weakness: sender and receiver had to share a secret key, and "
        "the key itself had to travel by courier. Public-key cryptography removed that need. Each user publishes one key "
        "that anyone may use to lock a message and keeps secret a second key that alone can open it. The trick rests on "
        "operations that are easy to do and very hard to undo, such as multiplying two large prime numbers and then "
        "finding them again from their product, a puzzle the economist Jevons had already set his readers in 1874. At "
        "the British signals agency GCHQ, James Ellis conceived of such non-secret encryption in 1970, and his "
        "colleagues found working methods by 1974, but their work stayed secret until 1997. The idea was published "
        "openly in 1976 and the first practical scheme based on factoring followed in 1977. Digital signatures, secure "
        "web pages, electronic payments and distributed ledgers all rest on it, and so does the contest over networks "
        "that the age calls Cyberwarfare.",
  strategy="Brings the Certificate Authority, which makes trade on the network safe and profitable; it leads to "
           "Cyberwarfare and to Distributed Ledgers.")

# ====================================================================================== buildings and wonders
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity ratings;
# gates / eff = ordered (tag, value) lists; gp = (great person unit, points) or None; props = per-turn property sources
SPEC = []


def B(**k):
    SPEC.append(k)


B(key='HZ_COUNTING_BOARD', kind='REG', name='Counting Board', tech='TECH_HZ_ABACUS', adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  obsolete='TECH_HZ_MECHANICAL_COMPUTATION',
  gates=[('PrereqOrBuildings', blist(['TRADING_POST', 'MARKET', 'BAZAAR']))],
  eff=[('CommerceChanges', commerce(2, 1))], gp=None, props=[('CRIME', -3)], flav=[('GOLD', 4), ('SCIENCE', 2)],
  pedia="Before written arithmetic, a merchant's counter was literally a counter: a table or slab ruled into lines, on "
        "which pebbles or tokens stood for units, tens and hundreds. Greek bankers were called trapezitai, men of the "
        "table, after the boards on which they changed and counted money, and the marble board found on Salamis shows "
        "the kind of slab they used. Medieval Europe still reckoned this way: the officials of the English treasury "
        "audited the sheriffs' accounts with counters on a chequered cloth, and from it the Exchequer took its name. A "
        "counting board was cheap, quick and public. Both parties to a bargain could watch the counters move, which made "
        "cheating harder. It stayed in daily use in the counting houses of Europe until arithmetic with pen and the "
        "Hindu-Arabic figures displaced it in the early modern centuries.",
  strategy="A cheap early building for a market town: a little gold and research, and less crime because everyone can "
           "watch the counters move. It is retired when calculating machines arrive.",
  icon="A small wooden counting board ruled with dark lines, a few round white and black pebble counters resting on the "
       "lines. Warm wood brown, ivory and black.")

B(key='HZ_ABACUS_SCHOOL', kind='REG', name='Abacus School', tech='TECH_HZ_POSITIONAL_NOTATION', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), obsolete='TECH_COMPULSORY_EDUCATION',
  gates=[('PrereqBonuses', bonus_or(['TABLETS', 'SCROLLS', 'PAPER', 'BOOKS'])),
         ('PrereqOrBuildings', blist(['TRADING_POST', 'MARKET', 'BAZAAR']))],
  eff=[('CommerceChanges', commerce(1, 2)), ('SpecialistCounts', specs([('MERCHANT', 1)]))], gp=None,
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 3), ('GOLD', 3)],
  pedia="In the trading cities of Italy, from the thirteenth century on, a merchant's son went to the maestro d'abaco. "
        "Despite the name, the abacus schools did not teach the bead frame: abbaco meant calculation with the "
        "Hindu-Arabic figures that Leonardo of Pisa had championed in his Liber Abaci, and the schools sprang up in the "
        "wake of his book. Their lessons came straight from the counting house: writing numbers, multiplying and "
        "dividing on paper, converting currencies and measures, working out profit, interest and the shares of "
        "partners. Some schools were founded by the commune, which looked for the best master it could get and bound "
        "him by contract; others were run by independent masters for fees or overseen by religious houses. They drove "
        "the error-prone Roman numerals out of commerce, trained the clerks and accountants of the merchant houses, and "
        "carried arithmetic, and in time algebra, far beyond the universities.",
  strategy="Teaches written arithmetic to the young: education, a little research and gold, and a place for a merchant. "
           "It closes when compulsory schooling takes over.",
  icon="An open ledger page covered with neat Hindu-Arabic numerals and a long multiplication, a quill resting across "
       "it. Cream parchment, brown ink, a touch of Florentine red.")

B(key='HZ_MATHEMATICAL_INSTRUMENT_MAKER', kind='REG', name='Mathematical Instrument Maker', tech='TECH_HZ_LOGARITHMS',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), obsolete='TECH_MICROPROCESSOR',
  gates=[('PrereqBonuses', bonus_or(['BRASS_WARES', 'BRONZE_WARES']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 1)), ('SpecialistCounts', specs([('ENGINEER', 1)]))],
  gp=None, props=[], flav=[('PRODUCTION', 4), ('SCIENCE', 2)],
  pedia="Logarithms became most useful once they were cut into wood and brass. In 1620 Edmund Gunter engraved a "
        "logarithmic scale on a rule, so that a navigator could multiply with a pair of dividers instead of a book of "
        "tables, and about 1622 William Oughtred set two such scales to slide against each other and made the first "
        "slide rule. Instrument makers turned out sectors, Gunter's rules, slide rules, quadrants and drawing "
        "instruments for surveyors, gunners and ships' officers. The trade demanded fine engraving and the careful "
        "division of scales, and many of its masters also made the instruments of astronomy and navigation. The slide "
        "rule stayed the engineer's companion for three and a half centuries; only after the pocket scientific "
        "calculator appeared in 1972 and grew cheap did it fall out of use.",
  strategy="Slide rules and sectors in every engineer's pocket: extra production, a little research and a place for an "
           "engineer, until the microprocessor makes them museum pieces.",
  icon="A boxwood slide rule with a sliding middle strip and a glass cursor, crossed with a brass sector. Pale "
       "boxwood yellow, brass gold, fine black scale marks.")

B(key='HZ_COMPUTING_OFFICE', kind='REG', name='Computing Office', tech='TECH_HZ_LOGARITHMS', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['MATHEMATICS_ACADEMY', 'MATHEMATICS_DEPARTMENT', 'OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(-1, 3)),
       ('TechCommerceChanges', techcom([('TECH_CALCULUS', (0, 200)), ('TECH_HZ_MECHANICAL_COMPUTATION', (0, 200)),
                                        ('TECH_EARLY_COMPUTING', (0, 300))])),
       ('SpecialistCounts', specs([('SCIENTIST', 1)]))],
  gp=None, props=[('EDUCATION', 4)], flav=[('SCIENCE', 5)],
  pedia="Before the machine there was the computer, a person who computed: the word is recorded in that sense from 1613. "
        "Tables of logarithms, of the planets, of tides and of gunfire were made by teams of such people, each working "
        "a share of a long calculation by fixed rules. In the 1750s Alexis Clairaut split the prediction of the return "
        "of Halley's Comet between himself and two colleagues, Jerome Lalande and Nicole-Reine Lepaute. From the late "
        "1760s the computers of the British Nautical Almanac, overseen by Nevil Maskelyne, worked out the positions of "
        "the Moon and stars that let navigators find their longitude. The work went on into the twentieth century in "
        "observatories, insurance offices and wartime laboratories, until electronic machines took over the arithmetic "
        "and many of the computers became the first programmers.",
  strategy="Rooms of patient calculators give research and a place for a scientist, and the office earns more with each "
           "new way of calculating: the Calculus, calculating machines, the first computers. It never goes out of date.",
  icon="A long table seen from above with sheets of figures, an inkwell and an open book of logarithm tables, a pencil "
       "laid across a column of numbers. Paper white, ink blue-black, green desk baize.")

B(key='HZ_LOTTERY_OFFICE', kind='REG', name='Lottery Office', tech='TECH_HZ_PROBABILITY', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(6))], gp=None, props=[('CRIME', 3)], flav=[('GOLD', 5)],
  pedia="Probability theory explained why a well-run lottery cannot lose: chance decides who wins, but arithmetic "
        "decides that the house does. England's first official lottery was chartered by Elizabeth I in 1566 and drawn "
        "in 1569 to pay for the repair of harbours, and a lottery authorised by James I in 1612 raised money for the "
        "Virginia Company and its settlers at Jamestown. The English State Lottery ran from 1694 until 1826. In Genoa "
        "people bet on which five of ninety candidates would be drawn for the city's Great Council, and the game, "
        "lotto, spread across Italy. Lottery offices sold tickets and shares of tickets, drew the numbers in public "
        "and paid the prizes. For centuries their profits paid for harbours, colleges and colonies, while moralists "
        "complained that the poor bought the tickets.",
  strategy="Sells hope at a price: steady gold for the treasury, with a little more crime around the ticket counters.",
  icon="A wooden lottery wheel drum with a crank handle, a few rolled tickets spilling from its open door. Mahogany "
       "brown, brass, paper white with a red seal.")

B(key='HZ_ACTUARYS_OFFICE', kind='REG', name="Actuary's Office", tech='TECH_HZ_PROBABILITY', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['INSURANCE_OFFICE', 'BANK']))],
  eff=[('CommerceChanges', commerce(2)), ('iMaintenanceModifier', -5)], gp=None, props=[], flav=[('GOLD', 4)],
  pedia="An actuary measures risk with the mathematics of probability. The craft began with tables of how many people of "
        "each age die each year: John Graunt drew the first from the London Bills of Mortality in 1662, and Edmond "
        "Halley, using records from the city of Breslau, showed how the price of a life annuity should depend on the "
        "buyer's age. James Dodson worked out how a life policy could carry the same premium for its whole term, and "
        "the Society for Equitable Assurances on Lives and Survivorship, founded in London in 1762, became the first "
        "life insurer to set its premiums by such calculation. It was Edward Rowe Mores who gave its chief officer the "
        "title of actuary. Pension funds, friendly societies and governments followed, and the actuary's office became "
        "the place where an institution learned how much its promises would really cost.",
  strategy="Prudent arithmetic lowers the city's upkeep and adds a little gold. It needs an Insurance Office or a Bank "
           "in the city.",
  icon="A printed life table with columns of ages and numbers, a pair of spectacles lying on it and a small hourglass "
       "beside. Paper cream, black print, brass and sand gold.")

B(key='HZ_CALCULATING_MACHINE_WORKS', kind='REG', name='Calculating Machine Works', tech='TECH_HZ_MECHANICAL_COMPUTATION',
  adv='ADVISOR_ECONOMY', sizes=(2, 1, 1, 2), obsolete='TECH_MICROPROCESSOR',
  gates=[('PrereqBonuses', bonus_or(['PARTS']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(4, 3)), ('ExtraFreeBonuses', freebonus([('CALCULATORS', 1)]))],
  gp=None, props=[], flav=[('GOLD', 3), ('SCIENCE', 3), ('PRODUCTION', 2)],
  pedia="For forty years from 1851 one machine had the market to itself: the arithmometer of Charles Xavier Thomas de "
        "Colmar, patented in France in 1820 and built in series in Paris from 1851. A number was set on sliders, a "
        "crank was turned, and a movable carriage held the result; the machine was strong and reliable enough to be "
        "used every day in an office, and it moved the work of calculation from human computers to machines. From 1878 "
        "a German firm, and from 1883 a British one, built copies, and some twenty European makers followed before the "
        "First World War. Pinwheel calculators, key-driven adding machines and electric desk calculators came after "
        "them. The works that made such machines needed the precision of the clockmaker on the scale of the machine "
        "shop, and the industry they began went on building millions of mechanical calculators into the 1970s.",
  strategy="Builds desk calculating machines: gold, research and production, and once Electronics arrives a supply of "
           "Calculators. It needs Parts, and closes when the microprocessor makes its machines obsolete.",
  icon="A brass arithmometer seen from above: a long box with a row of slider slots and number windows, a crank "
       "handle at one end. Polished brass, black enamel, ivory number dials.")

B(key='HZ_SIGNAL_LABORATORY', kind='REG', name='Signal Laboratory', tech='TECH_HZ_INFORMATION_THEORY', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['TELEPHONE_NETWORK']))],
  eff=[('CommerceChanges', commerce(-3, 6, 0, 2)),
       ('TechCommerceChanges', techcom([('TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY', (0, 0, 0, 300))])),
       ('SpecialistCounts', specs([('ENGINEER', 1)]))],
  gp=None, props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('ESPIONAGE', 2)],
  pedia="Information theory turned the engineering of communication into a science, and its working home was the "
        "laboratory where signals were measured, coded and tested. There engineers built the error-correcting codes "
        "that Richard Hamming devised in 1950 to catch the mistakes of punched-card readers, the compression schemes "
        "that squeeze a message down towards its true content of information, and the modulation methods that push a "
        "telephone line or a radio band towards the capacity Shannon had proved it possessed. With oscilloscopes, noise "
        "generators and test channels they measured how many bits per second a wire could carry and how much "
        "redundancy a message needed to survive the journey. Every modem, compact disc, mobile telephone and radio "
        "link to a distant spacecraft carries the work of such laboratories in its circuits.",
  strategy="A powered laboratory beside the telephone exchange: research, a little espionage and a place for an "
           "engineer, and more espionage once Public-Key Cryptography is known.",
  icon="An oscilloscope screen showing a green square-wave pulse train above a short row of ones and zeros. Dark "
       "grey instrument casing, phosphor green, a red indicator lamp.")

B(key='HZ_CERTIFICATE_AUTHORITY', kind='REG', name='Certificate Authority', tech='TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS'), ('PrereqInCityBuildings', blist(['COMPUTER_NETWORK']))],
  eff=[('CommerceChanges', commerce(6, 0, 0, 3)), ('iEspionageDefense', 10)], gp=None, props=[('CRIME', -10)],
  flav=[('GOLD', 4), ('ESPIONAGE', 3)],
  pedia="Public-key cryptography lets strangers communicate securely, but only if each can be sure that the public key in "
        "front of them really belongs to the other party. The answer, proposed in 1978, was the certificate: a short "
        "document that binds a name to a public key and is digitally signed by someone both sides trust. The "
        "international standard X.509, first published in 1988, fixed its form. A certificate authority is the "
        "organisation that checks identities and signs such certificates. Web browsers and operating systems carry a "
        "list of authorities they trust, and secure web pages, signed software and many national electronic identity "
        "cards depend on a chain of signatures leading back to one of them. When an authority is careless or broken "
        "into, every certificate beneath it becomes worthless, so the trade guards its signing keys in vaults and "
        "special tamper-proof hardware.",
  strategy="Makes trade on the network trustworthy: gold, espionage, less crime and a city that resists enemy spies. It "
           "needs Computers and a Computer Network in the city.",
  icon="A digital certificate document with a wax-red seal stamped with a key symbol, a thin chain linking it to a "
       "second, smaller certificate. White, deep blue and seal red.")

# ---------------------------------------------------------------------------------------------- World Wonders
B(key='HZ_LIBER_ABACI', kind='WW', name='Liber Abaci', tech='TECH_HZ_POSITIONAL_NOTATION', adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 1),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['HZ_ABACUS_SCHOOL']))],
  eff=culture(2, 3, 3) + [('GlobalBuildingExtraCommerces', gbec([('HZ_ABACUS_SCHOOL', (1, 1)), ('HZ_COUNTING_BOARD', (1,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3), ('EDUCATION', 5)], flav=[('GOLD', 5), ('SCIENCE', 3)], nuke=True,
  pedia="Leonardo of Pisa, known much later as Fibonacci, was the son of a merchant and customs official who directed a "
        "Pisan trading post at Bugia in North Africa. There, as a boy, he learned the Hindu-Arabic numerals, and on "
        "journeys around the Mediterranean he studied every method of reckoning the merchants used. In 1202 he set it "
        "all down in the Liber Abaci, the Book of Calculation, and he issued a revised version in 1228. It opens with "
        "the nine Indian figures and zero, teaches arithmetic on paper, and applies it to everything a trader needed: "
        "prices and measures, the conversion of currencies, profit, interest and partnerships, and harder puzzles, "
        "among them a problem about breeding rabbits whose answer is the sequence now named after him. The book "
        "did much to turn Italian merchants from Roman numerals to the new figures, and the abacus schools that grew up in its wake taught "
        "its methods for centuries.",
  strategy="The merchant's arithmetic book: every Abacus School and Counting Board in your empire earns more, and the "
           "city trains Great Merchants. It must be built in a city with an Abacus School.",
  icon="A thick medieval book lying open, its page showing a column of Hindu-Arabic numerals with a red initial "
       "letter. Parchment cream, red and black ink, brown leather.",
  splash="A sunlit study in thirteenth-century Pisa, with the white marble cathedral and its bell tower seen through an "
         "arched window: a young merchant-scholar in a red cap and a plain wool robe writes the figures 1 to 9 and a "
         "round 0 in a large book, while ledgers, coins from many Mediterranean ports, a set of scales and a small "
         "drawing of rabbits lie on the table. A boy apprentice copies the figures onto a wax tablet.",
  notes="Warm Tuscan light, cream, terracotta and deep red; the numerals must be clearly Hindu-Arabic.")

B(key='HZ_NAPIERS_BONES', kind='WW', name="Napier's Bones", tech='TECH_HZ_LOGARITHMS', adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['HZ_MATHEMATICAL_INSTRUMENT_MAKER']))],
  eff=culture(0, 6, 2) + [('GlobalBuildingExtraCommerces', gbec([('OBSERVATORY', (0, 1)),
                                                                   ('HZ_MATHEMATICAL_INSTRUMENT_MAKER', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 2), ('EDUCATION', 8)], flav=[('SCIENCE', 6), ('CULTURE', 2)], nuke=True,
  pedia="John Napier, laird of Merchiston near Edinburgh, wanted above all to spare calculators the drudgery of large "
        "multiplications. Besides his logarithms he devised a simpler aid, described in his Rabdologiae, printed in "
        "Edinburgh in 1617, the year he died: a set of square rods of metal, wood or ivory, each face engraved with a "
        "column of the multiplication table divided by diagonal lines. Laid side by side to spell out a number, the "
        "rods let anyone read off its multiples by adding neighbouring digits, so that multiplication was reduced to "
        "addition and division to subtraction; with more practice they could even extract square roots. The ivory sets "
        "gave the device its name. Napier's bones were soon in use across Europe and were made, in many forms, for "
        "two centuries. In the preface to his logarithms Napier wrote that nothing so troubled mathematical practice as "
        "the multiplications, divisions and extractions of great numbers, and the rods were his simpler answer.",
  strategy="Tables and rods that make astronomy bearable: every Observatory and Mathematical Instrument Maker in your "
           "empire gives more research, and the city trains Great Scientists. It needs a Mathematical Instrument Maker "
           "in the city.",
  icon="A small set of square ivory rods engraved with numbers in diagonal lattices, lying fanned out beside their "
       "wooden box. Ivory white, black numerals, dark wood.",
  splash="A stone tower house in a Scottish garden at dusk: inside by candlelight a bearded laird in a dark cloak and "
         "ruff lays ivory rods side by side on a board and reads a product from their diagonal lattices, while sheets "
         "of tables, an hourglass and a globe crowd the oak table. Through the window, the castle rock of Edinburgh on "
         "the skyline.",
  notes="Candle gold, ivory, deep green and grey stone; scholarly and calm.")

B(key='HZ_PASCALINE', kind='WW', name='Pascaline', tech='TECH_HZ_PROBABILITY', adv='ADVISOR_ECONOMY', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqBonuses', bonus_or(['BRASS_WARES', 'BRONZE_WARES']))],
  eff=culture(4, 2, 2) + [('GlobalBuildingExtraCommerces', gbec([('TAX_OFFICE', (2,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2)], flav=[('GOLD', 5), ('SCIENCE', 2)], nuke=True,
  pedia="Etienne Pascal was the king's supervisor of taxes in Rouen, and his accounts meant endless additions of livres, "
        "sols and deniers. His son Blaise, still in his teens, set out to build him a machine. Designed in 1642 and presented "
        "to the public in 1645 after some fifty prototypes, the Pascaline was a box of toothed wheels turned with a "
        "stylus. Its great invention was the carry: when a wheel passed from nine to zero it moved the next wheel on by "
        "one, however many carries followed in a row. The accounting model counted in the money of the day, twenty sols "
        "to the livre and twelve deniers to the sol. Pascal built about twenty more machines, and in 1649 the king "
        "granted him the sole right to make calculating machines in France. Nine survive. Twelve years after his first "
        "design, the same Pascal, in his letters with Fermat, founded the mathematics of chance.",
  strategy="Built to add up taxes: every Tax Office in your empire collects more gold, and the city trains Great "
           "Engineers. It needs brass or bronze wares.",
  icon="A long brass box with a row of eight toothed dials and small number windows above them, a thin stylus beside. "
       "Polished brass and dark wood.",
  splash="A tax office in Rouen in the 1640s: a tired official in black with a white collar sits among stacks of "
         "ledgers and coin bags, while his teenage son proudly sets before him a long brass box with a row of toothed "
         "dials and number windows, a stylus in his hand. Discarded wooden prototypes and gear wheels litter a side "
         "table; a clerk peers over in disbelief.",
  notes="Dutch-interior lighting, warm browns and brass gold; a family moment more than a machine portrait.")

B(key='HZ_DIFFERENCE_ENGINE', kind='WW', name='Difference Engine', tech='TECH_HZ_MECHANICAL_COMPUTATION',
  adv='ADVISOR_SCIENCE', sizes=(3, 0, 2, 3),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['HZ_CALCULATING_MACHINE_WORKS']))],
  eff=culture(0, 8, 3) + [('CommerceModifiers', commerce(0, 10)), ('FreeSpecialistCounts', freespecs([('ENGINEER', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4), ('EDUCATION', 8)], flav=[('SCIENCE', 6), ('PRODUCTION', 2)],
  nuke=True,
  pedia="Mathematical tables were full of errors, copied and recopied by human computers and by printers, and in the "
        "early 1820s Charles Babbage set out to have them made by machinery. His Difference Engine would compute the "
        "values of polynomials by repeated addition of differences and print the results itself. He announced it in "
        "1822, the British government funded it from 1823, and in 1832 he and his engineer Joseph Clement finished a "
        "working section; but the full engine, planned with some 25,000 parts and a weight of four tons, was never "
        "completed. His improved Difference Engine No. 2 stayed on paper for a century and a half, until the Science "
        "Museum in London built its calculating section from his drawings between 1985 and 1991, for the two hundredth "
        "anniversary of his birth. Its printer followed in 2002. It works, holding numbers of thirty-one digits, "
        "exactly as Babbage designed it.",
  strategy="A great engine of research: much more science in this city, a free engineer, and Great Engineers. It must "
           "be built in a city with a Calculating Machine Works.",
  icon="A tall frame of stacked bronze number wheels in columns with a crank handle at the side. Bronze gold, steel "
       "grey, black.",
  splash="A bright museum gallery: a long machine of polished bronze and blued steel, eight tall columns of stacked "
         "number wheels and a forest of levers, with a separate printing apparatus at one end, being cranked by a "
         "museum engineer while visitors watch. In the background, as a faint portrait on the wall, a Victorian "
         "gentleman with side whiskers looks on.",
  notes="Gleaming bronze against cool museum white; precise and impressive.")

# ---------------------------------------------------------------------------------------------- capstone National Wonder
B(key='HZ_MATHEMATICAL_LABORATORY', kind='NW', name='Mathematical Laboratory', tech='TECH_HZ_INFORMATION_THEORY',
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 0, 1),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['HZ_COMPUTING_OFFICE'])),
         ('PrereqAmountBuildings', amount([('HZ_COMPUTING_OFFICE', 2), ('HZ_CALCULATING_MACHINE_WORKS', 2)]))],
  eff=[('CommerceChanges', commerce(0, 6)), ('SpecialistCounts', specs([('SCIENTIST', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('HZ_COMPUTING_OFFICE', (0, 2)), ('HZ_CALCULATING_MACHINE_WORKS', (1, 1)),
                                              ('HZ_SIGNAL_LABORATORY', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 7), ('GOLD', 2)], nuke=False,
  pedia="On 14 May 1937 the University of Cambridge founded a Mathematical Laboratory, intended to provide a computing "
        "service for general use and to be a centre for developing new techniques of calculation. It was properly "
        "established only after the war, when its director Maurice Wilkes, inspired by von Neumann's report on the "
        "EDVAC, set out to build a stored-program computer. EDSAC ran its first programs on 6 May 1949, a table of "
        "squares and a list of prime numbers, and it went on to give the university a regular computing service. The "
        "laboratory's team built up a library of subroutines and in 1951 published the first textbook of programming. "
        "In 1970 it was renamed the Computer Laboratory. Its idea, a house where mathematicians, engineers and the "
        "scientists who needed answers worked side by side, became the model of the university computing centre.",
  strategy="The academy of the Tally: every Computing Office, Calculating Machine Works and Signal Laboratory in your "
           "empire produces more. It needs two Computing Offices and two Calculating Machine Works in the empire.",
  icon="A row of tall grey valve-filled computer racks with a paper-tape reader in front. Grey steel, warm orange "
       "valve glow, white paper tape.",
  splash="A long post-war laboratory room in an old stone university building: tall racks crowded with glowing valves "
         "and mercury delay-line tanks run along one wall, a woman feeds punched paper tape into a reader, a man in a "
         "tweed jacket reads a printout of prime numbers, and students with notebooks gather around a desk calculator "
         "and a blackboard of equations. Tall Gothic windows let in grey English daylight.",
  notes="Grey daylight, warm valve glow, tweed browns; busy, collegial, the dawn of computing.")

# ====================================================================================== small tables
GP = [   # (unit, name, note)
    ('UNIT_MERCHANT', 'Leonardo of Pisa', 'Fibonacci (c. 1170 - after 1240), merchant\'s son, Liber Abaci 1202: brought Hindu-Arabic numerals to Italian trade'),
    ('UNIT_MERCHANT', 'Cheng Dawei', 'Chinese merchant and mathematician (1533-1606), Suanfa tongzong 1592, the classic handbook of the suanpan'),
    ('UNIT_SCIENTIST', 'Jamshid al-Kashi', 'Persian astronomer and mathematician (c. 1380-1429) at Samarkand, Key to Arithmetic 1427, decimal fractions'),
    ('UNIT_SCIENTIST', 'John Napier', 'Scottish laird and mathematician (1550-1617), inventor of logarithms 1614 and of Napier\'s bones 1617'),
    ('UNIT_SCIENTIST', 'Henry Briggs', 'English mathematician (1561-1630), first Gresham professor of geometry, base-ten logarithms'),
    ('UNIT_SCIENTIST', 'Jacob Bernoulli', 'Swiss mathematician (1655-1705), Ars Conjectandi 1713, the law of large numbers'),
    ('UNIT_SCIENTIST', 'Abraham de Moivre', 'French-born mathematician in London (1667-1754), The Doctrine of Chances 1718, annuities'),
    ('UNIT_MERCHANT', 'John Graunt', 'London haberdasher (1620-1674), Natural and Political Observations upon the Bills of Mortality 1662, first life table'),
    ('UNIT_GREAT_ENGINEER', 'Thomas de Colmar', 'French inventor and insurer (1785-1870), the arithmometer, patented 1820, made from 1851'),
    ('UNIT_GREAT_ENGINEER', 'Herman Hollerith', 'American engineer (1860-1929), electric tabulating machines for the 1890 US census'),
    ('UNIT_SCIENTIST', 'Claude Shannon', 'American mathematician and engineer (1916-2001), A Mathematical Theory of Communication 1948'),
    ('UNIT_GREAT_SPY', 'James Ellis', 'British cryptographer at GCHQ (1924-1997), conceived non-secret (public-key) encryption in 1970'),
]

HINTS = [
    "Logarithms and Probability both grow out of the Scientific Method: research both and the Tally gives you an "
    "instrument maker, a computing office, a lottery and an actuary within a few turns of each other.",
    "The Mathematical Laboratory needs two Computing Offices and two Calculating Machine Works in your empire; Computing "
    "Offices never go out of date and earn more research with each new way of calculating.",
]

REHOME = [   # (type, kind, old_tech, new_tech, why)
    ('BUILDING_TABULATION_FIRM', 'building', 'TECH_ENCRYPTION_MACHINES', 'TECH_HZ_MECHANICAL_COMPUTATION',
     'Its subject is Hollerith\'s punched-card tabulating business (1890 census, Tabulating Machine Company 1896), the '
     'plan note of Mechanical Computation itself; Mechanical Computation is a prerequisite of Encryption Machines. '
     'rehome_check.py: column 73 -> 70, EARLIER by 3, nothing stranded; its Punch Cards still work from column 73 as '
     'today; its Telephone Network (column 68) comes before the new technology. VERDICT: SAFE-EARLIER'),
]

# art for the technologies: (object, brief)
TECH_ART = {
    'ABACUS': ('bead abacus', 'A wooden-framed bead abacus with a crossbar, two beads above and five below on each rod, some beads pushed to the bar. Dark red-brown wood, pale bone beads, bold silhouette.'),
    'POSITIONAL_NOTATION': ('the numeral zero', 'A large bold numeral zero drawn as a ring, with a small 1 and 0 beside it forming the number ten, carved like an inscription on sandstone. Warm sandstone ochre and deep red, high contrast.'),
    'LOGARITHMS': ('slide rule and log curve', 'A slide rule seen at an angle with its middle strip pulled out, a smooth rising logarithm curve drawn behind it. Boxwood yellow and black, a blue curve.'),
    'PROBABILITY': ('pair of dice and bell curve', 'Two white dice showing five and two, resting in front of a simple bell-shaped curve. Ivory white dice with black pips, a green baize background and a gold curve.'),
    'MECHANICAL_COMPUTATION': ('gear wheel and punched card', 'A large brass gear wheel with digits around its rim, partly covering a buff punched card with rows of rectangular holes. Brass gold, card buff, black.'),
    'INFORMATION_THEORY': ('bit stream', 'A wave of a signal turning into a clean row of ones and zeros, as if passing through a narrow channel. Electric blue on dark navy, white digits.'),
    'PUBLIC_KEY_CRYPTOGRAPHY': ('two keys and a padlock', 'An open padlock with two different keys, one gold and one silver, crossing in front of it. Gold, silver and steel grey on deep blue.'),
}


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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('Type', t)]
    if k == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif k == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], k)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'REG': 3, 'NW': 8, 'WW': 10}[k]))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L.append(('iConquestProb', 100))
        if e.get('nuke'):
            L.append(('bNukeImmune', 1))
    elif k == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def text_rows():
    rows = []
    for t in TECHS:
        b = 'TXT_KEY_TECH_HZ_' + t['key']
        rows += [(b, t['name']), (b + '_PEDIA', t['pedia']), (b + '_QUOTE', t['quote']), (b + '_STRATEGY', t['strategy'])]
    for e in SPEC:
        b = 'TXT_KEY_BUILDING_' + e['key']
        rows += [(b, e['name']), (b + '_PEDIA', e['pedia']), (b + '_STRATEGY', e['strategy'])]
    return rows


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    problems = []
    for key, val in text_rows():
        if any(ord(ch) > 126 for ch in val) or any(ch in val for ch in '%<>&\t\n[]'):
            problems.append('%s: bad character' % key)
    for t in TECHS:
        n = words(t['pedia'])
        if not 120 <= n <= 200:
            problems.append('tech %s pedia %d words' % (t['key'], n))
        if len(t['quote']) > 220:
            problems.append('tech %s quote %d chars' % (t['key'], len(t['quote'])))
    for e in SPEC:
        n = words(e['pedia'])
        if not 90 <= n <= 160:
            problems.append('%s pedia %d words' % (e['key'], n))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % e['key'])
    print('technologies %d, buildings %d (REG %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(e['kind'] == 'REG' for e in SPEC), sum(e['kind'] == 'WW' for e in SPEC),
        sum(e['kind'] == 'NW' for e in SPEC)))
    for t in TECHS:
        print('  TECH %-28s pedia %3d w  quote %3d ch  strat %2d w' % (t['key'], words(t['pedia']), len(t['quote']),
                                                                      words(t['strategy'])))
    for e in SPEC:
        print('  %-3s %-34s %-32s cc%-3d %5d  pedia %3d w  strat %2d w' % (
            e['kind'], e['key'], e['tech'], COSTCOL[e['tech']][0], cost(e['tech'], e['kind']), words(e['pedia']),
            words(e['strategy'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    nr = sum(e['kind'] == 'REG' for e in SPEC)
    nw = sum(e['kind'] == 'WW' for e in SPEC)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TN (round 7 "Tapestry", the Tally - number and computation): %d buildings, %d World '
           'Wonders and the capstone National Wonder -->' % (nr, nw),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TN, 'Modules', 'Horizons', 'Horizons_TN_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_rows():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TN_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join(('TECH_HZ_' + t['key'], t['advisor'], t['flavors'], t['effect'], t['quote_source'])))
    write(os.path.join(TN, 'techs_TN.tsv'), '\n'.join(rows) + '\n')

    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        obj, brief = TECH_ART[t['key']]
        rows.append('\t'.join(('hz_tech_' + t['key'].lower(), 'icon', '%s (technology %s)' % (obj, t['name']),
                               brief + ' Technology emblem that must read at 48 pixels: one object, no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        label = {'REG': 'building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]
        rows.append('\t'.join((i, 'icon', '%s (%s)' % (e['name'], label),
                               e['icon'] + ' 64x64 button: one bold silhouette, no text.')))
        if e['kind'] != 'REG':
            rows.append('\t'.join((i, 'splash', '%s (%s)' % (e['name'], label),
                                   e['splash'] + ' ' + e['notes'] + ' 720x480 splash, no text.')))
    write(os.path.join(TN, 'art_TN.tsv'), '\n'.join(rows) + '\n')

    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TN, 'rehome_TN.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TN, 'gp_names_TN.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TN, 'hints_TN.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: building XML, game text (%d keys), techs, art (%d rows), rehome, gp names, hints'
          % (len(text_rows()), len(rows)))


if __name__ == '__main__':
    main()
