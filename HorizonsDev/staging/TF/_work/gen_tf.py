# -*- coding: ascii -*-
"""Generator for Horizons batch TF (round 7 "Tapestry"): the Furrow - farming.

    python gen_tf.py

ONE table (TECHS, SPEC, REHOME, GP, HINTS below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_TF_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_TF_CIV4GameText.xml   (technologies and buildings)
  techs_TF.tsv, art_TF.tsv, rehome_TF.tsv, gp_names_TF.tsv, hints_TF.json
Edit here, then re-run; do not hand-edit the generated files. verify_tf.py checks the result.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TF))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())

# cost columns of the plan (content\r7\TECH_PLAN_R7.tsv, column cost_col) - the house cost table is read at these
PLAN = {}
for line in open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = line.split('\t')
    if len(c) > 7 and c[0] == 'TF':
        PLAN[c[1]] = {'name': c[2], 'era': c[3], 'cost_col': int(c[7])}

MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def cost(tech, kind):
    return COST_BASE[PLAN['TECH_HZ_' + tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]))


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                          # PrereqBonuses: any one of these, CONTINUOUS requirement
    return ('raw', [('Bonus', b) for b in items])


def terrains(ts):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in ts])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', h)]) for b, h in pairs])


def bonus_yield(pairs):
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', yields(*y))]) for b, y in pairs])


def bonus_commerce100(pairs):                 # hundredths of commerce per bonus the city has
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def bonus_yield_mod(pairs):
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def plot_yield(pairs):
    return ('raw', [('PlotYieldChange', [('PlotType', p), ('Yields', yields(*y))]) for p, y in pairs])


def gbec(pairs):                              # GlobalBuildingExtraCommerces
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def gbpm(pairs):                              # GlobalBuildingProductionModifiers
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def amount(pairs):                            # PrereqAmountBuildings
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs, tag='SpecialistCount', count='iSpecialistCount'):
    return ('raw', [(tag, [('SpecialistType', s), (count, n)]) for s, n in pairs])


def free_specialists(pairs):
    return specialists(pairs, 'FreeSpecialistCount', 'iFreeSpecialistCount')


def unit_xp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(n):                               # culture that doubles after 1000 years, as the core Earth wonders do
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# ====================================================================================== TECHNOLOGIES
# type suffix -> advisor, flavors, effects ('' or one 'tag:value'), quote source, then the texts (pedia, quote, strategy)
TECHS = [
    dict(t='TERRACE_FARMING', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:8;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:2', eff='',
         qsrc='Psalm 104:13, King James Version (1611); text checked in Project Gutenberg ebook 8019',
         quote='"He watereth the hills from his chambers: the earth is satisfied with the fruit of thy works." - Psalm 104',
         pedia="Terrace farming turns a slope into a staircase of level fields, each held up by a wall of stone or packed "
               "earth. A terrace stops the rain from running off and carrying the soil away, holds water where the crop "
               "needs it, and lets farmers grow grain on hillsides that would otherwise feed only goats. It grew from the "
               "same skills as its neighbours: the irrigation channels of the river valleys and the dry-stone walls of the "
               "mason. Terraces appear in the Levant by the fourth millennium BC and in the highlands of Yemen early in "
               "the Bronze Age. In the Andes the Wari built them before AD 1000 and the Inca made them a work of state, "
               "with stone faces, drains and canals; in southern China and in the mountains of Luzon whole valleys were "
               "carved into rice paddies. Terraces need constant repair and many hands, so they bound villages together. "
               "The lesson they taught, that good soil can be built, kept and improved, leads on to crop rotation.",
         strat="Opens hillside storehouses and the first great terraced landscape: cities among hills can now feed and "
               "keep far more people than before."),
    dict(t='HORSE_COLLAR', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:7;FLAVOR_PRODUCTION:5;FLAVOR_MILITARY:2',
         eff='iWorkerSpeedModifier:10',
         qsrc='Job 39:19, King James Version (1611); text checked on Wikisource, Bible (King James)/Job',
         quote='"Hast thou given the horse strength? hast thou clothed his neck with thunder?" - The Book of Job',
         pedia="For most of history the plough was pulled by oxen. Horses are faster, but the old throat-and-girth "
               "harness pulled from too high a point and pressed on the windpipe. The rigid padded collar, which rests on "
               "the shoulders, was a Chinese invention: it is clearly painted in a Dunhuang cave of the late fifth century "
               "AD. It spread west and was common in Europe by the twelfth century, together with the nailed iron "
               "horseshoe, first clearly mentioned in writing around AD 900. Collar, shoe and the smith's craft put the "
               "horse in front of the heavy plough. A horse works roughly half as fast again as an ox, so a family could "
               "plough more land in the short season, and horse teams carried the harvest to more distant markets. "
               "Historians still argue how much of the growth of medieval towns this explains, but horse breeding had "
               "found a new use, and the gains fed straight into crop rotation and better farm tools.",
         strat="Workers labour faster from now on, and the Farrier turns every city with horses into a better farm "
               "and a better stable."),
    dict(t='SELECTIVE_BREEDING', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:7;FLAVOR_GOLD:3;FLAVOR_SCIENCE:4', eff='',
         qsrc='Charles Darwin, On the Origin of Species (1859), chapter I "Variation under Domestication"; text checked in '
              'Project Gutenberg ebook 1228',
         quote="\"The key is man's power of accumulative selection: nature gives successive variations; man adds them up "
               "in certain directions useful to him.\" - Charles Darwin",
         pedia="Farmers had always kept their best animals for breeding, but in eighteenth-century England it became a "
               "method. Robert Bakewell of Dishley Grange in Leicestershire, who lived from 1725 to 1795, chose sire and "
               "dam for exactly the traits he wanted and bred close relatives to fix them. His hornless New Leicester "
               "sheep, his Dishley Longhorn cattle and the black cart horse that became the Shire spread across Britain "
               "and abroad, and in 1783 he founded the Dishley Society to promote his methods. Great landowners such as "
               "Thomas Coke of Holkham showed off the new breeds and new grasses at gatherings of hundreds of farmers. "
               "With the turnip and clover rotations of Norfolk and the seed drill, these changes are remembered as the "
               "British Agricultural Revolution. Selective breeding grew out of the zoologist's natural history and repaid "
               "it: Charles Darwin opened On the Origin of Species with the work of breeders. It leads on to agricultural "
               "engineering, and two centuries later to the plant breeders of the Green Revolution.",
         strat="Opens pedigree stock farms and agricultural shows, which make livestock and wool pay, and the wonder of "
               "Holkham, which spreads them through the empire."),
    dict(t='MINERAL_FERTILIZERS', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:8;FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:2',
         eff='',
         qsrc="Jonathan Swift, Gulliver's Travels (1726), part II chapter VII (the King of Brobdingnag); text checked in "
              "Project Gutenberg ebook 829; shortened at the end, marked with three dots",
         quote="\"Whoever could make two ears of corn, or two blades of grass, to grow upon a spot of ground where only "
               "one grew before, would deserve better of mankind...\" - Jonathan Swift",
         pedia="By 1800 many of the fields of Europe were tired: manure, clover and fallow could only give back what the "
               "farm already held. In 1840 the German chemist Justus von Liebig published Organic Chemistry in its "
               "Application to Agriculture and Physiology. Plants, he argued, take nitrogen, phosphorus and potassium "
               "from the soil, and he popularised Carl Sprengel's rule that a harvest is limited by whichever nutrient is "
               "scarcest. Farmers began to buy fertility. In 1842 John Bennet Lawes patented superphosphate, made by "
               "treating phosphate with sulphuric acid, and in 1843 he opened a factory at Deptford to make it. From the 1840s ships "
               "carried guano from the Chincha Islands of Peru to Europe, until the islands were stripped bare; Chilean "
               "saltpetre and German potash followed, and the gasworks sold the ammonia of their waste liquor as "
               "sulphate of ammonia. The new trade drew on organic chemistry and the gas industry, and its nitrates also "
               "fed the makers of explosives. When the guano ran out, where nitrogen would come from became the great "
               "question of the next age.",
         strat="Opens soil laboratories that make fertilizer pay in every city, the Rothamsted Experimental Station, and "
               "the Royal Agricultural College that crowns the whole thread."),
    dict(t='NITROGEN_FIXATION', adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:7;FLAVOR_GROWTH:7;FLAVOR_SCIENCE:5;FLAVOR_MILITARY:3',
         eff='',
         qsrc='Sir William Crookes, presidential address to the British Association, Bristol, September 1898 (the wheat '
              'problem); text checked as quoted in Popular Science Monthly vol. 54, December 1898, on Wikisource',
         quote='"It is the chemist who must come to the rescue of the threatened communities. It is through the laboratory '
               'that starvation may ultimately be turned into plenty." - Sir William Crookes',
         pedia="Air is four-fifths nitrogen, yet plants cannot use it until it is fixed into compounds, a task done in "
               "nature by lightning and by bacteria in the roots of beans and clover. In 1898 William Crookes warned the "
               "British Association that the wheat-eating nations would run short of fixed nitrogen within decades, and "
               "he called on chemists to take it from the air. Fritz Haber answered in 1909: with Robert Le Rossignol he "
               "made ammonia from nitrogen and hydrogen at high pressure over a catalyst, drop by drop. Carl Bosch of BASF "
               "turned the bench apparatus into an industry, Alwin Mittasch found a cheap iron catalyst, and the first "
               "plant opened at Oppau in 1913. The same ammonia gave Germany the nitrates for its explosives in the First "
               "World War. Haber received the Nobel Prize in 1918 and Bosch in 1931. Nearly half the nitrogen in the "
               "bodies of people alive today has passed through the process, and the high-pressure chemistry it "
               "pioneered opened the way to plastics.",
         strat="Opens the ammonia synthesis plant, which makes fertilizer and the nitrates of the munitions industry, "
               "and brings the great Haber-Bosch works within reach."),
    dict(t='GREEN_REVOLUTION', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:10;FLAVOR_SCIENCE:4;FLAVOR_GOLD:2', eff='iHealth:1',
         qsrc='Norman Borlaug, Nobel Lecture "The Green Revolution, Peace, and Humanity", Oslo, 11 December 1970; wording '
              'checked as quoted in the English Wikipedia article Norman Borlaug',
         quote="\"The green revolution has won a temporary success in man's war against hunger and deprivation; it has "
               "given man a breathing space.\" - Norman Borlaug",
         pedia="In the 1960s famine seemed certain in South Asia. It was averted by a package: short-stemmed, "
               "high-yielding varieties of wheat and rice, mineral fertilizer, controlled irrigation and pesticides. "
               "Norman Borlaug had bred semi-dwarf, disease-resistant wheat in Mexico since 1944, and Mexico was "
               "self-sufficient in wheat by 1956; between 1965 and 1970 the wheat harvests of India and Pakistan nearly "
               "doubled. In 1966 the International Rice Research Institute in the Philippines released IR8, which raised "
               "Asian rice yields from one or two tonnes a hectare to four or five. In 1968 William Gaud of the United "
               "States aid agency named it the Green Revolution, and in 1970 Borlaug received the Nobel Peace Prize. It "
               "was carried by foundations, governments and research centres working across borders, and it rested on "
               "the agricultural chemicals of the age before. It also left hard questions, which the new science of "
               "ecology took up: aquifers pumped down, poorer farmers unable to afford the inputs, and old local "
               "varieties abandoned.",
         strat="Every city is a little healthier, and tube wells, high-yield seed farms and the International Rice "
               "Research Institute let crowded lands feed themselves."),
    dict(t='PRECISION_AGRICULTURE', adv='ADVISOR_GROWTH', flav='FLAVOR_GROWTH:7;FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:3',
         eff='',
         qsrc='Pliny the Elder, Natural History (AD 77), book XVIII chapter 8, translated by John Bostock and H. T. Riley '
              '(1855); text checked on the Perseus Digital Library. The full sentence begins "Agriculture, in fact, depends '
              'upon the expenditure of labour and exertion; and hence it is that the ancients were in the habit of '
              'saying, that"; the quotation starts at "the ancients" (Pliny reports an old saying)',
         quote='"The ancients were in the habit of saying, that it is the eye of the master that does more towards '
               'fertilizing a field than anything else." - Pliny the Elder',
         pedia="A field is not uniform: soil, water and pests change from one corner to the next, yet for most of history "
               "it was farmed as one. Precision agriculture farms every part of it on its own data. It began in the "
               "United States in the 1980s, when researchers varied lime and fertilizer across a field according to a "
               "grid of soil samples. Satellite positioning and yield sensors on combine harvesters then made it "
               "possible to map a harvest metre by metre. Variable-rate machines spread seed, fertilizer and water only "
               "where the map asks for them; drones and satellites photograph the crop in infrared to find stress "
               "before the eye can; and guided tractors steer themselves along the same lines year after year, which "
               "spares the soil from being packed hard by wheels. Less is wasted and less runs off into the rivers. It "
               "grows out of machine learning and unmanned aircraft, and the self-steering tractor was one of the first "
               "autonomous vehicles in everyday use.",
         strat="Opens the agronomic data center, which raises the food of a whole city and cleans its rivers."),
]

# ====================================================================================== BUILDINGS
# key = Type without BUILDING_; kind REG / WW / NW; tech = suffix of TECH_HZ_; sizes = iCost Size/Count/Materials/Complexity;
# gates / eff = ordered (tag, value) lists; gp = (unit, points) or None; obs = (ObsoleteTech, replacement building or None)
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------------------ Terrace Farming (cost column 27)
B(key='HZ_QOLLQA_STOREHOUSES', kind='REG', name='Qollqa Storehouses', tech='TERRACE_FARMING', adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 1), obs=('TECH_REFRIGERATION', None),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_HILL'])),
         ('PrereqOrBuildings', blist(['BUILDING_GRANARY', 'BUILDING_MODERN_GRANARY']))],
  eff=[('iFoodKept', 10), ('BonusHealthChanges', bonus_health([('BONUS_POTATOES', 1), ('BONUS_CORN', 1)]))],
  flav=[('GROWTH', 5)], props=[], gp=None,
  pedia="Qollqa, also written colca, is the Quechua word for a storehouse. The Inca state built them by the hundred, "
        "in rows on dry hillsides above its towns, roads and state farms, where the wind and a channel under the floor "
        "kept the contents cool and dry. Round storehouses usually held maize; rectangular ones held chuno, the "
        "freeze-dried potato of the high Andes, and other roots, and cloth, wool, tools and weapons were stored as well. "
        "The stores fed the army, officials and labourers on state service, and in bad years the people. About 2,400 "
        "stood at Cotapachi in Bolivia and more than 2,500 in the Mantaro Valley of Peru. In a land without markets, "
        "where one frost could ruin a mountain harvest, the terraces and their storehouses together made the empire's "
        "food reliable.",
  strat="Build it in a granary town among hills: the city keeps part of its food store when it grows, and maize and "
        "potatoes make it healthier.",
  icon="A round Inca stone storehouse with a conical thatched roof of yellow grass, standing on a hillside terrace "
       "edge. Grey stone, straw yellow, green slope.",
  splash=None)

# ------------------------------------------------------------------------------ Horse Collar (cost column 43)
B(key='HZ_FARRIER', kind='REG', name='Farrier', tech='HORSE_COLLAR', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), obs=None,
  gates=[('Bonus', 'BONUS_HORSE'),
         ('PrereqBonuses', bonus_or(['BONUS_IRON_WARES', 'BONUS_STEEL_WARES']))],
  eff=[('YieldChanges', yields(2, 1)),
       ('UnitCombatFreeExperiences', unit_xp([('UNITCOMBAT_MOUNTED', 2)]))],
  flav=[('GROWTH', 4), ('PRODUCTION', 2), ('MILITARY', 2)], props=[], gp=None,
  pedia="A farrier trims horses' hooves and fits their shoes. The nailed iron horseshoe protects the hoof from wear on "
        "stony roads and from rot in wet clay; it is first clearly mentioned in writing around AD 900, and by the "
        "thirteenth century shoes were forged in quantity and sold ready-made. With the padded collar, the shod horse "
        "could draw the heavy plough through the clay soils of northern Europe and haul carts on long roads, and every "
        "village that farmed with horses needed a forge that knew them. The farrier was also the village's horse "
        "doctor, and his skills went to war with the cavalry. The craft survives: in Britain shoeing a horse is still "
        "restricted by law to qualified farriers.",
  strat="Worth building in any city with horses and iron: a little more food and production, and mounted units trained "
        "there start with experience.",
  icon="A horseshoe and a farrier's hammer crossed over an anvil, with sparks. Dark iron, glowing orange, brown leather.",
  splash=None)

# ------------------------------------------------------------------------------ Selective Breeding (cost column 59)
LIVESTOCK_FARMS = ['BUILDING_FARM_ANIMAL_COW', 'BUILDING_FARM_ANIMAL_SHEEP', 'BUILDING_FARM_ANIMAL_PIG',
                   'BUILDING_INDUSTRIAL_FARMS', 'BUILDING_MEAT_INDUSTRY_CONGLOMERATE']
B(key='HZ_PEDIGREE_STOCK_FARM', kind='REG', name='Pedigree Stock Farm', tech='SELECTIVE_BREEDING', adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 1), obs=None,
  gates=[('PrereqOrBuildings', blist(LIVESTOCK_FARMS))],
  eff=[('BonusYieldChanges', bonus_yield([('BONUS_COW', (1,)), ('BONUS_SHEEP', (1,)), ('BONUS_PIG', (1,))])),
       ('BonusCommercePercentChanges', bonus_commerce100([('BONUS_WOOL', (100,)), ('BONUS_MILK', (100,))]))],
  flav=[('GROWTH', 5), ('GOLD', 2)], props=[], gp=None,
  pedia="The pedigree stock farm was Robert Bakewell's method made into a business. Instead of letting the animals of "
        "a village breed as they ran together on the common, the improver kept his stock apart, chose sire and dam for "
        "the traits he wanted, and sold the offspring to other farmers at high prices. Bakewell's New Leicester sheep "
        "fattened quickly on little feed; his Dishley Longhorns were bred for beef. Others followed: the Colling "
        "brothers of County Durham improved the Shorthorn, and herd books began to record the descent of every animal. "
        "The new breeds put more meat, milk and wool on the same pasture, and they spread from Britain to the farms of "
        "Europe, the Americas and Australia.",
  strat="Build it where you raise cattle, sheep or pigs: each of those animals in reach adds food, and wool and milk "
        "add gold.",
  icon="The head of a prize ram with curled horns beside a red rosette ribbon. Cream wool, rosette red, green.",
  splash=None)

B(key='HZ_AGRICULTURAL_SHOW_GROUND', kind='REG', name='Agricultural Show Ground', tech='SELECTIVE_BREEDING',
  adv='ADVISOR_CULTURE', sizes=(2, 1, 0, 1), obs=None,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PEDIGREE_STOCK_FARM']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  flav=[('CULTURE', 4), ('GROWTH', 2)], props=[('TOURISM', 2)], gp=None,
  pedia="Agricultural shows brought breeders, farmers and townspeople together to judge animals, try out implements "
        "and trade ideas. The first known show was held by the Salford Agricultural Society in Lancashire in 1768. "
        "Thomas Coke's sheep shearings at Holkham drew hundreds of guests, and the English Agricultural Society, "
        "founded in 1838 and royal from 1840, held its first show in 1839 under the motto Practice with Science. "
        "Prizes made a good bull or ram famous and its offspring valuable, and so spread the new breeds faster than "
        "any book. Ploughing matches tested the new implements in front of crowds. The county show, with its ring, its "
        "pens and its tents, became a summer holiday for the whole countryside, and many still run today, as do the "
        "great state and county fairs of North America.",
  strat="A cheerful addition to a city with a pedigree stock farm: a little happiness, culture and gold, and visitors.",
  icon="A judge's blue rosette pinned to a white fence post, with a small striped show tent behind. Blue, white, green.",
  splash=None)

# ------------------------------------------------------------------------------ Mineral Fertilizers (cost column 65)
B(key='HZ_SOIL_ANALYSIS_LABORATORY', kind='REG', name='Soil Analysis Laboratory', tech='MINERAL_FERTILIZERS',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), obs=None,
  gates=[('Bonus', 'BONUS_FERTILIZERS')],
  eff=[('YieldModifiers', yields(10)), ('CommerceChanges', commerce(0, 1)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  flav=[('GROWTH', 5), ('SCIENCE', 3)], props=[], gp=None,
  pedia="Once Liebig had argued that a harvest is limited by the scarcest nutrient in the soil, the obvious question "
        "was which nutrient a given field lacked. Chemists began to analyse soils and manures for farmers. Jean-Baptiste "
        "Boussingault ran field experiments on his farm at Pechelbronn in Alsace from 1836, and in 1850 Saxony founded "
        "the agricultural experiment station of Moeckern near Leipzig to study soils, manures and fertilizing. Such "
        "stations spread across Germany and Europe and, after the Hatch Act of 1887, to every state of the United "
        "States. A soil laboratory turned a guess into a prescription: the right fertilizer, in the right amount, on "
        "the right field.",
  strat="Where fertilizer reaches the city, this raises its food by a tenth and adds a place for a scientist.",
  icon="A glass flask of soil with a green seedling growing out of its neck, beside a test tube. Brown soil, glass blue, "
       "green.",
  splash=None)

# ------------------------------------------------------------------------------ Nitrogen Fixation (cost column 73)
B(key='HZ_AMMONIA_SYNTHESIS_PLANT', kind='REG', name='Ammonia Synthesis Plant', tech='NITROGEN_FIXATION',
  adv='ADVISOR_ECONOMY', sizes=(3, 1, 2, 2), obs=None,
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_FACTORY'])),
         ('PrereqBonuses', bonus_or(['BONUS_HYDROGEN', 'BONUS_NATURAL_GAS', 'BONUS_COAL']))],
  eff=[('iHealth', -1), ('CommerceChanges', commerce(4)), ('iMilitaryProductionModifier', 10)],
  flav=[('PRODUCTION', 4), ('GROWTH', 4), ('GOLD', 2)], props=[('AIR_POLLUTION', 5), ('WATER_POLLUTION', 5)], gp=None,
  pedia="An ammonia plant does what Haber did on his laboratory bench, on a giant scale. Hydrogen, made from coal in "
        "the early plants and from natural gas in most modern ones, is mixed with nitrogen from the air, compressed to "
        "hundreds of atmospheres, heated and passed over an iron catalyst; the ammonia that forms is condensed out and "
        "the rest of the gas goes round again. The ammonia becomes urea, ammonium nitrate and other fertilizers, and "
        "also nitric acid for explosives, which is why the plant at Oppau was enlarged and a second built at Leuna in wartime. "
        "Ammonia making uses one or two percent of the world's energy, and its fertilizer underpins a large share of "
        "the world's food.",
  strat="An industrial city with power makes ammonia here: it earns gold and, with nitric acid for explosives, builds "
        "military units faster, at the price of some pollution.",
  icon="A tall steel pressure column with pipes and a white cloud of steam, a nitrogen symbol N on a plate at its foot. "
       "Steel grey, white, blue.",
  splash=None)

# ------------------------------------------------------------------------------ Green Revolution (cost column 78)
B(key='HZ_TUBE_WELL_STATION', kind='REG', name='Tube Well Station', tech='GREEN_REVOLUTION', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), obs=None,
  gates=[('bPrereqPower', 1)],
  eff=[('bProvidesFreshWater', 1), ('YieldChanges', yields(3)), ('iHealth', 1)],
  flav=[('GROWTH', 6)], props=[], gp=None,
  pedia="A tube well is a narrow pipe bored down to the groundwater, with a strainer at its foot and a pump at its "
        "head. It was invented in the United States in 1861 and became known as the Abyssinian well after British "
        "troops used it in Ethiopia in 1868. Its great age came with cheap electric and diesel pumps: on the plains of "
        "the Punjab and across South Asia, farmers sank their own wells and watered their fields whenever the new "
        "seeds needed it, not only when the canal ran. Reliable water made fertilizer pay. It also let pumping outrun "
        "the rain, and in many districts the water table has fallen year after year.",
  strat="Gives a powered city fresh water even far from a river, so buildings that need it can be built, together with "
        "more food and health.",
  icon="A pump head on a steel pipe gushing clear water into a green rice field channel. Steel grey, water blue, bright "
       "green.",
  splash=None)

B(key='HZ_HIGH_YIELD_SEED_FARM', kind='REG', name='High-Yield Seed Farm', tech='GREEN_REVOLUTION', adv='ADVISOR_GROWTH',
  sizes=(2, 1, 1, 1), obs=('TECH_GAIA_ECOLOGY', 'BUILDING_FARMSCRAPER_I'),
  gates=[('Bonus', 'BONUS_FERTILIZERS')],
  eff=[('BonusYieldModifiers', bonus_yield_mod([('BONUS_WHEAT', (5,)), ('BONUS_RICE', (5,)), ('BONUS_CORN', (5,))]))],
  flav=[('GROWTH', 6), ('SCIENCE', 1)], props=[('WATER_POLLUTION', 2)], gp=None,
  pedia="The high-yielding varieties of the Green Revolution had short, stiff stems, so that heavy heads of grain fed "
        "by fertilizer did not bend over and rot in the mud. Their seed had to be grown in quantity and kept true to "
        "type, so governments and companies set up seed farms to multiply the few kilograms that came from the "
        "breeders into the thousands of tonnes the farmers needed. A seed farm grows each variety in isolated plots, "
        "pulls out off-type plants, dries, cleans and tests the seed and sends it out to the villages. Without them "
        "the semi-dwarf wheat of Mexico and the IR8 rice of the Philippines would have stayed in the research plots.",
  strat="Where fertilizer reaches the city, each of wheat, rice and maize in its reach raises its food; the runoff "
        "adds a little water pollution.",
  icon="A golden ear of short, heavy wheat beside a bulging seed sack. Gold, sack brown, green.",
  splash=None)

# ------------------------------------------------------------------------------ Precision Agriculture (cost column 92)
B(key='HZ_AGRONOMIC_DATA_CENTER', kind='REG', name='Agronomic Data Center', tech='PRECISION_AGRICULTURE',
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2), obs=None,
  gates=[('Bonus', 'BONUS_COMPUTERS'), ('bPrereqPower', 1)],
  eff=[('YieldModifiers', yields(10)), ('CommerceChanges', commerce(0, 2))],
  flav=[('GROWTH', 5), ('SCIENCE', 3)], props=[('WATER_POLLUTION', -5)], gp=None,
  pedia="Precision agriculture produces data faster than a farmer can read it: yield maps from every harvest, soil "
        "samples, images from drones and satellites, weather records and the logs of every machine. An agronomic data "
        "center gathers them, cleans them and turns them into prescriptions, maps that tell the seed drill, the sprayer "
        "or the fertilizer spreader how much to apply on each part of each field. Its agronomists and programmers advise "
        "many farms at once, compare their results year by year and warn of disease or drought before it shows. The "
        "aim is the old one of the careful farmer, now kept for every square metre: nothing wasted, nothing washed off "
        "into the river.",
  strat="Raises a city's food by a tenth, adds research and cleans the water; it needs computers and power.",
  icon="A green field seen from above divided into coloured map squares, with a small drone over it. Greens, yellow, "
       "blue.",
  splash=None)

# ------------------------------------------------------------------------------ World Wonders
B(key='HZ_IFUGAO_RICE_TERRACES', kind='WW', name='Ifugao Rice Terraces', tech='TERRACE_FARMING', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), obs=None,
  gates=[('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 2)])])), ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))],
  eff=[('PlotYieldChanges', plot_yield([('PLOT_HILLS', (1,))]))] + culture(3),
  flav=[('GROWTH', 6), ('CULTURE', 3)], props=[('TOURISM', 3)], gp=('UNIT_GREAT_ENGINEER', 1), nuke=True,
  pedia="The rice terraces of the Ifugao people climb the mountains of northern Luzon in the Philippines, above a "
        "thousand metres, on slopes steeper and higher than most terraces anywhere. Each cluster is crowned by a "
        "communally kept forest, the muyong, whose springs feed water from terrace to terrace all year. Rice growing "
        "is bound into the Ifugao calendar of rites, and the hudhud chants sung at sowing and harvest are listed by "
        "UNESCO as intangible heritage. In 1995 five clusters, Batad, Bangaan, Mayoyao, Hungduan and Nagacadan, became "
        "the first property inscribed on the World Heritage List as a cultural landscape; they were listed as "
        "endangered from 2001 to 2012, as young people left and walls collapsed. Their age is debated: long said to be "
        "two thousand years old, they may, recent excavations suggest, have been built mostly after about 1600.",
  strat="Build it in a hill city: every hill the city works yields an extra food, and the terraces give culture and "
        "great engineers.",
  icon="Green rice terraces curving round a steep mountainside like contour lines. Bright green, brown walls, blue sky.",
  splash="Morning in the mountains of northern Luzon: stepped rice terraces curve round a steep valley like a giant "
         "amphitheatre, each green paddy edged by a narrow earth wall, mirrors of water reflecting the sky. A few "
         "thatched pyramid-roofed Ifugao houses stand on stilts among them, and a crown of dark forest tops the ridge "
         "above. Farmers in conical hats work knee-deep in a lower paddy.")

B(key='HZ_HOLKHAM_HALL', kind='WW', name='Holkham Hall', tech='SELECTIVE_BREEDING', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), obs=None,
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PEDIGREE_STOCK_FARM']))],
  eff=[('GlobalBuildingProductionModifiers', gbpm([('BUILDING_HZ_PEDIGREE_STOCK_FARM', 50),
                                                   ('BUILDING_HZ_AGRICULTURAL_SHOW_GROUND', 50)])),
       ('YieldChanges', yields(3)), ('iHealth', 1)] + culture(4),
  flav=[('GROWTH', 5), ('CULTURE', 3)], props=[('TOURISM', 4)], gp=('UNIT_MERCHANT', 2), nuke=True,
  pedia="Holkham Hall in Norfolk, a Palladian house built between 1734 and 1764 for Thomas Coke, Earl of Leicester, to "
        "designs chiefly by William Kent, became famous less for its marble hall than for its farms. A later owner, "
        "Thomas William Coke, known as Coke of Norfolk, who lived from 1754 to 1842, granted his tenants unusually long "
        "leases, tried new grasses such as cocksfoot and lucerne, crossed breeds of sheep, and had Samuel Wyatt design "
        "more than fifty estate buildings, among them the Great Barn of about 1790. His yearly sheep shearings grew "
        "from small gatherings into great dinners: the American minister Richard Rush came in 1819, and some 300 guests "
        "in 1821. "
        "His legend as the inventor of the four-course rotation is exaggerated, since much was the work of earlier "
        "Norfolk farmers, but Holkham made the new farming fashionable.",
  strat="Its fame spreads the new breeding: every city builds pedigree stock farms and show grounds much faster, and the "
        "hall's own farms feed and strengthen its city while it draws culture, merchants and visitors.",
  icon="A pale Palladian country house with a columned portico and a ram standing on the lawn in front. Cream stone, "
       "green, white.",
  splash="A summer day in Norfolk in about 1800: the long pale Palladian front of Holkham Hall with its columned "
         "portico stands behind a park of green lawns and great trees. In the foreground a crowd of farmers and "
         "gentlemen in tailcoats and top hats inspects sheep penned in hurdles, a shearer clipping a fat ram, while "
         "servants carry tables for the dinner. A large brick barn shows at one side.")

B(key='HZ_ROTHAMSTED_EXPERIMENTAL_STATION', kind='WW', name='Rothamsted Experimental Station',
  tech='MINERAL_FERTILIZERS', adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2), obs=None,
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SOIL_ANALYSIS_LABORATORY']))],
  eff=[('FreeSpecialistCounts', free_specialists([('SPECIALIST_SCIENTIST', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_FERTILIZER_PLANT', (0, 2))]))] + culture(2),
  flav=[('SCIENCE', 6), ('GROWTH', 4)], props=[('EDUCATION', 3)], gp=('UNIT_SCIENTIST', 2), nuke=True,
  pedia="Rothamsted, at Harpenden in Hertfordshire, is one of the oldest agricultural research stations in the world. "
        "John Bennet Lawes inherited the estate, patented superphosphate in 1842, opened one of the first artificial fertilizer factories in 1843, and "
        "in 1843 began field experiments at home with the chemist Joseph Henry Gilbert, who had studied under Liebig. "
        "They divided fields into strips, gave each strip the same treatment year after year, and weighed every "
        "harvest. The Broadbalk field has carried winter wheat every year since 1843, and the Park Grass plots have "
        "been watched since 1856: the oldest continuing field experiments in the world. In 1919 the station hired "
        "the young statistician Ronald Fisher to make sense of their records, and much of modern statistics grew from "
        "his work there.",
  strat="A research wonder for a city with a soil laboratory: free scientists, great scientists, and research from "
        "every fertilizer plant you own.",
  icon="A single tall ear of wheat standing in a strip of a striped experimental field. Gold, green stripes, brown.",
  splash="An English field in early summer divided into long parallel strips of wheat, each a different height and "
         "shade of green and gold, with numbered white posts at their ends. Two Victorian gentlemen in frock coats, "
         "one with a notebook, stand beside a brick manor house with tall chimneys, and a labourer weighs sheaves on a "
         "hanging scale.")

B(key='HZ_INTERNATIONAL_RICE_RESEARCH_INSTITUTE', kind='WW', name='International Rice Research Institute',
  tech='GREEN_REVOLUTION', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2), obs=None,
  gates=[('iPrereqPopulation', 7), ('PrereqBonuses', bonus_or(['BONUS_RICE', 'BONUS_WHEAT', 'BONUS_CORN'])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_HIGH_YIELD_SEED_FARM']))],
  eff=[('iGlobalHealth', 1),
       ('GlobalBuildingProductionModifiers', gbpm([('BUILDING_HZ_HIGH_YIELD_SEED_FARM', 50),
                                                   ('BUILDING_HZ_TUBE_WELL_STATION', 25)]))] + culture(3),
  flav=[('GROWTH', 7), ('SCIENCE', 3)], props=[], gp=('UNIT_SCIENTIST', 2), nuke=True,
  pedia="The International Rice Research Institute was founded in 1960 at Los Banos in the Philippines by the Ford and "
        "Rockefeller Foundations together with the Philippine government. In 1962 its breeders, a team that included "
        "Henry Beachell, crossed the tall Indonesian rice Peta with the Taiwanese dwarf Dee-geo-woo-gen. The eighth "
        "line, IR8, was introduced in November 1966. Short and stiff, it could take heavy fertilizer without falling "
        "over; it raised yields from one or two tonnes a hectare to four or five, was soon called miracle rice, and "
        "helped save India from famine. The institute has since trained more than fifteen thousand scientists, keeps "
        "the largest collection of rice varieties in the world in its genebank, and by 2005 rice bred there or from "
        "its lines grew on more than half the rice land of the world.",
  strat="Better rice makes every city of yours healthier, and seed farms and tube wells go up quickly everywhere; it needs a large "
        "city with grain and a high-yield seed farm.",
  icon="A rice plant with drooping golden grain heads in a laboratory test tube rack. Gold, green, white.",
  splash="A sunny research farm at Los Banos in the Philippines: rows of experimental rice paddies in many shades of "
         "green run toward a forested volcano, numbered stakes standing in the water. Scientists in white shirts and "
         "straw hats kneel to measure short, heavy-headed rice plants, and a low modern laboratory building with a "
         "flag stands at the edge of the fields.")

# ------------------------------------------------------------------------------ National Wonder: the capstone
B(key='HZ_ROYAL_AGRICULTURAL_COLLEGE', kind='NW', name='Royal Agricultural College', tech='MINERAL_FERTILIZERS',
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 1), obs=None,
  gates=[('iPrereqPopulation', 5),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_PEDIGREE_STOCK_FARM', 2), ('BUILDING_HZ_FARRIER', 2)]))],
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_PEDIGREE_STOCK_FARM', (1, 1)),
                                              ('BUILDING_HZ_FARRIER', (1,)),
                                              ('BUILDING_HZ_SOIL_ANALYSIS_LABORATORY', (0, 1)),
                                              ('BUILDING_HZ_HIGH_YIELD_SEED_FARM', (0, 1)),
                                              ('BUILDING_HZ_AGRONOMIC_DATA_CENTER', (0, 1))])),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)])),
       ('CommerceChanges', commerce(0, 0, 2))],
  flav=[('GROWTH', 5), ('SCIENCE', 4)], props=[('EDUCATION', 3)], gp=None, nuke=False,
  pedia="The Royal Agricultural College at Cirencester in Gloucestershire grew out of a meeting of the Fairford and "
        "Cirencester Farmers' Club, which called for a school where farmers' sons could learn their trade as a "
        "science; the college was founded in 1842. Queen Victoria granted it a royal charter in 1845, the year its "
        "first twenty-five students arrived, and it is counted the first agricultural college in the English-speaking "
        "world. Its professors taught chemistry, geology, botany and zoology beside practical work on the college "
        "farm, in the years when Liebig's chemistry and the new fertilizers were changing farming. It gained full "
        "university status in 2013 as the Royal Agricultural University.",
  strat="The crown of the Furrow: needs farriers and pedigree stock farms in your empire, and then every farrier, stock "
        "farm, soil laboratory, seed farm and agronomic data center you own earns gold or research.",
  icon="A college crest: a golden wheatsheaf and a plough on a green shield under a small crown. Gold, green, red.",
  splash="A Victorian Gothic college of pale Cotswold stone with a tall gabled tower and mullioned windows, set among "
         "green fields. Students in frock coats and caps walk across the lawn with books, a professor demonstrates a "
         "plough to a small group by a hedge, and a herd of cattle grazes on the college farm beyond.")

# ====================================================================================== RE-HOMES (existing content)
REHOME = [
    ('BUILDING_TERRACE', 'building', 'TECH_AGRICULTURAL_TOOLS', 'TECH_HZ_TERRACE_FARMING',
     'The Terrace (hill, river, stone) is the subject of the technology. rehome_check: column 45 -> 27, EARLIER by 18, '
     'nothing stranded; VERDICT SAFE-EARLIER (iCost 332 stays as set for column 45).'),
    ('BUILDING_RICE_TERRACE', 'building', 'TECH_AGRICULTURAL_TOOLS', 'TECH_HZ_TERRACE_FARMING',
     'The rice terrace is the subject (needs a Rice Paddy, rice, hill, river). rehome_check: column 45 -> 27, EARLIER by '
     '18, nothing stranded; VERDICT SAFE-EARLIER.'),
    ('BUILDING_FERTILIZER_PLANT', 'building', 'TECH_ORGANIC_CHEMISTRY', 'TECH_HZ_MINERAL_FERTILIZERS',
     'The factory of artificial manure is exactly the subject. rehome_check: column 64 -> 65, LATER by 1, nothing '
     'stranded (BONUS_FERTILIZERS still works from column 64; 0 newly stranded); VERDICT SAFE-LATER.'),
    ('BUILDING_HZ_HABER_BOSCH_WORKS', 'building', 'TECH_AGRICHEMICALS', 'TECH_HZ_NITROGEN_FIXATION',
     'Round-1 wonder (batch HT) whose subject is the Haber-Bosch process itself; batch TF therefore makes no second '
     'Oppau or ammonia wonder. rehome_check: column 75 -> 73, EARLIER by 2, nothing stranded; VERDICT SAFE-EARLIER.'),
    ('BUILDING_PRECISION_FARM', 'building', 'TECH_AUTONOMOUS_VEHICLES', 'TECH_HZ_PRECISION_AGRICULTURE',
     'Precision Farm is the subject. rehome_check: column 94 -> 92.5, EARLIER by 1.5, nothing stranded (also named by '
     'CIVIC_HZ_PRECISION_FARMING of batch TV: not stranded); VERDICT SAFE-EARLIER.'),
]

# ====================================================================================== GREAT PEOPLE NAMES
GP = [
    ('UNIT_SCIENTIST', 'Columella', 'Lucius Junius Moderatus Columella, Roman writer of the twelve books De Re Rustica on farming (1st century AD)'),
    ('UNIT_SCIENTIST', 'Jia Sixie', 'Chinese official of the 6th century AD, author of the Qimin Yaoshu, the oldest complete Chinese farming manual'),
    ('UNIT_GREAT_ENGINEER', 'Jethro Tull', 'English agriculturist (1674-1741), improved the horse-drawn seed drill and the horse hoe'),
    ('UNIT_GREAT_STATESMAN', 'Charles Townshend', '2nd Viscount Townshend (1674-1738), Secretary of State, then a promoter of turnips and rotation in Norfolk ("Turnip" Townshend)'),
    ('UNIT_MERCHANT', 'Robert Bakewell', 'English stockbreeder of Dishley Grange (1725-1795), the first systematic selective breeder of livestock'),
    ('UNIT_GREAT_STATESMAN', 'Thomas William Coke', 'Coke of Norfolk (1754-1842), MP and improving landlord of Holkham, host of the Holkham sheep shearings'),
    ('UNIT_SCIENTIST', 'Ibn al-Awwam', 'Andalusian agronomist of Seville (late 12th century), author of the Kitab al-Filaha, the great Arabic book of farming'),
    ('UNIT_MERCHANT', 'John Bennet Lawes', 'English landowner (1814-1900), superphosphate manufacturer and founder of Rothamsted'),
    ('UNIT_SCIENTIST', 'Joseph Henry Gilbert', 'English chemist (1817-1901), Lawes\'s partner in the Rothamsted field experiments from 1843'),
    ('UNIT_GREAT_ENGINEER', 'Carl Bosch', 'German chemical engineer of BASF (1874-1940), scaled up the Haber process; Nobel Prize 1931'),
    ('UNIT_SCIENTIST', 'Norman Borlaug', 'American plant breeder (1914-2009), semi-dwarf wheat in Mexico; Nobel Peace Prize 1970'),
    ('UNIT_SCIENTIST', 'Henry Beachell', 'American rice breeder (1906-2006), member of the IRRI team that bred IR8'),
]

HINTS = [
    "The Ifugao Rice Terraces give every hill their city works an extra food: found the city among hills and let it "
    "farm them.",
    "The Royal Agricultural College needs farriers and pedigree stock farms in your empire, and then makes every "
    "building of the Furrow you own earn gold or research.",
]

# ====================================================================================== emit
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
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
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k != 'REG':
        L += [('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1)]
    L.append(('PrereqTech', 'TECH_HZ_' + e['tech']))
    L += e['gates']
    if e.get('obs'):
        L.append(('ObsoleteTech', e['obs'][0]))
        if e['obs'][1]:
            L += [('ReplacementBuildings', blist([e['obs'][1]])), ('ObsoletesToBuilding', e['obs'][1])]
    s = e['sizes']
    L += [('iCost', cost(e['tech'], k)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if k != 'REG':
        L.append(('iAsset', 10))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L.append(('iConquestProb', 100))
    elif k == 'NW':
        L.append(('bNeverCapture', 1))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def text_entries(pairs):
    out = []
    for k, v in pairs:
        out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    return out


def write(rel, lines):
    p = os.path.join(TF, rel)
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def main():
    missing = [t['t'] for t in TECHS if 'TECH_HZ_' + t['t'] not in PLAN]
    if missing or len(PLAN) != len(TECHS):
        sys.exit('plan / table mismatch: %s (plan has %s)' % (missing, sorted(PLAN)))

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TF (round 7 "Tapestry", thread the Furrow - farming): %d ordinary buildings, %d World '
           'Wonders and the capstone National Wonder -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join('Modules', 'Horizons', 'Horizons_TF_CIV4BuildingInfos.xml'), xml)

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for t in TECHS:
        k = 'TXT_KEY_TECH_HZ_' + t['t']
        txt += text_entries([(k, PLAN['TECH_HZ_' + t['t']]['name']), (k + '_PEDIA', t['pedia']),
                             (k + '_QUOTE', t['quote']), (k + '_STRATEGY', t['strat'])])
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        txt += text_entries([(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strat'])])
    txt.append('</Civ4GameText>')
    write(os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TF_CIV4GameText.xml'), txt)

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join(('TECH_HZ_' + t['t'], t['adv'], t['flav'], t['eff'], t['qsrc'])))
    write('techs_TF.tsv', rows)

    art = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        art.append('\t'.join(('hz_tech_' + t['t'].lower(), 'icon', 'technology: ' + PLAN['TECH_HZ_' + t['t']]['name'],
                              TECH_ICON[t['t']])))
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        label = {'REG': 'building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]
        art.append('\t'.join((i, 'icon', '%s: %s' % (label, e['name']), e['icon'] + ' Reads at 64 px; no text.')))
        if e['kind'] != 'REG':
            art.append('\t'.join((i, 'splash', '%s: %s' % (label, e['name']), e['splash'] + ' No text.')))
    write('art_TF.tsv', art)

    write('rehome_TF.tsv', ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME])
    write('gp_names_TF.tsv', ['unit\tname\tnote'] + ['\t'.join(r) for r in GP])
    open(os.path.join(TF, 'hints_TF.json'), 'w', encoding='ascii', newline='\n').write(json.dumps(HINTS, indent=2) + '\n')

    for e in SPEC:
        print('  %-3s %-24s %-40s %6d' % (e['kind'], e['tech'], e['key'], cost(e['tech'], e['kind'])))
    print('written: %d buildings, %d technologies, %d art rows' % (len(SPEC), len(TECHS), len(art) - 1))


TECH_ICON = {
    'TERRACE_FARMING': 'A green hillside cut into four stepped terraces with stone retaining walls, a trickle of water '
                       'running down from step to step. Green, grey stone, blue.',
    'HORSE_COLLAR': 'A padded horse collar, a thick brown leather ring with wooden hames, seen from the front. Brown '
                    'leather, wood yellow, iron grey.',
    'SELECTIVE_BREEDING': 'A prize ram in side view standing on a small pedestal, with a curled pedigree scroll. Cream '
                          'wool, black face, gold.',
    'MINERAL_FERTILIZERS': 'A cloth sack spilling white fertilizer granules onto dark soil from which a green shoot rises. '
                           'Sack beige, white, dark brown, green.',
    'NITROGEN_FIXATION': 'A steel high-pressure reaction vessel with a dripping glass outlet, a large letter N on its '
                         'side. Steel grey, ice blue, white.',
    'GREEN_REVOLUTION': 'A short, heavy ear of golden wheat curving over a bright green rice seedling. Gold, bright green, '
                        'a touch of blue sky.',
    'PRECISION_AGRICULTURE': 'A green field seen from above, overlaid with a fine grid and a satellite crosshair. Greens, '
                             'cyan grid lines, white.',
}

if __name__ == '__main__':
    main()
