# -*- coding: ascii -*-
"""Generator for Horizons batch CM (round 8 "Crescendo"): the thread "the Mine" - mining and geology.

    python gen_cm.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CM_CIV4BuildingInfos.xml     9 ordinary buildings (2 of them for space cities near the Sun),
                                                         4 World Wonders, 1 National Wonder (the capstone)
  XML\\GameText\\Modules\\Horizons\\Horizons_CM_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CM.tsv, art_CM.tsv, rehome_CM.tsv, gp_names_CM.tsv, hints_CM.json
Edit here and re-run; never hand-edit the generated files. notes_CM.md is written by hand.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CM))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_SOLAR_SYSTEM']          # deep-space colonies: open space and the small bodies, Mercury included
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

USE_TRADITION = True     # the capstone's free promotion PROMOTION_HZ_TRADITION_MINE (batch NT); off if NT is not installed


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CM' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CM = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 - space buildings too (R8-B13)."""
    return COST_BASE[int(PLAN_CM[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK / CF pattern)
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


def bonuslist(items):
    return ('raw', [('Bonus', b) for b in items])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def gbpm(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_bonuses(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonus_yields(pairs):                       # flat yields while the city has the bonus
    return ('raw', [('BonusYieldChange', [('BonusType', b), ('YieldChanges', yields(*y))]) for b, y in pairs])


def bonus_yield_mods(pairs):                   # percent yields while the city has the bonus
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', h)]) for b, h in pairs])


def plot_yields(pairs):                        # yields on every plot of that kind the city works (CvCity::getYieldChangeAt)
    return ('raw', [('PlotYieldChange', [('PlotType', p), ('Yields', yields(*y))]) for p, y in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


FS, MD, SA, OD, OP, OF, MX = ('TECH_HZ_FIRE_SETTING', 'TECH_HZ_MINE_DRAINAGE', 'TECH_HZ_SILVER_AMALGAMATION',
                              'TECH_HZ_OIL_DRILLING', 'TECH_HZ_OPEN_PIT_MINING', 'TECH_HZ_OCEAN_FLOOR_MINING',
                              'TECH_HZ_MERCURY_DISASSEMBLY')
COLONY = 'BUILDING_SPACE_COLONY_DEEP_SPACE'     # auto-built core of every deep-space colony (Mercury included)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[FS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:2', 'bGoodyTech:1',
    'Diodorus Siculus, Library of History III.12.4 (about 60 BC), trans. C. H. Oldfather, Loeb Classical Library (1935), '
    'as published on LacusCurtius (penelope.uchicago.edu, Diodorus Siculus Book III, chapters 1-33)',
    "Long before gunpowder, miners broke hard rock with fire. They stacked dry wood against the rock face and let it "
    "burn; the heat cracked the stone, which could then be prised off with picks and wedges, and the hot face was "
    "sometimes doused with water. Traces of the method from the Copper Age have been found in southern France, and "
    "Bronze Age miners in the Alps, around Schwaz and Brixlegg in Tyrol, used it to win the copper ore that, alloyed "
    "with tin, made Bronze Working possible. Diodorus Siculus described it in the gold mines of Egypt about 60 BC, "
    "Pliny the Elder told of rock broken with fire and vinegar, and wood ash found at the Roman gold mine of Dolaucothi "
    "in Wales shows the same work. Underground the fumes could kill, and Georgius Agricola warned in 1556 that miners "
    "must stay out of the workings while the fires burned. The method devoured firewood, the same fuel the charcoal "
    "burners wanted, yet it lasted for thousands of years: at the Rammelsberg in the Harz it was still in use at the "
    "end of the 1870s.",
    '"The gold-bearing earth which is hardest they first burn with a hot fire, and when they have crumbled it in this '
    'way they continue the working of it by hand..." - Diodorus Siculus',
    "Fire-Setting lets miners burn their way through hard rock: the Fire-Setting Gallery adds production to mining "
    "towns, above all where copper and tin ore are at hand, and the way to Bronze Working opens.",
    'A rock face in a dark tunnel with a stack of burning logs against it, cracks of orange light running through the '
    'stone. Flame orange, soot black and rock grey.')
TECHS[MD] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:2;FLAVOR_SCIENCE:2', '',
    'Georgius Agricola, De re metallica (1556), Book VI, trans. Herbert Clark Hoover and Lou Henry Hoover (1912), '
    'Project Gutenberg ebook 38015',
    "Every deep mine fills with water. Roman miners at Rio Tinto in Spain lifted it with sixteen treadwheels working in "
    "pairs, each pair raising it about three and a half metres, and a bucket from such a wheel found at Dolaucothi in "
    "Wales has been dated to about AD 90. Medieval miners drove drainage adits, tunnels from a lower valley that let "
    "the water run away by itself. In his De re metallica of 1556 Georgius Agricola set out the law of such tunnels and "
    "the pumps of his day, from rag-and-chain pumps turned by men to three great pumps at Schemnitz in the Carpathians, "
    "driven by ninety-six horses, that lifted water from 660 feet down. In the Harz mountains miners built dams, "
    "ditches and tunnels to turn hundreds of water wheels for their pumps. The need to drain ever deeper pits drove "
    "invention: Thomas Savery called his steam pump of 1698 the Miner's Friend, and the first Newcomen engine was set "
    "up in 1712 to pump out a coal pit near Dudley Castle in England, opening the way for deep Coal Mining.",
    '"Human strength cannot draw water higher than this, because such very heavy labour exhausts not only men, but even '
    'horses; only water-power can drive continuously a drum of this kind." - Georgius Agricola',
    "Mine Drainage keeps the pits dry: the Drainage Adit makes hill towns more productive, the Upper Harz Water "
    "Management System makes every hill its city works yield more, and the road to Coal Mining opens.",
    'A wooden rag-and-chain pump in a mine shaft, its chain of leather balls running over a drum, water spilling from '
    'the spout into a wooden trough. Wood brown, water blue, iron black.')
TECHS[SA] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:7;FLAVOR_PRODUCTION:3', '',
    'Miguel de Cervantes, Don Quixote, Part II (1615), chapter 71, trans. John Ormsby (1885), Project Gutenberg '
    'ebook 996',
    "Silver ore too poor to smelt can still be worked with mercury, which takes up the silver into an amalgam. In 1554 "
    "Bartolome de Medina, a merchant from Seville who had learned the method from a German known as Maestro Lorenzo, "
    "put it to work at scale at Pachuca in New Spain: finely ground ore was mixed with water, salt, copper sulphate and "
    "mercury on a paved yard, the patio, and trodden by labourers and mules for six to eight weeks, then the amalgam was "
    "washed out and heated until the mercury boiled away. The method lived on mercury, which the Spanish crown kept as "
    "a monopoly, from Almaden in Spain and from Huancavelica in Peru, found in 1563. Amalgamation reached the Andes in "
    "1571 and Peru's silver output rose fivefold in four years, dug at Potosi by thirteen thousand forced labourers of "
    "the mita every year. Spanish America produced three-fifths of the world's silver before 1900; from 1565 the Manila "
    "galleons carried it across the Pacific to China, and the flood of bullion shaped the thinking of Mercantilism.",
    '"...the treasures of Venice, the mines of Potosi, would be insufficient to pay thee." - Miguel de Cervantes',
    "Silver Amalgamation turns poor silver ore into bullion: the Amalgamation Patio makes Silver Ingots where silver ore "
    "and cinnabar meet, the Valenciana Mine pays for every silver mine you own, and Mercantilism lies ahead.",
    'A heap of grey ore sand on a stone-paved yard with bright silver beads of mercury gleaming in it and a single '
    'hoofprint pressed into the heap. Silver, slate grey and earth brown.')
TECHS[OD] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:4', '',
    'Marco Polo, The Book of Ser Marco Polo, Book I, chapter III "Description of Greater Armenia", trans. Henry Yule, '
    'revised by Henri Cordier (1903), Project Gutenberg ebook 10636',
    "Drilling began as a search for salt. Well-makers in Sichuan lifted and dropped heavy iron bits, hung from bamboo, "
    "to cut down through rock to brine, and burned the natural gas they met to boil it; the Shenhai well at Zigong "
    "reached about 1,001 metres in 1835. Wells for petroleum itself followed in the nineteenth century: at Bibi-Heybat "
    "near Baku a well was drilled with percussion tools in 1846, Ignacy Lukasiewicz sank one of the first modern oil "
    "wells at Bobrka in Galicia in 1854, a commercial well opened at Oil Springs in Ontario in 1858, and in August 1859 "
    "Edwin Drake's steam-driven well at Titusville in Pennsylvania struck oil at 69 and a half feet and set off the "
    "first oil boom. The oil was wanted for lamp kerosene, until the motor car made it the fuel of a new age. At "
    "Spindletop in Texas in January 1901 a well gushed an estimated 100,000 barrels a day, and in the twentieth "
    "century rotary drills replaced the old cable tools and reached far deeper. Crude oil also became the raw "
    "material of Petrochemicals.",
    '"On the confines towards Georgiania there is a fountain from which oil springs in great abundance, insomuch that a '
    'hundred shiploads might be taken from it at one time." - Marco Polo',
    "Oil Drilling brings Pipeline Pumping Stations that make oil towns richer and more productive, and Drake Well, which "
    "fills your markets with kerosene and petroleum products; Petrochemicals and Open-Pit Mining follow.",
    'A tall wooden derrick of the 1850s with a small engine house beside it and a black jet of oil spraying from the '
    'top. Timber brown, oil black and sky blue.')
TECHS[OP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:7;FLAVOR_GOLD:3', 'iWorkerSpeedModifier:10',
    'Herbert C. Hoover, Principles of Mining: Valuation, Organization and Administration (1909), chapter on the '
    'valuation of mines, Project Gutenberg ebook 26697',
    "Rich ore runs out; poor ore lasts. In 1903 the engineer Daniel Jackling organized the Utah Copper Company to work "
    "the porphyry copper of Bingham Canyon, a body of ore too low in grade to pay by the old methods, and in 1904 he "
    "resolved to dig it from the surface in bulk, with steam shovels loading railway cars; mining began in 1906. The "
    "same years brought froth flotation, in which air bubbles carry the fine grains of metal-bearing minerals to the "
    "surface of a slurry and leave the waste rock behind: it succeeded at Broken Hill in Australia in 1905 and spread "
    "to American mills from 1911. Together the shovel and the bubble turned whole mountains into ore. Diamonds had "
    "already been dug from an open pit at Kimberley in South Africa from 1871, by hand, to a depth of 240 metres; now "
    "machines did such work on a vast scale, and by 1991 copper ore mined in the United States averaged only 0.6 "
    "percent copper. Cheap metal in bulk fed the electrical age and the alloys of Advanced Metallurgy.",
    '"The value of low grade mines, especially, is very much a factor of the volume of output contemplated." '
    '- Herbert Hoover',
    "Open-Pit Mining speeds your workers and brings the Flotation Mill, the Diamond Cutting Works, the Bingham Canyon "
    "Mine and the thread's guild, the Royal School of Mines; Advanced Metallurgy follows.",
    'A huge terraced open pit seen from its rim, its stepped walls spiralling down to a small steam shovel at the '
    'bottom. Copper orange, rust red and grey.')
TECHS[OF] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:4;FLAVOR_SCIENCE:2', '',
    'United Nations Convention on the Law of the Sea (1982), Part XI, section 2, Article 136 "Common heritage of '
    'mankind" (un.org, depts/los, UNCLOS text)',
    "Much of the deep ocean floor is strewn with nodules, dark lumps that grow only a centimetre or two in a million "
    "years and hold manganese, nickel, copper and cobalt. They were first found in the Kara Sea in 1868, and the HMS "
    "Challenger expedition of 1872 to 1876 found them in most of the world's oceans. In 1965 the mining engineer John "
    "Mero estimated in The Mineral Resources of the Sea that more than a trillion tonnes lay on the sea floor, and in "
    "the late 1970s international consortia lifted several hundred tonnes from the abyssal plains of the eastern "
    "Pacific. The richest field, the Clarion-Clipperton Zone, lies 4,000 to 6,000 metres down. The Convention on the "
    "Law of the Sea declared the seabed beyond national waters the common heritage of mankind, and the International "
    "Seabed Authority, which first met in Kingston, Jamaica, in 1994, licenses its exploration. In 2022 a pilot "
    "collector lifted more than 3,000 tonnes of nodules up a riser 4.3 kilometres long. Scientists warn that the life "
    "of the abyss is little known and slow to recover, and the rules for mining remain unfinished. Machines for the "
    "deep lead on to Abyss Colonization.",
    '"The Area and its resources are the common heritage of mankind." - Convention on the Law of the Sea, 1982',
    "Ocean-Floor Mining brings the Nodule Processing Plant, which gives a coastal city manganese, nickel and cobalt from "
    "the seabed, and leads on to Abyss Colonization.",
    'A dark round nodule on pale abyssal mud, lit by the cone of a robot lamp from above. Deep navy, black and a '
    'metallic bronze sheen.')
TECHS[MX] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:8;FLAVOR_SCIENCE:5', '',
    'Freeman J. Dyson, "Search for Artificial Stellar Sources of Infra-Red Radiation", Science 131 (3 June 1960), '
    'pp. 1667-1668 (text read on fermatslibrary.com)',
    "Mercury is the nearest planet to the Sun and the readiest quarry in the Solar System. It is small, airless and "
    "dense, about seventy percent metal, with an escape velocity of only 4.25 kilometres a second, and it receives "
    "between four and a half and ten and a half times the sunlight of the Earth. In 1960 Freeman Dyson argued that a "
    "growing industrial civilization could in time take a planet apart and spread its mass in a shell of habitats and "
    "collectors around its star; the energy needed to dismantle a planet as large as Jupiter, he reckoned, was what the "
    "Sun radiates in about 800 years. Later studies chose Mercury instead. In 2013 Stuart Armstrong and Anders "
    "Sandberg of Oxford's Future of Humanity Institute worked through a plan in which self-copying, solar-powered "
    "machines on Mercury dismantle the planet to make more of themselves and the thin collectors of a swarm around the "
    "Sun, a task measured in decades. Mass drivers, first built as a model by Gerard O'Neill and Henry Kolm in 1976 "
    "and 1977, would throw the material into orbit. Taking apart one small planet is the rehearsal for Planet Cracking.",
    '"The reader may well ask in what sense can anyone speak of the mass of Jupiter or the total radiation from the sun '
    'as being accessible to exploitation." - Freeman Dyson',
    "Mercury Disassembly opens the swarm's quarry: the Mercurian Mass Driver for colonies on Mercury and the Swarm "
    "Feedstock Yard near the Sun, which speeds the Swarm Collector Station of its city; Planet Cracking follows.",
    'A small grey cratered planet with a bright white line of a mass driver track across its face and a thin stream of '
    'glinting payloads arcing up toward a huge Sun. Grey, white and solar gold.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; cats = map categories
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Fire-Setting (Ancient, cost column 25)
B(key='HZ_FIRE_SETTING_GALLERY', kind='REG', name='Fire-Setting Gallery', tech=FS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuslist(['BONUS_WOOD', 'BONUS_PRIME_TIMBER', 'BONUS_CHARCOAL'])),
         ('PrereqInCityBuildings', blist(['BUILDING_MINING_CAMP']))],
  obsolete='TECH_NITROGLYCERIN',
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 1)),
       ('BonusYieldChanges', bonus_yields([('BONUS_COPPER_ORE', (0, 1)), ('BONUS_TIN_ORE', (0, 1))]))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 5)],
  summary='+1 production, +1 more each with Copper Ore and Tin Ore, -1 health; needs a Mining Camp and wood or '
          'charcoal; obsolete with Nitroglycerin',
  pedia="In a fire-setting gallery the miners fought the rock with fire. Georgius Agricola, whose De re metallica "
        "appeared in 1556, described the work: dried logs were piled against the face of a low tunnel, or in two heaps "
        "one above the other in a high one, and left to burn out, and the draught drove the flame into the vein until "
        "even the hardest rock became easy to break. While the hot rock gave off its foul vapour nobody went down, and "
        "the mine official forbade fires wherever the smoke could seep into a neighbouring mine. The loosened rock was "
        "then brought down with crowbars. The method ate up whole woods of firewood, but it worked where iron tools "
        "failed, and in some German and Norwegian mines it lasted until the end of the nineteenth century.",
  strategy="Burning through hard rock makes a mining town more productive, and more so where copper or tin ore is at "
           "hand; the smoke costs a little health. It needs a Mining Camp and wood or charcoal, and dynamite makes it "
           "obsolete.",
  icon='A low rock tunnel with a heap of burning logs against its end wall and dark cracks spreading through the stone. '
       'Fire orange, soot black and rock grey.',
  splash=None)

# ------------------------------------------------------------------ Mine Drainage (Medieval, cost column 44)
B(key='HZ_DRAINAGE_ADIT', kind='REG', name='Drainage Adit', tech=MD, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_MINING_CAMP'])),
         ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))],
  eff=[('YieldChanges', yields(0, 2)), ('YieldModifiers', yields(0, 5))],
  props=[('WATER_POLLUTION', 3)], flav=[('PRODUCTION', 6)],
  summary='+2 production, +5 percent production; needs a Mining Camp and hills near the city; never obsolete',
  pedia="A drainage adit is a tunnel driven into a hillside from a lower valley until it meets the workings of a mine, "
        "so that their water runs out by itself, without pumps. Georgius Agricola described in 1556 how a miner "
        "troubled by water would ask the mine official for the right to drive such a tunnel, and how the owners of the "
        "mines it drained had to pay their share of its cost. Adits could take many years to dig, and a single mining "
        "district might have dozens of them: the Rammelsberg at Goslar kept its medieval Rathstiefste adit, its walls "
        "now crusted with coloured minerals, and about a hundred kilometres of drainage adits belong to the water "
        "system of the Upper Harz. A dry mine could be worked deeper, longer and more safely, and a well-placed adit "
        "served for centuries.",
  strategy="A dry mine is a productive mine: this hill town gains production for as long as it stands. It needs a "
           "Mining Camp and hills near the city, and the Royal School of Mines asks for several.",
  icon='The arched stone mouth of a tunnel in a green hillside with a stream of water flowing out of it into a ditch. '
       'Stone grey, grass green and water blue.',
  splash=None)

B(key='HZ_UPPER_HARZ_WATER_SYSTEM', kind='WW', name='Upper Harz Water Management System', tech=MD,
  adv='ADVISOR_ECONOMY', sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DRAINAGE_ADIT'])),
         ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 0, 2))] + culture_doubling(1) +
      [('PlotYieldChanges', plot_yields([('PLOT_HILLS', (0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('PRODUCTION', 7), ('CULTURE', 2)], nuke=True,
  summary='+1 production on every hill plot the city works, +3 production, +2 culture (doubles), Great Engineer points; '
          'needs pop 5, a Drainage Adit and hills near the city',
  pedia="Between the sixteenth and the nineteenth centuries the miners of the Upper Harz in Germany turned a whole "
        "mountain region into a machine for driving their pumps. They built 143 dammed ponds, about 500 kilometres of "
        "ditches and about 30 kilometres of water tunnels to gather rain and snowmelt and lead it to overshot water "
        "wheels, which raised water from the mines and hoisted ore; an inventory of 1868 counted 198 wheels with some "
        "3,000 horsepower between them. The Oderteich dam, finished in 1722, was the largest dam in Germany until 1892. "
        "When mining ended in 1930 the water was turned to making electricity. With the mines of the Rammelsberg and "
        "the old town of Goslar the system is now a World Heritage Site, and 65 of its ponds are still kept in "
        "working order.",
  strategy="Dams and ditches put the mountain's water to work: every hill this city works yields more production, and "
           "the city gains lasting culture and Great Engineers. It needs a Drainage Adit and hills near the city.",
  icon='A small dammed mountain pond among dark spruce woods with a wooden water wheel turning below its outlet. '
       'Spruce green, water blue and timber brown.',
  splash='A wooded upland of the Harz in the eighteenth century: an earth dam holds a still pond, from which a long '
         'ditch runs along the contour of the hillside to a row of timber wheel houses above a mine, where great '
         'overshot water wheels turn beside a shaft tower with its spoil heaps. Miners in black smocks walk the ditch '
         'path. Dark spruce green, slate grey, water silver and timber brown.')

# ------------------------------------------------------------------ Silver Amalgamation (Renaissance, cost column 53)
B(key='HZ_AMALGAMATION_PATIO', kind='REG', name='Amalgamation Patio', tech=SA, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 1),
  gates=[('Bonus', 'BONUS_SILVER_ORE'), ('PrereqBonuses', bonuslist(['BONUS_CINNABAR_ORE']))],
  eff=[('iHealth', -2), ('CommerceChanges', commerce(3)),
       ('ExtraFreeBonuses', free_bonuses([('BONUS_SILVER_INGOTS', 1)]))],
  props=[('WATER_POLLUTION', 5)], flav=[('GOLD', 6), ('PRODUCTION', 2)],
  summary='makes 1 Silver Ingots, +3 gold, -2 health; needs Silver Ore and Cinnabar Ore (mercury)',
  pedia="On the patio, a paved yard of the refinery, Spanish-American refiners turned poor ore into silver. The ore was "
        "ground to a fine sand called harina and piled in heaps of a ton or more; salt, water, mercury and magistral, "
        "an impure copper sulphate, were added, and labourers or mules trod the heaps until, after six to eight weeks, "
        "the silver had joined the mercury as an amalgam. This was washed out, strained through canvas and heated under "
        "a hood, so that the mercury boiled off and could be caught and used again. Much of it never came back: the "
        "process lost one to two times as much mercury as it won silver, and the price of mercury governed how much "
        "silver the colonies could produce. In the cold Andes the refiners worked in stone tanks warmed by fires "
        "instead of open yards.",
  strategy="Where silver ore and cinnabar for mercury meet, this yard turns poor ore into Silver Ingots and gold, at a "
           "cost in health. The Valenciana Mine needs one in its city.",
  icon='A stone-paved yard with a low heap of grey ore mud in which round silver beads of mercury glint, a mule\'s '
       'hoofprints across it. Slate grey, silver and earth brown.',
  splash=None)

B(key='HZ_VALENCIANA_MINE', kind='WW', name='Valenciana Mine', tech=SA, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_AMALGAMATION_PATIO']))],
  eff=[('CommerceChanges', commerce(8, 0, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_MINE_SILVER', (2,)), ('BUILDING_HZ_AMALGAMATION_PATIO', (1,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 8), ('CULTURE', 2)], nuke=True,
  summary='+8 gold, +3 culture (doubles), every Mine (Silver) +2 gold and every Amalgamation Patio +1 gold, Great '
          'Merchant points; needs pop 7 and an Amalgamation Patio',
  pedia="Silver was found at Guanajuato in New Spain in 1548, but the Valenciana vein made the town's fortune two "
        "centuries later. In 1760 the young Antonio de Obregon y Alcocer borrowed money from a merchant to work it, and "
        "from 1768 the mine poured out silver; when Alexander von Humboldt visited in 1803 it was among the richest "
        "silver mines in the world and employed more than three thousand people. King Charles III made Obregon Count "
        "of La Valenciana in 1780, and in thanks for his fortune he built beside the mine the church of San Cayetano, "
        "finished in 1788 in the lavish churrigueresque style. Guanajuato became the world's leading silver centre of "
        "the eighteenth century, and since 1988 the old town and its adjacent mines, with a shaft that plunges 600 "
        "metres, have been a World Heritage Site.",
  strategy="The richest vein of New Spain pays gold here, adds gold to every silver mine and amalgamation patio you own, "
           "and builds lasting culture and Great Merchants. It needs an Amalgamation Patio.",
  icon='The pink stone churrigueresque facade of the church of San Cayetano with a mine headframe rising behind it. '
       'Rose pink, silver and dusty ochre.',
  splash='A sunny hillside above Guanajuato in the 1790s: the ornate pink stone church of San Cayetano with its '
         'carved facade and single tower stands beside the mine, where a great stone shaft house and horse whims raise '
         'ore, mule trains carry it down the slope, and workers in broad hats spread grey ore on a paved patio below. '
         'Rose pink, silver, ochre and deep blue sky.')

# ------------------------------------------------------------------ Oil Drilling (Industrial, cost column 70)
B(key='HZ_PIPELINE_PUMPING_STATION', kind='REG', name='Pipeline Pumping Station', tech=OD, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_OIL_DERRICK', 'BUILDING_OIL_REFINERY', 'BUILDING_ULTRAFUEL_REFINERY']))],
  eff=[('CommerceChanges', commerce(4)),
       ('BonusYieldModifiers', bonus_yield_mods([('BONUS_OIL', (0, 5))]))],   # review: 10 -> 5
  props=[('WATER_POLLUTION', 2)], flav=[('PRODUCTION', 5), ('GOLD', 4)],
  summary='+4 gold, +5 percent production while the city has Oil; needs an Oil Derrick, Oil Refinery or Ultrafuel '
          'Refinery; never obsolete',
  pedia="The first oil booms moved crude in barrels on horse-drawn wagons, and the teamsters who drove them often "
        "overcharged the producers or refused the work. In October 1865 the oil buyer Samuel Van Sykle opened a pipe "
        "two inches wide and five and a half miles long from the boom town of Pithole in Pennsylvania to the Oil Creek "
        "Railroad. Three steam engines pushed the oil along it, at first 81 barrels an hour, the work of three hundred "
        "teams on a ten-hour shift, and a fourth engine raised its capacity to 2,500 barrels a day. Longer and wider "
        "lines followed, and each needed pumping stations along its route to keep the oil moving. Pipelines made oil "
        "cheap to carry over land and tied the oil fields to refineries, railways and ports.",
  strategy="Piping oil instead of hauling it earns gold, and a city with access to oil works faster. It needs an oil "
           "derrick or a refinery, and the Drake Well's city is a fine place for it.",
  icon='A squat brick pump house with a smoking chimney and a thick iron pipeline running out of it across the ground. '
       'Brick red, iron black and smoke grey.',
  splash=None)

B(key='HZ_DRAKE_WELL', kind='WW', name='Drake Well', tech=OD, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('VicinityBonus', 'BONUS_OIL')],
  eff=[('CommerceChanges', commerce(6)),
       ('ExtraFreeBonuses', free_bonuses([('BONUS_KEROSENE', 1), ('BONUS_PETROLEUM_PRODUCTS', 1)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 2), ('AIR_POLLUTION', 5), ('WATER_POLLUTION', 5)],
  flav=[('GOLD', 6), ('PRODUCTION', 5)], nuke=True,
  summary='makes 1 Kerosene and 1 Petroleum Products, +6 gold, Great Merchant points; needs pop 6 and Oil worked near '
          'the city',
  # review r8-rev-threads-2: Drake's "Colonel" title, the drive pipe, the date and depth, his ruin and annuity are
  # the story ZE E05_DRAKES_FOLLY (OVERLAPS_R8.md); the pedia keeps the well itself
  pedia="After a chemist's report of 1855 showed that rock oil could be refined into a good lamp oil, the Seneca Oil "
        "Company, formed in 1858, sent Edwin Drake to drill for it near Titusville in Pennsylvania. Until then oil had "
        "been skimmed from seeps and springs or found by chance in salt wells; Drake set out to drill for oil itself, "
        "with a small steam engine working the drill beneath a wooden derrick, and in August 1859 the well struck "
        "oil. It gave twelve to twenty barrels a day, a modest flow, but it showed that oil could be won on purpose "
        "and in quantity. Within months derricks crowded the valley of Oil Creek, Titusville and Oil City grew into "
        "boom towns, and the oil rush of western Pennsylvania had begun. The well site, with a replica of the engine "
        "house and derrick, is now a museum and a National Historic Landmark.",
  strategy="The well that began the oil age fills your markets with kerosene and petroleum products, earns gold and "
           "trains Great Merchants. It needs an oil field worked near the city.",
  icon='A replica of the first oil derrick: a narrow timber tower with a small wooden engine house beside it. '
       'Weathered timber brown and dark green.',
  splash='Oil Creek valley, Pennsylvania, late summer 1859: a narrow timber derrick and a plank engine house with a '
         'smoking stovepipe stand among stumps and mud, barrels lined up beside them. A driller in shirtsleeves holds '
         'up a dripping dipper of dark oil while a man in a frock coat and top hat looks on, and curious townsfolk '
         'gather at the edge of the clearing. Earthy browns, green woods, oil black.')

# ------------------------------------------------------------------ Open-Pit Mining (Industrial, cost column 70)
B(key='HZ_FLOTATION_MILL', kind='REG', name='Flotation Mill', tech=OP, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 2),
  gates=[('PrereqBonuses', bonuslist(['BONUS_COPPER_ORE', 'BONUS_LEAD_ORE', 'BONUS_ZINC_ORE', 'BONUS_SILVER_ORE'])),
         ('PrereqInCityBuildings', blist(['BUILDING_MINING_CAMP']))],
  eff=[('iHealth', -1), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(2))],   # review: 10 -> 5
  props=[('WATER_POLLUTION', 5)], flav=[('PRODUCTION', 7), ('GOLD', 2)],
  summary='+5 percent production, +2 gold, -1 health; needs a Mining Camp and Copper, Lead, Zinc or Silver Ore; '
          'never obsolete',
  pedia="A flotation mill sorts ore with bubbles. The ore is ground fine and stirred in water with small doses of "
        "reagents; air is blown through, the grains of the valuable minerals, which repel water, cling to the bubbles "
        "and rise into a froth that is skimmed off, and the waste rock stays behind. The Elmore brothers first floated "
        "ore, with oil, at the Glasdir mine in Wales in 1897, and the true froth process, patented in 1905, succeeded "
        "that same year at Broken Hill in Australia. American mills took it up from 1911, and in 1913 it came to the "
        "Inspiration copper mine in Arizona. Flotation let mines profit from ore far poorer than any smelter could "
        "take, and with it the great open pits became worth digging.",
  strategy="Concentrating ore with froth makes a mining town much more productive and adds a little gold, at a small "
           "cost in health. It needs a Mining Camp and an ore of copper, lead, zinc or silver.",
  icon='A row of flotation cells brimming with grey-green froth, a paddle skimming the froth into a trough. Mineral '
       'green, steel grey and white bubbles.',
  splash=None)

B(key='HZ_DIAMOND_CUTTING_WORKS', kind='REG', name='Diamond Cutting Works', tech=OP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_DIAMOND'),
         ('PrereqOrBuildings', blist(['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']))],
  eff=[('CommerceChanges', commerce(5, 0, 1)),
       ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 1)])),
       ('BonusHappinessChanges', bonus_happy([('BONUS_DIAMOND', 1)]))],
  props=[], flav=[('GOLD', 6)],
  summary='+5 gold, +1 culture, 1 Merchant slot, +1 happiness with Diamond; needs Diamond and a Trading Post or '
          'Shopping District',
  pedia="Rough diamonds look like dull pebbles; the cutter makes them blaze. Diamond cutters in Nuremberg formed a "
        "guild as early as 1375, and the point cut of the later fourteenth century simply polished the faces of the "
        "natural crystal. Antwerp has been a centre of the trade since the fifteenth century, and tradition credits "
        "one of its masters, Lodewyk van Berken, with the polishing wheel that made many-faceted cuts possible. When "
        "the hand-dug pit at Kimberley in South Africa yielded some 2,700 kilograms of diamonds between 1871 and 1914, "
        "cutting became an industry: in the 1890s families of Amsterdam cutters set up in Antwerp, and in 1908 the "
        "Asscher firm of Amsterdam split the 3,106-carat Cullinan into nine major stones and ninety-six small "
        "brilliants. Since the 1960s most of the world's polishing has moved to India.",
  strategy="Cut stones sell dear: this city gains gold, a little culture and a merchant's seat, and diamonds make its "
           "people happier. It needs diamonds and a market.",
  icon='A brilliant-cut diamond held in tweezers above a spinning polishing wheel, sparks of light around it. White, '
       'ice blue and steel grey.',
  splash=None)

B(key='HZ_BINGHAM_CANYON_MINE', kind='WW', name='Bingham Canyon Mine', tech=OP, adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('Bonus', 'BONUS_COPPER_ORE'),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_FLOTATION_MILL']))],
  eff=[('iHealth', -2), ('YieldChanges', yields(0, 8)),
       ('ExtraFreeBonuses', free_bonuses([('BONUS_COPPER_WIRES', 2)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2), ('WATER_POLLUTION', 10), ('AIR_POLLUTION', 5)],
  flav=[('PRODUCTION', 8), ('GOLD', 3)], nuke=True,
  summary='+8 production, makes 2 Copper Wires, -2 health, Great Engineer points; needs pop 8, Copper Ore and a '
          'Flotation Mill',
  pedia="Bingham Canyon in Utah held a vast body of porphyry copper ore, too poor in metal to pay until Daniel "
        "Jackling's Utah Copper Company began to dig it in bulk in 1906, with steam shovels loading railway trains. "
        "The pit grew into the largest human-made excavation on Earth, more than 1,200 metres deep and 4 kilometres "
        "wide, visible to the naked eye from an orbiting space shuttle, and it has yielded more than 19 million short "
        "tons of copper, more than any other mine in history. It was named a National Historic Landmark in 1966. In "
        "April 2013 part of one wall slid into the pit, possibly the largest non-volcanic landslide in the recorded "
        "history of North America; the mine had been shut down the day before, and no one was hurt.",
  strategy="The greatest pit on Earth adds heavy production and turns its copper into wire for your whole empire, "
           "while it trains Great Engineers. It needs Copper Ore and a Flotation Mill.",
  icon='A vast terraced copper pit in rust and grey, its benches spiralling down, a tiny ore train on one terrace. '
       'Copper orange, rust red and grey.',
  splash='Bingham Canyon from its rim in the 1920s: an immense amphitheatre of stepped terraces cut into the mountain, '
         'each bench with a railway track, steam shovels biting into orange and grey rock and short ore trains '
         'puffing smoke along the levels, while engineers in hats look down from the rim with plans in hand. Copper '
         'orange, rust, ash grey and pale desert sky.')

# ------------------------------------------------------------------ the capstone (Open-Pit Mining, cost column 70)
B(key='HZ_CAPSTONE_MINE', kind='NW', name='Royal School of Mines', tech=OP, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1), capstone='MINE',
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_DRAINAGE_ADIT', 3), ('BUILDING_HZ_FLOTATION_MILL', 2)]))],
  eff=[('CommerceChanges', commerce(0, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_DRAINAGE_ADIT', (1, 1)),
                                              ('BUILDING_HZ_FLOTATION_MILL', (0, 2))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 10)], flav=[('PRODUCTION', 5), ('SCIENCE', 4)], nuke=False,
  summary='capstone: every Drainage Adit +1 gold +1 research, every Flotation Mill +2 research; +4 research, +10 '
          'education, Great Engineer points, the Tradition of the Mine for units trained here; needs 3 Drainage Adits '
          'and 2 Flotation Mills (neither ever obsoletes)',
  pedia="In 1851 the geologist Henry De la Beche, first director of the Geological Survey of Great Britain, opened the "
        "Government School of Mines and of Science Applied to the Arts in London, in the new building on Jermyn Street "
        "that also housed his Museum of Practical Geology; officers of the Survey were its first lecturers, and Thomas "
        "Henry Huxley was its professor of natural history from 1854 to 1885. Renamed the Royal School of Mines in "
        "1863, it moved to South Kensington in 1872 and joined Imperial College in 1907. Its building on Prince "
        "Consort Road, designed by Aston Webb and built between 1909 and 1913, still carries the name, and the school's "
        "tradition lives on in the college's departments of earth science, engineering and materials.",
  strategy="The academy that crowns the Mine: every Drainage Adit and Flotation Mill in your realm earns more, the "
           "city trains Great Engineers, and units raised here carry the Tradition of the Mine. A National Wonder.",
  icon='A heraldic shield with crossed miner\'s hammers under a crown, framed by a laurel wreath. Gold, black and '
       'royal blue.',
  splash='The galleried hall of the old Museum of Practical Geology on Jermyn Street in the 1860s: students in dark '
         'coats crowd around a long table of rock specimens and a model of a mine shaft, a lecturer points to a great '
         'geological map of Britain on the wall, and glass cases of minerals glitter along the iron galleries above. '
         'Warm wood, brass, map colours and grey stone.')

# ------------------------------------------------------------------ Ocean-Floor Mining (Information, cost column 98)
B(key='HZ_NODULE_PROCESSING_PLANT', kind='REG', name='Nodule Processing Plant', tech=OF, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 2, 2),
  gates=[('bWater', 1), ('PrereqOrBuildings', blist(['BUILDING_DEEP_SEA_MINE', 'BUILDING_OCEAN_ADMINISTRATION']))],
  eff=[('CommerceChanges', commerce(4)),
       ('ExtraFreeBonuses', free_bonuses([('BONUS_MANGANESE', 1), ('BONUS_NICKEL_ORE', 1), ('BONUS_COBALT_ORE', 1)]))],
  props=[('WATER_POLLUTION', 10)], flav=[('PRODUCTION', 5), ('GOLD', 4)],
  summary='makes 1 Manganese, 1 Nickel Ore and 1 Cobalt Ore, +4 gold; coastal, needs a Deep Sea Mine or Ocean '
          'Administration',
  pedia="Nodules lifted from the abyss are only half the work, for their metals must still be parted. A typical nodule "
        "from the Clarion-Clipperton Zone of the eastern Pacific holds about 27 to 30 percent manganese, more than one "
        "percent each of nickel and copper and about a quarter of a percent of cobalt, built up in thin layers of "
        "manganese and iron oxides around a tiny core. A processing plant on the coast washes, crushes and dries them, "
        "then smelts them or leaches them with acid to win the separate metals: manganese for steel, nickel and cobalt "
        "for batteries and alloys, copper for wiring. The plant's tailings and waste water must be kept from the shore, "
        "and how cleanly it can run is one of the questions the rules for deep-sea mining still have to answer.",
  strategy="Metals from the deep sea floor give this coastal city manganese, nickel and cobalt and add some gold. It "
           "needs a Deep Sea Mine or an Ocean Administration.",
  icon='A heap of dark round nodules on a conveyor belt running into a white industrial plant by the sea. Black, '
       'white and sea blue.',
  splash=None)

# ------------------------------------------------------------------ Mercury Disassembly (Transhuman, cost column 122)
B(key='HZ_MERCURIAN_MASS_DRIVER', kind='REG', name='Mercurian Mass Driver', tech=MX, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), cats=SPACE,
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_MERCURY'])), ('PrereqInCityBuildings', blist([COLONY]))],
  eff=[('YieldChanges', yields(0, 30)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(10))],
  props=[], flav=[('PRODUCTION', 8), ('GOLD', 3)],
  summary='space (Mercury): +30 production, +10 percent production, +10 gold; needs Mercury near the city and the '
          'deep-space colony core',
  pedia="A mass driver is an electric catapult: a long track of magnetic coils that throws buckets of material off a "
        "world without rockets or fuel. Gerard O'Neill and Henry Kolm, with a team of students, built a small working "
        "model in 1976 and 1977, and the idea was proposed for launching lunar soil to factories and habitats in "
        "space. On Mercury it works better still: the planet has no air to slow the payload, a low escape velocity, and "
        "sunlight four to ten times as strong as on Earth to power the coils. A Mercurian mass driver is a track many "
        "kilometres long laid across the plains, hurling refined metal and rock into orbit around the Sun, where it "
        "becomes the raw material of the swarm.",
  strategy="A colony on Mercury that throws its rock into space works with great production and earns some gold. The "
           "Swarm Feedstock Yard needs at least one of these in your realm.",
  icon='A long straight track of ring-shaped coils running across a grey cratered plain, a glowing payload leaving its '
       'end toward a black sky. Grey, electric blue and white.',
  splash=None)

B(key='HZ_SWARM_FEEDSTOCK_YARD', kind='REG', name='Swarm Feedstock Yard', tech=MX, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), cats=SPACE,
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_SUN', 'TERRAIN_MERCURY', 'TERRAIN_INNER_SOLAR_SYSTEM'])),
         ('PrereqInCityBuildings', blist([COLONY])),
         ('bForceNoPrereqScaling', 1),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_MERCURIAN_MASS_DRIVER', 1)]))],
  eff=[('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(0, 15)),
       ('BuildingProductionModifiers', gbpm([('BUILDING_SWARM_COLLECTOR', 25)]))],   # review: local, no stacking
  props=[], flav=[('PRODUCTION', 7), ('SCIENCE', 4)],
  summary='space (near the Sun): +20 production, +15 research, +25 percent production of a Swarm Collector Station '
          'built in this city; needs the Sun, Mercury or inner-system space near the city, the colony '
          'core and one Mercurian Mass Driver in the empire',
  pedia="A Dyson swarm is not built from raw rock. The stream of material thrown up from Mercury must be caught, sorted "
        "and refined in orbit near the Sun: metals for frames, silicon for solar cells, thin foil for mirrors. A "
        "feedstock yard is such a catching and sorting station, a cluster of solar furnaces, separators and "
        "fabricators fed by the mass drivers below and tended by self-copying machines. In the plan that Stuart "
        "Armstrong and Anders Sandberg described in 2013, the machines that dismantle Mercury build not only "
        "collectors but more copies of themselves, so the work speeds up as it goes. A yard beside the collectors it "
        "feeds lets them be built far faster.",
  strategy="Catching and refining Mercury's rock near the Sun gives this colony production and research and makes "
           "a Swarm Collector Station built here a quarter quicker to build. It needs a Mercurian Mass Driver somewhere in "
           "your realm.",
  icon='A spidery orbital station with a big catching net facing a stream of glinting pellets, the Sun blazing behind '
       'it. Gold, white and black.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
# The tool does not know round-8 technologies yet ("unknown technology"); each row was judged against a live
# technology of the SAME frozen cost column (content\r7\cost_columns.tsv) as the new one - see notes_CM.md.
REHOME = [
    ('BUILDING_OIL_DERRICK', 'building', 'TECH_REFINING', OD,
     'The Oil Derrick is the drilled oil well of the technology (Drake 1859). rehome_check.py with the same-column proxy '
     'TECH_MOTORSPORTS (cost column 70 = Oil Drilling): VERDICT: SAFE-LATER (nothing stranded) (column 65 -> 70)'),
    ('BUILDING_HZ_MINT_OF_POTOSI', 'building', 'TECH_METALLURGY', SA,
     'The Potosi mint was founded with amalgamation (Toledo, 1570s) to coin the patio silver. rehome_check.py with the '
     'same-column proxy TECH_COLONIALISM (cost column 53 = Silver Amalgamation): VERDICT: SAFE-LATER (nothing stranded) '
     '(column 52 -> 53); a building of round 1 (batch HR)'),
    ('BUILDING_DEEP_SEA_MINE', 'building', 'TECH_UNMANNED_NAVAL_VEHICLES', OF,
     'The Deep Sea Mine IS seabed mining of nodules and vent sulphides (its pedia). rehome_check.py with the '
     'same-column proxy TECH_GRAPHENE_ALLOYS (cost column 98 = Ocean-Floor Mining): VERDICT: SAFE-LATER (nothing '
     'stranded) (column 89 -> 98; it still obsoletes later, at Launch Arcology, column 125)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Georgius Agricola', 'German physician and mineralogist, 1494-1555; De re metallica (1556), the classic of mining'),
    ('UNIT_SCIENTIST', 'Lazarus Ercker', 'Bohemian assayer and mint master, about 1530-1594; his book on ores and assaying appeared in 1574'),
    ('UNIT_GREAT_ENGINEER', 'Bartolome de Medina', 'Seville merchant, born about 1504; worked the patio amalgamation of silver at scale at Pachuca (1554)'),
    ('UNIT_GREAT_ENGINEER', 'Edwin Drake', 'American, 1819-1880; drilled the oil well at Titusville that struck oil in August 1859'),
    ('UNIT_GREAT_ENGINEER', 'Anthony F. Lucas', 'Croatian-born American oil explorer and engineer, 1855-1921; the Spindletop gusher (1901)'),
    ('UNIT_GREAT_ENGINEER', 'Daniel C. Jackling', 'American mining engineer, 1869-1956; open-pit mining of low-grade copper at Bingham Canyon'),
    ('UNIT_SCIENTIST', 'Henry De la Beche', 'English geologist, 1796-1855; first director of the Geological Survey of Great Britain (1835), founder of the School of Mines'),
    ('UNIT_SCIENTIST', 'Lou Henry Hoover', 'American geologist, 1874-1944; first woman geology graduate of Stanford (1898), co-translator of De re metallica'),
]

HINTS = [
    "The Royal School of Mines needs several Drainage Adits and Flotation Mills, so dig adits in your hill towns early; "
    "it is also one of the two guilds the Foundry of the Swarm asks for.",
    "A Swarm Feedstock Yard near the Sun makes the Swarm Collector Station of its own city a quarter quicker to build; "
    "it needs a Mercurian Mass Driver somewhere in your realm.",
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


def is_space(e):
    return e['cats'] != EARTH


def btype(e):
    return 'BUILDING_' + e['key']


def art_id(e):
    return 'hz_' + e['key'][len('HZ_'):].lower()


def building_xml(e):
    t = btype(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    # FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3; C2C_CIV4BuildingsSchema.xml 1024-1025)
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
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
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 8 if is_space(e) else 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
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
    return sorted(PLAN_CM, key=lambda x: float(PLAN_CM[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CM[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_' + btype(e)
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CM if t not in TECHS] + [t for t in TECHS if t not in PLAN_CM]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    count = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CM (round 8 "Crescendo", thread "the Mine"): mining and geology - %d ordinary '
           'buildings (2 for space cities near the Sun), %d World Wonders, %d National Wonder (the capstone) -->'
           % (count['REG'], count['WW'], count['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CM, 'Modules', 'Horizons', 'Horizons_CM_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CM_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CM, 'techs_CM.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CM[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = art_id(e)
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CM, 'art_CM.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CM, 'rehome_CM.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CM, 'gp_names_CM.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CM, 'hints_CM.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-31s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
