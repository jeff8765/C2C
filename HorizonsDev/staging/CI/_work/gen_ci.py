# -*- coding: ascii -*-
"""Generator for Horizons batch CI (round 8 "Crescendo"): the thread "the Inn" - hospitality and travel for pleasure.

    python gen_ci.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CI_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 2 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CI_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CI.tsv, art_CI.tsv, rehome_CI.tsv, gp_names_CI.tsv, hints_CI.json
Edit here and re-run; never hand-edit the generated files. notes_CI.md is written by hand.
Pattern: round 7's batch TK (gen_tk.py).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CI = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CI))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# Switches (ROUND8_GUIDE 4.3): the tradition promotion comes from batch NT.
USE_TRADITION = True
CAPSTONE = 'HZ_CAPSTONE_INN'
TRADITION = 'PROMOTION_HZ_TRADITION_INN'
ATHLETE = 'SPECIALIST_HZ_ATHLETE'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CI' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CI = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CI[tech]['cost_col'])] * MULT[kind]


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


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def terrain_or(terrains):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in terrains])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_once(n):
    """one-time population gate (round-7 review finding 9): size n needed only while the wonder is built;
    iPrereqPopulation is continuous (CvCity::checkBuildings switches the building off when the city shrinks)"""
    return ('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])]))


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


PB, MI, GT, PT, SR, TP, WH = ('TECH_HZ_PUBLIC_BATHS', 'TECH_HZ_MERCHANT_INNS', 'TECH_HZ_GRAND_TOUR',
                              'TECH_HZ_PACKAGE_TOURS', 'TECH_HZ_SEASIDE_RESORTS', 'TECH_HZ_THEME_PARKS',
                              'TECH_HZ_WORLD_HERITAGE')
MARKETS = ['BUILDING_MARKET', 'BUILDING_BAZAAR', 'BUILDING_SUPERMARKET', 'BUILDING_MALL', 'BUILDING_HYPERMARKET']
FUNPARKS = ['BUILDING_AMUSEMENT_PARK', 'BUILDING_WATER_PARK', 'BUILDING_FAIRGROUNDS',
            'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PB] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_CULTURE:3;FLAVOR_GOLD:2', 'iHealth:1',
    'Seneca, Epistulae Morales 56.1, trans. Richard M. Gummere, Moral Letters to Lucilius (Loeb, 1917-1925), '
    'Letter 56 (Wikisource)',
    "People have washed together for pleasure and for health since the first cities, and the bath grew into one of the "
    "great pastimes of Leisure. The Great Bath of Mohenjo-daro in "
    "the Indus valley, a brick-lined tank of about 2500 BC, was probably used for ritual washing. Greek towns kept public "
    "bath-houses, and the Romans made the bath a daily habit of city life. Marcus Agrippa began the first of the "
    "great thermae of Rome in 25 BC and left them to its citizens for their free use; the Baths of Caracalla, finished "
    "in AD 216, covered about 25 hectares. A Roman bather passed from a warm room to a hot room and a cold pool over "
    "floors heated by hypocausts, and the larger baths held exercise yards, libraries and food stalls. The baths kept "
    "hours, and the poet Martial teased a ball player who played on after the bell of the baths had rung - public time "
    "first kept by sundials and Water Clocks. The bath lived on in the hammams of Islamic cities and the public baths "
    "of Japan, and its clean water and drains prepared the way for Sanitation.",
    '"Imagine what a variety of noises reverberates about my ears! I have lodgings right over a bathing '
    'establishment." - Seneca',
    "Public Baths makes every city a little healthier and brings the Thermopolium, where townspeople buy hot food, and "
    "Aquae Sulis, the healing baths of Roman Britain; it leads to Sanitation.",
    'A bronze Roman strigil, the curved scraper bathers used, crossed with a small round oil flask on a chain, with '
    'wisps of steam behind. Bronze, terracotta and pale water blue.')
TECHS[MI] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:7;FLAVOR_GROWTH:2', 'iGlobalForeignTradeModifier:5',
    'Geoffrey Chaucer, The Canterbury Tales, General Prologue, lines 28-29 (about 1387-1400), text of the Riverside '
    'Chaucer, ed. L. D. Benson (1987)',
    "A merchant far from home needed a bed, a stable, a strongroom for his goods and a place to meet buyers, and "
    "medieval cities built houses that were all of these at once. In the Islamic world the funduq, a word taken from "
    "the Greek pandocheion, the house that welcomes all, stood on several storeys around a courtyard, with stores and "
    "workshops below and lodgings above. Italian cities took over the word as fondaco: in 1228 Venice gave the German "
    "merchants a house beside the Rialto, where they lived, stored their wares and traded under the eye of a Venetian "
    "official. The Hanseatic League kept settlements of its own, the kontors, in London, Bruges, Bergen and "
    "Novgorod. Such houses held the resident agents of distant firms, so that a trader could pay in one city with a "
    "letter drawn on a partner in another, and these networks of correspondents underlay Banking. Merchant Inns grew "
    "out of the Guilds, which organised merchants and craftsmen at home.",
    '"The chambres and the stables weren wyde, and wel we weren esed atte beste." - Geoffrey Chaucer',
    "Merchant Inns makes trade with foreign cities a little more profitable and opens the Funduq and the Fondaco dei "
    "Tedeschi, which draw foreign merchants; it leads to Banking.",
    'A heavy iron key on a ring hanging in front of a corded bale stamped with a merchant\'s mark. Iron grey, hessian '
    'brown and a touch of red sealing wax.')
TECHS[GT] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2', '',
    'James Boswell, The Life of Samuel Johnson (1791), entries for April 1776 (Project Gutenberg ebook 9180, Hill\'s '
    'edition, vol. 3)',
    "From the middle of the seventeenth century young men of the British and northern European elites ended their "
    "education with a long journey to the south that could last months or years. The English priest Richard Lassels "
    "used the phrase in The Voyage of Italy, published after his death in 1670. The usual route ran through Paris and "
    "over the Alps to Turin, Florence, Venice and Rome, and after the middle of the eighteenth century on to Naples, "
    "where digging had resumed at Herculaneum in 1738 and begun at Pompeii in 1748. A tutor, nicknamed the "
    "bear-leader, kept the young traveller in order, and a hired guide, the cicerone, showed him the ruins. Tourists "
    "sat for portraits, bought views of Venice and Rome, antique marbles and prints, and carried home a taste for the "
    "classical. Clubs of returned travellers paid for expeditions to record ancient sites, a curiosity that led to "
    "Archeology. The Grand Tour grew out of Free Artistry and its market for art; the railways of the 1840s ended it "
    "as a privilege of the few.",
    '"A man who has not been in Italy, is always conscious of an inferiority, from his not having seen what it is '
    'expected a man should see." - Samuel Johnson',
    "Grand Tour opens the Souvenir Workshop, which sells the sights of your cities to visitors, and the Society of "
    "Dilettanti, a club of travellers that fosters culture and artists; it leads to Archeology.",
    'A brown leather travelling trunk with brass corners and a rolled painting of the Colosseum strapped to its lid. '
    'Warm leather brown, brass and the ochre of Rome.')
TECHS[PT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_CULTURE:3;FLAVOR_GROWTH:2', '',
    'William Wordsworth, sonnet "On the Projected Kendal and Windermere Railway", dated Rydal Mount, 12 October 1844, '
    'printed in the Morning Post (Wikisource: Kendal and Windermere Railway, two letters re-printed from the Morning '
    'Post)',
    "On 5 July 1841 Thomas Cook, a campaigner for temperance, took 485 members of the Leicester temperance society by "
    "train to a meeting at Loughborough, at a shilling a head. He went on to sell whole journeys - tickets, meals and "
    "lodging bought in advance for one price. In 1851 he brought some 165,000 people to the Great Exhibition in "
    "London; in 1855 he led his first tour across the Channel, to the Paris Exhibition; and from the 1860s his parties "
    "travelled to Switzerland, Italy, Egypt and the Holy Land. His hotel coupons of 1868 and circular notes of 1874, "
    "an early traveller's cheque, let tourists pay their way abroad, and the guidebooks of John Murray and Karl "
    "Baedeker told them what to see. Cheap fares, a gift of Mass Transit, brought crowds where only the rich had gone, "
    "and William Wordsworth protested in verse against a railway to the Lake District. The package holiday became the "
    "pattern of twentieth-century Tourism.",
    '"Is then no nook of English ground secure from rash assault?" - William Wordsworth',
    "Package Tours brings the Railway Hotel and the Hill Station, the World's Columbian Exposition and the Lausanne "
    "Hotel School, which crowns the Inn; it leads to Tourism and Seaside Resorts.",
    'A pasteboard railway ticket with a clipped corner and a small steam locomotive printed on it. Cream card, black '
    'print and a red stripe.')
TECHS[SR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_GOLD:4;FLAVOR_CULTURE:3', '',
    'Jane Austen, Sanditon (unfinished, written 1817), chapter 2 (text: americanliterature.com, Sanditon chapter II; '
    'the manuscript reads "The Sea air and Sea Bathing" with ampersands and capitals)',
    "Until the eighteenth century the sea was a place of work and danger rather than of pleasure. Scarborough on the "
    "Yorkshire coast, a spa since a medicinal spring was found in its cliffs in the seventeenth century, was one of "
    "the first seaside resorts in the 1720s, and by 1735 bathers could be wheeled into the waves in bathing machines. "
    "In 1750 the physician Richard Russell published a Latin dissertation, translated in 1752, that prescribed bathing "
    "in sea water and drinking it; he moved his practice to Brighton, and the patronage of the Prince of Wales, later "
    "George IV, made the fishing village fashionable. Railway excursions and Package Tours brought the sea within reach "
    "of working people: a "
    "branch line reached Blackpool in the 1840s, the cotton towns of Lancashire closed their mills for a holiday week "
    "each year, and Blackpool built its first pier in 1863. Promenades, piers and boarding houses spread along the "
    "coasts of Europe and America. Swimming, surfing and sailing grew up on the resort beaches and led on to Extreme "
    "Sports.",
    '"Sea air and sea bathing together were nearly infallible, one or the other of them being a match for every '
    'disorder of the stomach, the lungs or the blood." - Jane Austen',
    "Seaside Resorts brings the Pleasure Pier, the Lido, where athletes train, and Blackpool Tower; it leads to "
    "Extreme Sports.",
    'A wooden bathing machine on four big wheels, painted in red and white stripes, standing at the edge of the surf. '
    'Red, white, sand and sea blue.')
TECHS[TP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:4', '',
    'Walt Disney, as quoted in the Wikipedia article "Theme park" (history section); widely printed in Disney '
    'company histories',
    "Pleasure gardens and fairs are old: Dyrehavsbakken near Copenhagen dates from 1583 and the Tivoli Gardens opened "
    "in 1843. The theme park adds a story. On Coney Island, Frederic Thompson and Elmer Dundy opened Luna Park on 16 "
    "May 1903, lit by more than 200,000 electric bulbs and built around their ride A Trip to the Moon. At Kaatsheuvel "
    "in the Netherlands the artist Anton Pieck designed a Fairy Tale Forest that opened in 1952 with about ten tales. "
    "Walt Disney's park at Anaheim in California, opened on 17 July 1955, was built around the characters of his "
    "studio's Animation and laid out as separate lands, each a world of its own; its Tomorrowland offered a rocket "
    "trip to the Moon in the year Disney's television films with Wernher von Braun brought Astronautics to a mass "
    "audience. In 1959 it opened the first permanent roller coaster on a tubular steel track. Walt Disney World in "
    "Florida, opened on 1 October 1971, made a whole region a destination for flights and hotels, and the shared "
    "worlds of story that theme parks built prepared the ground for the virtual worlds of Online Community.",
    '"Disneyland will never be completed. It will continue to grow as long as there is imagination left in the '
    'world." - Walt Disney',
    "Theme Parks brings the Steel Roller Coaster, a crowd-puller for cities that already have an amusement park, a "
    "water park or fairgrounds; it leads to Online Community.",
    'A tall fairy-tale castle turret with a blue cone roof and a golden pennant streaming from its tip. Pale stone, '
    'royal blue and gold.')
TECHS[WH] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:7;FLAVOR_SCIENCE:3', '',
    'Convention concerning the Protection of the World Cultural and Natural Heritage, adopted by the General '
    'Conference of UNESCO, Paris, 16 November 1972, preamble (wording confirmed through the Union of International '
    'Associations encyclopedia, "Conserving world heritage")',
    "In 1954 Egypt decided to build a high dam at Aswan, whose lake would drown the temples of ancient Nubia. At the "
    "request of Egypt and Sudan, UNESCO launched an international campaign in 1960 to save them. In the 1960s the "
    "two temples of Abu Simbel were cut into 1,036 blocks and rebuilt more than 60 metres higher on an artificial "
    "hill, and Philae and other temples were moved; some fifty countries gave money. The campaign showed that "
    "monuments could be the common charge of the world, and on 16 November 1972 the General Conference of UNESCO in "
    "Paris adopted the Convention concerning the Protection of the World Cultural and Natural Heritage. The first "
    "sites were inscribed in 1978, the Galapagos Islands among them; today there are more than twelve hundred, and a "
    "List of World Heritage in Danger warns of those under threat. Heritage travel grew with Airlines, and the wish "
    "to record what might be lost led on to the scans and archives of Digitization.",
    '"Deterioration or disappearance of any item of the cultural or natural heritage constitutes a harmful '
    'impoverishment of the heritage of all the nations of the world." - World Heritage Convention',
    "World Heritage brings the Conservation Laboratory, which keeps a city's treasures sound and raises its culture; "
    "it leads to Digitization.",
    'A colossal sandstone pharaoh\'s face being lifted on a steel cable from a crane hook. Warm sandstone, steel grey '
    'and a pale desert sky.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Public Baths (Ancient, cost column 31)
B(key='HZ_THERMOPOLIUM', kind='REG', name='Thermopolium', tech=PB, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(MARKETS))],
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(1)),
       ('BonusHappinessChanges', bonus_happy([('BONUS_BREAD', 1)]))],
  props=[], flav=[('GROWTH', 3), ('GOLD', 2)],
  summary='+1 food, +1 gold, +1 happy with Bread; needs a Market or Bazaar (or their successors)',
  pedia="The thermopolium, from a Greek word for a place where hot things are sold, was the snack bar of Roman "
        "towns. Its counter opened onto the street, and large earthenware jars, the dolia, were set into it to hold "
        "nuts, stews, soups and wine, while paintings on the wall showed the food on offer. Most townspeople lived "
        "in rented flats without kitchens of their own, so they ate at these counters, and the wealthy, who had "
        "cooks at home, looked down on them. Good examples survive at Pompeii, Herculaneum and Ostia. In 2020 "
        "archaeologists at Pompeii finished uncovering a counter with eight jars, painted with the animals it sold "
        "and with a dog on a leash, perhaps a reminder to customers to keep their own dogs tied up; the bones of a "
        "very small dog lay nearby.",
  strategy="Hot food on every street corner feeds the city and earns a little gold, and townspeople are happier "
           "while bread is plentiful. Several are needed for the Lausanne Hotel School.",
  icon='A Roman street counter of painted plaster with round clay jars sunk into its top and a ladle resting on it. '
       'Pompeian red, ochre and terracotta.',
  splash=None)

B(key='HZ_AQUAE_SULIS', kind='WW', name='Aquae Sulis', tech=PB, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2), gates=[pop_once(4), ('PrereqInCityBuildings', blist(['BUILDING_HYPOCAUSTS']))],
  eff=[('iHealth', 3), ('iAreaHealth', 1), ('CommerceChanges', commerce(0, 0, 2))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([(ATHLETE, 1)]))],
  gp=('UNIT_DOCTOR', 2), props=[('TOURISM', 4)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=True,
  summary='+3 health, +1 health in every city on the continent, +2 culture (doubles), 1 Athlete slot, Great '
          'Doctor points, +4 tourism; needs pop 4 and Hypocausts',
  pedia="At Bath in the west of England hot water rises from the ground at about 46 degrees Celsius, more than a "
        "million litres a day. The Romans, who called the place Aquae Sulis, built a temple there in about AD 60 to "
        "70 to the goddess Sulis, whom they identified with Minerva, and over the next three centuries a great "
        "bathing complex grew around the sacred spring, its great pool lined with lead from the Mendip hills. "
        "Visitors threw offerings into the spring, among them some 130 curse tablets found in 1979 and 1980, most "
        "of which ask the goddess to punish a thief. The baths fell into ruin after Roman rule ended, but the "
        "springs drew bathers again in Georgian times, when the Grand Pump Room was built between 1789 and 1799. "
        "The Roman Baths and the Pump Room now receive more than a million visitors a year.",
  strategy="Hot healing water makes this city and every city on its continent healthier, gives culture that grows "
           "with age, trains Great Doctors and gives an athlete a place to train. It needs Hypocausts.",
  icon='A green rectangular Roman pool steaming in the cold air, framed by a colonnade with stone statues on the '
       'terrace above. Green water, honey-coloured stone and white steam.',
  splash='The Great Bath at Aquae Sulis in the second century: a steaming green pool under a vaulted roof, Roman '
         'bathers in tunics on the steps, an attendant carrying towels, and through an arch the temple of Sulis '
         'Minerva with its gilded bronze head of the goddess. Pilgrims drop small lead tablets into the hot spring. '
         'Honey stone, jade water, lamp gold.')

# ------------------------------------------------------------------ Merchant Inns (Medieval, cost column 45)
B(key='HZ_FUNDUQ', kind='REG', name='Funduq', tech=MI, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_WAREHOUSE', 'BUILDING_MODERN_WAREHOUSE']))],
  eff=[('iForeignTradeRouteModifier', 10), ('CommerceChanges', commerce(1)),
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 1)]))],
  props=[('CRIME', -2), ('TOURISM', 1)], flav=[('GOLD', 5)],
  summary='+10 percent foreign trade route yield, +1 gold, 1 Merchant slot, -2 crime, +1 tourism; needs a Warehouse',
  pedia="Funduq is the Arabic name, taken from the Greek pandocheion, welcoming all, for an inn of merchants. Built "
        "on several storeys around a courtyard, it gave a trader a room to sleep in, a store for his bales, a stall "
        "for his animals and a place to meet buyers, and many housed workshops as well. In the cities a funduq often "
        "belonged to a charitable endowment, a waqf, whose rents paid for mosques and schools. The word travelled "
        "with the trade: Venice and Genoa said fondaco, Spain alhondiga and fonda. The Funduq al-Najjarin in Fes and "
        "the Corral del Carbon in Granada, a merchants' inn of the Nasrid fourteenth century, still stand, and in "
        "modern Arabic funduq is simply the word for a hotel.",
  strategy="Foreign merchants lodge here with their goods: trade routes to foreign cities earn more, the city gains a "
           "merchant and some gold, and the guarded storerooms keep crime down. It needs a Warehouse.",
  icon='The arched gateway of a two-storey courtyard inn with a bale of cloth and a camel saddle at its foot. Sand, '
       'cedar brown and indigo.',
  splash=None)

B(key='HZ_FONDACO_DEI_TEDESCHI', kind='WW', name='Fondaco dei Tedeschi', tech=MI, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('bWater', 1), ('iPrereqPopulation', 8),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_FUNDUQ']))],
  eff=[('iTradeRoutes', 2), ('iForeignTradeRouteModifier', 25), ('CommerceChanges', commerce(3, 0, 2))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True,
  summary='+2 trade routes, +25 percent foreign trade route yield, +3 gold, +2 culture, Great Merchant points, '
          '+3 tourism; coastal, needs pop 8 and a Funduq',
  pedia="In 1228 Venice gave the German merchants trading in the city a house of their own beside the Rialto, at the "
        "heart of its market. The Fondaco dei Tedeschi was hostel, warehouse and market in one. Its storerooms on the "
        "ground floor could be reached by boat, and its upper floors held living quarters and a common dining hall; "
        "on arrival the Germans handed over their weapons to a Venetian official, the fontegher, who gave them their "
        "rooms. After a fire in 1505 the Fondaco was rebuilt by 1508 on four floors around a great courtyard, with "
        "fifty-six rooms for more than a hundred merchants and their servants, and its outer walls were painted with "
        "frescoes by Giorgione and the young Titian, of which fragments survive. German merchants used the house "
        "until the arrival of Napoleon, in 1806.",
  strategy="Venice's great house of foreign merchants brings this coastal city more trade routes, makes its foreign "
           "trade far more profitable and trains Great Merchants. It needs a Funduq.",
  icon='A square four-storey Venetian palace on the Grand Canal with arched ground-floor water gates and faded '
       'red frescoes on its walls. Brick red, white stone and canal green.',
  splash='The courtyard of the Fondaco dei Tedeschi in 1510: four storeys of arcades round a busy yard, German '
         'merchants in fur-trimmed gowns checking bales and barrels, porters hauling goods up from a gondola at the '
         'water gate, and a Venetian official with a ledger. High on the canal front, fresh frescoes of nudes and '
         'figures glow red and gold. Venetian red, white stone and green water.')

# ------------------------------------------------------------------ Grand Tour (Renaissance, cost column 53)
B(key='HZ_SOUVENIR_WORKSHOP', kind='REG', name='Souvenir Workshop', tech=GT, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_HOSTEL', 'BUILDING_HOTEL', 'BUILDING_HZ_FUNDUQ']))],
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  props=[('TOURISM', 2)], flav=[('GOLD', 3), ('CULTURE', 3)],
  summary='+2 gold, +1 culture, 1 Artist slot, +2 tourism; needs a Hostel, a Hotel or a Funduq',
  pedia="Travellers on the Grand Tour wanted to carry Italy home, and a trade grew up to sell it to them. In Rome "
        "painters of views and of portraits worked for the visiting season, and those with less money bought the "
        "etchings of Giovanni Battista Piranesi. Workshops set tiny pieces of coloured glass into micromosaics of "
        "Roman ruins, small enough for the lid of a snuffbox or a brooch; the art came from the mosaic studio set "
        "up at the Vatican in 1576 to copy altarpieces in St Peter's, and it reached its height in the nineteenth "
        "century. Plaster casts of ancient gems and copies of famous statues filled the cabinets and halls of "
        "country houses across northern Europe, and the souvenir trade of Rome, Florence and Naples employed "
        "many craftsmen.",
  strategy="Selling the sights to visitors earns gold and culture, employs an artist and draws tourists. It needs a "
           "Hostel, a Hotel or a Funduq.",
  icon='A small round micromosaic of the Colosseum set in the gilt lid of a snuffbox. Gold, ochre and sky blue.',
  splash=None)

B(key='HZ_SOCIETY_OF_DILETTANTI', kind='NW', name='Society of Dilettanti', tech=GT, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SOUVENIR_WORKSHOP']))],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('CommerceModifiers', commerce(0, 0, 5))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 2), ('EDUCATION', 5)], flav=[('CULTURE', 6)], nuke=False,
  summary='+3 culture, +5 percent culture, Great Artist points, +2 tourism, +5 education; needs a Souvenir Workshop',
  pedia="About 1734 a group of young men back from the Grand Tour formed a dining club in London, the Society of "
        "Dilettanti. Horace Walpole sneered in 1743 that its nominal qualification was having been in Italy and the "
        "real one being drunk, but the club grew serious. By 1775 it had money enough to send students to Rome "
        "and Greece, and it paid for expeditions such as that of Richard Chandler, Nicholas Revett and William Pars, "
        "whose drawings, published as Ionian Antiquities, shaped British neoclassical architecture. The Society "
        "supported Italian opera, was a prime mover in founding the Royal Academy of Arts and had its members "
        "painted by Joshua Reynolds. It still meets, with sixty members elected by secret ballot, and gives money "
        "each year to the British Schools at Rome and Athens.",
  strategy="A club of returned travellers makes this city a patron of the arts: more culture, Great Artists, a few "
           "tourists and better schooling. It needs a Souvenir Workshop. A National Wonder.",
  icon='A silver goblet raised in a toast in front of a small Ionic column capital. Silver, crimson and marble '
       'white.',
  splash='A London tavern room in the 1770s: gentlemen in velvet coats and powdered wigs toast one another round a '
         'candlelit table laden with wine glasses, a cast of an antique head and an open folio of drawings of Greek '
         'temples; one member holds a cameo up to a magnifying glass while a painter sketches the company. Crimson, '
         'gold candlelight and dark oak.')

# ------------------------------------------------------------------ Package Tours (Industrial, cost column 70)
B(key='HZ_RAILWAY_HOTEL', kind='REG', name='Railway Hotel', tech=PT, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 1), gates=[('Bonus', 'BONUS_FURNITURE'),
                             ('PrereqInCityBuildings', blist(['BUILDING_RAILROAD_STATION']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(4)), ('iTradeRouteModifier', 10)],
  props=[('TOURISM', 2)], flav=[('GOLD', 5), ('GROWTH', 1)],
  summary='+4 gold, +1 happy, +10 percent trade route yield, +2 tourism; needs a Railroad Station and Furniture',
  pedia="Railway companies built hotels at their great stations so that travellers could step from the train to "
        "their rooms. Among the grandest was the Midland Grand Hotel in front of St Pancras station in London, "
        "designed by George Gilbert Scott after a competition held in 1865 and opened in 1873, with a grand "
        "staircase, gold leaf on its walls, a fireplace in every room, hydraulic lifts and revolving doors. None of "
        "its rooms had a bathroom, which was usual at the time, and in 1935 it closed because its old services had "
        "become too costly to run; it opened again as a hotel in 2011. Railway hotels rose beside stations across "
        "Europe, and in North America railway companies built hotels among the mountains to sell the journey "
        "itself.",
  strategy="A hotel at the station turns arriving travellers into paying guests: gold, a little happiness, richer "
           "trade routes and some tourism. It needs a Railroad Station and furniture.",
  icon='A Gothic red-brick hotel front with a clock tower beside a curved iron-and-glass train shed. Red brick, '
       'slate grey and gold windows.',
  splash=None)

B(key='HZ_HILL_STATION', kind='REG', name='Hill Station', tech=PT, adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 1), gates=[('PrereqOrTerrain', terrain_or(['TERRAIN_HILL']))],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('DISEASE', -5), ('TOURISM', 2)], flav=[('GROWTH', 4), ('CULTURE', 1)],
  summary='+2 health, +1 happy, +1 culture, -5 disease, +2 tourism; needs hills near the city',
  pedia="To escape the summer heat of the plains, which they believed bred disease, the British in India built "
        "sanatoria in the hills from the 1820s and then whole towns, most of them between one and two and a half "
        "thousand metres up. Simla, now Shimla, began with a wooden cottage in 1819 and its first permanent house in "
        "1822; from 1864 it was the summer capital of British India, and the government travelled there from "
        "Calcutta every year. Darjeeling, Ootacamund and Murree grew up in the same way, and other colonial powers built Dalat, "
        "Bogor and Baguio. Mountain railways carried visitors up: the Darjeeling Himalayan Railway was completed in "
        "1881 and the Kalka-Shimla line in 1903, and both are now World Heritage sites. Many hill stations live on "
        "as holiday towns.",
  strategy="Cool air in the hills keeps the city healthier and less troubled by disease, and holidaymakers bring a "
           "little culture and tourism. It needs hills near the city.",
  icon='A white bungalow with a red tin roof and a deep veranda on a pine-covered ridge above the clouds. White, '
       'red and deep green.',
  splash=None)

B(key='HZ_WORLDS_COLUMBIAN_EXPOSITION', kind='WW', name="World's Columbian Exposition", tech=PT,
  adv='ADVISOR_SCIENCE', sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist(['BUILDING_RAILROAD_STATION']))],
  eff=[('CommerceChanges', commerce(0, 6, 8))] + culture_doubling(1) + [('iGreatPeopleRateModifier', 25)],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('TOURISM', 8)], flav=[('SCIENCE', 4), ('CULTURE', 5)], nuke=True,
  summary='+6 research, +8 culture (doubles), +25 percent great people rate, Great Engineer points, +8 tourism; '
          'needs pop 12 and a Railroad Station',
  pedia="To mark four hundred years since Columbus reached the Americas, Chicago held a world's fair from 1 May to "
        "30 October 1893 in Jackson Park on the shore of Lake Michigan. Daniel Burnham directed the works and "
        "Frederick Law Olmsted laid out the grounds, and its white neoclassical halls gave it the name of the White "
        "City. Westinghouse lit it with alternating current, using Nikola Tesla's polyphase system, a public victory "
        "in the war of the currents. On the Midway turned the first Ferris wheel, built by George Ferris, 264 feet "
        "high, with 36 cars of forty seats each. More than 27 million visits were counted. The buildings were "
        "temporary, and a fire in 1894 destroyed most of them; the Palace of Fine Arts was rebuilt in stone and "
        "reopened in 1933 as the Museum of Science and Industry.",
  strategy="The great fair of the electric age fills this city with research and lasting culture, speeds the birth "
           "of great people, trains Great Engineers and draws huge crowds. It needs a Railroad Station.",
  icon='A giant Ferris wheel with boxy cars in front of a white domed exhibition hall. White, steel grey and '
       'electric gold.',
  splash='Chicago, summer 1893, at dusk: the white domes and colonnades of the Court of Honor reflected in a long '
         'basin, thousands of electric bulbs outlining every cornice, and beyond them the huge Ferris wheel turning '
         'against a violet sky. Crowds in straw boaters and long skirts stroll the promenade and a gondola glides '
         'on the water. White, electric gold and violet.')

B(key=CAPSTONE, kind='NW', name='Lausanne Hotel School', tech=PT, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_THERMOPOLIUM', 3), ('BUILDING_HZ_FUNDUQ', 2),
                                           ('BUILDING_HZ_RAILWAY_HOTEL', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_THERMOPOLIUM', (1,)), ('BUILDING_HZ_FUNDUQ', (1,)),
                                               ('BUILDING_HZ_RAILWAY_HOTEL', (1, 0, 1))]))],
  gp=('UNIT_MERCHANT', 1), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('GOLD', 6), ('CULTURE', 2)],
  nuke=False, capstone=True,
  summary='capstone: every Thermopolium +1 gold, every Funduq +1 gold, every Railway Hotel +1 gold +1 culture; '
          '+3 culture, +10 education, +3 tourism, Great Merchant points, Tradition of the Inn for units trained here; '
          'needs 3 Thermopolia, 2 Funduqs and 2 Railway Hotels',
  pedia="In the 1890s the hotels of Switzerland were filling with tourists faster than trained staff could be found. "
        "The hotelier Jacques Tschumi pressed for a school that would train professionals for the trade, and on 15 "
        "October 1893 the first lessons were given to twenty-seven students in a room of the Hotel d'Angleterre on "
        "the shore of Lake Geneva at Lausanne. The school, named the Ecole Hoteliere de Lausanne, is held to be the oldest hotel school "
        "in the world. Its graduates went out to run hotels and restaurants across Europe and beyond, and the idea "
        "that hospitality is a profession to be learned, like medicine or engineering, spread with them. The school "
        "still teaches, now at the level of a university, students from many countries.",
  strategy="The school that crowns the Inn: every Thermopolium, Funduq and Railway Hotel you own earns more, the city "
           "gains culture, education and Great Merchants, and units trained here carry the Tradition of the Inn. It "
           "needs several of all three. A National Wonder.",
  icon='A white chef\'s toque and a brass reception bell on a polished counter, under a small Swiss shield. White, '
       'brass and red.',
  splash='Lausanne, autumn 1893: in a high-ceilinged room of a lakeside hotel, young students in white jackets lay '
         'a long table with silver and crystal while a master hotelier in a frock coat watches, a chef demonstrates '
         'at a side table, and through tall windows Lake Geneva and the Alps shine in evening light. White linen, '
         'brass and the blue of the lake.')

# ------------------------------------------------------------------ Seaside Resorts (Industrial, cost column 70)
B(key='HZ_PLEASURE_PIER', kind='REG', name='Pleasure Pier', tech=SR, adv='ADVISOR_CULTURE',
  sizes=(2, 1, 1, 1), gates=[('bWater', 1)],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(3))],
  props=[('TOURISM', 2)], flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+2 happy, +3 gold, +2 tourism; coastal',
  pedia="The first seaside piers were landing stages for steamers, like the one opened at Ryde on the Isle of Wight "
        "in 1814, but visitors soon paid to stroll out over the waves, and the pier became an attraction in itself. "
        "Twenty-two were built in Britain in the 1860s alone, and by 1914 more than a hundred stood around its "
        "coasts, carrying kiosks, theatres and later amusement arcades on their decks. The pier at Southend, rebuilt "
        "in iron by 1889, reaches more than two kilometres into the Thames estuary and is the longest pleasure pier "
        "in the world. Storms, fires and stray ships have destroyed many, but fifty-five survive in England and "
        "Wales, and pleasure piers stand on the coasts of America as well.",
  strategy="A promenade over the sea makes this coastal city happier and earns gold from strollers and tourists. "
           "Blackpool Tower needs one.",
  icon='A long white iron pier on slender legs running out to sea, a domed pavilion at its end. White, sea blue and '
       'gold.',
  splash=None)

B(key='HZ_LIDO', kind='REG', name='Lido', tech=SR, adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 1), gates=[('bWater', 1), ('bRiver', 1)],
  eff=[('iHealth', 1), ('iHappiness', 1), ('SpecialistCounts', specialists([(ATHLETE, 2)]))],
  props=[('TOURISM', 1)], flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+1 health, +1 happy, 2 Athlete slots, +1 tourism; on a coast or a river',
  pedia="Lido is the Italian word for a beach, and the long sand bar of the Lido at Venice became a famous bathing "
        "resort. In Britain the word came to mean an open-air public swimming pool with terraces around it, after "
        "the bathing place on the Serpentine in London's Hyde Park was rebuilt in 1930 under George Lansbury, the "
        "First Commissioner of Works, who let men and women swim together; the newspapers called it Lansbury's Lido. "
        "Many more open-air pools were built by towns in the 1930s as places where working people could swim, "
        "sunbathe and watch swimming galas and diving displays. Some closed in later decades, but others have been "
        "restored and fill up again on summer days.",
  strategy="An open-air pool makes the city healthier and happier and gives athletes a place to train. It needs a "
           "coast or a river.",
  icon='A blue open-air swimming pool with a white stepped diving tower at one end. Pool blue, white and sun yellow.',
  splash=None)

B(key='HZ_BLACKPOOL_TOWER', kind='WW', name='Blackpool Tower', tech=SR, adv='ADVISOR_CULTURE',
  sizes=(3, 0, 1, 2), gates=[('bWater', 1), pop_once(10),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_PLEASURE_PIER']))],
  eff=[('iHappiness', 4), ('iAreaHappiness', 1), ('CommerceChanges', commerce(6, 0, 4)),
       ('SpecialistCounts', specialists([(ATHLETE, 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 8)], flav=[('GROWTH', 4), ('GOLD', 4), ('CULTURE', 3)], nuke=True,
  summary='+4 happy, +1 happy in every city on the continent, +6 gold, +4 culture, 1 Athlete slot, Great Artist '
          'points, +8 tourism; coastal, needs pop 10 and a Pleasure Pier',
  pedia="Blackpool on the Lancashire coast grew rich on the holidays of the mill towns, and its businessmen wanted a "
        "landmark to rival the new Eiffel Tower in Paris; at first they planned a copy of it. Designed by the "
        "Lancashire architects James Maxwell and Charles Tuke, with Heenan and Froude as engineers, Blackpool Tower "
        "opened on 14 May 1894 and rises 158 metres. Between its four legs is a circus that opened the same day; its "
        "present interior was finished in 1900 by the theatre architect Frank Matcham, who also designed the Tower "
        "Ballroom, opened in 1899. Generations of factory workers spent their holiday week dancing in the ballroom "
        "and riding up the tower, and it became the emblem of the working-class seaside holiday. It is a listed "
        "building of the highest grade.",
  strategy="The emblem of the seaside holiday makes this city and its whole continent happier, earns gold and "
           "culture, trains Great Artists, gives an athlete a place and draws crowds. It needs a Pleasure Pier.",
  icon='A tall red-brown iron lattice tower rising from a brick building on a seafront promenade. Rust red, cream '
       'and sea blue.',
  splash='Blackpool seafront on a bank-holiday afternoon in the 1900s: the red iron lattice of the tower soaring '
         'over the promenade, trams and horse carriages below, a pier reaching out to sea and thousands of mill '
         'workers in their best clothes on the sands. Inside a cutaway, couples waltz in a gilded ballroom. Rust '
         'red, cream, sea blue and gold.')

# ------------------------------------------------------------------ Theme Parks (Atomic, cost column 85)
B(key='HZ_STEEL_ROLLER_COASTER', kind='REG', name='Steel Roller Coaster', tech=TP, adv='ADVISOR_CULTURE',
  sizes=(2, 1, 1, 2), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(FUNPARKS))],
  eff=[('iHappiness', 4), ('CommerceChanges', commerce(3, 0, 2))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('GOLD', 3)],
  summary='+4 happy, +3 gold, +2 culture, +2 tourism; needs power and an Amusement Park, Water Park or Fairgrounds',
  pedia="The roller coaster grew from the gravity rides of the nineteenth century, and for decades its track was "
        "built of wood. On 14 June 1959 Disneyland opened the Matterhorn Bobsleds, cars racing on tubular steel "
        "rails through and around a model of the Alpine peak; it was the first known roller coaster with a "
        "permanent track of steel tubes, built by the Arrow Development company. Steel tubes could be bent into "
        "curves, loops and corkscrews that a wooden frame could not carry, and they ran more smoothly and needed "
        "less upkeep. Within a few decades steel coasters with loops and inversions had become the centrepiece of "
        "theme parks around the world, each competing to be the tallest, fastest or longest.",
  strategy="A thrill ride makes the city much happier and earns gold and culture while it has power. It needs an "
           "Amusement Park, a Water Park or Fairgrounds.",
  icon='A red tubular steel roller coaster track twisting through a vertical loop with a small car at the top. '
       'Red, white and sky blue.',
  splash=None)

# ------------------------------------------------------------------ World Heritage (Atomic, cost column 85)
B(key='HZ_CONSERVATION_LABORATORY', kind='REG', name='Conservation Laboratory', tech=WH, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[('PrereqInCityBuildings', blist(['BUILDING_MUSEUM']))],
  eff=[('CommerceChanges', commerce(0, 2, 4)), ('CommerceModifiers', commerce(0, 0, 2)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('TOURISM', 1)], flav=[('CULTURE', 4), ('SCIENCE', 2)],
  summary='+2 research, +4 culture, +2 percent culture, 1 Scientist slot, +1 tourism; needs a Museum',
  pedia="Museums learned slowly that their treasures were decaying: bronzes broke out in powdery spots, stone flaked "
        "and salts crept out of pottery. On 1 April 1888 the Royal Museums in Berlin appointed the chemist Friedrich "
        "Rathgen to a laboratory of their own, the first scientist to work in a museum laboratory; he held the post "
        "for some forty years, and his handbook on the conservation of antiquities appeared in 1898. The British "
        "Museum followed with a laboratory in 1919. Conservation laboratories use chemistry, microscopes and X-rays "
        "to learn what an object is made of and why it is decaying, and they clean and strengthen it, as far as "
        "possible by methods that can be undone later. The laboratory Rathgen began still works, as part of the "
        "National Museums in Berlin.",
  strategy="Scientific conservation keeps a city's treasures sound: more culture, a scientist's post, some research "
           "and a few more visitors. It needs a Museum.",
  icon='A conservator\'s binocular microscope bent over a small cracked Greek vase on a white bench. White, steel '
       'and terracotta.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (judged by hand: rehome_check.py
# does not know round-8 technologies yet; columns from content\r7\cost_columns.tsv and the plan's cost_col)
REHOME = [
    ('BUILDING_BATH_HOUSE', 'building', 'TECH_CANAL_SYSTEMS', PB,
     'The Bath House IS the public bath of the technology. By hand (tool lacks round-8 techs): EARLIER, cost column '
     '37 -> 28; its Aqueduct (also Canal Systems) and Hypocausts (Central Heating, 30) keep it at column 37 in '
     'practice; the Bathing Ritual still obsoletes into it; the only building that needs it, the Baths of Caracalla '
     '(HC, Sanitation, column 39), still comes later; not in the Python. VERDICT (by hand): SAFE-EARLIER'),
    # BUILDING_HAMMAM dropped by the reviewer (2026-11-15): the Islamic bath (from the 7th century) is the heir of
    # the thermae, not the subject of an Ancient technology, and the move would put it further before its history.
    ('BUILDING_TRAVEL_AGENCY', 'building', 'TECH_TOURISM', PT,
     'The Travel Agency is the subject of Package Tours (Cook opened his Fleet Street office in 1865). By hand: '
     'EARLIER, column 79 -> 70; its Modern Offices (Civil Engineering, 68) is still earlier; its ObsoleteTech Space '
     'Tourism stays later; nothing requires it; not in the Python. VERDICT (by hand): SAFE-EARLIER'),
    ('BUILDING_DISNEYLAND', 'building', 'TECH_ANIMATION', TP,
     'Disneyland (1955) IS the theme park of the technology. By hand: LATER, column 70 -> 83 (its AND tech Civil '
     'Engineering, 68, stays); no building, unit or tech requires it; one live event trigger (National Sports League '
     'champion) lists it and simply waits longer; its free Effect - Disneyland comes with it; not in the Python. '
     'VERDICT (by hand): SAFE-LATER (nothing stranded)'),
    ('BUILDING_UNESCO_HERITAGE_SITE', 'building', 'TECH_GLOBALIZATION', WH,
     'The UNESCO Heritage Site is the subject of World Heritage. By hand: LATER, column 77 -> 85; no building, unit '
     'or tech requires it (the Travel Agency only speeds it); its ObsoleteTech Cultural Evolution stays later; not in '
     'the Python. VERDICT (by hand): SAFE-LATER (nothing stranded)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_MERCHANT', 'Thomas Cook', 'English travel organiser, 1808-1892; the Leicester-Loughborough excursion of 5 July 1841, circular notes 1874'),
    ('UNIT_MERCHANT', 'Karl Baedeker', 'German publisher of travel guidebooks, Koblenz, 1801-1859'),
    ('UNIT_MERCHANT', 'Cesar Ritz', 'Swiss hotelier, 1850-1918; managed the Savoy in London, opened the Ritz in Paris (1898)'),
    ('UNIT_ARTIST', 'Auguste Escoffier', 'French chef, 1846-1935; kitchens of the Savoy and the Ritz, Le Guide culinaire (1903)'),
    ('UNIT_DOCTOR', 'Richard Russell', 'English physician, 1687-1759; De Tabe Glandulari (1750) on sea water, made Brighton a resort'),
    ('UNIT_GREAT_ENGINEER', 'Eugenius Birch', 'English engineer, 1818-1884; designer of seaside pleasure piers, among them Brighton West Pier (1866)'),
    ('UNIT_GREAT_ENGINEER', 'George Ferris', 'American engineer, 1859-1896; the first Ferris wheel, Chicago 1893'),
    ('UNIT_GREAT_ENGINEER', 'Daniel Burnham', 'American architect, 1846-1912; director of works of the World\'s Columbian Exposition (1893)'),
    ('UNIT_ARTIST', 'Anton Pieck', 'Dutch artist, 1895-1987; designed the Fairy Tale Forest of Efteling (1952)'),
    ('UNIT_SCIENTIST', 'Friedrich Rathgen', 'German chemist, 1862-1942; head of the Berlin museums\' laboratory from 1 April 1888'),
]

HINTS = [
    "The Lausanne Hotel School needs Thermopolia, Funduqs and Railway Hotels across your empire, and then makes "
    "every one of them earn more - eating houses built in the Ancient era pay again in the Industrial age.",
    "Most buildings of the Inn feed the Tourism property, which brings gold, culture and happiness as it rises but "
    "also crime, disease and pollution - Hill Stations and Lidos help keep a busy resort healthy.",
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
    # ROUND8_GUIDE 4.3: the tradition block sits immediately before <MapCategoryTypes>
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', TRADITION)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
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
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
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
        L.append(('iConquestProb', 75))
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
    return sorted(PLAN_CI, key=lambda x: float(PLAN_CI[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CI[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CI if t not in TECHS] + [t for t in TECHS if t not in PLAN_CI]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CI (round 8 "Crescendo", thread "the Inn"): hospitality and travel for '
           'pleasure - %d ordinary buildings, %d World Wonders, %d National Wonders -->' % (n['REG'], n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CI, 'Modules', 'Horizons', 'Horizons_CI_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CI, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CI_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CI, 'techs_CI.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CI[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CI, 'art_CI.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CI, 'rehome_CI.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CI, 'gp_names_CI.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CI, 'hints_CI.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-33s %-27s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
