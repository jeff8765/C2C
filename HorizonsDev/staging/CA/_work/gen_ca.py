# -*- coding: ascii -*-
"""Generator for Horizons batch CA (round 8 "Crescendo"): the thread "the Arena" - sport, games of skill and chance.

    python gen_ca.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CA_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 2 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CA_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CA.tsv, art_CA.tsv, rehome_CA.tsv, gp_names_CA.tsv, hints_CA.json
Edit here and re-run; never hand-edit the generated files. notes_CA.md is written by hand.
Pattern: round 7's batch TK (staging\\TK\\_work\\gen_tk.py).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CA))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# switches (ROUND8_GUIDE 4.3): the tradition promotion comes from batch NT
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_ARENA'

EARTH = ['MAPCATEGORY_EARTH']
SOL_SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
             'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
SURFACE = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CA' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CA = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CA[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def pop_once(n):
    """reviewer 2026-11-15: one-time population gate (round-7 review finding 9) for wonders whose happiness reaches
    other cities; iPrereqPopulation is continuous (CvCity::checkBuildings switches the building off)"""
    return ('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])]))


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specialists(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def ucxp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonus_prod(pairs):
    return ('raw', [('BonusProductionModifier', [('BonusType', b), ('iProductonModifier', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


ATHLETE = 'SPECIALIST_HZ_ATHLETE'
BG, PC, HR, SF, EG, GM, RL = ('TECH_HZ_BALL_GAMES', 'TECH_HZ_PLAYING_CARDS', 'TECH_HZ_HORSE_RACING',
                              'TECH_HZ_SPORTS_FEDERATIONS', 'TECH_HZ_ELECTRONIC_GAMES',
                              'TECH_HZ_GAME_PLAYING_MACHINES', 'TECH_HZ_ROBOT_LEAGUES')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[BG] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_CULTURE:3;FLAVOR_RELIGION:2', 'bGoodyTech:1',
    'Homer, Odyssey, book VI, trans. Samuel Butler (1900), Project Gutenberg ebook 1727',
    "People played with balls long before anyone wrote down the rules. The oldest known ball court, at Paso de la Amada "
    "on the Pacific coast of Chiapas in Mexico, was laid out in the middle of the second millennium BC, and the solid "
    "rubber balls offered in the sacred bog of El Manati in Veracruz are older still, from about 1700 to 1600 BC. More "
    "than 1,300 courts are known across Mesoamerica, and the game belonged to the gods as much as to Leisure. In the "
    "Popol Vuh of the Maya the Hero Twins play ball against the lords of Xibalba, the underworld, who had killed their "
    "father after a game; they die in an oven, come back to life and defeat the lords, a myth of death and "
    "Resurrection. In the Odyssey the princess Nausicaa plays ball with her "
    "maids by the sea. In China the Warring States collection Zhan Guo Ce counts kicking the ball among the pastimes "
    "of Linzi, and under the Han dynasty a form of it trained soldiers. From such games, and from the rough village "
    "football that London banned for its noise in 1314, the codified games of Team Sports were made.",
    '"When they had done dinner they threw off the veils that covered their heads and began to play at ball, while '
    'Nausicaa sang for them." - Homer',
    "Ball Games brings the Cuju Field, where a city plays and its Athletes train, and the Great Ball Court; it leads "
    "on to Team Sports.",
    'A solid dark rubber ball, heavy and gleaming, resting on a stone step marked with a carved ring. Dark brown, '
    'warm limestone and a touch of jade green.')
TECHS[PC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:2', '',
    'James Boswell, The Journal of a Tour to the Hebrides with Samuel Johnson (1785), November 1773, at Sir John '
    'Dalrymple\'s (Project Gutenberg ebook 6018)',
    "Playing cards were probably invented in Tang China in the ninth century, in the age of woodblock printing: the "
    "writer Su E records that in 868 Princess Tongchang played the 'leaf game' with members of the Wei clan, although "
    "scholars still argue whether that game used cards. Cards travelled west through the Islamic world. The Mamluk "
    "packs of Egypt had suits of polo sticks, coins, swords and cups, and a nearly complete Mamluk pack of the "
    "fifteenth century survives in the Topkapi Palace in Istanbul. Europe met them in the 1370s: a Catalan rhyming "
    "dictionary of 1371 lists the word naip, Florence banned the new game in 1377, and in the same year Johannes of "
    "Rheinfelden wrote a treatise on the cards and the moral lessons they could teach. Gamblers at the table counted "
    "their chances, and Gerolamo Cardano, the physician whose Great Art of 1545 was a landmark of Algebra and himself "
    "an accomplished gambler, wrote a book on games of chance around 1564 that was printed only in 1663; the "
    "reckoning of chances led on to Statistics.",
    '"I am sorry I have not learnt to play at cards. It is very useful in life: it generates kindness, and '
    'consolidates society." - Samuel Johnson',
    "Playing Cards brings the Playing Card Maker, which needs paper and pays in gold and cheer, and the "
    "Visconti-Sforza Tarot; with Horse Racing it leads to Statistics.",
    'A fan of four old playing cards seen from above: a gilded court card, a coin, a cup and a sword. Gold, deep red '
    'and ivory.')
TECHS[HR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GOLD:4;FLAVOR_GROWTH:3;FLAVOR_MILITARY:2', '',
    'Daniel Defoe, A Tour Thro\' the Whole Island of Great Britain (1724), letter 1, as printed in Tour through the '
    'Eastern Counties of England, 1722 (Cassell 1891; Project Gutenberg ebook 983)',
    "Horses had been raced since the chariots of the hippodrome, and towns such as Siena ran their own famous races, "
    "but the modern turf grew up at Newmarket in England. Racing there is recorded under James I, and the first "
    "recorded race on the heath, a match for 100 pounds, was run in 1622. Charles II, a keen racegoer and owner, "
    "founded the Town Plate about 1665 and in 1671 became the only reigning monarch to ride a winner. Three stallions "
    "imported between the 1680s and 1729, the Byerley Turk, the Darley Arabian and the Godolphin Arabian, became the "
    "foundation sires of the Thoroughbred. The sport kept records as no other: a Racing Calendar printed the results "
    "by 1727, the Jockey Club made the rules from about 1750, and the General Stud Book of 1791 registered the "
    "pedigree of the whole breed. Gamblers made a trade of the odds; the first bookmaker, Harry Ogden, stood at "
    "Newmarket in 1795. Year after year of pedigrees, results and prices became material for Statistics. Cavalry "
    "Tactics bred horses for war; racing bred them for speed.",
    '"I was so sick of the jockeying part that I left the crowd about the posts and pleased myself with observing the '
    'horses." - Daniel Defoe',
    "Horse Racing brings Racing Stables, which train riders and mounted troops, and lets you found the Jockey Club; "
    "with Playing Cards it leads to Statistics.",
    'A racehorse at full gallop seen from the side, its jockey crouched low in bright silks. Chestnut brown, emerald '
    'green turf and a flash of scarlet.')
TECHS[SF] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_CULTURE:4;FLAVOR_GOLD:2', '',
    'The Football Association, Laws of the Game (1863), law 10, as settled on 1 December 1863 and submitted for '
    'adoption on 8 December 1863 (Wikisource, Laws of the Game (1863) (as submitted for adoption))',
    "Games played in parks and on lawns had as many rules as there were schools and clubs, until the clubs bound "
    "themselves to one code. On 26 October 1863 clubs met at the Freemasons' Tavern in London and founded the "
    "Football Association; its Laws of the Game, drafted by its secretary Ebenezer Cobb Morley, banned hacking and "
    "carrying the ball, and the clubs that wanted both went their own way to rugby. The FA Cup was first played for "
    "in 1871 and 1872, and the lawn tennis championship at Wimbledon began in 1877. On 23 June 1894 a congress that "
    "Pierre de Coubertin had called at the Sorbonne in Paris founded the International Olympic Committee, and the "
    "first modern Olympic Games opened in the Panathenaic Stadium of Athens on 6 April 1896. FIFA followed in 1904. "
    "Federations fixed the rules, kept the records and crowned the champions; together with the radio and the great "
    "stadium they turned the pastimes of Public Parks and Lawn Sports into the mass spectator sport of Modern Sports.",
    '"Neither tripping nor hacking shall be allowed, and no player shall use his hands to hold or push his '
    'adversary." - The Football Association, 1863',
    "Sports Federations brings the Sports Club, home of the Athletes, the Panathenaic Stadium and the Olympic "
    "Congress that crowns the Arena; it leads to Modern Sports.",
    'A gold medal on a ribbon in front of a leather football with laces. Gold, deep blue and tan.')
TECHS[EG] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:4;FLAVOR_SCIENCE:3', '',
    'William Higinbotham, recollection quoted by Brookhaven National Laboratory, "The First Video Game?" '
    '(bnl.gov/about/history/firstvideo.php)',
    "On 18 October 1958, a visitors' day at Brookhaven National Laboratory on Long Island, the physicist William "
    "Higinbotham showed a tennis game drawn on the five-inch screen of an oscilloscope and computed by a small analog "
    "computer, a kind of machine then used to work out the flight of shells and Guided Weapons; hundreds of visitors "
    "lined up to play it. In 1962 a group at the Massachusetts Institute of Technology "
    "wrote Spacewar! for a PDP-1 computer, and copies passed from one research computer to the next. Ten years later "
    "games reached living rooms and bars. Ralph Baer's home console, which played on the family television set, went "
    "on sale in September 1972, and its ping-pong game inspired the arcade game Pong the same year; on 18 October "
    "1972 Stanford held the first known video game tournament. When real-time 3D became common in games in the 1990s, "
    "players' demand for it paid for the graphics chips that brought 3D Modelling into every home, and in 2012 a "
    "headset meant for game makers began the revival of Virtual Reality.",
    '"...it might liven up the place to have a game that people could play, and which would convey the message that '
    'our scientific endeavors have relevance for society." - William Higinbotham',
    "Electronic Games brings the Game Studio, which supplies your empire with video games, and Tennis for Two; it "
    "leads to Virtual Reality.",
    'A small round oscilloscope screen glowing green, a bright dot arcing over a short vertical net line. Glowing '
    'green on black with a grey metal rim.')
TECHS[GM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_CULTURE:2', '',
    'Claude E. Shannon, "Programming a Computer for Playing Chess", Philosophical Magazine, ser. 7, vol. 41, no. 314 '
    '(March 1950), section 1 (Fermat\'s Library transcription)',
    "In 1950 Claude Shannon published a plan for programming a computer to play chess, in the hope that the problem "
    "would open the way to harder ones. Arthur Samuel wrote a checkers program for IBM's first commercial computer, "
    "the 701, that improved as it played, and in 1959 he described it in a paper that coined the term machine "
    "learning. Chess programs grew slowly stronger: in 1976 one won a section of a human tournament, and in May 1997 "
    "the computer Deep Blue beat the world champion Garry Kasparov by three and a half points to two and a half. A "
    "backgammon program, TD-Gammon, taught itself by playing against itself with a neural network and by 1993 played "
    "just below the level of the best human players; experts changed their openings to follow it. In March 2016 the "
    "program AlphaGo beat Lee Sedol, one of the strongest Go players, by four games to one in Seoul. Games, with "
    "their clear rules and clear scores, were the proving ground of artificial intelligence: the methods learned on "
    "them, with the data of Knowledge Management, became the core of Neural Networks.",
    '"...it is hoped that a satisfactory solution of this problem will act as a wedge in attacking other problems of '
    'a similar nature and of greater significance." - Claude Shannon',
    "Game-Playing Machines brings the Mind Sports Academy, where players of chess and Go train against machines; it "
    "leads to Neural Networks.",
    'A chess king of polished black wood standing on a glowing circuit board, the board\'s traces running into its '
    'base. Black, ivory and electric blue.')
TECHS[RL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:2', '',
    'RoboCup Federation, statement of its objective (robocup.org/objective)',
    "In 1997 the first RoboCup was held in Nagoya, Japan, with 38 teams from 11 countries, and its founders set "
    "robotics a public goal: by the middle of the twenty-first century a team of autonomous humanoid robots should "
    "beat the latest human World Cup winners under FIFA's rules. Football is a hard test for a machine. A robot must "
    "find a moving ball, run, keep its balance, kick and play with team-mates against opponents it cannot predict, "
    "with no one steering it. RoboCup grew leagues for simulated, small, middle-sized and humanoid players, for rescue "
    "robots and for robots in the home. Races did the same for vehicles: in the DARPA Grand Challenge of March 2004 no "
    "robot car crossed the Mojave Desert, but in October 2005 five of them finished a course of 212 kilometres. Robot "
    "leagues turn engineering into a season of fixtures, rivals and champions in which every year's teams build on "
    "the last year's winners. From the Droids of today they lead toward the walking, seeing, team-playing machines of "
    "Androids.",
    '"...a team of fully autonomous humanoid robot soccer players shall win a soccer game, complying with the official '
    'rules of FIFA, against the winner of the most recent World Cup." - RoboCup Federation',
    "Robot Leagues brings the Robot Football Pitch on Earth and robot leagues for space cities, the Free-Flyer Robot "
    "League and the Regolith Robot Arena; it leads to Androids.",
    'A small white humanoid robot in mid-kick, a black and white football leaving its foot. White, steel grey and '
    'stadium green.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('hurry', 100)
    k.setdefault('obsolete', None)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('tradition', False)
    SPEC.append(k)


# ------------------------------------------------------------------ Ball Games (Ancient, cost column 29)
B(key='HZ_CUJU_FIELD', kind='REG', name='Cuju Field', tech=BG, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_LEATHER')], obsolete='TECH_MODERN_SPORTS',
  eff=[('iHappiness', 1), ('iHealth', 1), ('SpecialistCounts', specialists([(ATHLETE, 1)]))],
  props=[], flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 happy, +1 health, 1 Athlete slot; needs leather; obsolete with Modern Sports',
  pedia="Cuju, 'kick ball', is a Chinese football game with a written history of more than two thousand years. The Zhan Guo Ce, a collection of "
        "stories of the Warring States, already counts it among the pastimes of Linzi, the rich capital of the state of "
        "Qi. Under the Han dynasty a competitive form trained soldiers and amused the court, where matches were played "
        "on palace grounds with crescent-shaped goals at each end. The ball was at first stuffed with feathers; under "
        "the Tang it became an air-filled ball with a two-layered hull, and goals of two posts with a net between them "
        "appeared. In the Song dynasty professional players served the court or performed in the cities, and amateurs "
        "joined a league, the Qi Yun She, that required them to hire a professional teacher. The game reached Japan, "
        "where its courtly cousin kemari is still played on special occasions.",
  strategy="A ground for kicking the ball makes the city happier and healthier and gives work to an Athlete. It needs "
           "leather for the balls.",
  icon='A round leather ball stitched from panels, rising above a bamboo goal frame with a net. Tan leather, bamboo '
       'yellow and red silk ribbons.',
  splash=None)

B(key='HZ_GREAT_BALL_COURT', kind='WW', name='Great Ball Court', tech=BG, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[pop_once(5), ('Bonus', 'BONUS_STONE'),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_CUJU_FIELD']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_CUJU_FIELD', 1), ('BUILDING_BALL_COURT', 1)]))],
  gp=('UNIT_PROPHET', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('RELIGION', 2)], nuke=True,
  summary='+2 happy, +3 culture (doubles), +1 happy in every city with a Cuju Field or a Ball Court, Great Prophet '
          'points; needs pop 5, stone and a Cuju Field',
  pedia="The Great Ball Court of Chichen Itza, in the north of the Yucatan peninsula, is the largest ball court known "
        "in Mesoamerica. The whole complex measures 168 by 70 metres, and two parallel platforms 95 metres long rise "
        "8 metres above the playing alley. High in the centre of each wall is a stone ring carved with intertwined "
        "feathered serpents, the target for the heavy rubber ball. Reliefs along the base of the walls show the "
        "ritual side of the game: a beheaded player whose wound pours out blood in the form of wriggling snakes. The "
        "Temple of the Jaguars rises above one of its walls. Chichen Itza was a great centre of the Maya "
        "world from about 600 to 1200, and since 1988 it has been a World Heritage Site.",
  strategy="The greatest of the ball courts makes this city happy, spreads lasting culture and Great Prophets, and "
           "every Cuju Field and Ball Court in your empire adds happiness. It needs stone and a Cuju Field.",
  icon='Two long sloping stone walls facing each other, a carved stone ring high in the middle of one wall. Pale '
       'limestone, jungle green and sky blue.',
  splash='The Great Ball Court of Chichen Itza at noon: two long parallel walls of pale carved limestone enclosing a '
         'grass alley, a stone ring with feathered serpents high on each wall, the Temple of the Jaguars rising at '
         'one side. Maya players in hip guards drive a dark rubber ball toward the ring while nobles watch from the '
         'platforms. Bright limestone, jungle green, jade and red.')

# ------------------------------------------------------------------ Playing Cards (Medieval, cost column 49)
B(key='HZ_PLAYING_CARD_MAKER', kind='REG', name='Playing Card Maker', tech=PC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_PAPER')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 1))],
  props=[('CRIME', 2)], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='+1 happy, +2 gold, +1 culture, +2 crime per turn; needs paper',
  pedia="From about 1418 to 1450 professional card makers in Ulm, Nuremberg and Augsburg turned out printed packs, and "
        "playing cards became, with pictures of saints, the commonest work of the woodcut. A card maker cut the "
        "figures into wooden blocks, printed and coloured the sheets, pasted them onto card and cut them apart. "
        "Around 1480 French makers simplified the German suit signs into the trefoils, tiles, hearts and pikes that "
        "most of the world now plays with. Cards were cheap enough for every tavern table, and so they were taxed: "
        "England extended its stamp duty to playing cards in 1711, and from 1712 a stamp on one card, usually the ace "
        "of spades, showed that the duty was paid. From 1765 the Stamp Office printed an official ace itself, and the "
        "duty lasted until 1960.",
  strategy="A workshop that prints packs of cards for the city's tables brings gold and some cheer, and a little crime "
           "with the gambling. It needs paper.",
  icon='A sheet of uncut playing cards fresh from the press, a carved wooden printing block beside it. Cream paper, '
       'black ink and touches of red and yellow stencil colour.',
  splash=None)

B(key='HZ_VISCONTI_SFORZA_TAROT', kind='WW', name='Visconti-Sforza Tarot', tech=PC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_PLAYING_CARD_MAKER']))],
  eff=[('CommerceChanges', commerce(2, 0, 4))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PLAYING_CARD_MAKER', (1, 0, 1))])),
       ('BonusProductionModifiers', bonus_prod([('BONUS_GOLD_WARES', 50)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 6), ('GOLD', 3)], nuke=True,
  summary='+2 gold, +4 culture (doubles), every Playing Card Maker +1 gold +1 culture, Great Artist points, built '
          'faster with gold wares; needs pop 6 and a Playing Card Maker',
  pedia="The tarot began in fifteenth-century Italy as a card game called trionfi, 'triumphs', played with a pack that "
        "added a row of picture cards to the four suits. The most famous early packs were painted for the dukes of "
        "Milan, Filippo Maria Visconti and his son-in-law and successor Francesco Sforza. The finest, the Pierpont "
        "Morgan-Bergamo pack of about 1451, keeps 74 of its 78 cards, their trumps and court cards set on grounds of "
        "gold; among the cards lost are the Devil and the Tower. Its cards are divided today between the Morgan "
        "Library and Museum in New York, which has 35, the Accademia Carrara in Bergamo, which has 26, and the "
        "Colleoni family, which keeps 13. The painter Bonifacio Bembo is credited with the pack, though some "
        "scholars now name Franco dei Russi. Luxury objects as they were, the cards were made to be played.",
  strategy="The painted cards of the dukes of Milan bring lasting culture and Great Artists, and every Playing Card "
           "Maker in your empire earns gold and culture. It needs a Playing Card Maker.",
  icon='A tall gilded tarot trump card showing a crowned figure on a gold patterned ground. Burnished gold, crimson '
       'and lapis blue.',
  splash='A Renaissance chamber of the castle of Milan: a duke and duchess in brocade sit at a table playing cards, '
         'the tall gilded tarot cards fanned in their hands and laid on a green cloth, each card glowing with gold '
         'leaf and painted figures. A painter at a side table finishes another card with a fine brush. Gold, crimson, '
         'lapis blue and candlelight.')

# ------------------------------------------------------------------ Horse Racing (Renaissance, cost column 55)
B(key='HZ_RACING_STABLES', kind='REG', name='Racing Stables', tech=HR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_HORSE'),
                             ('PrereqOrBuildings', blist(['BUILDING_STABLE', 'BUILDING_KNIGHTS_STABLE',
                                                          'BUILDING_MODERN_STABLE']))],
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('SpecialistCounts', specialists([(ATHLETE, 1)])),
       ('UnitCombatFreeExperiences', ucxp([('UNITCOMBAT_MOUNTED', 2)]))],
  props=[], flav=[('GOLD', 3), ('MILITARY', 2)],
  summary='+2 gold, +1 culture, 1 Athlete slot, +2 experience for mounted units; needs horses and a stable',
  pedia="A racehorse is made on the gallops. Newmarket, the headquarters of British racing, has the largest cluster of "
        "training yards in the country, where trainers keep their strings of horses and work them each morning on the "
        "open heath. Daniel Defoe watched them there in the 1720s, taking their airings and running their trial heats "
        "before the great day. The most famous of the early trainers was Tregonwell Frampton, called the father of "
        "the turf, keeper of the running horses at Newmarket for William III, Queen Anne, George I and George II; in "
        "1700 he was paid a thousand pounds a year to keep ten racehorses and ten boys to ride and tend them. He "
        "trained the royal horses, arranged their matches and bred horses of his own. The training yard, with its "
        "boys, grooms and early starts, is still the working heart of racing.",
  strategy="Stables that train racehorses give work to an Athlete, bring gold and culture, and give mounted units "
           "trained here extra experience. They need horses and a stable.",
  icon='A sleek racehorse in a light rug led out of a stable door by a stable boy at dawn. Chestnut brown, straw '
       'yellow and morning blue.',
  splash=None)

B(key='HZ_JOCKEY_CLUB', kind='NW', name='The Jockey Club', tech=HR, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1), gates=[pop_once(6),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_RACING_STABLES']))],
  eff=[('CommerceChanges', commerce(4, 0, 2)),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_RACING_STABLES', 1), ('BUILDING_ANIMAL_RACE_TRACK', 1)]))],
  gp=('UNIT_MERCHANT', 1), props=[('CRIME', -5)], flav=[('GOLD', 5), ('GROWTH', 2)],
  summary='+4 gold, +2 culture, -5 crime per turn, +1 happy in every city with Racing Stables or an Animal Race '
          'Track, Great Merchant points; needs pop 6 and Racing Stables',
  pedia="The Jockey Club, which dates itself to 1750, began as a club of noblemen and gentlemen who raced their horses "
        "at Newmarket. Its first meetings were held at the Star and Garter tavern in Pall Mall, London, before it "
        "settled at Newmarket. Its first recorded resolution, in 1758, required riders to weigh in after a race, and "
        "its rules and the rulings of its stewards became the law of the British turf. It governed British racing "
        "day by day for more than two centuries, until it handed its regulation to a separate authority in 2006; "
        "only after a court case in 1966 did it license its first women trainers, Florence Nagle and Norah Wilmot. "
        "Today a company under a royal charter that puts its profits back into the sport, it owns fifteen "
        "racecourses, Newmarket, Epsom Downs, Aintree and Cheltenham among them.",
  strategy="The club that wrote the rules of the turf adds gold, culture and order to this city, and every Racing "
           "Stables and Animal Race Track in your empire becomes a source of happiness. A National Wonder.",
  icon='A heraldic shield with a galloping horse above crossed riding whips, framed by a laurel wreath. Gold, '
       'black and racing green.',
  splash='The Jockey Club Rooms at Newmarket in the eighteenth century: gentlemen in riding coats and tricorn hats '
         'gather by a great bay window overlooking the heath, a racing calendar open on the table, a groom leading a '
         'Thoroughbred past outside and a jockey in silks stepping onto the weighing scales. Green baize, '
         'mahogany, gold and morning light.')

# ------------------------------------------------------------------ Sports Federations (Industrial, cost column 70)
B(key='HZ_SPORTS_CLUB', kind='REG', name='Sports Club', tech=SF, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_ATHLETIC_FIELDS', 'BUILDING_SOCCER_FIELD',
                                                          'BUILDING_CRICKET_FIELD', 'BUILDING_RUGBY_FIELD',
                                                          'BUILDING_TENNIS_COURT']))],
  eff=[('iHappiness', 1), ('iHealth', 1), ('CommerceChanges', commerce(0, 0, 2)),
       ('SpecialistCounts', specialists([(ATHLETE, 2)]))],
  props=[], flav=[('GROWTH', 4), ('CULTURE', 2)],
  summary='+1 happy, +1 health, +2 culture, 2 Athlete slots; needs Athletic Fields or a sports ground',
  pedia="The sports club, a society of members who play and train together and run their own affairs, became the cell "
        "of modern sport in the nineteenth century. Sheffield Football Club, founded on 24 October 1857 by members of "
        "a Sheffield cricket club, is regarded by FIFA as the oldest existing club still playing football, and its "
        "rules, agreed in 1858, were the first detailed rules published by a football club. In Germany the "
        "gymnastics clubs of the Turner movement began under the French occupation, and emigrants after the failed "
        "revolution of 1848 carried them to the United States, where in 1894 there were 317 Turner societies with "
        "some 40,000 men, 25,000 children and 3,000 women. Clubs elected committees, collected subscriptions, kept "
        "their grounds and joined the federations that ran the leagues and championships.",
  strategy="A club for every sport makes the city healthier and happier, brings culture and gives work to two "
           "Athletes; several are needed before the Olympic Congress can be held. It needs Athletic "
           "Fields or a sports ground.",
  icon='A club pavilion with a flagpole and a pennant, a football and a pair of gymnastic rings hung on the rail. '
       'White paint, club red and grass green.',
  splash=None)

B(key='HZ_PANATHENAIC_STADIUM', kind='WW', name='Panathenaic Stadium', tech=SF, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 10), ('Bonus', 'BONUS_MARBLE'),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_SPORTS_CLUB', 'BUILDING_ATHLETIC_FIELDS']))],
  eff=[('iHappiness', 4), ('CommerceChanges', commerce(3, 0, 6))] + culture_doubling(1) +
      [('FreeSpecialistCounts', free_specialists([(ATHLETE, 2)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 8)], flav=[('CULTURE', 6), ('GROWTH', 4)], nuke=True,
  summary='+4 happy, +3 gold, +6 culture (doubles), 2 free Athletes, Great Artist points; needs pop 10, marble and '
          'a Sports Club or Athletic Fields',
  pedia="The Panathenaic Stadium in Athens was first laid out by the statesman Lycurgus around 330 BC for the games of "
        "the Panathenaic festival, and rebuilt in marble by Herodes Atticus by AD 144; it is the only stadium in the "
        "world built entirely of marble. Long buried, it was excavated by Ernst Ziller in 1869 and 1870 and held the "
        "Olympic revival games of Evangelis Zappas in 1870 and 1875. For the first modern Olympic Games the "
        "benefactor Georgios Averoff gave 920,000 drachmas to restore it to the plans of the architect Anastasios "
        "Metaxas. The Games opened there on 6 April 1896, Easter Monday and Greek Independence Day, and four days "
        "later the water carrier Spyridon Louis ran into the stadium to win the marathon. In 2004 it again held the "
        "Olympic archery and the finish of the marathon, and the Olympic flame is handed there to every new host.",
  strategy="The marble stadium of the Olympic revival fills this city with spectators: happiness, gold, lasting culture, "
           "Great Artists and two Athletes who need no other work. It needs marble and a Sports Club or Athletic Fields.",
  icon='The long white marble horseshoe of the Panathenaic Stadium seen from above its open end. White marble, '
       'olive green and Aegean blue.',
  splash='Athens, 6 April 1896: the gleaming white marble horseshoe of the Panathenaic Stadium packed with spectators '
         'in straw hats and dark suits, Greek and foreign flags along the rim, athletes in white marching onto the '
         'track and the pine-covered hill of Ardettos behind. Brilliant white marble, Aegean blue sky, olive green.')

B(key='HZ_CAPSTONE_ARENA', kind='NW', name='Olympic Congress', tech=SF, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_SPORTS_CLUB', 3), ('BUILDING_HZ_RACING_STABLES', 2)]))],
  eff=[('CommerceChanges', commerce(2, 0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SPORTS_CLUB', (1, 0, 1)),
                                               ('BUILDING_HZ_RACING_STABLES', (1, 0, 1))]))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('GROWTH', 3)], tradition=True,
  summary='capstone: every Sports Club and Racing Stables +1 gold +1 culture; +2 gold, +4 culture, Great Artist points, '
          'Tradition of the Arena for units trained here; needs 3 Sports Clubs and 2 Racing Stables',
  pedia="In June 1894 Pierre de Coubertin gathered sportsmen and educators at the Sorbonne in Paris for a congress on "
        "two questions: the principles of amateur sport and the revival of the Olympic Games. On 23 June the congress "
        "decided that the Games should return, held every four years, and chose Athens as the host of the first of "
        "them in 1896. It also created an International Olympic Committee to run them and laid the groundwork for its "
        "statutes; the Greek businessman and writer Demetrios Vikelas became its first president and Coubertin its "
        "second. Much grew from that week. The Games of Athens opened two years later, and further Olympic congresses "
        "met at Le Havre in 1897, Brussels in 1905, Varna in 1973 and Paris again in 1994 for the centenary. Coubertin "
        "designed a flag of five interlaced rings in 1913, first raised at the Games of Antwerp in 1920, and from 1915 "
        "the movement had its seat at Lausanne.",
  strategy="The congress that crowns the Arena: every Sports Club and Racing Stables in your empire earns more, units "
           "trained here carry the Tradition of the Arena, and its city gains culture and Great Artists. A National "
           "Wonder; it needs several Sports Clubs and Racing Stables.",
  icon='A laurel wreath around a scroll tied with a ribbon, a small classical torch rising behind it. Laurel green, '
       'parchment cream and gold.',
  splash='The great amphitheatre of the Sorbonne in Paris, June 1894: delegates in frock coats and top hats crowd the '
         'curved benches, a young Frenchman with a large moustache speaks from the rostrum, and a painted frieze of '
         'scholars fills the wall behind him while sunlight falls through the high windows. Warm wood, dark coats, '
         'gold and cream.')

# ------------------------------------------------------------------ Electronic Games (Atomic, cost column 85)
B(key='HZ_GAME_STUDIO', kind='REG', name='Game Studio', tech=EG, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(3, 0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)])),
       ('ExtraFreeBonuses', free_bonus([('BONUS_VIDEO_GAMES', 1)]))],
  props=[], flav=[('CULTURE', 4), ('GOLD', 4)],
  summary='+3 gold, +3 culture, 1 Artist slot, provides Video Games; needs power and computers',
  pedia="A game studio is a workshop of programmers, artists, designers, writers, composers and testers who make "
        "games for consoles and computers. The first games were written by one or two people, often scientists or "
        "students in their spare hours, and passed around for free; once games were sold for the home television and "
        "the home computer, their makers formed companies. In 1979 four programmers who had left a maker of "
        "game consoles founded the first company that made games for another firm's machine, and the licence fee it "
        "agreed to pay became the pattern of the industry. A developer can still be one person who does everything, "
        "or a large business in which each of these crafts has its own department; between them they made the games "
        "into one of the great creative industries.",
  strategy="A studio that makes games brings gold, culture and an Artist, and supplies your empire with video games. "
           "It needs power and computers.",
  icon='A game controller lying on a desk in front of a monitor showing a pixelated landscape and a sketch pad of '
       'characters. Charcoal grey, bright pixel colours and paper white.',
  splash=None)

B(key='HZ_TENNIS_FOR_TWO', kind='WW', name='Tennis for Two', tech=EG, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[pop_once(10), ('bPrereqPower', 1),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_GAME_STUDIO', 'BUILDING_VIDEO_GAME_ARCADE']))],
  eff=[('CommerceChanges', commerce(0, 6, 4))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_GAME_STUDIO', 1), ('BUILDING_VIDEO_GAME_ARCADE', 1)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 5)], flav=[('SCIENCE', 5), ('CULTURE', 4)], nuke=True,
  summary='+6 research, +4 culture (doubles), +1 happy in every city with a Game Studio or Video Game Arcade, Great '
          'Scientist points; needs pop 10, power and a Game Studio or Video Game Arcade',
  # reviewer 2026-11-15 (OVERLAPS_R8.md): rewritten around the machine and its legacy; the visitors' day, the queue,
  # the three weeks and the patent are story ZD E06's and are left to it
  pedia="Tennis for Two showed that a computer could be played. At Brookhaven National Laboratory on Long Island a "
        "small analog computer worked out the path of "
        "a ball pulled down by gravity and bouncing off the ground, and the round five-inch screen of an oscilloscope "
        "showed the court from the side: a line for the ground, a short upright for the net and a bright moving dot "
        "for the ball. Each player held a box with a knob to aim the shot and a button to strike it. William "
        "Higinbotham, head of the laboratory's Instrumentation Division, designed it for a visitors' day in October "
        "1958; the next year's version had a larger screen and let players choose the gravity of the Moon or of "
        "Jupiter. Then it was dismantled and largely forgotten, until historians of the new industry rediscovered it "
        "as one of the first games played on an electronic screen, more than a decade before games were sold.",
  strategy="The first game made for the public brings research, lasting culture and Great Scientists, and every Game "
           "Studio and Video Game Arcade in your empire becomes a source of happiness. It needs a Game Studio or a "
           "Video Game Arcade.",
  icon='A small round oscilloscope screen on a laboratory cart with two little control boxes, a green dot arcing over '
       'a net. Green glow, grey metal and black.',
  splash='Brookhaven National Laboratory, October 1958: in a gymnasium hung with exhibits a crowd of visitors, men in '
         'hats and women in autumn coats, children in front, watch two players turn dials and press buttons at a cart '
         'of electronics, where a small round oscilloscope screen shows a glowing green ball bouncing over a net. '
         'Grey metal, phosphor green and warm 1950s colours.')

# ------------------------------------------------------------------ Game-Playing Machines (Information, cost column 90)
B(key='HZ_MIND_SPORTS_ACADEMY', kind='REG', name='Mind Sports Academy', tech=GM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 3, 2))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+1 happy, +3 research, +2 culture, +4 education per turn; needs power and computers',
  pedia="Chess, Go, draughts, xiangqi and bridge are games of the mind that their best players play as a sport, and "
        "their academies teach them like one. Since machines began to beat the strongest human players, from Deep "
        "Blue in 1997 to AlphaGo in 2016, these schools have changed: players now treat the strongest programs as "
        "tools of analysis rather than as opponents, test their prepared lines against them and study the machines' "
        "unexpected moves. In October 2008 Beijing held the first World Mind Sports Games, at which 2,763 players from "
        "143 countries competed in bridge, chess, draughts, Go and xiangqi for 35 gold medals; its organisers, the "
        "International Mind Sports Association, called it a step toward a third kind of Olympic Games.",
  strategy="A school of chess, Go and the other mind sports that trains against machines raises research, culture "
           "and education in the city. It needs power and computers.",
  icon='A Go board with black and white stones beside a chess knight, a laptop screen glowing behind them. Wood '
       'brown, black, white and screen blue.',
  splash=None)

# ------------------------------------------------------------------ Robot Leagues (Nanotech, cost column 106)
B(key='HZ_ROBOT_FOOTBALL_PITCH', kind='REG', name='Robot Football Pitch', tech=RL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1),
                             ('PrereqOrBuildings', blist(['BUILDING_ROBOTICS_LAB', 'BUILDING_BATTLEBOT_ARENA',
                                                          'BUILDING_BATTLEMECH_ARENA']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(3, 3)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 4), ('GROWTH', 3), ('PRODUCTION', 2)],
  summary='+3 happy, +3 gold, +3 research, 1 Engineer slot, +5 education per turn; needs power and a Robotics Lab or '
          'a robot arena',
  pedia="At the first RoboCup in Nagoya in 1997, 38 teams from 11 countries brought robots to play football, and the "
        "competition has grown into leagues that meet every year. The players are machines that act on their own: "
        "once a match begins nobody steers them, and each robot must find the ball and the goals, move, keep its "
        "balance, pass and defend. The leagues range from simulated players to small and middle-sized robots on "
        "wheels and to humanoids, and beside them RoboCup runs competitions for rescue robots, for robots in the home "
        "and for younger pupils. Teams of students and researchers build and program each year's robots, and what they "
        "learn passes into the next year's machines. A city with a pitch of its own trains engineers while it "
        "entertains a crowd.",
  strategy="A pitch for robot football leagues makes the city happier, adds gold and research, trains engineers and "
           "raises education. It needs power and a Robotics Lab or a robot arena.",
  icon='Two small white humanoid robots chasing a football across a green pitch with white lines. White, green and '
       'orange.',
  splash=None)

B(key='HZ_FREE_FLYER_LEAGUE', kind='REG', name='Free-Flyer Robot League', tech=RL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[], cats=SOL_SPACE, hurry=10000,
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 4))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='space cities: +3 happy, +4 research, +5 education per turn',
  pedia="Inside the International Space Station three small robots called SPHERES flew from 2006 to 2019. Built by "
        "the Space Systems Laboratory of the Massachusetts Institute of Technology, each was about 21 centimetres "
        "across, moved by twelve small jets of carbon dioxide and found its place by ultrasonic beacons. Every year, "
        "in a contest called Zero Robotics, students on Earth wrote programs for them, and the finalists' programs "
        "were uploaded to the station and run there in real time; after the SPHERES retired, the contest moved to "
        "their successor, Astrobee. In a space city such a league is sport and school at once: teams program the "
        "free-flying robots of their habitat for races, games and tasks, and the best code goes to work.",
  strategy="Leagues for the habitat's free-flying robots make a space city happier and better educated and add "
           "research. Space cities only.",
  icon='A small many-sided robot drifting in a space station module, tiny jets of gas puffing from its sides. '
       'Steel blue, white and a touch of yellow.',
  splash=None)

B(key='HZ_REGOLITH_ROBOT_ARENA', kind='REG', name='Regolith Robot Arena', tech=RL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[], cats=SURFACE, hurry=10000,
  eff=[('iHappiness', 1), ('YieldModifiers', yields(0, 5)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('EDUCATION', 3)], flav=[('PRODUCTION', 5), ('SCIENCE', 2)],
  summary='Moon and Mars: +1 happy, +5 percent production, 1 Engineer slot, +3 education per turn',
  pedia="Since May 2010 NASA has invited university teams to build robots that dig. At the first Lunabotics Mining "
        "Competition, held near the Kennedy Space Center, 23 teams set their machines loose in a giant sandbox of "
        "simulated lunar soil, and the winner, from Montana State University, dug out 21.6 kilograms in the time "
        "allowed. The contest became an annual event, and a NASA review written in 2020 looked back on the ten held "
        "by 2019. On the Moon and on Mars such an arena stands beside the real diggings: teams set their excavators and "
        "haulers against each other in the local regolith, and the designs that win go to work in the mines.",
  strategy="Contests of digging robots in the local regolith raise the production and education of a lunar or Martian "
           "city and train its engineers. Moon and Mars only.",
  icon='A small wheeled robot with a bucket drum scooping grey dust inside a walled arena. Regolith grey, rust red '
       'and white.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py cannot judge round-8 technologies yet (it reads only the round-7 plan; reported to main
# 2026-11-15); the verdicts below were worked out by hand from the live XML (see notes_CA.md, "Re-homes").
MANUAL = 'VERDICT (manual; rehome_check.py does not know round-8 technologies): '
REHOME = [
    ('BUILDING_ANIMAL_RACE_TRACK', 'building', 'TECH_CAVALRY_TACTICS', HR,
     'The Animal Race Track is the racecourse of Horse Racing. ' + MANUAL + 'SAFE-LATER (same cost column 55: Horse '
     'Racing follows Cavalry Tactics). Only dependant: the Kentucky Derby (Lawn Sports, later) needs 3 of them - not '
     'stranded. No Python, not religious.'),
    ('BUILDING_VIDEO_GAME_ARCADE', 'building', 'TECH_PERSONAL_COMPUTERS', EG,
     'The arcade is the subject of Electronic Games. ' + MANUAL + 'SAFE-LATER (cost column 81 -> 85 in the final '
     'plan). Dependants: Pachinko Arcade (PrereqOrBuildings with the '
     'Casino of the same technology - not stranded); Pinball Arcade is replaced by it (replacement only comes later). '
     'Its 3D Modelling commerce bonus applies at once. No Python.'),
    ('BUILDING_ELECTRONIC_GAMING_LEAGUE', 'building', 'TECH_COMPUTER_NETWORKS', EG,
     'Competitive video gaming is the sport of Electronic Games. ' + MANUAL + 'SAFE-LATER (cost column 82 -> 85); nothing '
     'depends on it; no Python.'),
    ('BUILDING_HZ_ALPHAGO_MATCH', 'building', 'TECH_NEURAL_NETWORKS', GM,
     'AlphaGo against Lee Sedol is named in the technology itself. ' + MANUAL + 'SAFE-EARLIER (Neural Networks '
     'requires Game-Playing Machines); it still waits for its Artificial Intelligence Labs. Pack content (round 2, '
     'HN): the Mind thread (CN) may want it too - coordinator decides.'),
    ('BUILDING_HZ_ROBOCUP_2050', 'building', 'TECH_AUTOMATED_ROBOTICS', RL,
     'RoboCup is the subject of Robot Leagues. ' + MANUAL + 'SAFE-LATER (cost column 102 -> 106: Robot Leagues '
     'follows Droids); nothing depends on it; no Python. Pack content (round 1, FW).'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_STATESMAN', 'Pierre de Coubertin', 'French educator, 1863-1937; called the 1894 Sorbonne congress, IOC president 1896-1925'),
    ('UNIT_GREAT_STATESMAN', 'Demetrios Vikelas', 'Greek businessman and writer, 1835-1908; first president of the IOC (1894-1896)'),
    ('UNIT_GREAT_STATESMAN', 'Ebenezer Cobb Morley', 'English solicitor, 1831-1924; first secretary of the Football Association, drafted the 1863 Laws of the Game'),
    ('UNIT_GREAT_STATESMAN', 'Kano Jigoro', 'Japanese educator, 1860-1938; founded the Kodokan (1882), member of the IOC from 1909'),
    ('UNIT_ARTIST', 'Bonifacio Bembo', 'Italian painter, born 1420, died before 1482; credited with the Visconti-Sforza tarot'),
    ('UNIT_ARTIST', 'Spyridon Louis', 'Greek water carrier, 1873-1940; won the first modern Olympic marathon, 10 April 1896'),
    ('UNIT_MERCHANT', 'Tregonwell Frampton', 'English racehorse trainer, 1641-1727; keeper of the running horses at Newmarket'),
    ('UNIT_SCIENTIST', 'Arthur Samuel', 'American computer scientist, 1901-1990; self-improving checkers program, coined machine learning (1959)'),
    ('UNIT_SCIENTIST', 'William Higinbotham', 'American physicist, 1910-1994; Tennis for Two (Brookhaven, 1958)'),
    ('UNIT_GREAT_ENGINEER', 'Ralph Baer', 'German-born American engineer, 1922-2014; the Brown Box, first home video game console (1972)'),
]

HINTS = [
    "The Olympic Congress, capstone of the Arena, needs Sports Clubs and Racing Stables in your empire; "
    "units trained in its city carry the Tradition of the Arena.",
    "The Great Ball Court, the Jockey Club and Tennis for Two each make a whole family of buildings across your empire "
    "a source of happiness: Cuju Fields, Racing Stables, Game Studios and their live cousins.",
]


# ====================================================================================== EMIT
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
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e['tradition'] and USE_TRADITION:
        # immediately before MapCategoryTypes (ROUND8_GUIDE 4.3; staging\NT\capstone_tag_NT.md)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e['obsolete']:
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', e['hurry'])]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if e['hurry'] == 10000 else 75))
    if e['nuke']:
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
    return sorted(PLAN_CA, key=lambda x: float(PLAN_CA[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CA[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CA if t not in TECHS] + [t for t in TECHS if t not in PLAN_CA]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CA (round 8 "Crescendo", thread "the Arena"): sport, games of skill and chance - '
           '%d ordinary buildings, %d World Wonders, %d National Wonders -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CA, 'Modules', 'Horizons', 'Horizons_CA_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CA_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CA, 'techs_CA.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CA[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CA, 'art_CA.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CA, 'rehome_CA.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CA, 'gp_names_CA.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CA, 'hints_CA.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-28s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
