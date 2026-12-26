# -*- coding: ascii -*-
"""gen_tl.py - single source of truth for Horizons batch TL (round 7 "Tapestry"), thread "the Loom": fibres, cloth, dyes.

    python gen_tl.py

ONE table (TECHS + SPEC + the text / art dictionaries below) holds every name, number and text. It writes, relative
to the batch folder (the parent of this _work folder):
    techs_TL.tsv
    Modules/Horizons/Horizons_TL_CIV4BuildingInfos.xml
    XML/GameText/Modules/Horizons/Horizons_TL_CIV4GameText.xml   (technology texts included)
    art_TL.tsv, rehome_TL.tsv, gp_names_TL.tsv, hints_TL.json
Costs come from survey/house_cost_rule.txt at the technology's cost_col (content/r7/TECH_PLAN_R7.tsv), never typed.
Do not hand-edit the generated files; edit here and re-run. Independent checks: verify_tl.py.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
B = 'TL'

# ------------------------------------------------------------------ plan and cost table (read, not typed)
PLAN = {}
for line in open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p[0] == B:
        PLAN[p[1]] = dict(name=p[2], era=p[3], x=float(p[4]), cost_col=int(p[7]))
COST = {}
for line in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p and p[0].isdigit() and len(p) >= 6:
        COST[int(p[0])] = (int(p[2]), int(p[3]), int(p[5]))     # ordinary, National Wonder, World Wonder


def cost(tech, kind):
    reg, nw, ww = COST[PLAN[tech]['cost_col']]
    return {'REG': reg, 'NW': nw, 'WW': ww}[kind]


# ------------------------------------------------------------------ technologies
# type, advisor, flavours, effect ('' = none), quote source; the four texts are in TT below
TECHS = [
    ('TECH_HZ_SPINNING', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2;FLAVOR_CULTURE:2', 'bGoodyTech:1',
     'Proverbs 31:19, King James Version (1611)'),
    ('TECH_HZ_DYEING', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', '',
     'William Shakespeare, Sonnet 111, lines 5-7 (Sonnets, 1609)'),
    ('TECH_HZ_SPINNING_WHEEL', 'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:4;FLAVOR_CULTURE:1', '',
     'John Ball, sermon at Blackheath, June 1381, as recorded by Thomas Walsingham (Historia Anglicana); modern spelling of "Whan Adam dalf, and Eve span, wo was thanne a gentilman?"'),
    ('TECH_HZ_JACQUARD_LOOM', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:4;FLAVOR_SCIENCE:3', '',
     'Ada Lovelace, Note A to her translation of L. F. Menabrea, Sketch of the Analytical Engine, Taylor\'s Scientific Memoirs vol. 3 (1843), p. 696'),
    ('TECH_HZ_SYNTHETIC_DYES', 'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GOLD:4;FLAVOR_CULTURE:2', '',
     'William Henry Perkin, British patent No. 1984 of 26 August 1856, title of the specification'),
    ('TECH_HZ_SYNTHETIC_FIBERS', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:5;FLAVOR_GROWTH:2', 'iHappiness:1',
     'Wallace H. Carothers, US patent 2,130,948 "Synthetic Fiber", filed 9 April 1937, granted 20 September 1938 (sentence shortened at its comma)'),
    ('TECH_HZ_SMART_FABRICS', 'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:2', '',
     'Mark Weiser, "The Computer for the 21st Century", Scientific American 265(3), September 1991, first paragraph'),
]

# tech -> (pedia, quote, strategy); the name is the plan's display name
TT = {}
TT['TECH_HZ_SPINNING'] = (
    "Spinning draws loose fibres out and twists them into a thread long and strong enough to weave. It is very old: "
    "twisted fibres of wild flax, some of them dyed, were found in Dzudzuana Cave in Georgia in layers more than "
    "30,000 years old. For most of history the tool was the hand spindle, a stick weighted with a whorl of stone, clay or bone "
    "that kept it turning, with the unspun fibre held on a distaff. Spindle whorls turn up in the first farming villages "
    "of the Near East; the early farmers grew flax for linen, and wool came to the fore once sheep were bred for their "
    "fleece. Spinning was slow work. A single loom needed the thread of several spinners, and in most societies women "
    "and girls spun whenever their hands were free, at home, in the fields and on the road to market. It was the hidden "
    "labour behind every cloth, sail, net and rope, and the loom could only follow where the spindle had gone first.",
    '"She layeth her hands to the spindle, and her hands hold the distaff." - Proverbs 31:19',
    "Opens the Spinners' Workshop, which turns raw wool, flax, hemp and cotton into trade goods, and leads on to the "
    "Textile Loom.")
TT['TECH_HZ_DYEING'] = (
    "Dyeing gives cloth a colour that does not wash out. Most plant and animal dyes do not cling to fibre by themselves: "
    "the dyer first treats the cloth with a mordant, most often alum, or, for blue, ferments the leaves of indigo or "
    "woad in a vat until the dye dissolves and lets the cloth turn blue in the air as it is lifted out. The oldest known "
    "indigo-dyed cloth, cotton from Huaca Prieta in Peru, is about 6,000 years old. Madder roots gave reds from India "
    "to Egypt, the kermes insect gave crimson, and the Phoenician cities of Tyre and Sidon grew rich on a purple taken "
    "from murex sea snails. Dyeworks stank of urine, dung and rotting shellfish and were pushed to the edge of town, "
    "but coloured cloth meant wealth, rank and pleasure. Dyed wool and linen, and soon dyed silk, made a culture of "
    "leisure and display possible, and the dyer's vats became one of the first chemical industries.",
    '"Thence comes it that my name receives a brand, and almost thence my nature is subdued to what it works in, like '
    'the dyer\'s hand." - William Shakespeare, Sonnet 111',
    "Opens the Dyehouse and the Paracas Mantles: dyed cloth brings gold, culture and happier people, and the road to "
    "Sericulture and Leisure.")
TT['TECH_HZ_SPINNING_WHEEL'] = (
    "The spinning wheel turns the spindle with a hand-cranked wheel and a driving band, so that the spinner draws out "
    "thread several times faster than with a hand spindle. Where it was invented is still argued: India, China and the "
    "Islamic world all have a claim, and the earliest clear pictures come from Baghdad in the 1230s, China around 1270 "
    "and Europe around 1280. In Europe the wheel spread with the wool trade of Flanders, Italy and England, though "
    "some cloth-makers long thought its yarn inferior, and by the sixteenth century the Saxony wheel "
    "added a foot treadle and a flyer that spun and wound at the same time. More and cheaper thread meant more linen in "
    "ordinary households, and worn-out linen became the rags from which the paper mills of Europe made their paper. "
    "The wheel also fed the putting-out system, in which merchant clothiers carried wool to cottage spinners and "
    "weavers and sold the finished cloth.",
    '"When Adam delved and Eve span, who was then the gentleman?" - John Ball, 1381',
    "Opens the Clothier's House, the Fulling Mill and the Ypres Cloth Hall, and leads on to Paper.")
TT['TECH_HZ_JACQUARD_LOOM'] = (
    "The Jacquard loom raises each warp thread separately under the command of a chain of punched cards: where a card "
    "has a hole a needle passes and its thread is lifted, where it has none the thread stays down, so that one card is "
    "one pass of the shuttle and the chain of cards is the whole pattern. Joseph Marie Jacquard of Lyon demonstrated his "
    "machine in 1804, building on the punched paper and cards of Basile Bouchon, Jean-Baptiste Falcon and Jacques de "
    "Vaucanson in the eighteenth century. One weaver could now produce figured silks, damasks and brocades that had "
    "needed a drawboy pulling cords by hand, and within a few decades the machine was in use across Europe. The silk "
    "weavers of Lyon, the canuts, rose in revolt in 1831 and again in 1834. The cards outlived the trade: Charles Babbage planned to program his "
    "Analytical Engine with them, and Herman Hollerith's punched cards counted the American census of 1890.",
    '"We may say most aptly that the Analytical Engine weaves algebraical patterns just as the Jacquard-loom weaves '
    'flowers and leaves." - Ada Lovelace, 1843',
    "Opens the Jacquard Weaving Shed, the Pattern Card Studio and the Croix-Rousse Silk Quarter, and leads on to Machine "
    "Tools and Gas Lighting.")
TT['TECH_HZ_SYNTHETIC_DYES'] = (
    "In 1856 William Henry Perkin, an eighteen-year-old student of August Wilhelm von Hofmann in London, tried to make "
    "quinine from coal-tar chemicals and found a purple instead. He patented it and built a works with his father and "
    "brother, and his mauve became the fashion colour of 1858 and 1859. Coal tar, the waste of the gasworks, turned out "
    "to hold a whole rainbow: magenta, aniline blues and blacks, and in 1868 Carl Graebe and Carl Liebermann made "
    "alizarin, the red of madder, after which the madder fields of France and the Netherlands went out of business "
    "within a few years. Adolf von Baeyer synthesised indigo, and from 1897 synthetic indigo was sold at a price the "
    "plantations could not match. The German dye firms built laboratories of their own, and their dyes led into "
    "medicine: Paul Ehrlich's search for stains that would mark and kill only germs led to Salvarsan in 1909, and "
    "Prontosil, the first of the sulfa drugs, was a red dye found to cure bacterial infections in the Bayer laboratories of IG Farben in 1932.",
    '"A new colouring matter for dyeing with a lilac or purple colour stuffs of silk, cotton, wool, or other '
    'materials." - William Henry Perkin, patent of 1856',
    "Opens the Dyestuffs Laboratory and the Greenford Dye Works, and the way from dyes to medicine leads on to "
    "Antibiotics.")
TT['TECH_HZ_SYNTHETIC_FIBERS'] = (
    "The first artificial fibres were remade from cellulose: Hilaire de Chardonnet's artificial silk was shown at the "
    "Paris Exposition of 1889, and viscose rayon followed. The first fibre built wholly from laboratory chemicals came "
    "out of the research department of a chemical conglomerate. At DuPont, Wallace Carothers and his team studied how "
    "small molecules join into long chains, and in 1935 they made nylon 6,6. Nylon went on sale as toothbrush bristles "
    "in 1938 and as women's stockings in May 1940, and during the Second World War it went into parachutes, tyre cords "
    "and ropes instead. In Britain John Rex Whinfield and James Tennant Dickson patented polyester in 1941; acrylics, "
    "spandex and the aramid fibre Kevlar followed. Synthetic fibres do not rot, need neither flock nor field, and can "
    "be spun to any length and thickness; today polyester alone makes up more than half of all the fibre the world "
    "produces. Fibres strong enough for ropes and armour also opened the way to fibre-reinforced composites.",
    '"The polyamide fabric was found to have far better elastic recovery than natural silk." - Wallace Carothers, '
    'patent of 1938',
    "Opens the Polyester Plant, which makes cloth without wool or cotton, makes every city a little happier, and leads "
    "on to Composites.")
TT['TECH_HZ_SMART_FABRICS'] = (
    "Smart fabrics, or electronic textiles, are cloths that sense, signal or respond. Conductive yarns of metal-coated "
    "or carbon-loaded fibre can be woven, knitted or embroidered into circuits, optical fibres can carry light through "
    "the cloth, and threads can hold sensors for heartbeat, breathing, strain and temperature. An early landmark was "
    "the Wearable Motherboard developed at the Georgia Institute of Technology in the late 1990s with military funding: "
    "a shirt woven with optical and conductive fibres that could report a soldier's wound and vital signs. Since then "
    "such textiles have been made into heated garments, pressure-mapping bed sheets, protective suits for firefighters "
    "and garments that watch over patients at home. Technical textiles of every kind, from the geotextiles under roads "
    "to the layered suits of astronauts, are now a large part of the industry. Smart fabrics join the old craft of the "
    "loom to flash memory and the new biomaterials, and they lead on to computers worn as part of the clothing.",
    '"The most profound technologies are those that disappear. They weave themselves into the fabric of everyday life '
    'until they are indistinguishable from it." - Mark Weiser, 1991',
    "Opens the Smart Textile Laboratory and leads on to Wearable Computers.")

# tech -> (icon subject, icon brief)
TA = {
    'TECH_HZ_SPINNING': ('drop spindle with thread',
        'A wooden drop spindle hanging upright, a round reddish clay whorl near its lower end, a strand of creamy '
        'white thread running up from it to a tuft of fleece. Warm wood brown, terracotta and cream on a dark blue '
        'background; one bold object.'),
    'TECH_HZ_DYEING': ('dyed hank lifted from a vat',
        'A hank of yarn lifted on a stick out of a round wooden dye vat, the yarn turning from green to deep indigo '
        'blue as it meets the air, drops falling back. Indigo blue, wood brown and a touch of madder red; bold shapes.'),
    'TECH_HZ_SPINNING_WHEEL': ('great wheel spinning wheel',
        'A medieval spinning wheel seen from the side: a large spoked wooden wheel on a slanted bench, a driving band '
        'running to a small spindle, a length of thread. Honey-coloured wood and cream thread on a dark green '
        'background.'),
    'TECH_HZ_JACQUARD_LOOM': ('chain of punched cards',
        'A folding chain of stiff buff punched cards with rows of round holes, draped over a brass cylinder, a few '
        'coloured silk threads running out below. Buff, brass and crimson silk on a dark background; crisp.'),
    'TECH_HZ_SYNTHETIC_DYES': ('flask of mauve',
        'A round glass laboratory flask filled with brilliant mauve-purple liquid, a strip of silk dyed the same mauve '
        'hanging over its neck. Vivid mauve, clear glass and a black background.'),
    'TECH_HZ_SYNTHETIC_FIBERS': ('spinneret with filaments',
        'A small round steel spinneret seen at an angle, a fan of fine glossy white filaments streaming out of its '
        'holes and gathering into one shining yarn. Steel grey, white and pale blue; clean industrial look.'),
    'TECH_HZ_SMART_FABRICS': ('fabric with circuit thread',
        'A square of dark woven fabric with a glowing pale-blue line of conductive thread stitched through it in a '
        'circuit pattern, ending in a tiny round sensor. Charcoal cloth, electric blue and silver.'),
}


# ------------------------------------------------------------------ XML value helpers (QF pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):             # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                      # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                            # PrereqBonuses: an OR list, continuous
    return ('raw', [('Bonus', b) for b in items])


def bonus_commerce100(pairs):                   # flat commerce in hundredths per bonus the city has
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', h)]) for b, h in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def tech_commerce(pairs):                       # TechCommerceChanges: hundredths of flat commerce once the tech is known
    return ('raw', [('TechCommerceChange', [('TechType', t), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for t, c in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specialists(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def flammable(n):
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', n)])])


def culture(n):                                 # culture that doubles after 1000 years, as most core Earth wonders do
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


WEAVING = ['BUILDING_WEAVER', 'BUILDING_FACTORY_CLOTH', 'BUILDING_TEXTILE_MANUFACTURING_DISTRICT']   # the live weaving chain
RAW_FIBRES = ['BONUS_WOOL', 'BONUS_FLAX', 'BONUS_HEMP', 'BONUS_COTTON', 'BONUS_HEMP_FIBERS', 'BONUS_COTTON_FIBERS']
SPUN = ['BONUS_WOOL', 'BONUS_FLAX_FIBERS', 'BONUS_HEMP_FIBERS', 'BONUS_COTTON_FIBERS', 'BONUS_SILK_FIBERS']

# ------------------------------------------------------------------ THE TABLE of buildings
# key = Type without BUILDING_; kind REG / WW / NW; sizes = iCost Size/Count/Materials/Complexity ratings;
# gates / eff = ordered (tag, value) lists; gp = (great person unit, points) or None; props = per-turn property sources;
# short = one-line effect for the hand-back table.
SPEC = []


def S(**k):
    k.setdefault('obsolete', None)
    k.setdefault('gates', [])
    k.setdefault('gp', None)
    k.setdefault('props', [])
    k.setdefault('flam', 0)
    SPEC.append(k)


# ---- Spinning (Ancient)
S(key='HZ_SPINNERS_WORKSHOP', kind='REG', name="Spinners' Workshop", tech='TECH_HZ_SPINNING', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), obsolete='TECH_RAPID_PROTOTYPING',
  gates=[('PrereqBonuses', bonus_or(RAW_FIBRES))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1)),
       ('BonusCommercePercentChanges', bonus_commerce100([(b, (100,)) for b in ('BONUS_WOOL', 'BONUS_FLAX', 'BONUS_HEMP', 'BONUS_COTTON')]))],
  flav=[('PRODUCTION', 2), ('GOLD', 2)], flam=1,
  short='+1 production, +1 gold, +1 gold each with Wool, Flax, Hemp, Cotton; needs a raw fibre')

# ---- Dyeing (Ancient)
S(key='HZ_DYEHOUSE', kind='REG', name='Dyehouse', tech='TECH_HZ_DYEING', adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), obsolete='TECH_RAPID_PROTOTYPING',
  gates=[('Bonus', 'BONUS_DYE'), ('PrereqBonuses', bonus_or(['BONUS_CLOTH', 'BONUS_WOOL', 'BONUS_SILK_FIBERS']))],
  eff=[('iHealth', -1), ('CommerceChanges', commerce(2, 0, 1)),
       ('BonusHappinessChanges', bonus_happy([('BONUS_CLOTHING', 1)]))],
  props=[('WATER_POLLUTION', 3)], flav=[('CULTURE', 2), ('GOLD', 2)],
  short='+2 gold, +1 culture, +1 happy with Clothing, -1 health, water pollution; needs Dye + cloth/fibre')
S(key='HZ_PARACAS_MANTLES', kind='WW', name='Paracas Mantles', tech='TECH_HZ_DYEING', adv='ADVISOR_CULTURE',
  sizes=(1, 0, 1, 2),
  gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DYEHOUSE']))],
  eff=culture(4) + [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DYEHOUSE', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 2)], flav=[('CULTURE', 7)], nuke=True,
  short='+4 culture (doubles), +1 culture on every Dyehouse, 2 Great Artist points, tourism')

# ---- Spinning Wheel (Medieval)
S(key='HZ_CLOTHIERS_HOUSE', kind='REG', name="Clothier's House", tech='TECH_HZ_SPINNING_WHEEL', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), obsolete='TECH_ASSEMBLY_LINE',
  gates=[('PrereqBonuses', bonus_or(['BONUS_WOOL', 'BONUS_CLOTH'])),
         ('PrereqOrBuildings', blist(['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']))],
  eff=[('CommerceChanges', commerce(3)), ('SpecialistCounts', specialists([('MERCHANT', 1)])),
       ('BonusCommercePercentChanges', bonus_commerce100([('BONUS_WOOL', (100,)), ('BONUS_CLOTH', (100,))]))],
  flav=[('GOLD', 4)],
  short='+3 gold, Merchant slot, +1 gold each with Wool and Cloth; needs wool or cloth and a Trading Post')
S(key='HZ_FULLING_MILL', kind='REG', name='Fulling Mill', tech='TECH_HZ_SPINNING_WHEEL', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), obsolete='TECH_ASSEMBLY_LINE',
  gates=[('bRiver', 1), ('PrereqBonuses', bonus_or(['BONUS_WOOL', 'BONUS_CLOTH']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1))],
  props=[('WATER_POLLUTION', 2)], flav=[('PRODUCTION', 4)],
  short='+2 production, +1 gold, water pollution; needs a river and wool or cloth')
S(key='HZ_YPRES_CLOTH_HALL', kind='WW', name='Ypres Cloth Hall', tech='TECH_HZ_SPINNING_WHEEL', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CLOTHIERS_HOUSE']))],
  eff=[('iTradeRoutes', 2), ('CommerceChanges', commerce(4, 0, 3)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 7), ('CULTURE', 2)], nuke=False,
  short='+2 trade routes, +4 gold, +3 culture (doubles), 2 Great Merchant points, tourism')

# ---- Jacquard Loom (Industrial)
S(key='HZ_JACQUARD_WEAVING_SHED', kind='REG', name='Jacquard Weaving Shed', tech='TECH_HZ_JACQUARD_LOOM',
  adv='ADVISOR_ECONOMY', sizes=(2, 1, 1, 2),
  gates=[('PrereqBonuses', bonus_or(SPUN)), ('PrereqOrBuildings', blist(WEAVING))],
  eff=[('CommerceChanges', commerce(3, 0, 2)),
       ('BonusCommercePercentChanges', bonus_commerce100([('BONUS_SILK_FIBERS', (200,))]))],
  flav=[('GOLD', 3), ('CULTURE', 2)], flam=5,
  short='+3 gold, +2 culture, +2 gold with Silk Fibers; needs spun fibre and the weaving chain; never obsolete')
S(key='HZ_PATTERN_CARD_STUDIO', kind='REG', name='Pattern Card Studio', tech='TECH_HZ_JACQUARD_LOOM',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_PAPER'), ('PrereqInCityBuildings', blist(['BUILDING_HZ_JACQUARD_WEAVING_SHED']))],
  eff=[('CommerceChanges', commerce(0, 3, 1)), ('SpecialistCounts', specialists([('ARTIST', 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('CULTURE', 2)], flam=5,
  short='+3 research, +1 culture, Artist slot, education; needs Paper and a Jacquard Weaving Shed')
S(key='HZ_CROIX_ROUSSE', kind='WW', name='Croix-Rousse Silk Quarter', tech='TECH_HZ_JACQUARD_LOOM', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqBonuses', bonus_or(['BONUS_SILK_FIBERS', 'BONUS_SILK'])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_JACQUARD_WEAVING_SHED']))],
  eff=[('CommerceChanges', commerce(6, 0, 4)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('FreeSpecialistCounts', free_specialists([('ARTIST', 2)])),
       ('BonusCommercePercentChanges', bonus_commerce100([('BONUS_SILK_FIBERS', (500,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('GOLD', 6), ('CULTURE', 4)], nuke=False,
  short='+6 gold, +4 culture (doubles), 2 free Artists, +5 gold with Silk Fibers, 2 Great Engineer points')

# ---- Synthetic Dyes (Industrial)
S(key='HZ_DYESTUFFS_LABORATORY', kind='REG', name='Dyestuffs Laboratory', tech='TECH_HZ_SYNTHETIC_DYES',
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 2),
  gates=[('Bonus', 'BONUS_CHEMICALS'), ('PrereqBonuses', bonus_or(['BONUS_COAL', 'BONUS_PETROLEUM_PRODUCTS']))],
  eff=[('iHealth', -1), ('CommerceChanges', commerce(2, 6)), ('SpecialistCounts', specialists([('SCIENTIST', 1)])),
       ('TechCommerceChanges', tech_commerce([('TECH_ANTIBIOTICS', (0, 300))]))],
  props=[('EDUCATION', 3), ('WATER_POLLUTION', 3)], flav=[('SCIENCE', 5), ('GOLD', 1)], flam=10,
  short='+2 gold, +6 research (+3 more with Antibiotics), Scientist slot, education, -1 health, water pollution')
S(key='HZ_GREENFORD_DYE_WORKS', kind='WW', name='Greenford Dye Works', tech='TECH_HZ_SYNTHETIC_DYES', adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('Bonus', 'BONUS_CHEMICALS'),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_DYESTUFFS_LABORATORY']))],
  eff=[('CommerceChanges', commerce(5, 5, 2)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_DYE', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DYESTUFFS_LABORATORY', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('WATER_POLLUTION', 3)], flav=[('SCIENCE', 6), ('GOLD', 3)], nuke=False,
  short='+5 gold, +5 research, +2 culture, two Dye, +2 research on every Dyestuffs Laboratory, 2 Great Scientist points')
S(key='HZ_TEXTILE_INSTITUTE', kind='NW', name='The Textile Institute', tech='TECH_HZ_SYNTHETIC_DYES', adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_DYEHOUSE', 3), ('BUILDING_HZ_JACQUARD_WEAVING_SHED', 2)]))],
  eff=[('CommerceChanges', commerce(0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SPINNERS_WORKSHOP', (1,)), ('BUILDING_HZ_DYEHOUSE', (1, 0, 1)),
                                              ('BUILDING_HZ_JACQUARD_WEAVING_SHED', (2, 0, 1))]))],
  gp=('UNIT_MERCHANT', 2), props=[('EDUCATION', 5)], flav=[('GOLD', 6), ('SCIENCE', 2)], nuke=False,
  short='capstone: +1 gold on every Spinners\' Workshop, +1 gold +1 culture on every Dyehouse, +2 gold +1 culture '
        'on every Jacquard Weaving Shed; +3 research, education, 2 Great Merchant points; needs 3 Dyehouses and 2 '
        'Jacquard Weaving Sheds (scaled with map size)')

# ---- Synthetic Fibers (Atomic)
S(key='HZ_POLYESTER_PLANT', kind='REG', name='Polyester Plant', tech='TECH_HZ_SYNTHETIC_FIBERS', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 1, 1),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_PETROLEUM_PRODUCTS'), ('PrereqBonuses', bonus_or(['BONUS_CHEMICALS'])),
         ('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('iHealth', -1), ('CommerceChanges', commerce(3)), ('ExtraFreeBonuses', free_bonus([('BONUS_CLOTH', 1)])),
       ('BonusHappinessChanges', bonus_happy([('BONUS_CLOTHING', 1)]))],
  props=[('AIR_POLLUTION', 5)], flav=[('PRODUCTION', 3), ('GOLD', 2)], flam=5,
  short='makes Cloth, +3 gold, +1 happy with Clothing, -1 health, air pollution; needs power, a Factory, Petroleum Products, Chemicals')

# ---- Smart Fabrics (Information)
S(key='HZ_SMART_TEXTILE_LAB', kind='REG', name='Smart Textile Laboratory', tech='TECH_HZ_SMART_FABRICS',
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_MICROCHIPS'), ('PrereqBonuses', bonus_or(['BONUS_CLOTH', 'BONUS_NYLON', 'BONUS_KEVLAR']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(3, 6)), ('SpecialistCounts', specialists([('ENGINEER', 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('GROWTH', 2)],
  short='+3 gold, +6 research, +1 health, Engineer slot, education; needs power, Microchips and cloth/nylon/kevlar')

# ------------------------------------------------------------------ building texts: key -> (pedia, strategy)
T = {}
T['HZ_SPINNERS_WORKSHOP'] = (
    "For thousands of years thread was made by hand with spindle and distaff, at home, in the yard and on the way to "
    "market, and in many places spinners gathered to work together in a shared room or courtyard. Wool was combed or "
    "carded first, flax was retted, beaten and hackled to free its long fibres, and cotton was cleaned and bowed. A "
    "good spinner judged the twist by feel and could spin thread fine enough for the best linen, but the work was slow, "
    "and a single loom kept several spinners busy. Spun thread, wound into balls or skeins, was traded as a good in its "
    "own right. Its makers were mostly women, and the English words spinster and distaff side still carry their memory.",
    "Build it where raw wool, flax, hemp or cotton is at hand: it adds a little production and turns each of those "
    "fibres into gold.")
T['HZ_DYEHOUSE'] = (
    "A dyehouse was a place of vats, fires and running water. Cloth or yarn was scoured, soaked in a mordant such as "
    "alum and boiled with madder, weld or other dyestuffs; for blue it was dipped again and again in a fermenting vat of "
    "woad or indigo and hung up to turn blue in the air. A master dyer guarded his recipes, for the same plants could "
    "give a dull or a brilliant colour depending on the water, the mordant and the timing. The work needed great "
    "quantities of water and fuel and left a stinking, coloured runoff, so towns kept their dyers by running water at "
    "the edge of the streets, as medieval Florence did on the Corso dei Tintori near the Arno. Dyers often formed a guild of their own, and dyed cloth "
    "sold for far more than undyed.",
    "Needs Dye and cloth or fibre: it brings gold and culture and lets clothing make people happy, at the price of some "
    "unhealthy, polluted water.")
T['HZ_PARACAS_MANTLES'] = (
    "On the Paracas peninsula of southern Peru the archaeologist Julio C. Tello and his team excavated, from 1927, a "
    "great cemetery at Wari Kayan with more than 400 mummy bundles, each body wrapped in many layers of cloth. Buried "
    "about two thousand years ago and preserved by the dry desert, the textiles have kept their colours. The finest are "
    "large mantles of cotton cloth embroidered with dyed camelid wool in reds, blues, yellows and greens, covered with "
    "repeated figures of birds, animals, plants and masked, flying beings. Each needed fibre spun to a fine thread, many "
    "dye baths and months of skilled needlework, and the mantles were wrapped around the dead as offerings. Many are "
    "now in the national archaeological museum in Lima and in museums abroad.",
    "A wonder of colour for a city with a Dyehouse: culture, Great Artist points and visitors, and every Dyehouse in "
    "your empire produces a little more culture.")
T['HZ_CLOTHIERS_HOUSE'] = (
    "In late medieval England and Flanders much cloth was made not in the towns but in the villages, under the "
    "putting-out system. A clothier, a merchant and manufacturer in one, bought wool, gave it out to families who spun "
    "and wove it at home, paid them by the piece, sent the cloth to fullers and dyers, and sold it in the cloth halls "
    "and to exporters. The richest clothiers built fine timber-framed houses and great churches; Paycocke's House at "
    "Coggeshall in Essex, built around 1500 for a family of clothiers, still stands, and wool towns such as Lavenham in "
    "Suffolk are full of them. The system let cloth-making grow far beyond what the town guilds allowed, gave country "
    "families a second income, and gathered the capital and skills that the factories would later put under one roof.",
    "A merchant's house for cities with wool or cloth and a Trading Post: it brings gold, a Merchant specialist, and "
    "more gold from wool and cloth.")
T['HZ_FULLING_MILL'] = (
    "Woollen cloth comes off the loom loose and open. Fulling soaks and beats it, traditionally with urine or fuller's "
    "earth, until the fibres felt together into a dense, warm and weatherproof cloth. The Romans did it by treading the "
    "cloth in tubs. In medieval Europe the work was handed to water: a waterwheel lifted heavy wooden hammers, the "
    "fulling stocks, that pounded the cloth in a trough. Fulling mills spread across England in the twelfth and "
    "thirteenth centuries, and the historian Eleanora Carus-Wilson called their coming an industrial revolution of the "
    "thirteenth century, because the cloth trade followed them out of the old towns of the plains into the valleys of "
    "fast streams in the north and west.",
    "Needs a river and wool or cloth: a water-driven workplace that adds production and a little gold, with some "
    "polluted water.")
T['HZ_YPRES_CLOTH_HALL'] = (
    "The Cloth Hall of Ypres (Ieper) in Flanders was one of the largest commercial buildings of the Middle Ages. Built "
    "between about 1200 and 1304 on the market square, its front stretched some 125 metres, with a belfry about 70 "
    "metres tall at its centre that kept the town's charters and bells. Cloth woven in Ypres from English wool was "
    "inspected, stored and sold there, and merchants from much of Europe came to buy it at the fairs of Flanders. The "
    "hall was shelled to ruins in the First World War and rebuilt between 1933 and 1967. Its belfry is one of the "
    "Belfries of Belgium and France on the UNESCO World Heritage list.",
    "The great market hall of medieval cloth: for a large city with a Clothier's House it brings trade routes, gold, "
    "culture and Great Merchant points.")
T['HZ_JACQUARD_WEAVING_SHED'] = (
    "Fitted with a Jacquard head, a loom could weave any figure its cards described, and pattern-woven silks, damasks, "
    "furnishing fabrics and shawls that had once been luxuries for courts became goods for the middle classes. A "
    "weaving shop held one or more such looms, each topped by the tall Jacquard machine with its hooks, needles and "
    "turning card cylinder, and the long chain of cards hanging behind it. In Lyon the looms stood in the weavers' own "
    "homes, the family working together while children wound the bobbins; in Britain power-driven Jacquard looms filled "
    "the weaving sheds of Macclesfield, Coventry and Paisley. Jacquard looms, controlled electronically since the late "
    "twentieth century, still weave patterned fabrics, labels and upholstery today.",
    "The figured-cloth workshop that never goes out of date: it needs the city's weaving and wool, flax, hemp, cotton or "
    "silk fibre, and pays most with silk.")
T['HZ_PATTERN_CARD_STUDIO'] = (
    "Before a Jacquard loom could weave a figure, someone had to turn the design into holes. The designer's drawing was "
    "enlarged onto squared paper, in which every square stood for one crossing of warp and weft, and a reader then went "
    "through it line by line while a card cutter punched the holes, one card for every pass of the shuttle. A complex "
    "silk could need thousands of cards: the silk portrait of Jacquard woven by Michel-Marie Carquillat in Lyon in 1839 "
    "is said to have needed some 24,000. Charles Babbage hung a copy in his drawing room and used it to explain how his "
    "Analytical Engine would follow a chain of instructions. The work joined the eye of the artist to the patience of "
    "the clerk.",
    "Built beside a Jacquard Weaving Shed and supplied with Paper, it adds research, culture, an Artist slot and "
    "education.")
T['HZ_CROIX_ROUSSE'] = (
    "The Croix-Rousse is the hill of Lyon where the silk weavers, the canuts, lived and worked in the nineteenth "
    "century. Its tall houses, many built in the early nineteenth century, have very high ceilings and large windows so "
    "that Jacquard looms would fit and the weavers would have light, and covered passages called traboules cut through "
    "the blocks down the slope. In November 1831 the canuts rose under the banner \"Live working or die fighting\" after "
    "the merchants refused to honour an agreed minimum price for their work, and held the city for several days; they "
    "rose again in 1834. Weaving went on in the quarter into the twentieth century, and some of its workshops can still "
    "be visited.",
    "The home of the silk weavers: a large city with a Jacquard Weaving Shed and silk gets free Artists, much gold from "
    "silk fibre, culture and Great Engineer points.")
T['HZ_DYESTUFFS_LABORATORY'] = (
    "The synthetic dye industry is often called the first science-based industry. A new dye could not be found by craft "
    "experience; it had to be designed, made and tested by trained chemists, and the German dye firms that rose after "
    "1860 hired university chemists in numbers and gave them laboratories inside the works. By the end of the century "
    "they ran some of the earliest industrial research laboratories, where teams made and tried thousands of compounds, "
    "tested their colour, fastness and price on wool, cotton and silk, and patented what they found. The same chemists "
    "and the same chemicals carried the firms into photography, explosives and medicines; Bayer, a dye maker, began "
    "selling aspirin in 1899. The research laboratory itself became the model for the chemical, electrical and "
    "pharmaceutical companies of the next century.",
    "Needs Chemicals and coal or petroleum products: a laboratory that brings research and a Scientist slot and grows "
    "more valuable once Antibiotics are known.")
T['HZ_GREENFORD_DYE_WORKS'] = (
    "After discovering mauve in 1856, the eighteen-year-old William Henry Perkin left his studies and, with the savings "
    "of his father George and the help of his brother Thomas, built a factory at Greenford Green, west of London, "
    "beside the Grand Junction Canal. Nobody had made such a chemical on an industrial scale before, so the Perkins had "
    "to work out much of the plant themselves, from making nitrobenzene and aniline out of benzene to the methods that "
    "fixed the new colour on cotton as well as silk. From December 1857 the works supplied mauve to the silk dyers, and "
    "soon it was the fashion. Perkin added other colours, among them alizarin red, and sold the works in 1874 to give "
    "himself to research. It is where the synthetic dye industry began.",
    "A wonder of the chemical age for a large city with a Dyestuffs Laboratory: research, gold, free Dye, Great "
    "Scientist points, and more research in every Dyestuffs Laboratory.")
T['HZ_TEXTILE_INSTITUTE'] = (
    "The Textile Institute was founded in Manchester in 1910 to give the textile trades what the older professions "
    "already had: a body to set standards, examine and qualify its members and publish research. It began with about "
    "two hundred members and started its Journal of the Textile Institute in its first year. A Royal Charter followed "
    "in 1925, which made it an authority for the technical and trade standards of the industry. It brought spinners, "
    "weavers, dyers, chemists and engineers together at a time when science was reshaping every part of the trade, "
    "from mercerised cotton and synthetic dyes to the first artificial fibres, and it has since grown into an "
    "international society with members in dozens of countries.",
    "The crown of the Loom: once you own several Dyehouses and Jacquard Weaving Sheds it raises the gold and culture of "
    "every Spinners' Workshop, Dyehouse and Jacquard Weaving Shed you own, and adds research and education.")
T['HZ_POLYESTER_PLANT'] = (
    "Polyester fibre was invented in 1941 by John Rex Whinfield and James Tennant Dickson, chemists of the Calico "
    "Printers' Association in Manchester, who followed up the earlier work of Wallace Carothers and made polyethylene "
    "terephthalate from chemicals of the coal and oil industries. A polyester plant melts the polymer and forces it "
    "through the fine holes of a spinneret; the filaments are stretched to line up their molecules and then cut into "
    "staple or wound as continuous yarn. Mass production began after the Second World War in Britain and the United "
    "States. Blended with cotton, polyester gave the wash-and-wear and permanent-press clothes of the 1950s and 1960s, "
    "and it has since become the most produced fibre in the world.",
    "A powered plant beside a Factory that makes Cloth from petroleum, so a city can have cloth without wool or cotton; "
    "cheap clothing also makes people happier.")
T['HZ_SMART_TEXTILE_LAB'] = (
    "Smart textile laboratories bring together weavers, knitters, electrical engineers and materials scientists. Their "
    "work begins with the yarn: fibres coated with silver or copper, polymers loaded with carbon, optical fibres fine "
    "enough to weave. From these they build fabrics with circuits, antennas, heating elements and sensors for pressure, "
    "strain, heartbeat and breathing, and then comes the hard part, making them survive bending, sweat and the washing "
    "machine. University and industrial laboratories in North America, Europe and Asia have developed such fabrics for "
    "medical monitoring, for protective clothing for soldiers and firefighters, for sportswear and for the seats and "
    "furnishings of cars and homes.",
    "Needs power, Microchips and cloth, nylon or kevlar: research, some gold, an Engineer slot and better health from "
    "clothes that watch over their wearers.")

# ------------------------------------------------------------------ art: key -> (icon subject, icon brief, splash brief or None)
A = {}
A['HZ_SPINNERS_WORKSHOP'] = ('spinner with distaff and spindle',
    'A woman in a plain wool dress seated on a low stool in a sunny mud-brick courtyard, a distaff of creamy fleece under '
    'her arm and a drop spindle twirling below her hand; baskets of fleece and balls of thread beside her. Warm ochre, '
    'cream and brown.', None)
A['HZ_DYEHOUSE'] = ('dye vats with coloured cloth',
    'A riverside workshop yard with three large round dye vats steaming, lengths of cloth in indigo blue, madder red and '
    'weld yellow hanging on poles to dry, a dyer with blue-stained arms lifting a hank on a stick; the river runs '
    'coloured below. Strong blue, red and yellow on earthy brown.', None)
A['HZ_PARACAS_MANTLES'] = ('embroidered Paracas mantle figure',
    'A large ancient Peruvian textile in the Paracas Necropolis style: a deep red cotton ground embroidered in rows with '
    'repeated stylised masked flying figures holding staffs, worked in dark blue, gold, green and pink camelid wool, '
    'with a patterned border. Flat, rich colour; the icon shows one embroidered figure.',
    'A desert headland on the coast of southern Peru at dawn, the pale sand of the Paracas peninsula behind; in the '
    'foreground archaeologists of the 1920s in hats carefully unfold a huge embroidered mantle beside a large '
    'cloth-wrapped mummy bundle, its rows of colourful masked flying figures glowing red, blue and gold against the '
    'sand. Calm, reverent, warm light; no text.')
A['HZ_CLOTHIERS_HOUSE'] = ('timber-framed clothier house with wool bale',
    'A handsome late-medieval English timber-framed house with close-set carved oak studs and an overhanging upper '
    'storey, a cart loaded with wool bales and folded cloth at the door, a merchant in a fur-trimmed gown counting '
    'coins. Oak brown, white plaster and red cloth.', None)
A['HZ_FULLING_MILL'] = ('fulling stocks driven by a waterwheel',
    'A stone mill on a fast stream with a wooden waterwheel; inside, seen through the open side, two heavy wooden '
    'hammers driven by a cam shaft pound a length of wet wool cloth in a trough. Green hills, grey stone, brown wood, '
    'white water.', None)
A['HZ_YPRES_CLOTH_HALL'] = ('Ypres Cloth Hall belfry',
    'The Cloth Hall of Ypres in Flanders: a very long Gothic stone hall with rows of pointed arched windows and a '
    'steep slate roof, a tall square belfry with four corner turrets in the middle. Grey-gold stone, slate blue roof; '
    'the icon shows the belfry and part of the long front.',
    'The market square of Ypres around 1300: the immense Gothic cloth hall stretches across the picture with its '
    'central belfry, its arcades open; merchants in medieval dress unload bales of English wool and bolts of red and '
    'blue cloth from carts, cloth inspectors check a length held up to the light, banners of Flanders hang from the '
    'windows. Busy, bright, late afternoon light; no text.')
A['HZ_JACQUARD_WEAVING_SHED'] = ('Jacquard loom with card chain',
    'A tall wooden hand loom topped by a Jacquard machine: a box of hooks above, a long looped chain of punched cards '
    'hanging down behind, a length of red and gold patterned silk on the cloth beam in front. Dark wood, buff cards, '
    'crimson and gold silk.', None)
A['HZ_PATTERN_CARD_STUDIO'] = ('punched card on squared design paper',
    'A designer\'s table: a large sheet of squared point paper painted with a coloured flower pattern square by square, '
    'a stack of buff punched cards and a hand punch beside it, a brass lamp. Buff, ink black and soft floral colours.', None)
A['HZ_CROIX_ROUSSE'] = ('tall canut house with big windows',
    'A tall plain Lyon apartment house of the 1830s on a hillside, its many storeys marked by unusually tall windows, '
    'the silhouette of a Jacquard loom visible in one lit window. Ochre and cream stucco, slate grey shutters.',
    'The slopes of the Croix-Rousse in Lyon in the 1830s: tall ochre and cream houses with very tall windows step down '
    'the hill towards the river Saone; through the open windows Jacquard looms with hanging card chains and families '
    'at work; in the street below a weaver carries a bolt of shimmering silk wrapped in cloth out of the dark arch of a '
    'covered passage. Warm evening light; no text.')
A['HZ_DYESTUFFS_LABORATORY'] = ('test tubes of bright dyes',
    'A wooden rack of glass test tubes filled with vivid synthetic colours - magenta, violet, emerald, scarlet - in front '
    'of small dyed swatches of silk and a brass balance. Glass, bright dye colours on dark wood.', None)
A['HZ_GREENFORD_DYE_WORKS'] = ('mauve-stained factory with chimney',
    'A small Victorian brick dye works with one tall chimney beside a canal, a barge moored at its wharf, a skein of '
    'mauve silk drawn large in the foreground. Red brick, canal green, mauve.',
    'Greenford Green west of London in 1858: a modest red-brick chemical works with a tall chimney and wooden sheds '
    'beside the Grand Junction Canal, a horse-drawn barge at the wharf; in the yard a very young chemist in a dark coat '
    'holds up a length of brilliant mauve silk for a group of workers, carboys and barrels around them. Grey sky, '
    'smoke, the mauve the only vivid colour; no text.')
A['HZ_TEXTILE_INSTITUTE'] = ('institute crest of spindle, shuttle and flask',
    'A dignified emblem: a shield bearing a spindle, a weaver\'s shuttle and a chemist\'s flask crossed, framed by a '
    'wreath of cotton bolls. Deep blue, gold and white.',
    'A wood-panelled lecture room in Manchester around 1910: men and women of the textile trades in Edwardian dress '
    'listen as a lecturer demonstrates a testing machine for yarn strength; on the tables lie samples of dyed cloth, '
    'cotton bolls and microscopes, and through the tall window rise the chimneys of the cotton mills. Warm lamplight; '
    'no text.')
A['HZ_POLYESTER_PLANT'] = ('spinneret pouring white filaments',
    'An industrial plant hall: a steel melt-spinning column from which a curtain of fine white filaments falls onto '
    'rows of spinning bobbins, pipes and gauges around it. Steel grey, white and blue light.', None)
A['HZ_SMART_TEXTILE_LAB'] = ('shirt with glowing circuit threads',
    'A sleeveless shirt on a laboratory mannequin, woven with fine glowing blue conductive threads running in a grid to '
    'a small sensor on the chest, a laptop with a heartbeat trace beside it. Charcoal, electric blue, white.', None)

# ------------------------------------------------------------------ re-home proposals (rehome_check.py verdicts, 2026-11-14)
REHOME = [
    ('BUILDING_FACTORY_DYE', 'building', 'TECH_ASSEMBLY_LINE', 'TECH_HZ_SYNTHETIC_DYES',
     'The industrial dye factory IS the synthetic-dye industry (coal-tar dyes made in a powered factory). '
     'rehome_check.py: VERDICT SAFE-SAME (column 65 -> 65, nothing stranded).'),
    ('BUILDING_FACTORY_NYLON', 'building', 'TECH_POLYMERIZATION', 'TECH_HZ_SYNTHETIC_FIBERS',
     'Nylon is the first fully synthetic fibre, the subject of the technology. rehome_check.py: VERDICT SAFE-LATER '
     '(column 66 -> 79, nothing stranded; BONUS_NYLON then usable from column 79).'),
    ('BUILDING_FACTORY_KEVLAR', 'building', 'TECH_MANUFACTURING', 'TECH_HZ_SYNTHETIC_FIBERS',
     'Kevlar is an aramid synthetic fibre (1965). rehome_check.py: VERDICT SAFE-LATER (column 77 -> 79, nothing '
     'stranded).'),
]

# ------------------------------------------------------------------ great people names (unit, name, note)
GP = [
    ('UNIT_GREAT_ENGINEER', 'Huang Daopo', 'about 1245-1330; brought the cotton spinning and weaving methods of Hainan to Songjiang, Yuan China'),
    ('UNIT_GREAT_ENGINEER', 'Basile Bouchon', 'Lyon weaver who controlled a loom with a perforated paper roll in 1725'),
    ('UNIT_GREAT_ENGINEER', 'John Kay', '1704-about 1779; patented the flying shuttle in 1733'),
    ('UNIT_GREAT_ENGINEER', 'James Hargreaves', 'about 1720-1778; spinning jenny, patented 1770'),
    ('UNIT_GREAT_ENGINEER', 'Samuel Crompton', '1753-1827; spinning mule, 1779'),
    ('UNIT_GREAT_ENGINEER', 'Edmund Cartwright', '1743-1823; power loom, 1785'),
    ('UNIT_MERCHANT', 'Richard Arkwright', '1732-1792; water frame and the Cromford mill (1771), the factory system'),
    ('UNIT_SCIENTIST', 'Michel Eugene Chevreul', '1786-1889; director of dyeing at the Gobelins, law of simultaneous contrast of colours (1839)'),
    ('UNIT_SCIENTIST', 'Adolf von Baeyer', '1835-1917; synthesis and structure of indigo, Nobel Prize 1905'),
    ('UNIT_SCIENTIST', 'Wallace Carothers', '1896-1937; led the DuPont team that made nylon in 1935'),
    ('UNIT_SCIENTIST', 'Stephanie Kwolek', '1923-2014; discovered the aramid fibre Kevlar in 1965'),
    ('UNIT_ARTIST', 'Anni Albers', '1899-1994; Bauhaus weaver and textile artist'),
]

HINTS = [
    "A Spinners' Workshop pays a little gold for every raw wool, flax, hemp or cotton resource the city has, and the "
    "Dyehouse makes Clothing a source of happiness.",
    "The Textile Institute needs Dyehouses and Jacquard Weaving Sheds in your empire; the weaving sheds never go out of "
    "date, and the Institute raises the gold of every one of them.",
]


# ------------------------------------------------------------------ emit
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
    wonder = e['kind'] in ('WW', 'NW')
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if wonder:
        L += [('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1)]
    L.append(('PrereqTech', e['tech']))
    L += e['gates']
    if e['obsolete']:
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if wonder:
        L.append(('iAsset', 10 if e['kind'] == 'WW' else 8))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
        if e['nuke']:
            L.append(('bNukeImmune', 1))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 70))
    if e['flam']:
        L.append(('Properties', flammable(e['flam'])))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def bad_chars(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n[]')


def write(rel, text):
    p = os.path.join(OUT, rel)
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(p, 'w', encoding='ascii', newline='\n').write(text)


def main():
    problems = []
    if sorted(PLAN) != sorted(t[0] for t in TECHS):
        problems.append('TECHS rows differ from the plan: %s' % sorted(set(PLAN) ^ set(t[0] for t in TECHS)))
    for t in TECHS:
        pedia, quote, strat = TT[t[0]]
        for label, s in (('pedia', pedia), ('quote', quote), ('strategy', strat)):
            if bad_chars(s):
                problems.append('%s %s: bad character' % (t[0], label))
        if not 120 <= words(pedia) <= 200:
            problems.append('%s pedia %d words' % (t[0], words(pedia)))
        if len(quote) > 220:
            problems.append('%s quote %d characters' % (t[0], len(quote)))
    keys = set()
    for e in SPEC:
        k = e['key']
        if k in keys:
            problems.append('duplicate key ' + k)
        keys.add(k)
        if k not in T or k not in A:
            problems.append('%s: missing text or art' % k)
            continue
        pedia, strat = T[k]
        for label, s in (('name', e['name']), ('pedia', pedia), ('strategy', strat), ('icon', A[k][1]), ('splash', A[k][2] or '')):
            if bad_chars(s):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(pedia) <= 160:
            problems.append('%s pedia %d words' % (k, words(pedia)))
        if re.search(r'\d', strat):
            problems.append('%s strategy has a digit' % k)
        if (A[k][2] is None) != (e['kind'] == 'REG'):
            problems.append('%s: splash brief wanted exactly for wonders' % k)
    print('technologies %d, buildings %d (REG %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(e['kind'] == 'REG' for e in SPEC), sum(e['kind'] == 'WW' for e in SPEC),
        sum(e['kind'] == 'NW' for e in SPEC)))
    for e in SPEC:
        print('  %-3s %-24s %-30s %6d  pedia %3d w' % (e['kind'], e['tech'][8:], e['name'], cost(e['tech'], e['kind']),
                                                     words(T[e['key']][0])))
    for t in TECHS:
        print('  TECH %-24s pedia %3d w, quote %3d chars' % (t[0][8:], words(TT[t[0]][0]), len(TT[t[0]][1])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # techs_TL.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source'] + ['\t'.join(t) for t in TECHS]
    write('techs_%s.tsv' % B, '\n'.join(rows) + '\n')

    # buildings
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TL (round 7 "Tapestry", thread the Loom): %d buildings and wonders of fibres, cloth '
           'and dyes, generated by _work/gen_tl.py -->' % len(SPEC),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join('Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B), '\n'.join(xml))

    # game text: technologies first, then buildings
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def entry(k, v):
        return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    for t in TECHS:
        base = 'TXT_KEY_' + t[0]
        pedia, quote, strat = TT[t[0]]
        for k, v in ((base, PLAN[t[0]]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)):
            txt += entry(k, v)
    for e in SPEC:
        base = 'TXT_KEY_BUILDING_' + e['key']
        for k, v in ((base, e['name']), (base + '_PEDIA', T[e['key']][0]), (base + '_STRATEGY', T[e['key']][1])):
            txt += entry(k, v)
    txt += ['</Civ4GameText>', '']
    write(os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B), '\n'.join(txt))

    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t[0][len('TECH_HZ_'):].lower(), 'icon', TA[t[0]][0],
                               TA[t[0]][1] + ' Icon for a technology: one bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        subj, icon, splash = A[e['key']]
        rows.append('\t'.join((i, 'icon', subj, icon + ' Building button: one bold silhouette that reads at 64 pixels; no text.')))
        if splash:
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            rows.append('\t'.join((i, 'splash', e['name'], splash + ' %s splash, 720x480.' % label)))
    write('art_%s.tsv' % B, '\n'.join(rows) + '\n')

    write('rehome_%s.tsv' % B, '\n'.join(['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]) + '\n')
    write('gp_names_%s.tsv' % B, '\n'.join(['unit\tname\tnote'] + ['\t'.join(r) for r in GP]) + '\n')
    write('hints_%s.json' % B, json.dumps(HINTS, indent=2) + '\n')
    print('written: techs, building XML, game text, art (%d rows), rehome, gp names, hints' % (len(rows) - 1))
    if '--table' in sys.argv:
        for e in SPEC:
            print('| %s | %s | %s | %s |' % (e['name'], e['kind'], PLAN[e['tech']]['name'], e['short']))


if __name__ == '__main__':
    main()
