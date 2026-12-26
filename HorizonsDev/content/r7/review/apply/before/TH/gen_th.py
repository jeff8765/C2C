# -*- coding: utf-8 -*-
# Generator for Horizons batch TH (round 7 "Tapestry", thread "the Hearth": food and drink).
# ONE table set (TECHS, B, T, A, GP, HINTS, REHOME) -> building XML, game text XML (technologies included),
# techs_TH.tsv, art_TH.tsv, gp_names_TH.tsv, hints_TH.json, rehome_TH.tsv.   Edit here, then:  python gen_th.py
# 9 ordinary buildings, 4 World Wonders, 1 National Wonder (the capstone, Les Halles).
import os, re, json, csv

HERE = os.path.dirname(os.path.abspath(__file__))
TH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TH))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'WW': 6, 'NW': 2, 'REG': 1}


def read_plan():
    plan = {}
    with open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            plan[row['type']] = row
    return plan


PLAN = read_plan()


def col(tech):
    """cost column: the plan's cost_col for a round-7 technology, the live grid column otherwise"""
    if tech in PLAN:
        return int(PLAN[tech]['cost_col'])
    return R['techs'][tech]['x']


def cost(tech, cls):
    return COST_BASE[col(tech)] * MULT[cls]


# ------------------------------------------------------------------ block helpers (value shapes copied from live entries)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def percents(g=0, r=0, c=0, e=0):            # hundredths of a point (100 = +1), same order
    return ('list', 'iCommercePercent', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def amounts(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def pop_gate(n):
    # one-time "city needs at least n citizens to BUILD it" (CvCity::canConstruct); never iPrereqPopulation
    return ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonus_commerce(pairs):
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', c)]) for b, c in pairs])


def bonus_yield(pairs):
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', y)]) for b, y in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', c)]) for b, c in pairs])


def spec_slots(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def static_props(pairs):
    return ('raw', [('Property', [('PropertyType', p), ('iPropertyValue', v)]) for p, v in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', f), ('iFlavor', n)]) for f, n in pairs])


CULTURE_DOUBLES = commerce(0, 0, 1000)       # culture doubles after 1000 game years, as on the live culture wonders
FOOD_DISTRICT = [('ObsoleteTech', 'TECH_MIND_UPLOADING'),
                 ('ReplacementBuildings', blist(['BUILDING_FOOD_MANUFACTURING_DISTRICT'])),
                 ('ObsoletesToBuilding', 'BUILDING_FOOD_MANUFACTURING_DISTRICT')]
MARKETS = ('PrereqOrBuildings', blist(['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']))

# ------------------------------------------------------------------ the technologies of the thread
# type, advisor, flavours, effect (empty or ONE whitelisted tag:value), quote_source, quote
TECHS = [
    dict(type='TECH_HZ_DAIRYING', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:5;FLAVOR_GOLD:2', eff='',
         qsrc='Exodus 3:8, King James Version of the Bible (1611)',
         quote='"Unto a good land and a large, unto a land flowing with milk and honey." - Exodus 3:8, King James Version'),
    dict(type='TECH_HZ_OIL_PRESSING', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:4;FLAVOR_GOLD:3', eff='',
         qsrc='Pliny the Elder, Natural History 14.150 (AD 77), tr. H. Rackham (Loeb, 1952)',
         quote='"There are two liquids that are specially agreeable to the human body, wine inside and oil outside." '
               '- Pliny the Elder, Natural History'),
    dict(type='TECH_HZ_DISTILLATION', adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:4;FLAVOR_GOLD:3;FLAVOR_GROWTH:1', eff='',
         qsrc='Exchequer Rolls of Scotland vol. 10 (ed. G. Burnett, 1887) p. 487, account of 1494-95; Latin "per preceptum '
              'compotorum rotulatoris ... de mandato domini regis ad faciendum aquavite ... viij bolle brasii", own translation',
         quote='"To Friar John Cor, by order of the comptroller, at the command of the lord king, to make aqua vitae, '
               'eight bolls of malt." - Exchequer Rolls of Scotland, 1494-95'),
    dict(type='TECH_HZ_SUGAR_REFINING', adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:5;FLAVOR_GROWTH:2', eff='iHappiness:1',
         qsrc='Voltaire, Candide (1759), chapter 19 ("C\'est a ce prix que vous mangez du sucre en Europe"), Modern Library '
              'translation (Standard Ebooks)',
         quote='"This is the price at which you eat sugar in Europe." - Voltaire, Candide'),
    dict(type='TECH_HZ_COFFEEHOUSES', adv='ADVISOR_ECONOMY', flav='FLAVOR_GOLD:4;FLAVOR_SCIENCE:4;FLAVOR_CULTURE:2', eff='',
         qsrc='anonymous broadside "News from the Coffe-House" (London: E. Crowch for Thomas Vere, 1667; EBBA 36533); verse '
              'as printed in the 1672 reprint quoted by Wikipedia, English coffeehouses',
         quote='"So great a Universitie, I think there ne\'re was any, in which you may a Schoolar be for spending of a '
               'Penny." - News from the Coffe-House, London broadside'),
    dict(type='TECH_HZ_COLD_CHAIN', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_GOLD:3', eff='iHealth:1',
         qsrc='John Aubrey, Brief Lives (written 1669-96), life of Francis Bacon; text checked in the Clark edition, '
              'Project Gutenberg ebook 47787, vol. 1',
         quote='"Snow lay on the ground, and it came into my lord\'s thoughts, why flesh might not be preserved in snow, '
               'as in salt." - John Aubrey, Brief Lives, on Francis Bacon'),
    dict(type='TECH_HZ_CELLULAR_AGRICULTURE', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3', eff='',
         qsrc='Winston Churchill, "Fifty Years Hence", Strand Magazine, December 1931 (Popular Mechanics, March 1932; '
              'Thoughts and Adventures, 1932); Quote Investigator 2017',
         quote='"We shall escape the absurdity of growing a whole chicken in order to eat the breast or wing, by growing '
               'these parts separately under a suitable medium." - Winston Churchill, Fifty Years Hence'),
]

# technology texts: (pedia, strategy)
TT = {}
TT['TECH_HZ_DAIRYING'] = (
    "Dairying is the keeping of animals for their milk and the craft of turning that milk into foods that keep. People "
    "hunted and herded cattle, sheep and goats for their meat long before they milked them, but traces of milk fat in "
    "Neolithic cooking pots show that farmers in north-western Anatolia were using milk soon after the first herds were "
    "tamed. Few adults of that age could digest fresh milk, so it had to be changed: soured, skimmed and churned into "
    "butter, or curdled and drained into cheese. Pottery sieves from Kuyavia in Poland, more than seven thousand years "
    "old, still hold the residues of cheesemaking, and a Sumerian tablet of about 2500 BC describes butter making from "
    "the milking of the cows onwards. The archaeologist Andrew Sherratt called this turn from meat to renewable "
    "products such as milk, wool and traction the secondary products revolution. Dairy foods let herders live on "
    "steppes and in mountains too poor for crops. Dairying grew out of the naming of plants and animals and the "
    "potter's craft, and it enriched the kitchens of cuisine.",
    "Opens the Creamery, which turns the milk of your herds into food and health for growing towns. Dairying is "
    "also a step towards Cuisine.")
TT['TECH_HZ_OIL_PRESSING'] = (
    "Olives and oily seeds hold a liquid that people learned to squeeze out long before they learned to write. "
    "Villagers in Galilee were turning olives into oil by about 6000 BC, and sesame, probably first domesticated in the "
    "north-west of the Indian subcontinent, was the main oil crop of the Indus cities and was probably shipped to "
    "Mesopotamia around 2500 BC. The method changed little for thousands of years: crush the fruit or seed, pack the "
    "paste in woven mats, and press it under weights or a lever, and in Roman imperial times under a screw. The oil "
    "that ran out was food, medicine and light at once. It fried and dressed food, carried the scents of perfumes, was "
    "rubbed into the skin of athletes in the Greek gymnasium, and burned in clay lamps through the night. Iron Age "
    "towns such as Ekron, Timnah and Gezer lived by its trade, and imperial Rome imported it by the shipload. Oil "
    "pressing follows the planting of orchards, and from it come the oil lamp and soap.",
    "Opens the Oil Mill for health and a little trade, and Monte Testaccio, a wonder of the oil trade. Oil Lamps and "
    "Soap Making both need it.")
TT['TECH_HZ_DISTILLATION'] = (
    "Distillation separates the parts of a liquid by boiling it and catching the vapour as it cools. Akkadian tablets "
    "of about 1200 BC describe perfume makers who seem to have known a simple form of it, and alchemists in Roman "
    "Alexandria in the first centuries AD worked with stills whose cooling heads, through Arabic, gave us the word "
    "alembic. In the ninth century al-Razi experimented with distillation, and al-Kindi and later al-Farabi wrote of "
    "distilling wine. Twelfth-century Latin recipes taught how to make aqua ardens, burning water, from wine, and the "
    "Florentine physician Taddeo Alderotti, who died in 1296, used a water-cooled still to make a spirit of about ninety "
    "parts in a hundred. Physicians prescribed it as aqua vitae, the water of life, and within two centuries a Scottish "
    "friar was being given malt to make it at the king's command. In 1500 Hieronymus Brunschwig of Strasbourg published "
    "the first book wholly about distillation. Distillation came out of the alchemist's laboratory and fed straight "
    "into the workshops of invention.",
    "Opens the Stillroom, where essences and cordials keep a city healthy and content. Invention cannot be "
    "researched without it.")
TT['TECH_HZ_SUGAR_REFINING'] = (
    "Sugarcane was first domesticated in New Guinea, but it was in India, around AD 350, that people learned to boil "
    "its juice down until it formed crystals; their Sanskrit name, khanda, is the source of the word candy. The craft "
    "travelled west: by the sixth century sugar was made in Persia, and the Arab expansion carried cane and the boiling "
    "house to Syria, Egypt, Cyprus and Sicily. Refiners boiled the raw sugar again, skimmed it and poured it into "
    "inverted cones of earthenware, from which the dark syrup drained away and left a white sugarloaf. In the twelfth "
    "century Venice set up sugar estates near Tyre for export to Europe, and in the fifteenth it was Europe's chief "
    "refining centre. Then Henry the Navigator had cane planted on Madeira in 1425, and the island pattern of cane "
    "fields, mills and forced labour moved on to Brazil and the Caribbean, where enslaved Africans became the main "
    "workforce of the plantations. Sugar refining drew on schooling and better farm tools, and it led directly to "
    "the colonial economy.",
    "Opens the Sugar Refinery, the Rum Distillery, the Kolossi Sugar Works and Les Halles, the national market that "
    "crowns this thread. Sweetness makes every city a little happier, and Colonialism needs this technology.")
TT['TECH_HZ_COFFEEHOUSES'] = (
    "Coffee was first drunk in fifteenth-century Yemen, where Sufis used it to stay awake through their night prayers. "
    "Houses that served it spread to Mecca, Cairo and Damascus; the imams of Mecca banned them more than once and "
    "failed, and in 1555, according to the historian Ibrahim Pecevi, Hakam of Aleppo and Shams of Damascus opened the "
    "first coffeehouses of Istanbul. From the Ottoman lands the custom reached Italy, then Oxford in 1650 or 1651 and "
    "London in 1652, where Pasqua Rosee, a native of Smyrna in the service of a Levant Company merchant, opened the "
    "first. England was said to have more than three thousand by 1675. For a penny anyone could sit, drink and listen, "
    "and the coffeehouse became an exchange of news and opinion. Underwriters met at Edward Lloyd's, which grew into "
    "Lloyd's of London, and in 1773 the stockbrokers of New Jonathan's renamed their coffeehouse the Stock Exchange. "
    "Coffeehouses grew out of colonial trade, and they were a seedbed of the modern corporation and of the "
    "Enlightenment.",
    "Opens the Chocolate House and Cafe Procope, where talk turns into research and culture. Both Corporation "
    "and Enlightenment need it.")
TT['TECH_HZ_COLD_CHAIN'] = (
    "A cold chain is an unbroken line of refrigeration from the farm, the fishing boat or the factory to the shop "
    "and the kitchen. Its links were forged over a century. In 1861 Thomas Mort opened a freezing works in Sydney; in "
    "1882 the sailing ship Dunedin carried frozen New Zealand mutton to London, and in the same year the first "
    "effective cold store in Britain opened at St Katharine Docks. Clarence Birdseye learned in Labrador that fish "
    "frozen fast in bitter cold tasted fresh when thawed, and in 1930 his quick-frozen foods went on trial sale in "
    "shops around Springfield, Massachusetts. The last link was the road: around 1940 Frederick McKinley Jones designed "
    "a portable refrigeration unit for trucks, and his units kept blood, medicine and food cold for army hospitals in "
    "the Second World War. After the war the refrigerated truck, the home refrigerator and the supermarket together "
    "changed what the world eats and where it comes from. The cold chain belongs to the new way of life of the atomic "
    "age, and franchised food could not exist without it.",
    "Opens the Cold Store, the Frozen Food Plant and the Rungis Market, and food kept safe makes every city a little "
    "healthier. Franchises need it.")
TT['TECH_HZ_CELLULAR_AGRICULTURE'] = (
    "Cellular agriculture makes animal products from cells instead of animals. One branch is as old as genetic "
    "engineering: microbes given the right gene brew a single protein. Chymosin, the enzyme of rennet that curdles "
    "milk, became in 1990 the first product of a genetically engineered microbe to be recognised as safe for food in "
    "the United States, and it now has more than ninety percent of the world's rennet market; in 2020 whey protein "
    "made by a fungus followed. The other branch grows animal tissue itself. The Dutch researcher Willem van Eelen "
    "pursued the idea from the 1950s, NASA paid for experiments with fish muscle in 2002, and on 5 August 2013 a "
    "hamburger grown at Maastricht University from more than 20,000 thin strands of muscle was cooked and eaten on "
    "live television in London; it had cost over 325,000 dollars. In December 2020 Singapore became the first country "
    "to approve cultured chicken for sale. Both branches feed on sugars in steel tanks, like a brewery. Cellular "
    "agriculture draws on the genomic encyclopedia of life, and it points towards consumables designed to order.",
    "Opens the Precision Fermentation Plant, which makes milk without cows and food without pastures. Augmented "
    "Consumables need it.")

# ------------------------------------------------------------------ the buildings
# key: Type without BUILDING_ ; cls WW / NW / REG ; sizes: iCostSize/Count/Materials/Complexity ratings (house style)
# gates: list of (tag, value) placed before iCost ; eff: list of (tag, value) ; gp: (unit, points)
B = [
    # ---- ordinary buildings, one or two per technology
    dict(key='HZ_CREAMERY', cls='REG', name='Creamery', tech='TECH_HZ_DAIRYING', adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
         asset=2, gates=[('Bonus', 'BONUS_MILK'), ('PrereqBonuses', bonuses(['BONUS_POTTERY']))] + FOOD_DISTRICT,
         eff=[('iHealth', 1), ('YieldChanges', yields(2)), ('CommerceChanges', commerce(1))],
         gp=None, flav=[('FLAVOR_GROWTH', 4), ('FLAVOR_GOLD', 1)]),
    dict(key='HZ_OIL_MILL', cls='REG', name='Oil Mill', tech='TECH_HZ_OIL_PRESSING', adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
         asset=2, gates=[('PrereqBonuses', bonuses(['BONUS_NUTS', 'BONUS_ALMONDS', 'BONUS_COCONUT', 'BONUS_FLAX']))]
         + FOOD_DISTRICT,
         eff=[('iHealth', 1), ('YieldChanges', yields(1)), ('CommerceChanges', commerce(1)),
              ('Properties', static_props([('PROPERTY_FLAMMABILITY', 3)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 3), ('FLAVOR_GOLD', 2)]),
    dict(key='HZ_STILLROOM', cls='REG', name='Stillroom', tech='TECH_HZ_DISTILLATION', adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
         asset=2, gates=[('Bonus', 'BONUS_GLASSWARE'),
                         ('PrereqBonuses', bonuses(['BONUS_FLOWERS', 'BONUS_HONEY', 'BONUS_SPICES', 'BONUS_SUGAR']))],
         eff=[('iHealth', 1), ('iHappiness', 1), ('PropertyManipulators', props([('PROPERTY_DISEASE', -3)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 4), ('FLAVOR_SCIENCE', 1)]),
    dict(key='HZ_SUGAR_REFINERY', cls='REG', name='Sugar Refinery', tech='TECH_HZ_SUGAR_REFINING', adv='ADVISOR_ECONOMY',
         sizes=(1, 1, 1, 1), asset=2,
         # never obsolete: the anchor of the capstone's requirement
         gates=[('Bonus', 'BONUS_SUGAR'), ('PrereqBonuses', bonuses(['BONUS_POTTERY']))],
         eff=[('iHappiness', 1), ('CommerceChanges', commerce(2)),
              ('BonusCommercePercentChanges', bonus_commerce([('BONUS_CANDY', percents(100)),
                                                              ('BONUS_MARZIPAN', percents(100)),
                                                              ('BONUS_CHOCOLATE', percents(100)),
                                                              ('BONUS_ICE_CREAM', percents(100))])),
              ('Properties', static_props([('PROPERTY_FLAMMABILITY', 5)]))],
         gp=None, flav=[('FLAVOR_GOLD', 4), ('FLAVOR_GROWTH', 1)]),
    dict(key='HZ_RUM_DISTILLERY', cls='REG', name='Rum Distillery', tech='TECH_HZ_SUGAR_REFINING', adv='ADVISOR_ECONOMY',
         sizes=(1, 1, 1, 1), asset=2,
         gates=[('Bonus', 'BONUS_SUGAR'), ('PrereqBonuses', bonuses(['BONUS_BARRELS'])),
                ('PrereqInCityBuildings', blist(['BUILDING_HZ_SUGAR_REFINERY'])),
                ('ObsoleteTech', 'TECH_MIND_UPLOADING'),
                ('ReplacementBuildings', blist(['BUILDING_FOOD_MANUFACTURING_DISTRICT',
                                                'BUILDING_ORDINANCE_ALCOHOL_PROHIBITION'])),
                ('ObsoletesToBuilding', 'BUILDING_FOOD_MANUFACTURING_DISTRICT')],
         eff=[('iHealth', -1), ('iHappiness', 1), ('CommerceChanges', commerce(3)),
              ('SpecialistCounts', spec_slots([('SPECIALIST_MERCHANT', 1)])),
              ('Properties', static_props([('PROPERTY_FLAMMABILITY', 5)])),
              ('PropertyManipulators', props([('PROPERTY_CRIME', 2)]))],
         gp=None, flav=[('FLAVOR_GOLD', 4), ('FLAVOR_GROWTH', 1)]),
    dict(key='HZ_CHOCOLATE_HOUSE', cls='REG', name='Chocolate House', tech='TECH_HZ_COFFEEHOUSES', adv='ADVISOR_ECONOMY',
         sizes=(1, 1, 1, 1), asset=2,
         gates=[('Bonus', 'BONUS_CHOCOLATE'), ('PrereqBonuses', bonuses(['BONUS_SUGAR'])), MARKETS,
                ('ObsoleteTech', 'TECH_SMART_DUST'), ('ReplacementBuildings', blist(['BUILDING_HYPERMARKET'])),
                ('ObsoletesToBuilding', 'BUILDING_HYPERMARKET')],
         eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 1, 1))],
         gp=None, flav=[('FLAVOR_GOLD', 3), ('FLAVOR_CULTURE', 1), ('FLAVOR_ESPIONAGE', 1)]),
    dict(key='HZ_COLD_STORE', cls='REG', name='Cold Store', tech='TECH_HZ_COLD_CHAIN', adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
         asset=2, gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_REFRIGERATORS')],
         eff=[('iHealth', 2), ('iFoodKept', 10), ('PropertyManipulators', props([('PROPERTY_DISEASE', -4)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 5)]),
    dict(key='HZ_FROZEN_FOOD_PLANT', cls='REG', name='Frozen Food Plant', tech='TECH_HZ_COLD_CHAIN', adv='ADVISOR_GROWTH',
         sizes=(1, 1, 1, 1), asset=2,
         gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_FACTORY', 'BUILDING_HZ_COLD_STORE']))]
         + FOOD_DISTRICT,
         eff=[('YieldChanges', yields(4)), ('CommerceChanges', commerce(2)),
              ('BonusYieldChanges', bonus_yield([('BONUS_FISH', yields(1)), ('BONUS_SHRIMP', yields(1)),
                                                 ('BONUS_CRAB', yields(1)), ('BONUS_LOBSTER', yields(1))])),
              ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', 2)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 5), ('FLAVOR_GOLD', 1)]),
    dict(key='HZ_PRECISION_FERMENTATION_PLANT', cls='REG', name='Precision Fermentation Plant',
         tech='TECH_HZ_CELLULAR_AGRICULTURE', adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), asset=2,
         gates=[('bPrereqPower', 1), ('PrereqBonuses', bonuses(['BONUS_SUGAR', 'BONUS_CORN', 'BONUS_GRAINS']))],
         eff=[('iHealth', 2), ('YieldChanges', yields(3)), ('CommerceChanges', commerce(3)),
              ('ExtraFreeBonuses', free_bonus([('BONUS_MILK', 1)])),
              ('PropertyManipulators', props([('PROPERTY_WATER_POLLUTION', 2)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 5), ('FLAVOR_SCIENCE', 2)]),
    # ---- World Wonders
    dict(key='HZ_MONTE_TESTACCIO', cls='WW', name='Monte Testaccio', tech='TECH_HZ_OIL_PRESSING', adv='ADVISOR_ECONOMY',
         sizes=(0, 0, 1, 2), asset=6,
         gates=[('ConstructCondition', pop_gate(4)), ('Bonus', 'BONUS_OLIVE_OIL'), ('PrereqBonuses', bonuses(['BONUS_POTTERY']))],
         eff=[('CommerceChanges', commerce(3, 0, 3)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES), ('iTradeRoutes', 2),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_OLIVE_PRESS', commerce(1)),
                                                     ('BUILDING_HZ_OIL_MILL', commerce(1))])),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 3)]))],
         gp=('UNIT_MERCHANT', 2), flav=[('FLAVOR_GOLD', 6), ('FLAVOR_CULTURE', 2)]),
    dict(key='HZ_KOLOSSI_SUGAR_WORKS', cls='WW', name='Kolossi Sugar Works', tech='TECH_HZ_SUGAR_REFINING',
         adv='ADVISOR_ECONOMY', sizes=(3, 0, 1, 2), asset=8,
         gates=[('ConstructCondition', pop_gate(6)), ('Bonus', 'BONUS_SUGAR'),
                ('PrereqInCityBuildings', blist(['BUILDING_HZ_SUGAR_REFINERY']))],
         eff=[('CommerceChanges', commerce(4, 0, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('ExtraFreeBonuses', free_bonus([('BONUS_SUGAR', 2)])),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 3)]))],
         gp=('UNIT_MERCHANT', 2), flav=[('FLAVOR_GOLD', 7), ('FLAVOR_GROWTH', 2)]),
    dict(key='HZ_CAFE_PROCOPE', cls='WW', name='Cafe Procope', tech='TECH_HZ_COFFEEHOUSES', adv='ADVISOR_CULTURE',
         sizes=(3, 0, 1, 2), asset=8,
         gates=[('ConstructCondition', pop_gate(7)),
                ('PrereqOrBuildings', blist(['BUILDING_COFFEE_SHOP', 'BUILDING_CAFE', 'BUILDING_HYPERMARKET']))],
         eff=[('CommerceChanges', commerce(0, 4, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('BuildingHappinessChanges', bhappy([('BUILDING_COFFEE_SHOP', 1), ('BUILDING_HZ_CHOCOLATE_HOUSE', 1),
                                                   ('BUILDING_CAFE', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 4)]))],
         gp=('UNIT_ARTIST', 2), flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_SCIENCE', 5)]),
    dict(key='HZ_RUNGIS_MARKET', cls='WW', name='Rungis Market', tech='TECH_HZ_COLD_CHAIN', adv='ADVISOR_ECONOMY',
         sizes=(3, 0, 1, 2), asset=10,
         gates=[('ConstructCondition', pop_gate(10)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COLD_STORE']))],
         eff=[('CommerceChanges', commerce(10, 0, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('SpecialistCounts', spec_slots([('SPECIALIST_MERCHANT', 2)])),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_COLD_STORE', commerce(3)),
                                                     ('BUILDING_HZ_FROZEN_FOOD_PLANT', commerce(3)),
                                                     ('BUILDING_SUPERMARKET', commerce(2))])),
              ('PropertyManipulators', props([('PROPERTY_DISEASE', -5)]))],
         gp=('UNIT_MERCHANT', 2), flav=[('FLAVOR_GOLD', 7), ('FLAVOR_GROWTH', 4)]),
    # ---- the capstone National Wonder: needs Creameries, Oil Mills and a Sugar Refinery (never obsolete: the anchor)
    dict(key='HZ_LES_HALLES', cls='NW', name='Les Halles', tech='TECH_HZ_SUGAR_REFINING', adv='ADVISOR_ECONOMY',
         sizes=(2, 0, 1, 2), asset=6,
         gates=[('ConstructCondition', pop_gate(6)),
                ('PrereqAmountBuildings', amounts([('BUILDING_HZ_CREAMERY', 2), ('BUILDING_HZ_OIL_MILL', 2),
                                                   ('BUILDING_HZ_SUGAR_REFINERY', 1)]))],
         eff=[('YieldChanges', yields(3)), ('CommerceChanges', commerce(4, 0, 2)),
              ('SpecialistCounts', spec_slots([('SPECIALIST_MERCHANT', 2)])),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CREAMERY', commerce(1)),
                                                     ('BUILDING_HZ_OIL_MILL', commerce(1)),
                                                     ('BUILDING_HZ_STILLROOM', commerce(1)),
                                                     ('BUILDING_HZ_SUGAR_REFINERY', commerce(1)),
                                                     ('BUILDING_HZ_CHOCOLATE_HOUSE', commerce(1)),
                                                     ('BUILDING_HZ_COLD_STORE', commerce(2)),
                                                     ('BUILDING_HZ_FROZEN_FOOD_PLANT', commerce(2)),
                                                     ('BUILDING_HZ_PRECISION_FERMENTATION_PLANT', commerce(2))]))],
         gp=('UNIT_MERCHANT', 2), flav=[('FLAVOR_GOLD', 8), ('FLAVOR_GROWTH', 4)]),
]

# ------------------------------------------------------------------ building texts: (pedia, strategy)
T = {}
T['HZ_CREAMERY'] = (
    "Cream rises on milk left to stand, and from the earliest days of dairying people skimmed it and beat it until "
    "the fat gathered into butter. A Sumerian tablet of about 2500 BC describes the whole process, from milking the "
    "cows onwards, and the Sumerians offered butter to their gods. In the warm Mediterranean butter soon turned "
    "rancid; Greeks and Romans used it mostly as ointment and medicine, and Pliny the Elder called it the most "
    "delicate of foods among barbarous nations. In the cooler north it was a staple and a trade good: Scandinavians "
    "exported butter at least from the twelfth century, and Irish farmers buried casks of it in the peat bogs, where "
    "archaeologists still dig them up. A creamery - a cool room of shallow pans, skimmers and churns, and from the late "
    "1870s a factory with a centrifugal cream separator - kept milk from spoiling by turning it into something that "
    "would last.",
    "Turns the city's milk into butter and cream: more food, better health and a little trade. It needs Milk and "
    "Pottery.")
T['HZ_OIL_MILL'] = (
    "Where olives would not grow, people pressed oil from seeds and nuts: sesame in India and Mesopotamia, linseed "
    "from flax, walnuts, rapeseed and coconut. An oil mill crushed them first, often under vertical millstones rolling "
    "round a central post, the edge runner, turned by people, oxen, water or wind; the crushed meal was then pressed. "
    "In South Asia the ghani, an oil press driven by an ox walking in circles, is still worked in villages, though "
    "powered steel mills are replacing it. In the Netherlands wind-driven oil mills pressed linseed for paint and "
    "rapeseed for lamps, and one of them, De Zoeker, still turns at the Zaanse Schans. Such a windmill could press "
    "between 100 and 200 tons of seed in a year. The oil lit homes, cooked meals and fed the soap boiler, and the "
    "pressed cake that was left fed the cattle.",
    "A press for nuts, coconut and flaxseed that adds food, health and a little gold. Monte Testaccio and Les Halles "
    "both make it more profitable.")
T['HZ_STILLROOM'] = (
    "From the Middle Ages to the age of Queen Victoria, most great houses of Europe had a stillroom, named after the "
    "still that stood in it. It was part pharmacy, part perfumery, part kitchen and part brewery. Its alembic turned "
    "rose petals into rosewater and herbs into medicinal waters and cordials; around it were dried lavender and orris "
    "root, pots of ointment, soap and furniture polish, and, once sugar became affordable, comfits, candied fruit, "
    "jellies, marmalades and quince paste. In earlier times the lady of the house ran it herself and taught her "
    "daughters; books such as The Good Huswifes Jewell of 1585 and The Closet of Sir Kenelm Digbie of 1669 collected "
    "its receipts. As apothecaries and chemists' shops spread and canned food arrived, the stillroom shrank into a "
    "store for jam and cake, kept by the stillroom maid.",
    "Rosewater, cordials and remedies keep the city healthier and happier and hold disease back. It needs Glassware "
    "for the still and flowers, honey, spices or sugar to distil.")
T['HZ_SUGAR_REFINERY'] = (
    "Raw cane sugar reached the refinery brown, sticky and full of impurities. The refiners dissolved it and boiled it "
    "in copper pans with lime-water and bullock's blood to draw out the scum, and filtered it. After the last boiling "
    "the syrup was poured into rows of inverted cones of earthenware or sheet iron. For several days dark syrup "
    "dripped from a hole in the tip of each cone, while wet white clay or dissolved loaf sugar spread on top washed the "
    "crystals whiter still. The finished sugarloaf was dried, trimmed and wrapped in blue paper to make it look whiter, "
    "and the grocer cut it with heavy sugar nips. Venice was Europe's chief refining centre in the fifteenth century; "
    "two refineries were set up in London in about 1544, and the London trade grew after the fall of Antwerp in 1585. "
    "Sugarloaves stayed the usual form of white sugar until granulated and cube sugar arrived late in the nineteenth "
    "century.",
    "Refined sugar makes the city happier and richer, and sweets of every kind sell for more here. Les Halles needs one "
    "in your empire, and the Rum Distillery uses its molasses.")
T['HZ_RUM_DISTILLERY'] = (
    "Refining cane sugar leaves molasses, a black syrup that will not crystallise but that yeast is glad to eat. In "
    "the sugar colonies of the Caribbean, probably on the plantations and probably by enslaved workers, it was "
    "fermented and put through a still, and the spirit was raw enough to earn its early names: a record of 1651 calls "
    "it Rumbullion, alias Kill-Divil. The craft may have come from Brazil, where cane spirit was made in the 1520s. "
    "Rum soon became a currency of the Atlantic: by the late seventeenth century it had replaced French brandy as the "
    "spirit of the triangle trade in enslaved Africans, and when Britain taxed foreign molasses in 1733, rum made up "
    "about four fifths of New England's exports. Its link with the Royal Navy began in 1655, when an English fleet "
    "took Jamaica; the sailors' daily tot was abolished only on 31 July 1970.",
    "Distils the molasses of a Sugar Refinery in the same city into rum: gold, a merchant's post and some cheer, at "
    "the cost of a little health and order.")
T['HZ_CHOCOLATE_HOUSE'] = (
    "Chocolate reached England from France around 1657, at about the same time as coffee and tea, and after the "
    "English took Jamaica in 1655 its plantations supplied the cocoa. It was served hot and sweetened in coffeehouses "
    "to anyone who could pay, and some houses made it their speciality. In 1693 an Italian immigrant, Francesco "
    "Bianco, opened Mrs White's Chocolate House in Chesterfield Street in Mayfair. It soon turned from a shop into an "
    "exclusive club, notorious in the early eighteenth century for gambling; its members recorded wagers in a famous "
    "betting book on sport, on politics and on whether their friends would marry. In 1778 it moved to St James's "
    "Street, and from 1783 it served as the unofficial headquarters of the Tory party, while the Whigs gathered at "
    "Brooks's nearby. The club, White's, still meets there.",
    "Chocolate, cards and politics: happiness, gold, a little culture and a little espionage for a city with Chocolate "
    "and Sugar. Cafe Procope makes every Chocolate House happier.")
T['HZ_COLD_STORE'] = (
    "A cold store is a warehouse kept cold by machinery, where meat, fish, butter and fruit wait between the ship or "
    "the farm and the shop. Ice houses had kept natural ice for centuries, but mechanical refrigeration made it "
    "possible to keep food cold anywhere and in any season. The first effective cold store in Britain opened in 1882 at "
    "St Katharine Docks in London and could hold 59,000 carcasses; by 1911 the cold stores of London held 2.84 million. "
    "In the twentieth century such stores grew into great insulated sheds at ports, rail yards and road junctions, "
    "joined by refrigerated ships, wagons and trucks, and the term cold chain, first used in 1908, came to describe "
    "the whole system. A cold store evens out the seasons, cuts the waste of rotting food, and keeps the medicines "
    "and vaccines that must never warm up.",
    "Keeps more food when the city grows, improves health and holds disease back. It needs power and Refrigerators, "
    "and the Rungis Market rewards every one you own.")
T['HZ_FROZEN_FOOD_PLANT'] = (
    "Freezing had always preserved food in cold climates, but slow freezing grows large ice crystals, and the thawed "
    "food came out soft and watery. Clarence Birdseye, on field work in Labrador between 1912 and 1915, watched Inuit "
    "fishermen freeze their catch in the open air at about forty degrees below zero and found that it still tasted "
    "fresh when thawed. Back in the United States he froze fish fillets with chilled air in 1922, and then packed fish "
    "between refrigerated plates under pressure; his double-belt freezer went to work in Gloucester, Massachusetts, in "
    "1925. In 1929 he sold his company and patents to the Postum Company and Goldman Sachs for 22 million dollars, and "
    "in 1930 the first packaged frozen foods, 26 items, went on trial sale in 18 shops around Springfield. Quick "
    "freezing put the catch of distant seas and the harvest of distant fields on the table all year round.",
    "Quick-freezes the harvest of land and sea: much more food and some gold, and more again for every kind of "
    "seafood the city has. It needs a Factory, a Cold Store and power.")
T['HZ_PRECISION_FERMENTATION_PLANT'] = (
    "Precision fermentation teaches a microbe to make one particular molecule. A gene for the wanted protein is placed "
    "in a yeast, fungus or bacterium, the microbes are fed sugars in steel fermenters, and the product is extracted and "
    "purified. Insulin and chymosin, the enzyme of rennet that turns milk into curds, have been made this way for "
    "decades. In 1990 fermentation-made chymosin became the first genetically engineered food ingredient accepted as "
    "safe in the United States, and today it supplies more than ninety percent of the world's rennet. In 2020 American "
    "regulators accepted beta-lactoglobulin, the main protein of whey, made by the fungus Trichoderma reesei without a "
    "cow anywhere in the process. Such plants can make milk proteins, egg white, fats and flavours; most of them still "
    "feed on refined glucose from food crops, and some engineers hope to feed them on farm waste instead.",
    "Brews milk proteins without cows: food, health and gold, and the city gains a source of Milk. It needs power and "
    "Sugar, Corn or Grains to feed the microbes.")
T['HZ_MONTE_TESTACCIO'] = (
    "Beside the Tiber in the south of Rome rises a hill made of nothing but broken pots. Monte Testaccio is about 35 "
    "metres high and nearly a kilometre round, built from the sherds of perhaps 53 million amphorae, most of them "
    "Dressel 20 jars that each carried about 70 litres of olive oil from Baetica in southern Spain. Rome imported oil "
    "on this scale to feed its people and its armies. Once emptied, the jars could not be reused, so they were probably "
    "carried up by donkeys and mules, smashed, laid in neat terraces and sprinkled with lime against the smell of rancid oil. "
    "Painted labels on the sherds record weights, merchants, estates and inspectors, and some of the second century "
    "record that the oil went to the prefect in charge of the city's food supply. Dumping ended around the 260s AD. The German archaeologist Heinrich Dressel "
    "began to study the labels in 1872.",
    "The oil trade of an empire: trade routes, gold and culture for a city with Olive Oil, and every Olive Press and Oil "
    "Mill in your empire earns more.")
T['HZ_KOLOSSI_SUGAR_WORKS'] = (
    "In 1210 King Hugh I of Cyprus bought the fief of Kolossi near Limassol, about sixty villages, and gave it to the "
    "Knights Hospitaller, who made it their Grand Commandery on the island. The knights grew sugarcane there and "
    "processed it on the spot: the castle housed extensive works for making sugar from the local cane, then one of "
    "the main exports of Cyprus, and the ruins of the sugar factory still stand beside the keep. The Templars held the "
    "castle from 1306 to 1313. Mamluk raiders destroyed it in 1427, and in 1454 the Hospitaller Louis de Magnac built "
    "the present square tower, 21 metres high, whose walls still carry his arms. The same estate gave its name to "
    "Commandaria, a sweet wine made from grapes dried in the sun, said to be the oldest named wine still produced.",
    "A medieval sugar estate for a large city with a Sugar Refinery: it yields two extra Sugar to trade, with gold and "
    "Great Merchants besides.")
T['HZ_CAFE_PROCOPE'] = (
    "In 1686 Procopio Cuto, a Sicilian who had sold lemonade and coffee from a stall in Paris, opened a cafe in the rue "
    "des Fosses-Saint-Germain, where waiters in Armenian dress served coffee and sorbets in porcelain cups. In 1689 the "
    "Comedie-Francaise opened across the street, actors, writers and critics made the cafe their own, and the street is "
    "still called the rue de l'Ancienne-Comedie. Through the eighteenth century the Procope was where the literary and "
    "philosophical world of Paris argued: Voltaire, Diderot, d'Alembert and Rousseau came there, and it is said that "
    "the Encyclopedie was first planned at its tables. Benjamin Franklin and Thomas Jefferson visited during their "
    "years in France, and in the Revolution so did Danton, Marat and Robespierre. The original cafe closed in 1872; a "
    "restaurant of the same name still serves on the site.",
    "The talk of the Enlightenment: research, culture, education and Great Artists for a large city with a Coffee Shop, "
    "and every Coffee Shop, Chocolate House and Cafe in your empire is happier.")
T['HZ_RUNGIS_MARKET'] = (
    "For eight centuries Paris bought its food in the middle of the city, at Les Halles. By the 1960s the old market, "
    "squeezed into about ten hectares, could no longer cope, and in 1969 its trade began to move to a new national "
    "wholesale market at Rungis in the southern suburbs, chosen for its easy access by rail and motorway and its "
    "closeness to Orly airport. Produce arrives by road, rail and air, and leaves before dawn for the shops and "
    "restaurants of the region. The site covers 232 hectares. Every day some 13,000 people work there and 26,000 "
    "vehicles, 3,000 of them heavy trucks, pass through its gates, and about 1,698,000 tonnes of food arrive each "
    "year. It is the second largest wholesale food market in the world, after the Central de Abasto of Mexico City, "
    "and has the largest turnover of any.",
    "A wholesale market of the cold-chain age for a large city with a Cold Store: gold, merchants and culture, and "
    "every Cold Store, Frozen Food Plant and Supermarket you own earns more.")
T['HZ_LES_HALLES'] = (
    "Paris had a market at Les Halles from the twelfth century. In 1137 King Louis VI came to share control of it, "
    "and in 1183 Philip Augustus took it over, built two market halls there and walled it in. It began as a market "
    "for dry goods and money changing, but food stalls crowded around the halls, more halls were built for food, and "
    "by the fifteenth century the prices at Les Halles were taken as the food prices of the whole city. In the 1850s "
    "the architect Victor Baltard rebuilt it as a set of pavilions of iron and glass, and for more than a century "
    "vegetables, meat, fish, butter and flowers passed through them every night. Emile Zola set a novel of 1873 among "
    "them and called the market the Belly of Paris. In 1969 most of the wholesale trade left for Rungis, and the "
    "pavilions were pulled down a few years later.",
    "The national market of the Hearth: once you own two Creameries, two Oil Mills and a Sugar Refinery, every food "
    "workshop of this thread in your empire earns more gold. The host city gains food, merchants and Great Merchants.")

# ------------------------------------------------------------------ art requests: (icon brief, splash brief or None)
A = {}
A['TECH_HZ_DAIRYING'] = (
    "A round-bellied clay sieve pot with rows of small holes, white milk dripping from its base. Terracotta brown and "
    "milk white on a pale green ground.", None)
A['TECH_HZ_OIL_PRESSING'] = (
    "A plump golden drop of olive oil falling from a sprig of three green olives with two silver-green leaves. Gold, "
    "olive green and dark wood brown.", None)
A['TECH_HZ_DISTILLATION'] = (
    "A glass alembic: a round flask on a small flame with a domed head and a long spout dripping one clear drop. Copper "
    "orange, glass blue-white and flame yellow.", None)
A['TECH_HZ_SUGAR_REFINING'] = (
    "A tall white sugarloaf cone half wrapped in blue paper, with a pair of steel sugar nips beside it. Brilliant "
    "white, deep blue paper and steel grey.", None)
A['TECH_HZ_COFFEEHOUSES'] = (
    "A tall Ottoman-style copper coffee pot with a curved spout pouring into a small cup, a wisp of steam rising. "
    "Copper, dark coffee brown and cream.", None)
A['TECH_HZ_COLD_CHAIN'] = (
    "A white refrigerated truck box seen from the side with a large blue snowflake on it and a small cooling unit on "
    "the front. Ice blue, white and steel grey.", None)
A['TECH_HZ_CELLULAR_AGRICULTURE'] = (
    "A laboratory flask in which a small pink cut of meat grows from a cluster of round cells. Pink, clear glass "
    "and laboratory green.", None)
A['HZ_CREAMERY'] = (
    "A tall wooden plunger butter churn bound with iron hoops, a pat of yellow butter on a board beside it and a "
    "shallow pan of cream. Warm wood, butter yellow and cream white; cool dairy light.", None)
A['HZ_OIL_MILL'] = (
    "A great stone edge-runner millstone standing on its rim in a round stone trough, crushing seeds, with a jar of "
    "golden oil in front. Grey stone, golden oil, a few brown nuts and flaxseeds.", None)
A['HZ_STILLROOM'] = (
    "A copper still on a brick stove in a whitewashed room, a glass bottle of pink rosewater catching its drops; "
    "bunches of drying lavender and rose petals around it. Copper, rose pink and lavender.", None)
A['HZ_SUGAR_REFINERY'] = (
    "Rows of upside-down earthenware cones on racks, dark syrup dripping into pots below, and one finished white "
    "sugarloaf in blue paper in front. Terracotta, molasses brown, white and blue.", None)
A['HZ_RUM_DISTILLERY'] = (
    "A squat copper pot still with a swan-neck pipe, an oak cask beside it and a short glass of amber rum. Copper, "
    "oak brown and amber; Caribbean light through a doorway.", None)
A['HZ_CHOCOLATE_HOUSE'] = (
    "A tall silver chocolate pot with a wooden stirring stick through its lid, a cup of frothy dark chocolate and a "
    "fan of playing cards on a green table. Silver, chocolate brown and card-table green.", None)
A['HZ_COLD_STORE'] = (
    "A heavy insulated warehouse door, open a crack with cold mist rolling out; inside, rows of hanging carcasses and "
    "crates under frost. Steel grey, frost white and cold blue.", None)
A['HZ_FROZEN_FOOD_PLANT'] = (
    "A conveyor belt carrying neat frozen fish fillets and green peas into a plate freezer that breathes white frost. "
    "Ice blue, stainless steel, green peas and pale fish.", None)
A['HZ_PRECISION_FERMENTATION_PLANT'] = (
    "A gleaming stainless-steel fermentation tank with pipes and a sight glass showing cloudy liquid, a glass of milk "
    "standing in front of it. Stainless steel, milk white and a touch of green.", None)
A['HZ_MONTE_TESTACCIO'] = (
    "A small terraced hill built entirely of orange-brown pottery sherds, with a broken amphora on top. Terracotta "
    "orange, lime white and grass green.",
    "Rome, second century AD: on a terraced mound of broken orange amphora sherds beside the Tiber, a line of donkeys "
    "carries empty oil jars up a ramp while workers smash them and lay the pieces in neat rows and scatter white lime. "
    "Below, river barges unload more round-bellied amphorae at the warehouses. Warm late light, terracotta, Roman "
    "brick red and river blue. No text.")
A['HZ_KOLOSSI_SUGAR_WORKS'] = (
    "A square three-storey stone keep with a long low vaulted stone hall beside it and a few sugarcane stalks in front. "
    "Honey-coloured stone, cane green and blue sky.",
    "Cyprus, fifteenth century: the square stone keep of Kolossi rises over a green field of tall sugarcane near "
    "Limassol. Beside it, in a long vaulted stone hall with smoke coming from its chimneys, workers feed cut cane to a "
    "crushing mill and stir great copper boiling pans; white sugar cones dry on racks in the yard. A knight with a "
    "white cross on his black surcoat watches from the gate. Mediterranean sun, honey stone, cane green. No text.")
A['HZ_CAFE_PROCOPE'] = (
    "A Paris cafe table with a small porcelain coffee cup, an open book and a quill, under a red-and-gold shop sign "
    "with no lettering. Red, gold and coffee brown.",
    "Paris, about 1750: inside a warm, crowded cafe with red walls, mirrors and candlelit chandeliers, writers in wigs "
    "and coats argue across small tables over cups of coffee and sorbet; one waves a manuscript, another writes with a "
    "quill, a waiter in a long Armenian-style robe carries a coffee pot. Through the window, across the street, the "
    "front of a theatre. Candle gold, deep red, coffee brown. Recognisable faces are not needed. No text.")
A['HZ_RUNGIS_MARKET'] = (
    "A huge modern market hall with a long low curved roof seen from above, rows of refrigerated trucks backed up to "
    "it. Steel grey, white and fresh vegetable green.",
    "Rungis before dawn: under floodlights a vast modern wholesale market of long low halls stretches into the "
    "distance; refrigerated trucks back up to loading bays, forklifts carry pallets of crates of fruit, vegetables "
    "and fish, and buyers in white coats inspect produce under bright lights. A motorway glows behind and a plane "
    "climbs from a nearby airport. Night blue, sodium orange, fresh greens and reds. No text.")
A['HZ_LES_HALLES'] = (
    "A tall iron-and-glass market pavilion with an arched roof and a lantern on top, crates of vegetables in front. "
    "Green-painted iron, glass blue and vegetable colours.",
    "Paris at night, 1870s: the iron-and-glass pavilions of Les Halles glow from within under gaslight; carts loaded "
    "with cabbages, carrots and baskets crowd the streets around them, porters carry sides of meat and baskets of "
    "fish, and market women arrange flowers and butter on their stalls under the high glass roofs. A church tower in "
    "the background. Gaslight gold, iron green, vegetable colours. No text.")

# ------------------------------------------------------------------ great people of the thread (unit, name, note)
GP = [
    ('UNIT_GREAT_ENGINEER', 'Clarence Birdseye', '1886-1956, American inventor of quick freezing; sold the first packaged frozen foods (1930)'),
    ('UNIT_GREAT_ENGINEER', 'Frederick McKinley Jones', '1893-1961, American engineer of portable refrigeration for trucks; co-founder of Thermo King; 61 patents'),
    ('UNIT_MERCHANT', 'Procopio Cuto', 'Sicilian cafe owner, also called Francesco Procopio dei Coltelli; opened the Cafe Procope in Paris in 1686'),
    ('UNIT_MERCHANT', 'Pasqua Rosee', 'from Smyrna; opened the first London coffeehouse in 1652'),
    ('UNIT_MERCHANT', 'Thomas Sutcliffe Mort', '1816-1878, Australian businessman; set up a freezing works in Sydney in 1861'),
    ('UNIT_SCIENTIST', 'Andreas Sigismund Marggraf', '1709-1782, German chemist who found sugar in beets (1747)'),
    ('UNIT_SCIENTIST', 'Franz Karl Achard', '1753-1821, German chemist; first produced beet sugar (1783) and built the first beet sugar factory (1801)'),
    ('UNIT_DOCTOR', 'Taddeo Alderotti', '1223-1296, Florentine physician who distilled strong spirit in a water-cooled still'),
    ('UNIT_DOCTOR', 'Hieronymus Brunschwig', 'surgeon of Strasbourg, about 1450-1512; wrote the first book wholly about distillation (1500)'),
    ('UNIT_GREAT_ENGINEER', 'Aeneas Coffey', 'Irish exciseman and engineer; patented the continuous column still in 1830'),
    ('UNIT_SCIENTIST', 'Willem van Eelen', '1923-2015, Dutch researcher who pursued cultured meat from the 1950s'),
]

HINTS = [
    "Les Halles, the national market of the Hearth, needs two Creameries, two Oil Mills and a Sugar Refinery in your "
    "empire; then every Creamery, Oil Mill, Stillroom, Sugar Refinery, Chocolate House, Cold Store, Frozen Food Plant "
    "and Precision Fermentation Plant you own pays extra gold.",
    "A Rum Distillery works from the molasses of a Sugar Refinery in the same city, and a Frozen Food Plant needs a "
    "Cold Store beside it: build the first of each pair before the second.",
]

# ------------------------------------------------------------------ re-home proposals (verdicts from tools\rehome_check.py, 2026-11-14)
REHOME = [
    ('BUILDING_OLIVE_PRESS', 'building', 'TECH_FERMENTATION', 'TECH_HZ_OIL_PRESSING',
     'An olive press IS oil pressing; Fermentation is about wine and beer. rehome_check.py: VERDICT: SAFE-SAME (cost column '
     '24 -> 24; its Olive Oil works from the same column as before; nothing stranded).'),
    ('BUILDING_DAIRY_BARN', 'building', 'TECH_ANIMAL_HUSBANDRY', 'TECH_HZ_DAIRYING',
     'The milking shed that makes Milk IS dairying (the plan: milk, cheese, the secondary products revolution). '
     'rehome_check.py: VERDICT: SAFE-LATER (nothing stranded) - column 15 -> 22, Milk arrives 7 columns later; one '
     'event (QA Stomach Bag) and the Nomadic traits name it, none stranded. The coordinator may prefer to keep it '
     'early for herding peoples.'),
    ('BUILDING_CHEESE_SHOP', 'building', 'TECH_CUISINE', 'TECH_HZ_DAIRYING',
     'Cheesemaking is the plan note of Dairying (pottery cheese strainers). rehome_check.py: VERDICT: SAFE-EARLIER '
     '(29 -> 22; it still waits for a Trading Post at 25 and its Cheese works from 29, so in play it changes little).'),
    ('BUILDING_DISTILLERY', 'building', 'TECH_ALCHEMY', 'TECH_HZ_DISTILLATION',
     'The Distillery IS distillation of spirits. rehome_check.py: VERDICT: SAFE-LATER (nothing stranded) - 44 -> 45.5.'),
    # BUILDING_COFFEE_SHOP -> TECH_HZ_COFFEEHOUSES was proposed and NOT accepted by the coordinator (2026-11-14):
    # 17.5 columns later is too large a delay for a building players already rely on.
    ('BUILDING_HZ_CULTURED_MEAT_VATS', 'building', 'TECH_BIOMATERIALS', 'TECH_HZ_CELLULAR_AGRICULTURE',
     'Cultured meat IS cellular agriculture (round-1 batch RS building). rehome_check.py: VERDICT: SAFE-LATER (nothing '
     'stranded) - 89 -> 92.5; it is the only source of Cultured Meat, whose bonus already works from 89, none of its '
     'users stranded.'),
    ('BUILDING_SUPERMARKET', 'building', 'TECH_CONSUMERISM', 'TECH_HZ_COLD_CHAIN',
     'The plan note of Cold Chain names the supermarket: the self-service food store of chilled and frozen goods is '
     'the cold chain\'s shop window. Weaker case than the others - the coordinator decides. rehome_check.py: VERDICT: '
     'SAFE-EARLIER (74 -> 72).'),
]


# ------------------------------------------------------------------ writers
def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(b):
    t = 'BUILDING_' + b['key']
    cls = b['cls']
    L = [('Type', t)]
    if cls == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif cls == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', b['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if cls in ('WW', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', b['tech'])]
    L += b['gates']
    s = b['sizes']
    L += [('iCost', cost(b['tech'], cls)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    pm = None
    for tag, v in b['eff']:
        if tag == 'PropertyManipulators':
            pm = v
            continue
        L.append((tag, v))
    if b['gp']:
        L += [('GreatPeopleUnitType', b['gp'][0]), ('iGreatPeopleRateChange', b['gp'][1])]
    L.append(('iAsset', b['asset']))
    L.append(('Flavors', flavors(b['flav'])))
    if cls == 'WW':
        L += [('iConquestProb', 100), ('bNukeImmune', 1)]
    elif cls == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 75))
    if pm:
        L.append(('PropertyManipulators', pm))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def bad_chars(s):
    return any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&\t[]')


def check():
    problems = []
    keys = [b['key'] for b in B]
    if len(set(keys)) != len(keys):
        problems.append('duplicate key')
    by = dict((b['key'], b) for b in B)
    for b in B:
        k = b['key']
        if k not in T or k not in A:
            problems.append('%s: text or art missing' % k)
            continue
        pedia, strat = T[k]
        icon, splash = A[k]
        if (b['cls'] in ('WW', 'NW')) != (splash is not None):
            problems.append('%s: splash request must exist exactly for wonders' % k)
        for f, s in (('name', b['name']), ('pedia', pedia), ('strat', strat), ('icon', icon), ('splash', splash or '')):
            if bad_chars(s):
                problems.append('%s %s: forbidden or non-ASCII character' % (k, f))
        if not 90 <= words(pedia) <= 160:
            problems.append('%s: pedia has %d words (90-160)' % (k, words(pedia)))
        if re.search(r'\d', strat):
            problems.append('%s: strategy contains a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', strat)) > 2:
            problems.append('%s: strategy has more than two sentences' % k)
        # capstone: every member a REG of this batch, unlocked no later, and at least one never-obsolete anchor
        for tag, v in b['gates']:
            if tag == 'PrereqAmountBuildings':
                members = [m[1][0][1][len('BUILDING_'):] for m in v[1]]
                anchors = [m for m in members if m in by and not [g for g in by[m]['gates'] if g[0] == 'ObsoleteTech']]
                if not anchors:
                    problems.append('%s: no never-obsolete anchor among %s' % (k, members))
                for m in members:
                    if m not in by or by[m]['cls'] != 'REG':
                        problems.append('%s: member %s is not an ordinary building of this batch' % (k, m))
                    elif col(by[m]['tech']) > col(b['tech']):
                        problems.append('%s: member %s unlocks after it' % (k, m))
    for t in TECHS:
        if t['type'] not in PLAN or PLAN[t['type']]['thread'] != 'TH':
            problems.append('%s: not a TH technology of the plan' % t['type'])
        pedia, strat = TT[t['type']]
        if not 120 <= words(pedia) <= 200:
            problems.append('%s: pedia has %d words (120-200)' % (t['type'], words(pedia)))
        if len(t['quote']) > 220:
            problems.append('%s: quote has %d characters (220)' % (t['type'], len(t['quote'])))
        for s in (pedia, strat, t['quote'], A[t['type']][0]):
            if bad_chars(s):
                problems.append('%s: forbidden or non-ASCII character' % t['type'])
        if not [b for b in B if b['tech'] == t['type'] and b['cls'] == 'REG']:
            problems.append('%s: unlocks no ordinary building' % t['type'])
    if len([t for t in TECHS if t['eff']]) * 3 > len(TECHS):
        problems.append('more than a third of the technologies carry an effect')
    return problems


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    problems = check()
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TH (round 7 "Tapestry", thread the Hearth: food and drink) - 9 ordinary '
           'buildings, 4 World Wonders and the capstone National Wonder Les Halles -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for b in B:
        xml += building_xml(b)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TH, 'Modules', 'Horizons', 'Horizons_TH_CIV4BuildingInfos.xml'), '\n'.join(xml))

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        tx += text(k, PLAN[t['type']]['name'])
        tx += text(k + '_PEDIA', TT[t['type']][0])
        tx += text(k + '_QUOTE', t['quote'])
        tx += text(k + '_STRATEGY', TT[t['type']][1])
    for b in B:
        k = 'TXT_KEY_BUILDING_' + b['key']
        tx += text(k, b['name']) + text(k + '_PEDIA', T[b['key']][0]) + text(k + '_STRATEGY', T[b['key']][1])
    tx += ['</Civ4GameText>', '']
    write(os.path.join(TH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TH_CIV4GameText.xml'), '\n'.join(tx))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join((t['type'], t['adv'], t['flav'], t['eff'], t['qsrc'])))
    write(os.path.join(TH, 'techs_TH.tsv'), '\n'.join(rows) + '\n')

    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon', PLAN[t['type']]['name'],
                               A[t['type']][0] + ' One bold emblem that reads at 48 pixels.')))
    for b in B:
        i = b['key'].lower()
        icon, splash = A[b['key']]
        rows.append('\t'.join((i, 'icon', b['name'], icon + ' One bold object that reads at 64 pixels.')))
        if splash:
            rows.append('\t'.join((i, 'splash', b['name'], splash)))
    write(os.path.join(TH, 'art_TH.tsv'), '\n'.join(rows) + '\n')

    rows = ['unit\tname\tnote'] + ['\t'.join(g) for g in GP]
    write(os.path.join(TH, 'gp_names_TH.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TH, 'hints_TH.json'), json.dumps(HINTS, indent=2) + '\n')
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TH, 'rehome_TH.tsv'), '\n'.join(rows) + '\n')

    n = dict((c, sum(1 for b in B if b['cls'] == c)) for c in ('WW', 'NW', 'REG'))
    print('technologies %d; buildings %d (WW %d, NW %d, ordinary %d)' % (len(TECHS), len(B), n['WW'], n['NW'], n['REG']))
    for t in TECHS:
        print('  TECH col %-3d %-30s pedia %3d w, quote %3d ch' % (col(t['type']), t['type'], words(TT[t['type']][0]),
                                                                    len(t['quote'])))
    for b in B:
        print('  %-3s col %-3d %-34s %-30s %6d  pedia %3d w, strategy %2d w' % (
            b['cls'], col(b['tech']), b['key'], b['tech'], cost(b['tech'], b['cls']), words(T[b['key']][0]),
            words(T[b['key']][1])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
    else:
        print('no problems')


if __name__ == '__main__':
    main()
