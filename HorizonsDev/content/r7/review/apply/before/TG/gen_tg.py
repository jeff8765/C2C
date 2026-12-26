# -*- coding: ascii -*-
"""Generator for Horizons batch TG (round 7 "Tapestry", thread "the Forge": fire, metal, materials).

    python gen_tg.py

ONE table set (TECHS, SPEC, REHOME, GP, HINTS) holds every name, number and text of the batch. It writes:
  techs_TG.tsv, art_TG.tsv, rehome_TG.tsv, gp_names_TG.tsv, hints_TG.json            (batch root)
  Modules\\Horizons\\Horizons_TG_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_TG_CIV4GameText.xml   (technology AND building texts)
Edit here, then re-run; never hand-edit the generated files. verify_tg.py checks the result.
Building costs are taken from the validator's own rule (tools\\hz_validate_r7.cost_column: the frozen cost column of
the most advanced of PrereqTech + TechTypes, times 1 / 2 / 6).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TG))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_validate_r7 as V7          # noqa: E402  (read-only: reference tables and the cost rule)

R = V7.prepare(json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8')))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
EARTH = ['MAPCATEGORY_EARTH']
# SWITCH: True only if the coordinator APPLIES the BONUS_BAUXITE_ORE rows of rehome_TG.tsv (bauxite revealed and
# traded with Aluminum Smelting). While it is False the Alumina Refinery states its real wait openly: it carries
# TECH_INDUSTRIALISM as an AND technology (cost column 72), so nothing of the batch is dead if the rows are refused.
BAUXITE_ROWS_APPLIED = True


def cost(e):
    techs = [e['tech']] + list(e.get('and_techs', []))
    x, xtech, problem = V7.cost_column(R, techs)
    if problem or x is None:
        raise SystemExit('cost column unknown for %s (%s)' % (e['key'], problem))
    return COST_BASE[x] * MULT[e['kind']]


# ------------------------------------------------------------------ XML value helpers
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):                 # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                        # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                              # PrereqBonuses: OR list, continuous requirement
    return ('raw', [('Bonus', b) for b in items])


def techlist(items):
    return ('raw', [('PrereqTech', t) for t in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonus_ymod(pairs):                            # BonusYieldModifiers: percent yields while the city has the bonus
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def bonus_prod(pairs):                            # the building itself is built faster with the bonus
    return ('raw', [('BonusProductionModifier', [('BonusType', b), ('iProductonModifier', n)]) for b, n in pairs])


def bonus_c100(pairs):                            # flat commerce in hundredths for each listed bonus the city has
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def specialists(pairs, free=False):
    if free:
        return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def static_props(pairs):                          # <Properties>: a standing value (flammability of the building)
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', v)]) for p, v in pairs])


def culture(n):
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


# ==================================================================== TECHNOLOGIES
# type -> advisor, flavours, effect ('' = none), quote source; texts in TT below.
TECHS = [
    ('TECH_HZ_CHARCOAL_BURNING', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:7;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2',
     'iFeatureProductionModifier:10', None),
    ('TECH_HZ_GLAZING', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:4;FLAVOR_PRODUCTION:2', '', None),
    ('TECH_HZ_BLAST_FURNACE', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:9;FLAVOR_SCIENCE:3;FLAVOR_MILITARY:3;FLAVOR_GOLD:2', '', None),
    ('TECH_HZ_COKE_SMELTING', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:10;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', '', None),
    ('TECH_HZ_VULCANIZATION', 'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_SCIENCE:5;FLAVOR_GOLD:3', '', None),
    ('TECH_HZ_ALUMINUM_SMELTING', 'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:7;FLAVOR_SCIENCE:6;FLAVOR_GOLD:3;FLAVOR_MILITARY:2', '', None),
    ('TECH_HZ_RARE_EARTH_PROCESSING', 'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3', '', None),
    ('TECH_HZ_PROGRAMMABLE_MATTER', 'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:6;FLAVOR_MILITARY:3', '', None),
]

# type -> (pedia, quote, quote source, strategy)
TT = {}
TT['TECH_HZ_CHARCOAL_BURNING'] = (
    "Charcoal is wood heated with too little air to burn: water and tar are driven off and almost pure carbon is left, "
    "a fuel that burns far hotter and cleaner than wood. Burning it on purpose, in earth-covered stacks that smoulder for "
    "days under a burner's watch, was the step that made metal possible. Only a charcoal fire, blown hard, reaches the "
    "heat that frees copper from its ore, and its carbon draws the oxygen out of the ore at the same time; copper was "
    "smelted with charcoal in south-eastern Europe and western Asia by about 5000 BC. Mining had found the ore; charcoal "
    "turned it into copper, then bronze and iron. For the next six thousand years nearly every smelter, forge and glass "
    "furnace in the world burned charcoal, and woodlands were cut on a cycle to feed them, until coke took their place "
    "in the eighteenth century.",
    '"The best charcoal is made from the closest wood ... wherefore these are used in silver-mines for the first smelting of the ore." - Theophrastus', 'Theophrastus, Enquiry into Plants, book V chapter 9 (about 300 BC), translated by Arthur Hort (Loeb, 1916)',
    "Brings the Charcoal Burner and the Coppice Wood, which keep your first forges and smelters fed, and clearing "
    "forests yields a little more production. It leads on to Copper Working.")
TT['TECH_HZ_GLAZING'] = (
    "A glaze is a thin skin of glass fused onto a surface by heat. The first glazes were put not on pottery but on stone "
    "and quartz: in Egypt and Mesopotamia, beads of soapstone and objects of faience, a paste of crushed quartz, came out "
    "of the fire with a shining blue-green coat coloured by copper, from about 4000 BC. Glazing "
    "taught craftsmen to control heat, fluxes and colouring metals, and true glass, first made in Mesopotamia or Syria in the "
    "third millennium BC, probably grew out of it. Glazed bricks covered the Ishtar Gate of Babylon; in China, "
    "high-fired glazed stoneware appeared under the Shang dynasty and led, over two thousand years, to celadon and "
    "porcelain. A glazed jar holds wine or oil without seeping, a glazed bowl is easy to clean, and a glazed tile keeps "
    "its colour for centuries, so glazing changed both kitchens and palaces. It needed the hot, well-managed fire of "
    "the metal casters, and it leads on to glass blowing.",
    '"I was forced to burn the tables and the flooring of my house, to cause the melting of the second composition." - Bernard Palissy', 'Bernard Palissy, Discours admirables (1580), on firing his enamel glazes, translated in Henry Morley, Palissy the Potter (1852) vol. II p. 223 (checked by reviewer r7-tg in the scan)',
    "Brings the Glaze Maker, the Faience Workshop and the imperial kilns of Jingdezhen: culture, gold and porcelain "
    "for the world. It leads on to Glass Blowing.")
TT['TECH_HZ_BLAST_FURNACE'] = (
    "A blast furnace is a tall shaft filled from the top with ore and fuel and blown from below with a strong, steady "
    "blast of air. It runs so hot that the iron takes up carbon and melts, running out at the bottom as liquid pig iron "
    "that can be cast in moulds. China made cast iron from about the fifth century BC. In AD 31 Du Shi, prefect "
    "of Nanyang, drove the bellows of iron furnaces with water wheels, and Chinese ironworks cast ploughshares, hoes, "
    "pots and even statues and pagodas. Europe's first blast furnaces were built in Sweden and elsewhere in the twelfth "
    "and thirteenth centuries, also blown by water wheels, and in the fifteenth century they spread across the "
    "continent, while finery forges turned their brittle pig iron into tough wrought iron. It grew from the smith's "
    "craft and the water wheel, and iron in quantity was the ground on which metallurgy, cannon founding and in time "
    "the industrial age were built.",
    '"He invented a water-power reciprocator for the casting of agricultural implements ... Thus the people got great benefit for little labor." - Book of the Later Han', "Fan Ye, Book of the Later Han (Hou Hanshu, 5th century), biography of Du Shi (AD 31), in the translation of Joseph Needham, Science and Civilisation in China vol. 4 part 2 (1965) p. 370; a translator's bracketed (iron) is left out, and the sentence between the two (on push-bellows) is marked by the ellipsis",
    "Brings the Water-Blown Furnace and the Finery Forge, production and gold from iron in river cities, and the "
    "Iron Lion of Cangzhou. It leads on to Metallurgy.")
TT['TECH_HZ_COKE_SMELTING'] = (
    "Coke is coal baked without air until its tar and gases are gone, leaving a hard, porous fuel of almost pure carbon. "
    "By 1700 English ironmasters were short of wood for charcoal while coal lay everywhere, but raw coal spoiled iron. In "
    "1709 Abraham Darby, a Quaker who had cast brass and iron pots in Bristol, ran a furnace at Coalbrookdale in Shropshire on coke and "
    "made good iron for casting pots. The method spread slowly, but it freed iron from the forest. Coalbrookdale went on "
    "to cast cylinders for Newcomen's atmospheric engines from 1723 and the first cast-iron rails from 1767, and in 1779 "
    "Darby's grandson cast the Iron Bridge over the Severn. Coke furnaces could be built far larger than charcoal ones, "
    "and once steam engines blew them, iron became the cheap material of rails, machines and bridges. Together with the "
    "new engines and the geologists who mapped the coal, coke smelting opened the way to steam power.",
    '"He not discouraged, had the coal coak\'d into Cynder, as is done for drying Malt, and it then succeeded to his satisfaction." - Abiah Darby', 'Abiah Darby, undated letter about her father-in-law Abraham Darby I (about 1775, after T. S. Ashton, Iron and Steel in the Industrial Revolution), spelling of the transcription',
    "Brings Coke Ovens that never go out of date, the Iron Bridge and the Freiberg Mining Academy, which makes every "
    "furnace and refinery of the Forge a source of research. It leads on to Steam Power.")
TT['TECH_HZ_VULCANIZATION'] = (
    "Natural rubber, the dried sap of trees such as the Amazonian Hevea, was a curiosity in Europe for a century: it "
    "made erasers and waterproof cloth, but it turned sticky in summer and stiff and brittle in winter. In 1839 the "
    "American inventor Charles Goodyear, after years of failure and debt, found that rubber heated with sulphur became "
    "a new material that stayed firm and elastic in any weather. He patented it in the United States in 1844; in "
    "Britain Thomas Hancock, who had worked with rubber for more than twenty years, had filed his patent weeks earlier, "
    "and his friend William Brockedon named it vulcanization, after Vulcan, the Roman god of fire. Vulcanized rubber, a "
    "product of the new organic chemistry, gave machines belts, hoses and gaskets, railways springs and buffers, cables "
    "their insulation and people boots and balls; in 1888 John Boyd Dunlop's pneumatic tyre made the bicycle "
    "comfortable, and the motor car followed on rubber.",
    '"He was surprised to find that the specimen, being carelessly brought in contact with a hot stove, charred like leather." - Charles Goodyear', 'Charles Goodyear, Gum-Elastic and Its Varieties (New Haven, 1853), on his discovery of 1839; wording checked in the scan of the 1853 printing (archive.org, gumelasticitsva121853good)',
    "Brings the Factory (Rubber) and the Rubber Goods Works: production and gold from rubber manufactures. It leads on "
    "to Bicycles.")
TT['TECH_HZ_ALUMINUM_SMELTING'] = (
    "Aluminium is the most common metal in the Earth's crust, yet it holds on to oxygen so tightly that for most of the "
    "nineteenth century it was a precious metal. Chemists could free it only with costly sodium; Napoleon III is said "
    "to have served his most honoured guests with aluminium cutlery, and in 1884 the top of the Washington Monument was "
    "capped with a small aluminium pyramid. In 1886 two young men born in the same year solved the problem "
    "independently: Charles Martin Hall in Oberlin, Ohio, and Paul Heroult in France found that alumina dissolved in "
    "molten cryolite could be split by an electric current, the metal gathering at the bottom of the cell. Only the "
    "dynamo, child of electromagnetism, made so much current affordable, and the Bayer process of 1888 made pure alumina "
    "from bauxite cheaply. Within a few years the price fell to a small fraction, and light aluminium made airships, "
    "aircraft and the light alloys of advanced metallurgy possible.",
    '"Dissolving alumina in a fused bath composed of the fluorides of aluminium and a metal more electropositive than aluminium, and then passing an electric current through the fused mass." - Charles Martin Hall', 'Charles Martin Hall, US patent 400,766, Process of reducing aluminium by electrolysis (filed 9 July 1886, granted 2 April 1889), claim 1 (epigraph from a primary document)',
    "Brings the whole aluminium chain at once: bauxite is revealed and its mines, the Alumina Refinery, the Smelter "
    "(Aluminum) and the aluminium smiths can be built, and the Electrolytic Refinery earns gold from copper. It "
    "leads on to Flight and Advanced Metallurgy.")
TT['TECH_HZ_RARE_EARTH_PROCESSING'] = (
    "The rare earths are seventeen metals, the lanthanides with scandium and yttrium, so alike in their chemistry that "
    "separating them was one of the hardest tasks of chemistry. The first came from a black mineral found in 1787 at "
    "the Ytterby quarry near Stockholm, which gave its name to four elements, and it took more than a century of patient "
    "crystallisations to tell them all apart. In the 1940s Frank Spedding's team at Ames, Iowa, separated them by ion "
    "exchange, and from the 1960s solvent extraction, liquids passing through hundreds of mixing tanks, made them "
    "industrial products. Europium gave colour television its red; neodymium, in the iron-boron magnets announced in "
    "1984, gave the world small and powerful motors, hard drives and wind turbines; yttrium went into lasers and "
    "superconductors, and the strong magnets made magnetic levitation practical. The rare earths are not truly rare, "
    "but they are seldom concentrated, and the acid and radioactive waste of separating them is hard to manage.",
    '"These earths form a group to themselves; chemically, they are so much alike that it taxes the utmost skill of the chemist to effect even a partial separation ..." - William Crookes', 'William Crookes, Genesis of the Elements, lecture at the Royal Institution, 18 February 1887, printed in The Chemical News vol. 55 no. 1422, 25 February 1887, p. 83 (of the rare earths; the sentence continues, and is cut at the ellipsis)',
    "Brings the Rare Earth Separation Plant and the Bayan Obo mines, which supply rare earths in quantity at a heavy "
    "cost in pollution. It leads on to Magnetic Levitation.")
TT['TECH_HZ_PROGRAMMABLE_MATTER'] = (
    "Programmable matter is material whose shape and properties can be changed by a program. The term was coined in "
    "1991 by Tommaso Toffoli and Norman Margolus for ensembles of fine-grained computing elements. In 2002 Seth Goldstein and "
    "Todd Mowry of Carnegie Mellon University began the claytronics project: a mass of millions of tiny robots, called "
    "catoms, claytronic atoms, each able to compute, to hold on to its neighbours and to roll over them, so that the "
    "whole could form an object and reshape it on command. Modular robots, self-folding sheets and shape-changing "
    "materials took the first real steps. Built on the sensors and radios of smart dust, mature programmable matter "
    "would let one tool become another, a damaged part mend itself and the same stock of catoms serve as a thousand "
    "products. The prototype catoms built so far are centimetres across, and heat, power and communication among millions of "
    "units remain the hard problems. It is the road to the shape-shifting materials of nanomorphics.",
    '"The ultimate display would, of course, be a room within which the computer can control the existence of matter. A chair displayed in such a room would be good enough to sit in." - Ivan Sutherland', 'Ivan E. Sutherland, The Ultimate Display, Proceedings of the IFIP Congress 1965, pp. 506-508',
    "Brings the Catom Foundry, a great source of production for powered cities that also makes claytronic atoms. It "
    "leads on to Nanomorphics.")

# ==================================================================== BUILDINGS
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; gates / eff = ordered
# (tag, value) lists; gp = (great person unit, points) or None; props = per-turn property sources; flam = standing
# flammability; and_techs = extra AND technologies (TechTypes).
SPEC = []


def B(**k):
    k.setdefault('kind', 'REG')
    SPEC.append(k)


# ------------------------------------------------------------------ Charcoal Burning (Ancient, cost column 23)
B(key='HZ_COPPICE_WOOD', name='Coppice Wood', tech='TECH_HZ_CHARCOAL_BURNING', adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  obsolete='TECH_HZ_COKE_SMELTING',
  gates=[('PrereqBonuses', bonus_or(['BONUS_WOOD', 'BONUS_PRIME_TIMBER']))],
  eff=[('iHealth', 1), ('YieldChanges', yields(0, 1)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_CHARCOAL', (0, 5))]))],
  gp=None, props=[], flam=5, flav=[('PRODUCTION', 4), ('GROWTH', 2)])

# ------------------------------------------------------------------ Glazing (Ancient, cost column 25)
B(key='HZ_FAIENCE_WORKSHOP', name='Faience Workshop', tech='TECH_HZ_GLAZING', adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_SAND')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  gp=None, props=[('AIR_POLLUTION', 1)], flam=2, flav=[('CULTURE', 4), ('GOLD', 2)])

B(key='HZ_JINGDEZHEN_KILNS', kind='WW', name='Imperial Kilns of Jingdezhen', tech='TECH_HZ_GLAZING',
  and_techs=['TECH_AESTHETICS'], adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 3), ('Bonus', 'BONUS_FINE_CLAY'),
         ('PrereqOrBuildings', blist(['BUILDING_PORCELAIN_WORKSHOP', 'BUILDING_FACTORY_PORCELAIN_WARES',
                                      'BUILDING_MANUFACTURING_DISTRICT']))],
  eff=[('ExtraFreeBonuses', free_bonus([('BONUS_PORCELAIN', 3)])), ('CommerceChanges', commerce(3, 0, 4)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 4), ('AIR_POLLUTION', 3)], flam=0, flav=[('CULTURE', 6), ('GOLD', 4)],
  nuke=True)

# ------------------------------------------------------------------ Blast Furnace (Medieval, cost column 43)
B(key='HZ_WATER_BLOWN_FURNACE', name='Water-Blown Furnace', tech='TECH_HZ_BLAST_FURNACE', adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 2),
  gates=[('bRiver', 1), ('Bonus', 'BONUS_IRON_ORE'), ('PrereqBonuses', bonus_or(['BONUS_CHARCOAL', 'BONUS_COAL'])),
         ('PrereqOrBuildings', blist(['BUILDING_FORGE', 'BUILDING_FOUNDRY', 'BUILDING_METALS_MEGACOMPLEX']))],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 1)), ('YieldModifiers', yields(0, 5))],
  gp=None, props=[('AIR_POLLUTION', 5)], flam=10, flav=[('PRODUCTION', 6)])

B(key='HZ_FINERY_FORGE', name='Finery Forge', tech='TECH_HZ_BLAST_FURNACE', adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  obsolete='TECH_STEEL',
  gates=[('Bonus', 'BONUS_IRON_INGOTS'), ('PrereqInCityBuildings', blist(['BUILDING_HZ_WATER_BLOWN_FURNACE']))],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(3))],
  gp=None, props=[('AIR_POLLUTION', 3)], flam=10, flav=[('GOLD', 4), ('PRODUCTION', 3)])

B(key='HZ_IRON_LION_OF_CANGZHOU', kind='WW', name='Iron Lion of Cangzhou', tech='TECH_HZ_BLAST_FURNACE',
  adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_HZ_WATER_BLOWN_FURNACE']))],
  eff=[('BonusProductionModifiers', bonus_prod([('BONUS_IRON_INGOTS', 50)]))] + culture(4) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_WATER_BLOWN_FURNACE', (2,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flam=0, flav=[('PRODUCTION', 4), ('CULTURE', 4)], nuke=True)

# ------------------------------------------------------------------ Coke Smelting (Renaissance, cost column 59)
B(key='HZ_COKE_OVENS', name='Coke Ovens', tech='TECH_HZ_COKE_SMELTING', adv='ADVISOR_ECONOMY', sizes=(2, 1, 1, 1),
  gates=[('Bonus', 'BONUS_COAL')],
  eff=[('iHealth', -2), ('YieldModifiers', yields(0, 5)),
       ('BonusYieldModifiers', bonus_ymod([('BONUS_IRON_INGOTS', (0, 5))]))],
  gp=None, props=[('AIR_POLLUTION', 10)], flam=15, flav=[('PRODUCTION', 7)])

B(key='HZ_IRON_BRIDGE', kind='WW', name='The Iron Bridge', tech='TECH_HZ_COKE_SMELTING', adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 5), ('bRiver', 1), ('Bonus', 'BONUS_IRON_INGOTS'),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_COKE_OVENS']))],
  eff=[('iTradeRoutes', 1), ('BonusYieldModifiers', bonus_ymod([('BONUS_IRON_INGOTS', (0, 10))]))] + culture(3),
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 6)], flam=0, flav=[('PRODUCTION', 5), ('GOLD', 3)], nuke=True)

B(key='HZ_FREIBERG_MINING_ACADEMY', kind='NW', name='Freiberg Mining Academy', tech='TECH_HZ_COKE_SMELTING',
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 0, 1),
  gates=[('iPrereqPopulation', 5),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_WATER_BLOWN_FURNACE', 2), ('BUILDING_HZ_COKE_OVENS', 1)]))],
  eff=[('CommerceChanges', commerce(0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([(b, (0, 2)) for b in (
           'BUILDING_HZ_WATER_BLOWN_FURNACE', 'BUILDING_HZ_FINERY_FORGE', 'BUILDING_HZ_COKE_OVENS',
           'BUILDING_HZ_ELECTROLYTIC_REFINERY', 'BUILDING_HZ_ALUMINA_REFINERY', 'BUILDING_HZ_RARE_EARTH_SEPARATION_PLANT',
           'BUILDING_HZ_CATOM_FOUNDRY')]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flam=0, flav=[('SCIENCE', 6), ('PRODUCTION', 4)], nuke=False)

# ------------------------------------------------------------------ Vulcanization (Industrial, cost column 65)
B(key='HZ_RUBBER_GOODS_WORKS', name='Rubber Goods Works', tech='TECH_HZ_VULCANIZATION',
  adv='ADVISOR_ECONOMY', sizes=(2, 1, 1, 1),
  gates=[('Bonus', 'BONUS_VULCANIZED_RUBBER')],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(4))],
  gp=None, props=[('AIR_POLLUTION', 3)], flam=15, flav=[('PRODUCTION', 4), ('GOLD', 4)])

# ------------------------------------------------------------------ Aluminum Smelting (Industrial, cost column 65)
B(key='HZ_ELECTROLYTIC_REFINERY', name='Electrolytic Refinery', tech='TECH_HZ_ALUMINUM_SMELTING', adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 2),
  gates=[('Bonus', 'BONUS_COPPER_INGOTS')],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(3)),
       ('BonusCommercePercentChanges', bonus_c100([('BONUS_SILVER_INGOTS', (100,)), ('BONUS_GOLD_INGOTS', (100,))]))],
  gp=None, props=[('AIR_POLLUTION', 2), ('WATER_POLLUTION', 3)], flam=5, flav=[('GOLD', 5), ('PRODUCTION', 2)])

B(key='HZ_ALUMINA_REFINERY', name='Alumina Refinery', tech='TECH_HZ_ALUMINUM_SMELTING', adv='ADVISOR_ECONOMY',
  and_techs=[] if BAUXITE_ROWS_APPLIED else ['TECH_INDUSTRIALISM'],
  sizes=(2, 1, 1, 1),
  gates=[('Bonus', 'BONUS_BAUXITE_ORE')],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2))],
  gp=None, props=[('WATER_POLLUTION', 10)], flam=5, flav=[('PRODUCTION', 5), ('GOLD', 2)])

# ------------------------------------------------------------------ Rare Earth Processing (Information, cost column 87)
B(key='HZ_RARE_EARTH_SEPARATION_PLANT', name='Rare Earth Separation Plant', tech='TECH_HZ_RARE_EARTH_PROCESSING',
  adv='ADVISOR_SCIENCE', sizes=(2, 1, 1, 2),
  gates=[('Bonus', 'BONUS_RARE_EARTH_MINERALS'), ('bPrereqPower', 1)],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2, 3))],
  gp=None, props=[('WATER_POLLUTION', 10), ('AIR_POLLUTION', 3)], flam=10, flav=[('SCIENCE', 4), ('PRODUCTION', 4)])

B(key='HZ_BAYAN_OBO', kind='WW', name='Bayan Obo Mines', tech='TECH_HZ_RARE_EARTH_PROCESSING', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_RARE_EARTH_SEPARATION_PLANT']))],
  eff=[('iHealth', -2), ('ExtraFreeBonuses', free_bonus([('BONUS_RARE_EARTH_MINERALS', 4)])),
       ('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(10, 5))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('WATER_POLLUTION', 25), ('AIR_POLLUTION', 10)], flam=0,
  flav=[('PRODUCTION', 5), ('GOLD', 4), ('SCIENCE', 3)], nuke=False)

# ------------------------------------------------------------------ Programmable Matter (Transhuman, cost column 114)
B(key='HZ_CATOM_FOUNDRY', name='Catom Foundry', tech='TECH_HZ_PROGRAMMABLE_MATTER', adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 2),
  gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 30)), ('CommerceChanges', commerce(5, 5)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_CLAYTRONIC_ATOMS', 1)]))],
  gp=None, props=[('AIR_POLLUTION', 3)], flam=0, flav=[('PRODUCTION', 7), ('SCIENCE', 3)])


# ------------------------------------------------------------------ building texts: key -> (pedia, strategy)
T = {}
T['HZ_COPPICE_WOOD'] = (
    "A coppice is a wood that is cut to the ground on a regular cycle and grows back from the stumps. Hazel, oak, "
    "sweet chestnut, ash, hornbeam and many other trees send up a crown of straight new shoots from a cut stool, which "
    "can be cut again and again for centuries, every few years for birch and hazel, after decades for oak. Coppice woods supplied poles, hurdles, firewood "
    "and, above all, charcoal for the iron furnaces, glassworks and forges; an ironworks was valued by the woodland it "
    "could command. A well-kept coppice was a renewable fuel supply, and the open, sunny years after each cut made it "
    "rich in flowers, birds and butterflies. When coke replaced charcoal the coppices were neglected, and many were "
    "turned into plantations or left to grow tall. Some are worked again today for conservation and craft.",
    "A steady supply of fuel wood: a little production and health, and more production where the city has charcoal. It "
    "goes out of use with Coke Smelting.")
T['HZ_FAIENCE_WORKSHOP'] = (
    "Egyptian faience is not pottery at all. It is a paste of finely crushed quartz or sand with a little lime and "
    "natron or plant ash, moulded or modelled and then fired, when a glassy glaze forms on its surface, most often a "
    "brilliant blue or green coloured with copper. Workshops in Egypt and Mesopotamia made it for thousands of years: "
    "beads and amulets, scarabs, inlays for furniture and walls, tiles for the underground rooms of Djoser's step "
    "pyramid, little statues of gods and the blue hippopotamus figures placed in Middle Kingdom tombs. The Egyptians "
    "called it tjehenet. Faience was cheap enough for ordinary people and bright enough for "
    "kings, and its makers learned the colours and fluxes that later glassmakers used.",
    "Blue and green ornaments for everyone: a little happiness, gold and culture for a city with sand.")
T['HZ_JINGDEZHEN_KILNS'] = (
    "Jingdezhen, in Jiangxi province in south-eastern China, has made ceramics for well over a thousand years and took "
    "its present name from the Jingde reign of the Song emperor Zhenzong in the early eleventh century. White clay from "
    "the nearby hills, kaolin, named after the village of Gaoling, and porcelain stone made a ware that was white, hard "
    "and translucent. Under the Yuan dynasty its potters began to paint in cobalt blue under a clear glaze, and the Ming "
    "court set up an imperial factory there that made porcelain for the emperors. Its blue-and-white went to Persia, "
    "Africa and, by the shipload, Europe, where it was simply called china. In 1712 and 1722 the Jesuit Francois Xavier "
    "d'Entrecolles described its workshops, where a single piece passed through many hands, in letters that "
    "European potters read eagerly.",
    "The porcelain capital of the world: gold, culture and Great Artists, and porcelain to supply your cities and to "
    "trade. It must be built in a city with a Porcelain Workshop and fine clay.")
T['HZ_WATER_BLOWN_FURNACE'] = (
    "A blast furnace needs a strong, steady blast of air for hours and days, far more than men or horses can give at a "
    "bellows for long. Water power solved it. In China the official Du Shi used water wheels to work the bellows of iron "
    "furnaces in AD 31, and later Chinese engineers drove them with wheels and crankshafts. In Europe the furnaces of "
    "the twelfth and thirteenth centuries stood beside streams for the same reason, with great leather bellows pumped "
    "by a wheel turning in the race. Such a furnace was tapped once or twice a day, and the liquid iron ran into a bed "
    "of sand moulds, a main channel with side branches that reminded workers of a sow feeding her piglets: hence pig "
    "iron. A furnace in blast ran without stopping for months at a time.",
    "Water-blown, so it must stand on a river: a little more production for a river city with iron ore, a forge and "
    "charcoal or coal. Its iron feeds the Finery Forge.")
T['HZ_FINERY_FORGE'] = (
    "Pig iron from a blast furnace is hard and brittle, full of carbon. A finery forge turned it into wrought iron, "
    "tough enough to be hammered into tools, nails and bars. The pig was melted in a charcoal hearth under a blast of "
    "air that burned out the carbon, and the spongy lump that formed was beaten under a water-powered hammer into a "
    "bar. Chinese ironworkers had fined cast iron by stirring it in the open air since the Han dynasty; in Europe the "
    "finery spread from the fifteenth century, and the Walloon method practised at the Swedish forges of Uppland made "
    "the famous Oregrund iron, prized by English steelmakers. Bar iron travelled across Europe as a trade good. "
    "Puddling furnaces fired with coal replaced the fineries from the 1780s, and steel ended the age of wrought iron.",
    "Bar iron is a trade good: gold and a little production for a city with a Water-Blown Furnace. It goes out of use "
    "with Steel.")
T['HZ_IRON_LION_OF_CANGZHOU'] = (
    "In 953, under the short-lived Later Zhou dynasty, the founders of Cangzhou in what is now Hebei province cast an "
    "iron lion more than five metres tall and about six metres long, weighing an estimated forty tonnes. It was poured "
    "in stages into one great piece-mould, and the seams of the mould still show on its flanks. On its back it carries "
    "a basin-shaped lotus throne, which probably once held a bronze statue of the bodhisattva Manjushri, whose mount "
    "the lion is. Local people call it Zhenhai Hou, the Sea-Suppressing Howler, and a legend says its roar drove off a "
    "dragon that was flooding the land. It is the largest and oldest surviving cast-iron artwork known in China, a "
    "witness to what Chinese founders could do with the liquid iron of the blast furnace. A storm toppled it in 1803, "
    "and well-meant repairs have cracked it; since 2021 a great roof has sheltered it.",    "Fame for your ironfounders: culture and Great Engineers, and every Water-Blown Furnace in your empire earns gold. "
    "It needs a Water-Blown Furnace in the city, so a river city, and goes faster with iron ingots.")
T['HZ_COKE_OVENS'] = (
    "Coke is made by heating coal without air until its tar and gases are driven off. The first coke was made by burning "
    "coal in open heaps, so that only the outside burned, like a charcoal burner's stack; later coke was made in long rows of "
    "domed brick beehive ovens, each glowing for two or three days and lighting the night sky of the coalfields while "
    "their smoke and gases went to waste. Later by-product ovens, tight batteries of narrow chambers, "
    "collected the gas, tar, ammonia and benzene, which fed the gasworks and the chemical industry. Coke oven batteries "
    "still stand beside the blast furnaces of every integrated steelworks in the world, and they are still among the "
    "dirtiest workplaces of industry.",
    "A little more production from coal, and a little more again where the city has iron ingots. Coke Ovens never go "
    "out of date, but they foul the air.")
T['HZ_IRON_BRIDGE'] = (
    "The Iron Bridge crosses the River Severn in the gorge below Coalbrookdale in Shropshire. It was the first major "
    "bridge in the world built of cast iron. The architect Thomas Farnolls Pritchard proposed it, and Abraham Darby the "
    "Third, grandson of the man who first smelted iron with coke, built it between 1777 and 1779; it opened to traffic on the "
    "first day of 1781. Its single arch spans about thirty metres, and its builders, having no rules for iron, joined "
    "the ribs with the dovetails, mortises and wedges of carpentry. The bridge drew painters and tourists from the "
    "start and gave its name to the town that grew around it. Today the Ironbridge Gorge, with its furnaces, kilns "
    "and museums, is a World Heritage Site.",
    "A bridge that made a gorge famous: an extra trade route, more production from iron, culture and Great Engineers. "
    "It must stand by a river in a city with Coke Ovens.")
T['HZ_FREIBERG_MINING_ACADEMY'] = (
    "The Bergakademie at Freiberg in Saxony was founded in 1765 to train mining officials and metallurgists for the "
    "silver mines of the Ore Mountains, and it is the oldest existing university of mining and metallurgy in the world. "
    "Abraham Gottlob Werner taught geology there for forty years and drew students from all over Europe, among them "
    "Alexander von Humboldt. Its chemists, working on the ores of the district, discovered two new elements: indium in "
    "1863, named after the indigo line in its spectrum, and germanium in 1886. Its graduates ran mines, smelters and "
    "mints across Europe and the Americas, and carried its methods with them. "
    "It still teaches the science of raw materials today.",
    "The academy of the Forge: research and Great Scientists here, and every furnace, refinery and foundry of the "
    "Forge in your empire adds research. It needs Coke Ovens and Water-Blown Furnaces in your empire, which stand only in river cities.")
T['HZ_RUBBER_GOODS_WORKS'] = (
    "A rubber works of the nineteenth century took vulcanized rubber, often mixed with fillers, and turned it into "
    "hundreds of products. Thomas Hancock's masticator, a toothed roller turning in a drum, shredded and kneaded rubber into "
    "a workable mass; calenders pressed it into sheets and coated cloth with it; presses and steam-heated moulds cured "
    "it into shape. Out came belts that carried power from steam engines to machines, hoses for fire engines, gaskets "
    "and valves for pumps, buffers and springs for railway carriages, waterproof boots and coats, hot-water bottles, "
    "balls and, later, tyres. The North British Rubber Company in Edinburgh, founded by two Americans in 1856, made boots "
    "by the million. Rubber factories were hot and smelled of sulphur and solvents, but their goods kept the machines "
    "of the age running.",
    "Rubber manufactures sell well and keep machines running: production and gold for a city with vulcanized rubber, "
    "which the Factory (Rubber) makes from this technology on.")
T['HZ_ELECTROLYTIC_REFINERY'] = (
    "In an electrolytic refinery, plates of impure copper hang in tanks of copper sulphate solution between thin sheets "
    "of pure copper. A current dissolves the impure plates and builds up the pure ones, while the gold, silver and other "
    "metals the copper contained fall to the bottom as a slime. James Balleny Elkington patented the method in 1865 "
    "and the first commercial refinery of the kind opened at Pembrey in South Wales around 1870. Electrolytic "
    "copper was pure enough to carry electricity well, so it became the metal of telegraph, telephone and power wires, "
    "and the precious metals recovered from the slime paid a good part of the bill. The same idea, splitting a metal "
    "out of a solution or a melt with electricity, gave the world cheap aluminium.",
    "Pure copper and precious metals from the slime: gold for a city with copper, and more if it also has silver or "
    "gold.")
T['HZ_ALUMINA_REFINERY'] = (
    "Aluminium smelters do not use bauxite directly; they need alumina, pure aluminium oxide, a white powder. In 1888 "
    "the Austrian chemist Carl Josef Bayer devised the process still used for almost all of it: crushed bauxite is "
    "digested in hot caustic soda, which dissolves the alumina and leaves iron oxides and sand behind; the clear liquor "
    "is cooled and seeded so that aluminium hydroxide crystallises out, and the hydroxide is roasted in kilns to "
    "alumina. It takes about two tonnes of alumina to make a tonne of aluminium. The residue, a caustic red mud, piles up "
    "in huge ponds beside every refinery, and when a dam of red mud broke at Ajka in Hungary in 2010, it flooded "
    "villages and killed ten people.",
    "Turns bauxite into the feedstock of aluminium: production and gold, but red mud fouls the water. It needs "
    "bauxite, which Aluminum Smelting reveals.")
T['HZ_RARE_EARTH_SEPARATION_PLANT'] = (
    "A rare earth separation plant takes a concentrate of mixed rare earth minerals and turns it into pure oxides, one "
    "element at a time. The ore is cracked with acid or alkali and the rare earths taken into solution; the solution "
    "then flows through long chains of mixer-settlers, hundreds of small tanks in which an organic solvent is stirred "
    "with the liquid and allowed to separate again, each stage shifting the balance a little between two neighbouring "
    "elements. Because the rare earths are so alike, a plant may need hundreds of stages to deliver neodymium, "
    "praseodymium, dysprosium or europium of high purity. The plants are costly, use large amounts of acid and leave "
    "waste that is often slightly radioactive from the thorium that rare earth ores contain.",
    "Separated rare earths for magnets, phosphors and catalysts: production, gold and research for a powered city with "
    "rare earth minerals, at a cost in pollution.")
T['HZ_BAYAN_OBO'] = (
    "Bayan Obo, in Inner Mongolia north of the steel city of Baotou, is the largest known deposit of rare earths in the "
    "world. Chinese geologists found its iron ore in 1927, and rare earth minerals were identified there in the 1930s. "
    "The open pits were developed from the 1950s for iron for the Baotou steelworks, and the rare earths, at first a "
    "by-product, made China from the 1980s onward the main supplier of the world, for many years with most of its "
    "production. The price has been heavy: the waste of the mine and the separation plants has been pumped for decades "
    "into a vast tailings lake near Baotou, and each tonne of ore processed leaves acid wastewater and radioactive "
    "residue behind.",
    "Rare earths in quantity for your empire and for trade, with production, gold and research, at a heavy cost in "
    "pollution and health. It must be built in a large city with a Rare Earth Separation Plant.")
T['HZ_CATOM_FOUNDRY'] = (
    "A catom foundry would manufacture the building blocks of programmable matter. In the claytronics proposal of "
    "Carnegie Mellon University, each catom is a tiny module with its own processor, power store and means of "
    "gripping and rolling over its neighbours, by electrostatic forces, and of talking to them. Prototype "
    "catoms of the 2000s were several centimetres across; to make a solid object that looks and feels real they must be "
    "made far smaller, in huge numbers and very cheaply, much as microchips are printed on silicon wafers. A foundry "
    "would print catoms by the billion, test them and load them with the software that lets a mass of them hold a shape, "
    "change it and repair itself.",
    "A great source of production and some gold and research for a powered city, and it supplies your empire with "
    "claytronic atoms from Programmable Matter on.")

# ------------------------------------------------------------------ art: key -> (icon subject, splash subject or None, colours / notes)
A = {}
A['HZ_COPPICE_WOOD'] = (
    "A cut hazel stool, a low stump crowned with a fan of tall straight green shoots, a neat bundle of cut poles leaning "
    "beside it.", None, "Fresh greens, pale cut wood and brown bark; spring daylight.")
A['HZ_FAIENCE_WORKSHOP'] = (
    "A small Egyptian faience hippopotamus figure, bright turquoise-blue with black painted lotus flowers on its body.",
    None, "Brilliant turquoise blue with black line work; one figure, centred.")
A['HZ_JINGDEZHEN_KILNS'] = (
    "A blue-and-white Chinese porcelain vase with a painted dragon, in front of the dome of a brick kiln with a glowing "
    "door.",
    "Jingdezhen in the Ming dynasty on a misty morning: rows of long brick kilns climb a hillside, smoke drifting from "
    "their chimneys; in the foreground workers in blue cotton carry boards stacked with unfired white bowls, a painter "
    "with a fine brush decorates a large vase in cobalt blue, and a finished blue-and-white vase with a dragon stands on "
    "a table. A river with boats loaded with crates of porcelain runs below.",
    "Cobalt blue and porcelain white against warm brick and soft grey mist.")
A['HZ_WATER_BLOWN_FURNACE'] = (
    "A squat stone furnace tower with a glowing orange tap hole at its foot and a wooden water wheel turning beside it.",
    None, "Grey stone, glowing orange iron, brown wood and blue water.")
A['HZ_FINERY_FORGE'] = (
    "A heavy water-driven trip hammer striking a glowing bar of iron on an anvil, sparks flying.", None,
    "Dark iron and timber, bright orange-white glow and sparks.")
A['HZ_IRON_LION_OF_CANGZHOU'] = (
    "A massive dark cast-iron lion seen from the side, mouth open, a large lotus-flower seat on its back.",
    "A plain in northern China under a wide pale sky: a huge dark-grey cast-iron lion, mouth open as if roaring, stands "
    "on a low stone platform with a great basin-shaped lotus seat on its back; the seams of its mould show on its "
    "flanks. Small figures of visitors in Song-era robes look up at it, and in the distance a line of grey sea lies on "
    "the horizon.",
    "Dark iron grey with rust brown accents, pale sky, muted ochre earth; solemn and monumental.")
A['HZ_COKE_OVENS'] = (
    "A row of three domed brick beehive ovens, each with a glowing arched door and a plume of smoke above.", None,
    "Red-brown brick, orange glow, grey-black smoke against a dusky sky.")
A['HZ_IRON_BRIDGE'] = (
    "A single semicircular cast-iron arch bridge of open ribs over a river, black against green banks.",
    "The Severn gorge in the late eighteenth century: a single elegant black cast-iron arch, its five ribs and circles "
    "clearly visible, spans a brown river between wooded slopes; small horse-drawn carts and people in tricorn hats "
    "cross it, a sailing barge passes underneath, and the smoke of furnaces rises from the valley beyond.",
    "Black iron, deep green woods, brown river water and warm hazy light; must be recognisably the Iron Bridge.")
A['HZ_FREIBERG_MINING_ACADEMY'] = (
    "Crossed mining hammer and pick (the Schlagel und Eisen emblem) in front of an open book.",
    "A Saxon mountain town in the eighteenth century: a dignified baroque academy building with a steep roof stands on "
    "a cobbled square; in a lecture room seen through a tall window, a professor holds up a mineral specimen to students "
    "in dark coats, while outside miners in black uniforms with lanterns walk past and a headframe of a silver mine rises "
    "on the hill behind.",
    "Black and gold of the miners' uniforms, white walls, grey slate roofs, green hills.")
A['HZ_RUBBER_GOODS_WORKS'] = (
    "A coiled black rubber hose with a brass nozzle beside a single rubber boot.", None,
    "Glossy black rubber, brass, a warm workshop background.")
A['HZ_ELECTROLYTIC_REFINERY'] = (
    "A tank of blue liquid with copper plates hanging in it from a bar, a small electric spark at the wire.", None,
    "Copper orange, bright blue solution, a touch of gold.")
A['HZ_ALUMINA_REFINERY'] = (
    "A tall white silo and a pile of white alumina powder beside a pond of red mud.", None,
    "White, silver-grey, and rust red; clean industrial lines.")
A['HZ_RARE_EARTH_SEPARATION_PLANT'] = (
    "A row of small glass tanks, each with liquid of a slightly different colour, from pale pink to green.", None,
    "Pastel pinks, greens and lilacs of rare earth salts on steel grey.")
A['HZ_BAYAN_OBO'] = (
    "A deep terraced open-pit mine seen from above, with a single giant haul truck.",
    "The steppe of Inner Mongolia under a hazy sky: an enormous terraced open-pit mine cuts into a brown hill, huge "
    "haul trucks crawl up its spiral roads, and in the distance the chimneys of a steelworks and a broad grey-green "
    "tailings lake spread toward the horizon.",
    "Ochre and rust browns, grey-green tailings water, hazy yellow sky; serious, not glamorous.")
A['HZ_CATOM_FOUNDRY'] = (
    "A heap of tiny silver spheres flowing together to form the shape of a cup.", None,
    "Silver, white and a soft electric blue glow on dark grey.")

TECH_ART = {
    'TECH_HZ_CHARCOAL_BURNING': "A smouldering charcoal stack: a dome of earth and turf with thin wisps of smoke and a "
                                "glowing red opening at the base. Brown earth, red glow, grey smoke.",
    'TECH_HZ_GLAZING': "A small round pot with a shining turquoise glaze dripping down its sides. Turquoise, cream "
                       "and a white highlight.",
    'TECH_HZ_BLAST_FURNACE': "A stream of glowing orange molten iron pouring from a furnace tap into a sand channel. "
                             "Orange-white, dark grey, black.",
    'TECH_HZ_COKE_SMELTING': "A lump of grey porous coke glowing red at its edges. Silver grey, black and red.",
    'TECH_HZ_VULCANIZATION': "A black rubber ring (a simple tyre) with a small yellow flame of sulphur beside it. "
                             "Black, sulphur yellow, a touch of red.",
    'TECH_HZ_ALUMINUM_SMELTING': "A shining silver aluminium ingot with a white lightning bolt above it. Silver, white "
                                 "and electric blue.",
    'TECH_HZ_RARE_EARTH_PROCESSING': "A strong magnet in the shape of a horseshoe made of silver metal, holding a cluster "
                                     "of small lilac and pink crystals. Silver, lilac, pink.",
    'TECH_HZ_PROGRAMMABLE_MATTER': "A cloud of tiny silver spheres arranging themselves into a cube. Silver, white "
                                   "and pale blue glow on black.",
}

# ==================================================================== RE-HOMES (verdicts from tools\rehome_check.py, 2026-11-14)
REHOME = [
    ('BUILDING_CHARCOAL_BURNER', 'building', 'TECH_METAL_CASTING', 'TECH_HZ_CHARCOAL_BURNING',
     'it IS the subject (charcoal kilns); rehome_check.py: column 25 -> 23, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_GLAZE_MAKER', 'building', 'TECH_ORNAMENTATION', 'TECH_HZ_GLAZING',
     'it IS the subject (glaze making); rehome_check.py: column 27 -> 25.5, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_FACTORY_RUBBER', 'building', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION',
     'it makes Vulcanized Rubber from rubber and sulphur, which is vulcanization itself; with the BONUS_VULCANIZED_RUBBER '
     'rows the good counts from Vulcanization too; rehome_check.py: column 65 -> 65. VERDICT: SAFE-SAME'),
    ('BUILDING_SMELTER_ALUMINUM', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'it IS the subject (aluminium reduction); with the bauxite rows and Mine (Bauxite) the whole chain arrives with '
     'Aluminum Smelting; rehome_check.py: column 72 -> 65, helps Resources - Aluminum Ingots, nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BUILDING_MINE_BAUXITE', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'the mine that feeds the aluminium chain, together with the BONUS_BAUXITE_ORE rows; rehome_check.py: '
     'column 72 -> 65, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_NATIONAL_SMELTER_ALUMINUM', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'an aluminium smelter (National Wonder form); needs bauxite; rehome_check.py: column 72 -> 65, helps Resources - '
     'Aluminum Ingots, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BUILDING_SMITH_ALUMINUM', 'building', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'works aluminium ingots into wares, together with the BONUS_ALUMINUM_INGOTS rows; rehome_check.py: column 72 -> 65, '
     'nothing stranded. VERDICT: SAFE-EARLIER'),
    # live bonuses whose technology moves with the weave (kinds bonus-reveal / bonus-trade = TechReveal / TechCityTrade
    # of the BonusInfo, applied by a module merge entry; accepted by the coordinator 2026-11-14)
    ('BONUS_BAUXITE_ORE', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'bauxite matters because of the Hall-Heroult and Bayer processes: the Alumina Refinery, Smelter (Aluminum), Mine '
     '(Bauxite) and National Smelter - Aluminum use it from Aluminum Smelting; rehome_check.py: nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BONUS_BAUXITE_ORE', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'as the reveal row (TechReveal and TechCityTrade are the same technology for this bonus). VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_INGOTS', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'the product of the Smelter (Aluminum), which now arrives with Aluminum Smelting; rehome_check.py: nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_INGOTS', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'as the reveal row. VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_WARES', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'the product of Smith (Aluminum), which now arrives with Aluminum Smelting; rehome_check.py: nothing stranded. '
     'VERDICT: SAFE-EARLIER'),
    ('BONUS_ALUMINUM_WARES', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING',
     'as the reveal row. VERDICT: SAFE-EARLIER'),
    ('BONUS_VULCANIZED_RUBBER', 'bonus-reveal', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION',
     'vulcanized rubber IS the product of vulcanization; the re-homed Factory (Rubber) makes it; same cost column 65; '
     'rehome_check.py: nothing stranded. VERDICT: SAFE-SAME'),
    ('BONUS_VULCANIZED_RUBBER', 'bonus-trade', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION',
     'as the reveal row. VERDICT: SAFE-SAME'),
    ('BONUS_CLAYTRONIC_ATOMS', 'bonus-reveal', 'TECH_ANIMAMATERIALS', 'TECH_HZ_PROGRAMMABLE_MATTER',
     'catoms are claytronic atoms: the Catom Foundry (Programmable Matter) makes them; live producers Animamaterial '
     'Factory (116) and Picotech Complex (134), consumers Claytronic Fire Suppression (116) and Self-Aware City (115); '
     'rehome_check.py: nothing stranded. VERDICT: SAFE-EARLIER'),
    ('BONUS_CLAYTRONIC_ATOMS', 'bonus-trade', 'TECH_ANIMAMATERIALS', 'TECH_HZ_PROGRAMMABLE_MATTER',
     'as the reveal row. VERDICT: SAFE-EARLIER'),
]

# ==================================================================== GREAT PEOPLE NAMES (nobody living; checked against the game)
GP = [
    ('UNIT_GREAT_ENGINEER', 'Du Shi', 'Han official, prefect of Nanyang, who drove the bellows of iron furnaces with water power in AD 31'),
    ('UNIT_GREAT_ENGINEER', 'Abraham Darby', '1678-1717, Quaker ironmaster who first smelted iron with coke at Coalbrookdale (1709)'),
    ('UNIT_GREAT_ENGINEER', 'Henry Cort', 'about 1740-1800, English ironmaster who patented puddling and grooved rolling of iron (1783-84)'),
    ('UNIT_GREAT_ENGINEER', 'Benjamin Huntsman', '1704-1776, Doncaster clockmaker who developed crucible steel at Sheffield (1740s)'),
    ('UNIT_SCIENTIST', 'Charles Martin Hall', '1863-1914, American chemist who found the electrolytic aluminium process (1886)'),
    ('UNIT_SCIENTIST', 'Paul Heroult', '1863-1914, French metallurgist who found the same process independently (1886) and the electric arc steel furnace'),
    ('UNIT_SCIENTIST', 'Johan Gadolin', '1760-1852, Finnish chemist who identified the first rare earth, the earth later named yttria (1794)'),
    ('UNIT_SCIENTIST', 'Carl Auer von Welsbach', '1858-1929, Austrian chemist who split didymium into praseodymium and neodymium (1885)'),
    ('UNIT_SCIENTIST', 'Vannoccio Biringuccio', 'about 1480-1539, Sienese metallurgist, author of Pirotechnia (1540), one of the first printed books on metallurgy'),
    ('UNIT_MERCHANT', 'Thomas Hancock', '1786-1865, English rubber manufacturer, inventor of the masticator and of a British vulcanization patent'),
    ('UNIT_ARTIST', 'Bernard Palissy', 'about 1510-1590, French potter who sought for years the secret of white enamel glazes'),
    ('UNIT_ARTIST', 'Tang Ying', '1682-1756, superintendent of the imperial porcelain works at Jingdezhen under the Qing'),
]

HINTS = [
    "Coke Ovens never go out of date, and once you build the Freiberg Mining Academy every furnace, refinery and "
    "foundry of the Forge adds research in every city that has one.",
    "Aluminum Smelting reveals bauxite and brings the whole aluminium chain at once; its Electrolytic Refinery needs "
    "only copper ingots and earns more gold in a city that also has silver or gold ingots.",
]


# ==================================================================== emit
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
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k in ('WW', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    if e.get('and_techs'):
        L.append(('TechTypes', techlist(e['and_techs'])))
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 10 if k in ('WW', 'NW') else 2))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L.append(('iConquestProb', 100))
    elif k == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e.get('flam'):
        L.append(('Properties', static_props([('FLAMMABILITY', e['flam'])])))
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


def text_rows(key, value):
    return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(value), '\t</TEXT>']


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    problems = []
    plan = dict((t['type'], t) for t in __import__('hz_r7').thread_techs('TG'))
    # --- technologies
    for t, adv, fl, eff, _ in TECHS:
        if t not in plan:
            problems.append('%s is not a TG technology of the plan' % t)
        if t not in TT:
            problems.append('%s: no texts' % t)
            continue
        pedia, quote, qsrc, strat = TT[t]
        for label, s in (('pedia', pedia), ('quote', quote), ('strategy', strat), ('source', qsrc)):
            if bad_chars(s):
                problems.append('%s %s: bad character' % (t, label))
        if not 120 <= words(pedia) <= 200:
            problems.append('%s pedia %d words' % (t, words(pedia)))
        if 'PENDING' in quote or 'PENDING' in qsrc:
            problems.append('%s: quotation not filled in yet' % t)
        if len(quote) > 220:
            problems.append('%s: quote %d characters' % (t, len(quote)))
    # --- buildings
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
        for label, s in (('name', e['name']), ('pedia', pedia), ('strategy', strat), ('icon', A[k][0]),
                         ('splash', A[k][1] or ''), ('notes', A[k][2])):
            if bad_chars(s):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(pedia) <= 160:
            problems.append('%s pedia %d words' % (k, words(pedia)))
        if re.search(r'\d', strat):
            problems.append('%s strategy has a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', strat)) > 2:
            problems.append('%s strategy has more than two sentences' % k)
        if (e['kind'] in ('WW', 'NW')) != bool(A[k][1]):
            problems.append('%s: splash subject wrong for kind %s' % (k, e['kind']))
        if e['tech'] not in plan:
            problems.append('%s: PrereqTech %s is not a TG technology' % (k, e['tech']))
    print('techs %d, buildings %d (REG %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
        sum(1 for e in SPEC if e['kind'] == 'NW')))
    for e in SPEC:
        print('  %-3s %-34s %-30s %6d  pedia %3d w' % (e['kind'], e['key'], e['tech'], cost(e), words(T[e['key']][0])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        if any('quotation not filled' not in p for p in problems):
            sys.exit(1)

    # --- building XML
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TG (round 7 "Tapestry", thread "the Forge": fire, metal, materials): %d buildings, '
           '%d World Wonders, %d National Wonder -->' % (sum(1 for e in SPEC if e['kind'] == 'REG'),
                                                        sum(1 for e in SPEC if e['kind'] == 'WW'),
                                                        sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TG, 'Modules', 'Horizons', 'Horizons_TG_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # --- game text (technologies first, then buildings)
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for t, adv, fl, eff, _ in TECHS:
        pedia, quote, qsrc, strat = TT[t]
        base = 'TXT_KEY_' + t
        txt += text_rows(base, plan[t]['name'])
        txt += text_rows(base + '_PEDIA', pedia)
        txt += text_rows(base + '_QUOTE', quote)
        txt += text_rows(base + '_STRATEGY', strat)
    for e in SPEC:
        base = 'TXT_KEY_BUILDING_' + e['key']
        txt += text_rows(base, e['name'])
        txt += text_rows(base + '_PEDIA', T[e['key']][0])
        txt += text_rows(base + '_STRATEGY', T[e['key']][1])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TG_CIV4GameText.xml'), '\n'.join(txt))

    # --- techs_TG.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t, adv, fl, eff, _ in TECHS:
        rows.append('\t'.join((t, adv, fl, eff, TT[t][2])))
    write(os.path.join(TG, 'techs_TG.tsv'), '\n'.join(rows) + '\n')

    # --- art_TG.tsv
    rows = ['id\tkind\tsubject\tbrief']
    for t, adv, fl, eff, _ in TECHS:
        rows.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', plan[t]['name'] + ' (technology)',
                               TECH_ART[t] + ' Emblem for a 48-pixel technology button: one bold object, no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        icon, splash, notes = A[e['key']]
        rows.append('\t'.join((i, 'icon', e['name'], icon + ' ' + notes + ' 64x64 button: one bold silhouette, no text.')))
        if splash:
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            rows.append('\t'.join((i, 'splash', e['name'], splash + ' ' + notes + ' 720x480 %s splash; no text.' % label)))
    write(os.path.join(TG, 'art_TG.tsv'), '\n'.join(rows) + '\n')

    # --- rehome_TG.tsv, gp_names_TG.tsv, hints_TG.json
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TG, 'rehome_TG.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TG, 'gp_names_TG.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TG, 'hints_TG.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: building XML, game text, techs / art / rehome / gp_names tables, hints')


if __name__ == '__main__':
    main()
