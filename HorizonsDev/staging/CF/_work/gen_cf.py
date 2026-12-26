# -*- coding: ascii -*-
"""Generator for Horizons batch CF (round 8 "Crescendo"): the thread "the Flask" - chemistry.

    python gen_cf.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CF_CIV4BuildingInfos.xml     9 ordinary buildings (2 for space cities), 4 World Wonders,
                                                          2 National Wonders (one of them the capstone)
  XML\\GameText\\Modules\\Horizons\\Horizons_CF_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CF.tsv, art_CF.tsv, rehome_CF.tsv, gp_names_CF.tsv, hints_CF.json
Edit here and re-run; never hand-edit the generated files. notes_CF.md is written by hand.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CF))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# ------------------------------------------------------------------ switches
USE_TRADITION = True          # the capstone's free promotion (batch NT writes PROMOTION_HZ_TRADITION_FLASK)

# ------------------------------------------------------------------ map categories
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
SOL_SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
             'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CF':
            rows[d['type']] = d
    return rows


PLAN_CF = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 - Earth and space alike."""
    return COST_BASE[int(PLAN_CF[tech]['cost_col'])] * MULT[kind]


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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_bonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonus_commerce(pairs):
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


PF, MA, HC, PN, PL, PC, MM = ('TECH_HZ_PERFUMERY', 'TECH_HZ_MINERAL_ACIDS', 'TECH_HZ_HEAVY_CHEMICALS',
                              'TECH_HZ_PNEUMATIC_CHEMISTRY', 'TECH_HZ_PERIODIC_LAW', 'TECH_HZ_PETROCHEMICALS',
                              'TECH_HZ_MOLECULAR_MACHINES')
CHEM_LABS = ['BUILDING_CHEMISTRY_LAB', 'BUILDING_CHEMICALS_DISTRICT']     # the live lab and the district that replaces it

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PF] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:3;FLAVOR_GROWTH:2', 'bGoodyTech:1',
    'Proverbs 27:9, King James Version (biblegateway.com, Proverbs 27:9 KJV)',
    "Perfumery is the craft of drawing scents out of flowers, resins and woods and binding them in oil, water or, later, "
    "alcohol. It began in Mesopotamia, Egypt and the Indus valley. A cuneiform tablet of about 1200 BC from Assur, from "
    "the reign of Tukulti-Ninurta I, names Tapputi-Belet-ekallim, a perfumer who led a group of women perfumers and was "
    "an overseer in the royal palace. She worked flowers, oil and calamus with cyperus, myrrh and balsam, added water "
    "and other solvents, and distilled and filtered the mixture several times; she is often called the first chemist "
    "known by name. On Cyprus, archaeologists found perfumes more than four thousand years old at Pyrgos, in a workshop "
    "that held dozens of stills. Perfumes were kept in vessels of glass, lead or alabaster that slowed their "
    "evaporation. The patient handling of heat, solvents and filters became a school of method: Ibn Sina drew oils from "
    "flowers by distillation, the rose first among them, about 1370 a perfume of scented oils in alcohol, Hungary "
    "Water, spread across Europe, and the perfumers' stills passed into the workshops of Invention.",
    '"Ointment and perfume rejoice the heart: so doth the sweetness of a man\'s friend by hearty counsel." - The Book of '
    'Proverbs',
    "Perfumery brings the Kohl Maker, and the Perfume Maker now comes with it; the craft of stills and solvents leads on "
    "to Invention.",
    'A small round-bellied glass perfume flask with a narrow neck and a stopper, a thin curl of scent rising from it '
    'and a rose petal beside it. Deep blue glass, gold rim, rose pink.')
TECHS[MA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:2', '',
    'Georgius Agricola, De Re Metallica (1556), Book X, trans. Herbert Clark Hoover and Lou Henry Hoover (1912), '
    'Project Gutenberg ebook 38015',
    "The strong mineral acids were the first reagents that could dissolve metals and stones outright. An Arabic "
    "treatise, dated to the thirteenth century, tells the reader to distil green vitriol, an iron sulphate, in a "
    "cucurbit and alembic, and European writers of the same century describe it too; the oily liquid that came over was "
    "called oil of vitriol, our sulphuric acid. Latin works of the fourteenth century describe distilling saltpetre "
    "with green vitriol to make aqua fortis, the strong water that is nitric acid, and the book On the Discovery of "
    "Truth, ascribed to Geber, makes aqua regia, the royal water, by adding sal ammoniac to it; it was named royal "
    "because it dissolves even gold. Aqua fortis became the tool of refiners and assayers, because it eats silver and "
    "leaves gold, and Georgius Agricola described the parting of the two metals in De Re Metallica in 1556. The "
    "distilling skill of the alchemists made the acids, and the acids in turn served the "
    "assayers of Metallurgy and every chemist after them.",
    '"The gold remains in the bottom, of a blackish colour, and the silver mixed with the aqua floats above." - Georgius '
    'Agricola',
    "Mineral Acids opens the Aqua Fortis Works, which earns gold from precious metals; it leads to Metallurgy.",
    'A glass retort on a small brick furnace with a drop of acid falling into a round receiving flask that smokes '
    'faintly. Clear glass, orange fire, acid yellow-green.')
TECHS[HC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', '',
    'Alkali Act 1863 (26 and 27 Vict. c. 124), long title, as given in Wikipedia, "Alkali Act 1863"',
    "Heavy chemicals are the bulk acids and alkalis that other industries use by the ton. Sulphuric acid came first: in "
    "1746 John Roebuck began making it in Birmingham in chambers lined with lead, which were stronger and cheaper than "
    "the glass vessels used before. In 1791 Nicolas Leblanc patented a way to make soda from common salt, answering a "
    "prize offered in France for alkali from sea salt. Salt treated with sulphuric acid became salt cake, which was "
    "heated with coal and limestone into black ash, and water leached the soda ash out of it for glassmakers and soap "
    "boilers. In Glasgow Charles Tennant patented a bleaching powder in 1799, and from 1800 his St Rollox works grew "
    "into the largest chemical works in the world. The Leblanc works vented hydrogen chloride into the air until "
    "Britain's Alkali Act of 1863 made them condense it. From the 1860s Ernest Solvay's process made soda from brine and "
    "limestone more cleanly and cheaply. Sulphuric acid also made superphosphate fertiliser and nitroglycerin, and so "
    "the age of heavy chemicals opened the way to Agricultural Engineering and to Nitroglycerin.",
    '"An Act for the more effectual condensation of Muriatic Acid Gas in Alkali Works." - Alkali Act, 1863',
    "Heavy Chemicals brings the Alkali Works, which supply Chemicals to your realm, the Alkali Inspectorate and the St "
    "Rollox Chemical Works; it leads to Agricultural Engineering and Nitroglycerin.",
    'A tall brick chimney beside a stack of lead-lined chambers, with a white sack of soda in front marked by a simple '
    'crystal sign. Brick red, lead grey, white.')
TECHS[PN] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:2;FLAVOR_PRODUCTION:2', '',
    'Humphry Davy, Researches, Chemical and Philosophical, chiefly concerning Nitrous Oxide (London, 1800), as quoted in '
    'Wikipedia, "History of general anesthesia"',
    "Pneumatic chemistry was the study of airs, the gases that earlier chemists had let escape. In Vegetable Staticks "
    "(1727) Stephen Hales described the pneumatic trough, in which gas given off by burning or fermenting matter was "
    "caught over water and measured. With such apparatus Joseph Black studied fixed air, our carbon dioxide; Henry "
    "Cavendish described inflammable air, hydrogen, in 1766; and Joseph Priestley, who used mercury instead of water so "
    "that gases which dissolve in water could be kept, made a new air in August 1774 by focusing sunlight on mercury "
    "calx. In Paris Antoine Lavoisier named that air oxygen, made the chemistry of burning turn on it, and with Laplace "
    "made water by burning hydrogen in it. The new gases soon left the laboratory. In 1783 Jacques Charles flew a balloon "
    "filled with hydrogen made from scrap iron and sulphuric acid; in Bristol Humphry Davy breathed nitrous oxide and "
    "suggested it for surgery; and gas made from coal lit William Murdoch's house in Cornwall and then mills and "
    "foundries, the beginning of Gas Lighting.",
    '"As nitrous oxide in its extensive operation appears capable of destroying physical pain, it may probably be used '
    'with advantage during surgical operations..." - Humphry Davy',
    "Pneumatic Chemistry brings the Soda Water Works, Lavoisier's Laboratory and the Pneumatic Institution; it leads to "
    "Gas Lighting.",
    'A glass jar upside down in a shallow trough of water, bubbles of gas rising into it from a bent tube. Glass clear, '
    'water blue, bubbles silver.')
TECHS[PL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2', '',
    'Dmitri Mendeleev, "The Periodic Law of the Chemical Elements", Faraday Lecture, Journal of the Chemical Society 55 '
    '(1889), first of his eight statements of the law (Wikiquote, Dmitri Mendeleev)',
    "By the 1860s chemists knew some sixty elements, and after the Karlsruhe Congress of 1860, the first international "
    "meeting of chemists, they agreed far better on their atomic weights. Dmitri Mendeleev, writing his textbook The "
    "Principles of Chemistry in St Petersburg, arranged the elements in order of atomic weight and saw their properties "
    "come back at regular intervals. On 6 March 1869 his paper The Dependence between the Properties of the Atomic "
    "Weights of the Elements was presented to the Russian Chemical Society, and Lothar Meyer published a similar table "
    "early in 1870. Mendeleev left gaps in his table and described the elements that would fill them: gallium was "
    "found by Paul-Emile Lecoq de Boisbaudran in 1875, scandium in 1879 and germanium by Clemens Winkler in 1886. "
    "X-ray spectra later showed that atomic number, not weight, fixes an element's place, and Frederick Soddy introduced "
    "the word isotope in 1913 for atoms that share one place. In December 1938 Otto Hahn and Fritz Strassmann identified barium "
    "by its chemistry among the products of uranium struck by neutrons, the discovery that led to Fission.",
    '"The elements, if arranged according to their atomic weights, exhibit an evident periodicity of properties." - '
    'Dmitri Mendeleev',
    "Periodic Law brings the Radiochemistry Laboratory and the Chemical Society, the guild of the Flask, and the "
    "Periodic Table of Elements now waits for it; it leads to Fission.",
    'A small square tile of the periodic table with a bold letter symbol, three more tiles stepping away from it in a '
    'staircase. Ivory, deep red, ink black.')
TECHS[PC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:7;FLAVOR_GOLD:4', '',
    'United States Patent 1,049,667, "Manufacture of gasolene", William M. Burton, patented 7 January 1913 (Google '
    'Patents US1049667A) - an epigraph from a primary document',
    "Petrochemicals are the chemicals made from oil and natural gas instead of burning them as fuel. They grew out of "
    "Refining, as refiners hunted for more gasoline. In 1913 William Burton of Standard Oil of Indiana patented thermal "
    "cracking, which breaks heavy oil into lighter molecules under heat and pressure and more than doubled the yield of "
    "gasoline, and in 1937 the first unit of Eugene Houdry's catalytic cracking ran at the Marcus Hook refinery in "
    "Pennsylvania. In 1920 Union Carbide built in West Virginia what is counted as the world's first petrochemical "
    "plant. At ICI in England, Eric Fawcett and Reginald Gibson made polyethylene by accident in 1933, and industrial "
    "production began in 1939. Today steam crackers heat ethane or naphtha with steam to about 850 degrees Celsius for "
    "a moment, and in 2019 the world made about 190 million tonnes of ethylene and 120 million tonnes of propylene, "
    "much of it turned into plastics. Dmitri Mendeleev, who studied petroleum, had already valued it as a raw material "
    "for chemistry. Cheap ethylene and propylene from the crackers made the mass production of Plastics possible.",
    '"Manufacture of gasolene." - United States Patent 1,049,667, William M. Burton, 1913',
    "Petrochemicals brings the Steam Cracker, a source of Plastic once Plastics is known, and Jurong Island; it leads "
    "to Plastics.",
    'A tall steel distillation column with a small flame at its top and three coloured pipes leaving its side. Steel '
    'grey, flame orange, pipes red, yellow and blue.')
TECHS[MM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:5', '',
    'Richard Feynman, "There\'s Plenty of Room at the Bottom", talk of 29 December 1959 at the American Physical '
    'Society meeting at Caltech, printed in Engineering and Science, February 1960 (transcript at zyvex.com)',
    "A molecular machine is a single molecule, or a few joined together, whose parts move in a controlled way when it "
    "is given energy. Living cells are full of them: ATP synthase turns like a turbine, kinesin carries cargo along the "
    "cell's fibres, and the ribosome assembles proteins. In 1959 Richard Feynman told the American Physical Society that "
    "nothing in physics forbade building things atom by atom, and Eric Drexler described manufacturing with molecular "
    "machinery in Engines of Creation (1986) and Nanosystems (1992), with designs for bearings, gears and "
    "manufacturing equipment. Chemists began to build the parts. In 1983 Jean-Pierre Sauvage made catenanes, rings "
    "linked like the links of a chain; in 1991 Fraser Stoddart made a molecular shuttle, a ring that moves between two "
    "stations on an axle; and in 1999 Ben Feringa's group made a rotor that turns in one direction when light falls on "
    "it. The three shared the Nobel Prize in Chemistry in 2016 for the design and synthesis of molecular machines. "
    "Devices that work inside the body are one of the hopes of Nanomedicine, and switches, shuttles and motors are the "
    "parts from which shape-changing matter, the aim of Nanomorphics, might one day be built.",
    '"The principles of physics, as far as I can see, do not speak against the possibility of maneuvering things atom '
    'by atom." - Richard Feynman',
    "Molecular Machines brings the Molecular Shuttle Laboratory on Earth and, for space cities, the Mechanosynthesis "
    "Bay and the Light-Driven Motor Works; it leads to Nanomorphics.",
    'A ring molecule drawn as a bright torus threaded on a straight rod with a knob at each end, a small arrow showing '
    'the ring sliding. Electric cyan, violet and white on dark navy.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Perfumery (Ancient, cost column 31)
B(key='HZ_KOHL_MAKER', kind='REG', name='Kohl Maker', tech=PF, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_LEAD_ORE', 'BONUS_LEAD_INGOTS']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 1))], props=[('DISEASE', -2)],
  flav=[('CULTURE', 3), ('GROWTH', 2), ('GOLD', 1)],
  summary='+1 happiness, +1 gold, +1 culture, -2 disease; needs Lead Ore or Lead Ingots',
  pedia="Kohl, the dark eye paint of the ancient world, belonged to the same craft of oils, pastes and powders as "
        "perfume. Egyptians ground galena, a lead ore, into eye paint and painted their upper lids black and their "
        "lower lids green. Analyses of Egyptian make-up found two lead compounds that do not occur naturally in the "
        "Nile valley; they are believed to have been made on purpose, which would make kohl one of the oldest "
        "products of deliberate chemistry. The Ebers Papyrus, of about 1550 BC, describes such preparations as "
        "protective for the eyes, in a land where trachoma and other eye diseases were common. In 2010 French "
        "researchers reported that very small amounts of these lead compounds make living cells produce more nitric "
        "oxide, which can strengthen the body's immune response.",
  strategy="Eye paint pleases the townsfolk and was valued as a guard for the eyes: a little happiness, gold and "
           "culture, and less disease. It needs lead.",
  icon='A small alabaster kohl jar with a slim wooden applicator stick resting across its mouth, a smear of black '
       'powder beside it. Cream alabaster, black, a touch of malachite green.',
  splash=None)

# ------------------------------------------------------------------ Mineral Acids (Medieval, cost column 48)
B(key='HZ_AQUA_FORTIS_WORKS', kind='REG', name='Aqua Fortis Works', tech=MA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('CommerceChanges', commerce(2, 1)),
       ('BonusCommercePercentChanges', bonus_commerce([('BONUS_GOLD_INGOTS', (100,)), ('BONUS_SILVER_INGOTS', (100,))]))],
  props=[('AIR_POLLUTION', 2)], flav=[('GOLD', 4), ('SCIENCE', 2)],
  summary='+2 gold, +1 research, +1 gold each with Gold Ingots and Silver Ingots, +2 air pollution; needs Glassware',
  pedia="Aqua fortis, strong water, was the nitric acid of the old chemists, made by distilling saltpetre with green "
        "vitriol or alum in glass vessels. Its great use was parting. Poured over an alloy of gold and silver it "
        "dissolves the silver and leaves the gold, so refiners could separate the two precious metals and learn how "
        "much of each a piece of bullion held. Georgius Agricola described the work in the tenth book of De Re "
        "Metallica in 1556: the alloy was heated with the acid in a glass vessel until the silver had dissolved, the "
        "bubbling of the liquid showing when it was done, and the gold lay at the bottom as a blackish powder while "
        "the silver stayed in the acid above. The same distilling skill made oil of vitriol and aqua regia, which "
        "dissolves gold itself, and the strong acids became the everyday reagents of the laboratory.",
  strategy="Parting gold from silver makes precious metals pay: gold and a little research, and more gold where Gold "
           "or Silver Ingots are at hand. It needs glassware, and its fumes foul the air.",
  icon='Two glass flasks joined by a curved tube on a small furnace, a gold coin and a silver coin in a dish beside '
       'them. Glass clear, gold, silver, ember orange.',
  splash=None)

# ------------------------------------------------------------------ Heavy Chemicals (Renaissance era, cost column 57)
B(key='HZ_ALKALI_WORKS', kind='REG', name='Alkali Works', tech=HC, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 2, 2), gates=[('Bonus', 'BONUS_SALT'), ('PrereqBonuses', bonuses(['BONUS_COAL', 'BONUS_CHARCOAL']))],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_CHEMICALS', 1)]))],
  props=[('AIR_POLLUTION', 5), ('WATER_POLLUTION', 2)], flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+2 production, +2 gold, provides Chemicals, -1 health, +5 air and +2 water pollution; needs Salt and Coal '
          'or Charcoal',
  pedia="An alkali works of the nineteenth century made soda by the Leblanc process. Common salt was heated with "
        "sulphuric acid to give salt cake, and hydrogen chloride gas rose from the pans; the salt cake was then "
        "heated with coal and limestone into black ash, from which water leached the soda ash that glassmakers and "
        "soap boilers needed. The works stood where salt, coal and limestone could be brought together: Britain's "
        "first was at Walker on the Tyne, and others crowded around Glasgow and St Helens. They were hard "
        "neighbours. At first the acid gas was simply let into the air, and the solid waste, called galligu, was "
        "heaped up and gave off hydrogen sulphide as it weathered. From the 1860s the Solvay process, which made soda "
        "from brine and limestone, was cleaner and cheaper, and the Leblanc makers could not compete with it.",
  strategy="Salt, acid and coal become the soda and acids every later industry needs: production, gold and a supply "
           "of Chemicals, at a price in health and clean air. It needs salt and fuel.",
  icon='A squat brick furnace with an open pan of white salt cake steaming, a tall chimney behind. Brick red, white, '
       'grey smoke.',
  splash=None)

B(key='HZ_ALKALI_INSPECTORATE', kind='NW', name='Alkali Inspectorate', tech=HC, adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1), gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_ALKALI_WORKS', 2)]))],
  eff=[('iGlobalHealth', 1), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ALKALI_WORKS', (1,))]))],
  props=[('AIR_POLLUTION', -10)], flav=[('GROWTH', 4), ('GOLD', 2)], nuke=False,
  summary='+1 health in every city, every Alkali Works +1 gold, -10 air pollution here; needs 2 Alkali Works',
  pedia="The Leblanc alkali works poured hydrogen chloride into the air. Britain's Alkali Act, An Act for the more "
        "effectual condensation of Muriatic Acid Gas in Alkali Works, received royal assent on 28 July 1863 and "
        "came into force on 1 January 1864. It let no more than five percent of the acid gas escape, and the works "
        "caught the rest in towers packed with charcoal. To enforce it, an alkali inspector and four sub-inspectors "
        "were appointed; the first chief was the chemist Robert Angus Smith. The Act was made permanent in 1868 and "
        "amended in 1874, and later Acts extended it to other industrial fumes, so that the Alkali Acts became the "
        "main legislative control of industrial pollution in the United Kingdom until the Environmental Protection "
        "Act of 1990 replaced them.",
  strategy="Inspectors who make the works condense their fumes give every city cleaner air and better health, and "
           "every Alkali Works earns more. It needs two Alkali Works. A National Wonder.",
  icon='An official badge with a crown above a stylised chimney and a cloud crossed out by a bar. Navy blue, brass, '
       'white.',
  splash='A Lancashire alkali works in the 1860s: a bearded inspector in a frock coat and top hat stands at the foot of '
         'a tall condensing tower with a notebook and a small glass gas sampler, while a works manager points up at '
         'the chimneys. Brick sheds, heaps of white salt cake, faint smoke against a grey sky. Brick red, coal black, '
         'slate grey and a touch of brass.')

B(key='HZ_ST_ROLLOX_CHEMICAL_WORKS', kind='WW', name='St Rollox Chemical Works', tech=HC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2), gates=[('iPrereqPopulation', 7), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ALKALI_WORKS']))],
  eff=[('YieldModifiers', yields(0, 15)), ('CommerceChanges', commerce(4)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_CHEMICALS', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('AIR_POLLUTION', 10), ('TOURISM', 2)], flav=[('PRODUCTION', 6), ('GOLD', 3)],
  nuke=True,
  summary='+15 percent production, +4 gold, provides Chemicals, Great Engineer points, +10 air pollution; needs pop 7 '
          'and an Alkali Works',
  pedia="In 1798 the Scottish manufacturer Charles Tennant patented a bleaching liquor made by passing chlorine into a "
        "mixture of lime and water, and in 1799 a dry bleaching powder; his partner Charles Macintosh probably had a "
        "large part in its discovery. In 1800 Tennant founded a chemical works at St Rollox in Glasgow, beside the "
        "Monkland Canal. In the 1830s and 1840s it grew into the largest chemical works in the world, covering more "
        "than a hundred acres. Its chimney, Tennant's Stalk, built in 1842, rose about 435 feet over the city. Struck "
        "by lightning in 1922, it was brought down with explosives, and four workmen died when part of it fell "
        "during the demolition. The firm's chemical business later passed into the United Alkali Company, which in "
        "1926 joined the merger that formed Imperial Chemical Industries.",
  strategy="The greatest chemical works of its age makes this city an industrial powerhouse, adds a further supply of "
           "Chemicals and trains Great Engineers. It needs an Alkali Works.",
  icon='A sprawl of brick works buildings under a single immensely tall slender chimney. Brick red, soot black, pale '
       'sky.',
  splash='Glasgow in the 1840s: the St Rollox chemical works spreads along the Monkland Canal, barges unloading salt '
         'and coal at its wharves, rows of brick sheds and lead chambers, and above everything the slender brick '
         'column of Tennant\'s Stalk climbing into a smoky sky. Workers with barrows of white bleaching powder cross '
         'the yard. Brick red, soot, canal green and a pale northern sky.')

# ------------------------------------------------------------------ Pneumatic Chemistry (Renaissance, cost column 59)
B(key='HZ_SODA_WATER_WORKS', kind='REG', name='Soda Water Works', tech=PN, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(2))],
  props=[], flav=[('GROWTH', 3), ('GOLD', 3)],
  summary='+1 health, +1 happiness, +2 gold; needs Glassware',
  pedia="In 1767 Joseph Priestley, living next to a brewery in Leeds, poured water back and forth over a vat of "
        "fermenting beer and found that it took up the gas that lay over the beer, the fixed air we call carbon "
        "dioxide, and became pleasantly sparkling. In 1772 he published Directions for Impregnating Water with "
        "Fixed Air, making the gas by dripping oil of vitriol onto chalk. Thomas Henry of Manchester built the first "
        "factory for such water, replacing Priestley's bladder with large bellows, and from 1783 Johann Jacob "
        "Schweppe sold bottled carbonated mineral water in Geneva, moving his business to London in 1792. Pumps, "
        "strong bottles and later siphons made the gas of the pneumatic chemists an everyday thing.",
  strategy="Sparkling water in strong glass bottles makes a city a little healthier and happier and earns some "
           "gold. It needs glassware.",
  icon='A tall glass siphon bottle with a metal head and a spray of bubbles rising inside. Pale blue glass, chrome, '
       'white bubbles.',
  splash=None)

B(key='HZ_LAVOISIER_LABORATORY', kind='WW', name="Lavoisier's Laboratory", tech=PN, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[('iPrereqPopulation', 7), ('PrereqOrBuildings', blist(CHEM_LABS))],
  eff=[('CommerceChanges', commerce(0, 6, 3))] + culture_doubling(1) +
      [('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_CHEMISTRY_LAB', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 7), ('CULTURE', 2)],
  nuke=True,
  summary='+6 research, +3 culture (doubles), +10 percent research, every Chemistry Lab +2 research, Great Scientist '
          'points; needs pop 7 and a Chemistry Lab or Chemicals District',
  pedia="In 1775 Antoine Lavoisier became one of the four commissioners of the French gunpowder administration, which "
        "gave him a house and a laboratory at the Royal Arsenal in Paris; he lived and worked there until 1792, and "
        "his work raised both the quantity and the quality of French gunpowder. In October 1774 Joseph Priestley "
        "had told him of the air he made from mercury calx. In the Arsenal laboratory Lavoisier named it oxygen, "
        "made water with Laplace by burning hydrogen, and built gasometers to measure gases. His wife Marie-Anne "
        "Paulze translated English works for him, drew and engraved his instruments and received the scientists "
        "who came to the house. His Traite elementaire de chimie of 1789, often called the first modern chemistry "
        "textbook, stated the conservation of mass. He was guillotined on 8 May 1794.",
  strategy="The laboratory of the chemical revolution makes this city a seat of research and Great Scientists, and "
           "every Chemistry Lab you own works better. It needs a Chemistry Lab.",
  icon='A large brass-framed gasometer with a counterweight and a glass bell jar beside it. Brass gold, polished '
       'copper, glass.',
  splash='Paris, the 1780s: a high-ceilinged laboratory in the Arsenal with tall windows, a great brass gasometer, '
         'glass bell jars over a mercury trough, balances under glass cases. Lavoisier in a dark coat bends over an '
         'experiment while Marie-Anne Paulze sits at a side table sketching the apparatus, and an assistant reads a '
         'thermometer. Warm daylight, polished brass, white plaster and a deep green coat.')

B(key='HZ_PNEUMATIC_INSTITUTION', kind='WW', name='Pneumatic Institution', tech=PN, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 5)])]),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_SODA_WATER_WORKS']))],  # one-time gate (review)
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 3, 2))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  gp=('UNIT_DOCTOR', 2), props=[('DISEASE', -10), ('TOURISM', 2)], flav=[('GROWTH', 5), ('SCIENCE', 3)], nuke=True,
  summary='+3 health, +3 research, +2 culture (doubles), 1 Doctor slot, -10 disease, Great Doctor points; needs pop 6 '
          'and a Soda Water Works',
  pedia="The physician Thomas Beddoes hoped that the newly discovered gases, the factitious airs, might cure disease. "
        "In November 1798 he rented two houses in Dowry Square at Hotwells in Bristol, and in March 1799 he "
        "announced the Pneumatic Institution. James Watt designed apparatus to make the gases and give them to "
        "patients. The young superintendent, Humphry Davy, breathed nitrous oxide himself, named it laughing gas and "
        "in 1800 published his Researches, Chemical and Philosophical, chiefly concerning Nitrous Oxide, where he "
        "noted that it seemed able to destroy physical pain and might be used in surgical operations. The poet "
        "Samuel Taylor Coleridge took part in the experiments and Robert Southey breathed the gas for him. The "
        "Institution became a hospital when typhus broke out in 1800 and closed in 1802, but nitrous oxide became "
        "one of the first anaesthetics.",
  strategy="Gas therapy, careful trials and Davy's laughing gas: this city is healthier, studies medicine and trains "
           "Great Doctors. It needs a Soda Water Works.",
  icon='A green silk breathing bag with a wooden mouthpiece and a glass gas holder behind it. Silk green, glass, '
       'polished wood.',
  splash='Bristol, 1799: a Georgian drawing room turned laboratory in Dowry Square, a large gas holder and glass '
         'retorts on a bench, young Humphry Davy breathing from a silk bag through a wooden mouthpiece with a dazed '
         'smile while Thomas Beddoes takes his pulse and two well-dressed visitors watch, one laughing. Morning light '
         'through sash windows; cream, green silk and brass.')

# ------------------------------------------------------------------ Periodic Law (Industrial, cost column 69)
B(key='HZ_RADIOCHEMISTRY_LABORATORY', kind='REG', name='Radiochemistry Laboratory', tech=PL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(CHEM_LABS))],
  eff=[('CommerceChanges', commerce(0, 6)), ('CommerceModifiers', commerce(0, 1)),   # review: 5 percent -> 1 + 2 flat (R7 finding 2)
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 6)],
  summary='+6 research, +1 percent research, 1 Scientist slot, +5 education; needs a Chemistry Lab or Chemicals District',
  pedia="Radiochemistry is the chemistry of radioactive substances, and it began as a search through the periodic "
        "table. In 1898 Marie and Pierre Curie worked through pitchblende: in July they found polonium, an element "
        "that behaved like bismuth, and on 21 December radium, from ore mined at Jachymov; a ton of pitchblende "
        "yields only about a seventh of a gram of radium. In 1913 Frederick Soddy called atoms that share one place "
        "in the table isotopes, a name from the Greek for the same place that the physician Margaret Todd suggested "
        "to him. In 1923 George de Hevesy followed radioactive lead through bean plants as a tracer, work for which he "
        "received the Nobel Prize in 1943. In December 1938 Otto Hahn and the analytical chemist Fritz Strassmann found "
        "barium among the products of uranium struck by neutrons; Lise Meitner later said they had demonstrated a "
        "physical process with chemistry.",
  strategy="Chemists who sort the elements by their radiation raise this city's research and give it a Scientist. It "
           "needs a Chemistry Lab.",
  icon='A lead-lined glass flask glowing faintly green inside a lead brick shield, a small radiation trefoil on the '
       'brick. Lead grey, eerie green, yellow.',
  splash=None)

B(key='HZ_CAPSTONE_FLASK', kind='NW', name='Chemical Society', tech=PL, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_AQUA_FORTIS_WORKS', 2), ('BUILDING_HZ_ALKALI_WORKS', 2),
                                            ('BUILDING_HZ_RADIOCHEMISTRY_LABORATORY', 1)]))],
  eff=[('CommerceChanges', commerce(0, 4, 2)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_AQUA_FORTIS_WORKS', (1, 1)),
                                               ('BUILDING_HZ_ALKALI_WORKS', (1, 1)),
                                               ('BUILDING_HZ_RADIOCHEMISTRY_LABORATORY', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 6), ('GOLD', 3)], nuke=False,
  capstone='FLASK',
  summary='capstone: every Aqua Fortis Works and Alkali Works +1 gold +1 research, every Radiochemistry Laboratory +2 '
          'research; +4 research, +2 culture, 1 Scientist slot, +10 education, Great Scientist points, Tradition of '
          'the Flask for units trained here; needs 2 Aqua Fortis Works, 2 Alkali Works and a Radiochemistry Laboratory',
  pedia="In the nineteenth century chemists began to organise as a profession. The Chemical Society of London was "
        "formed in 1841 and from 1857 met in Burlington House. The German Chemical Society followed in 1867, with "
        "August Wilhelm von Hofmann as its first president, and the Russian Chemical Society in 1868, with Dmitri "
        "Mendeleev among its founders; it was to this society that his first paper on the periodic law was "
        "presented on 6 March 1869. The American Chemical Society was founded on 6 April 1876 at a meeting of chemists "
        "at the University of the City of New York, and today counts more than 262,000 members. Through their "
        "journals and meetings new work was read, argued over and made known, and the scattered trades of "
        "apothecaries, assayers and works chemists found a common voice. In 1980 the Chemical Society joined with "
        "others to form the Royal Society of Chemistry.",
  strategy="The guild that crowns the Flask: every Aqua Fortis Works, Alkali Works and Radiochemistry Laboratory in "
           "your realm earns more, and units trained here carry the Tradition of the Flask. It needs several of them. "
           "A National Wonder.",
  icon='A heraldic shield bearing a round-bottomed flask between two stars, a laurel wreath around it. Deep blue, '
       'silver, gold.',
  splash='A Victorian lecture theatre of a chemical society: steep curved benches crowded with chemists in dark frock '
         'coats, a long demonstration bench in front set with flasks, retorts and a burner, and a speaker pointing to '
         'a large hand-drawn table of the elements hung on the wall. Gaslight, mahogany, deep blue and brass.')

# ------------------------------------------------------------------ Petrochemicals (Atomic, cost column 85)
B(key='HZ_STEAM_CRACKER', kind='REG', name='Steam Cracker', tech=PC, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 2, 2), gates=[('PrereqBonuses', bonuses(['BONUS_OIL', 'BONUS_NATURAL_GAS', 'BONUS_PETROLEUM_PRODUCTS']))],
  eff=[('iHealth', -1), ('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(4)),
       ('ExtraFreeBonuses', free_bonus([('BONUS_PLASTIC', 1)]))],
  props=[('AIR_POLLUTION', 5), ('WATER_POLLUTION', 2)], flav=[('PRODUCTION', 6), ('GOLD', 3)],
  summary='+4 production, +4 gold, provides Plastic, -1 health, +5 air and +2 water pollution; needs Oil, Natural Gas '
          'or Petroleum Products',
  pedia="A steam cracker is the furnace at the heart of a petrochemical plant. Ethane, propane or naphtha is diluted "
        "with steam and heated briefly to about 850 degrees Celsius in furnace tubes, without air, so that its "
        "molecules break into smaller, reactive ones. What comes out is rich in the light alkenes ethylene, propylene "
        "and butadiene; hotter running favours ethylene and benzene. The gases are cooled and separated, and pipes "
        "carry them to the plants around the cracker that turn them into plastics, solvents and fibres. Steam "
        "cracking is the main industrial way of making the light alkenes: in 2019 the world produced about 190 "
        "million tonnes of ethylene and 120 million tonnes of propylene, and more than 100 million tonnes a year of "
        "polyethylene alone are made from ethylene.",
  strategy="Oil and gas are split into the building blocks of plastics: production, gold and, once Plastics is "
           "known, a supply of Plastic, at a cost in health and pollution. It needs oil, natural gas or petroleum products.",
  icon='A row of tall furnace boxes with glowing windows and a cluster of slim steel columns behind, a small flare '
       'burning. Steel grey, furnace orange, night blue.',
  splash=None)

B(key='HZ_JURONG_ISLAND', kind='WW', name='Jurong Island', tech=PC, adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 2, 2), gates=[('iPrereqPopulation', 12), ('bWater', 1),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_STEAM_CRACKER']))],
  eff=[('CommerceChanges', commerce(15)), ('YieldModifiers', yields(0, 10)), ('iTradeRouteModifier', 25),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_STEAM_CRACKER', (3,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('AIR_POLLUTION', 5)], flav=[('GOLD', 6), ('PRODUCTION', 4)], nuke=True,
  summary='+15 gold, +10 percent production, +25 percent trade route yield, every Steam Cracker +3 gold, Great '
          'Merchant points; needs pop 12, a coast and a Steam Cracker',
  pedia="Jurong Island is an island of refineries and chemical plants built off the coast of Singapore. It was made by "
        "joining seven small offshore islands, which together covered 991 hectares, with reclaimed land. Work began "
        "in 1995; the island was officially opened by Prime Minister Goh Chok Tong on 14 October 2000, and the "
        "reclamation was completed on 25 September 2009, years ahead of schedule, leaving more than 3,500 hectares. "
        "Its works make fuels and lubricants, polycarbonate resins for compact discs and super-absorbent polymers "
        "for nappies, among much else. Beneath the island, the Jurong Rock Caverns, opened in 2014, store crude oil "
        "in rock. Since 2001 the island has been a protected place, joined to Singapore's main island by a causeway and open "
        "only to staff and authorised visitors.",
  strategy="An island built for chemistry makes this port rich and productive, its trade routes earn more, and every "
           "Steam Cracker you own pays gold. It needs a coast and a Steam Cracker.",
  icon='A flat man-made island crowded with silver tanks, columns and flares, joined to the shore by a long causeway. '
       'Silver, sea blue, flare orange.',
  splash='Dusk over the Singapore Strait: Jurong Island seen from the water, a skyline of distillation columns, '
         'spherical tanks and pipe racks lit by thousands of lights and a few flares, tankers moored at long jetties, '
         'a causeway running back to the green mainland. Deep blue sky, sodium orange lights, silver steel.')

# ------------------------------------------------------------------ Molecular Machines (Nanotech, cost column 107)
B(key='HZ_MOLECULAR_SHUTTLE_LABORATORY', kind='REG', name='Molecular Shuttle Laboratory', tech=MM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('Bonus', 'BONUS_NANOTUBES')],
  eff=[('CommerceChanges', commerce(0, 8)), ('CommerceModifiers', commerce(0, 5)), ('YieldChanges', yields(0, 3)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 6), ('PRODUCTION', 2)],
  summary='+8 research, +5 percent research, +3 production, 1 Scientist slot, +5 education; needs Nanotubes',
  pedia="In 1991 Fraser Stoddart's group made the first molecular shuttle: a rotaxane, a ring molecule threaded on an "
        "axle, in which the ring moves back and forth between two binding sites, or stations, along the axle. Jean-"
        "Pierre Sauvage had already linked molecular rings into chains in 1983, and in 1999 Ben Feringa's group made "
        "a rotor that turns in only one direction when light falls on it. In 2016 the three shared the Nobel Prize in "
        "Chemistry for the design and synthesis of molecular machines. A laboratory of this kind designs and builds "
        "such parts one synthesis at a time, tests them in solution and on surfaces, and works out how many of them "
        "can be made to move together, the step from a single moving molecule to a machine that does useful work.",
  strategy="Chemists who build switches, shuttles and motors one molecule at a time raise this city's research and "
           "industry. It needs nanotubes.",
  icon='A molecular ring drawn as a glowing torus sliding along a rod between two bright stations. Cyan, magenta '
       'and white on dark blue.',
  splash=None)

B(key='HZ_MECHANOSYNTHESIS_BAY', kind='REG', name='Mechanosynthesis Bay', tech=MM, adv='ADVISOR_ECONOMY', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(0, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[], flav=[('PRODUCTION', 6), ('SCIENCE', 2)],
  summary='orbital cities: +20 production, +10 research, 1 Engineer slot',
  pedia="Mechanosynthesis is chemistry by position: instead of letting molecules meet by chance, a tool held by a "
        "machine brings a reactive group to an exact place and makes or breaks a bond there. A team led by Oyabu "
        "reported purely mechanical bond-making and bond-breaking with silicon atoms, and Ralph Merkle and Robert "
        "Freitas analysed a tool for placing pairs of carbon atoms on diamond in 2003 and a minimal set of nine "
        "tools for building diamond structures in 2008. Such tools are meant for carefully controlled surroundings "
        "such as a vacuum, which an orbital city has outside every wall. This bay is a projection of that work: racks "
        "of positional tools turning purified feedstock into hard, exact parts.",
  strategy="In the free vacuum of space, positional chemistry turns feedstock into exact parts: much more production "
           "and some research in an orbital city, and an Engineer's post.",
  icon='A robotic micro-arm with a needle-fine tip placing a glowing pair of atoms on a lattice of diamond. Diamond '
       'white, steel, cyan glow, black space.',
  splash=None)

B(key='HZ_LIGHT_DRIVEN_MOTOR_WORKS', kind='REG', name='Light-Driven Motor Works', tech=MM, adv='ADVISOR_ECONOMY',
  cats=SOL_SPACE, sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 15)), ('CommerceChanges', commerce(20))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 4)],
  summary='space cities: +15 production, +20 gold',
  pedia="In 1999 Ben Feringa's group described a molecular rotor that turns in one direction only, driven by light, "
        "and motors of this family are fuelled by light alone, needing neither wires nor chemical fuel. In space, "
        "where sunlight falls on a habitat's outer skin without night or cloud, such motors could be cast by the "
        "billion into films and gels that flex, stir and pump wherever light reaches them. This works is a "
        "projection of that idea, not something yet built: halls where motor films are cast, tested in the sun and "
        "cut into actuators for the machinery of the colony.",
  strategy="Machines that run on sunlight alone make a space city's workshops busier and its trade richer.",
  icon='A thin golden film curling and flexing in a beam of sunlight, tiny rotor symbols glinting on its surface. '
       'Gold, sun white, black space.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
REHOME = [
    ('BUILDING_PERFUME_MAKER', 'building', 'TECH_SPICE_TRADE', PF,
     'The Perfume Maker IS the craft of Perfumery. rehome_check.py cannot judge round-8 technologies yet (exit 3, '
     '"not a technology of the game or of the round-7 plan"), so it was run against TECH_GLASS_BLOWING, a live '
     'technology at the same cost column 31: VERDICT: SAFE-EARLIER (column 36 -> 31; nothing stranded; it still needs '
     'Flowers, Spices or Whale and a Trading Post or Shopping District)'),
    ('BUILDING_PERIODIC_TABLE_OF_ELEMENTS', 'building', 'TECH_CHEMISTRY', PL,
     'The Periodic Table of Elements is the subject of Periodic Law (Mendeleev 1869). Run against TECH_MANAGEMENT, a '
     'live technology at the same cost column 69 (the tool does not know round-8 technologies): VERDICT: SAFE-LATER '
     '(nothing stranded) (column 56 -> 69)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Tapputi-Belet-ekallim', 'Perfumer of Assur named on a cuneiform tablet of about 1200 BC; often called the first chemist known by name'),
    ('UNIT_SCIENTIST', 'Stephen Hales', 'English clergyman and scientist; the pneumatic trough, described in Vegetable Staticks (1727)'),
    ('UNIT_SCIENTIST', 'Joseph Black', 'Scottish chemist; studied fixed air (carbon dioxide)'),
    ('UNIT_SCIENTIST', 'Henry Cavendish', 'English chemist; inflammable air (hydrogen) in Three Papers on Factitious Air (1766); water from its burning (1784)'),
    ('UNIT_SCIENTIST', 'Carl Wilhelm Scheele', 'Swedish chemist; shares with Priestley and Lavoisier the credit for discovering oxygen'),
    ('UNIT_SCIENTIST', 'Marie-Anne Paulze Lavoisier', 'French chemist and illustrator; translated Kirwan for Lavoisier and drew and engraved his instruments'),
    ('UNIT_DOCTOR', 'Thomas Beddoes', 'English physician; founded the Pneumatic Institution at Bristol (1799)'),
    ('UNIT_GREAT_ENGINEER', 'John Roebuck', 'English industrialist; made sulphuric acid in lead-lined chambers at Birmingham from 1746'),
    ('UNIT_GREAT_ENGINEER', 'Nicolas Leblanc', 'French chemist; patented soda from common salt (1791), first plant at Saint-Denis'),
    ('UNIT_MERCHANT', 'Charles Tennant', 'Scottish chemical manufacturer (1768-1838); bleaching powder (1799), St Rollox works (1800)'),
    ('UNIT_GREAT_ENGINEER', 'Ernest Solvay', 'Belgian industrial chemist; the ammonia-soda process from 1861, first plant at Couillet (1864)'),
    ('UNIT_SCIENTIST', 'Frederick Soddy', 'English radiochemist; introduced the word isotope (1913), Nobel Prize in Chemistry 1921'),
]

HINTS = [
    "Every Alkali Works of Heavy Chemicals provides Chemicals, which dozens of later factories and laboratories "
    "need; the Alkali Inspectorate then gives every city a little more health and every Alkali Works more gold.",
    "The Chemical Society, the guild of the Flask, needs Aqua Fortis Works, Alkali Works and a Radiochemistry "
    "Laboratory in your realm; siege engines and rocket artillery trained in its city carry the Tradition of the Flask.",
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
    return e.get('cats', EARTH) != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    # schema order: FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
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
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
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
    return sorted(PLAN_CF, key=lambda x: float(PLAN_CF[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CF[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CF if t not in TECHS] + [t for t in TECHS if t not in PLAN_CF]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CF (round 8 "Crescendo", thread "the Flask"): chemistry - %d ordinary '
           'buildings (%d for space cities), %d World Wonders, %d National Wonders (one the capstone) -->' % (
               n('REG'), sum(1 for e in SPEC if is_space(e)), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CF, 'Modules', 'Horizons', 'Horizons_CF_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CF_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CF, 'techs_CF.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CF[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CF, 'art_CF.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CF, 'rehome_CF.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CF, 'gp_names_CF.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CF, 'hints_CF.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
