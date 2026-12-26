# -*- coding: ascii -*-
"""Generator for Horizons batch NL (round 14 "Cavalcade"): the thread "the Second Life of Things" - repair and
urban mining.

    python gen_nl.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_NL_CIV4BuildingInfos.xml          10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_NL_CIV4GameText.xml    buildings and the four texts of the 3 technologies
  techs_NL.tsv, _work\\art_NL.tsv
Prices: content\\r14\\tools\\cost_r14.py (house table at the cost_col of plan\\techs_r14.tsv or the live tech) at
every run. The technology rows themselves (Type, cell, prerequisites, cost) are the plan's, not written here.
Pattern: HZ\\staging\\RK\\_work\\gen_rk.py. Edit here and re-run; never hand-edit the generated files.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402

BATCH = 'NL'
TITLE = 'the Second Life of Things'
EARTH = ['MAPCATEGORY_EARTH']


def cost(e):
    p = C.price({'REG': 'REG', 'NW': 'NW', 'WW': 'WW'}[e['kind']], e['tech'])
    if p is None:
        raise SystemExit('no price for %s at %s' % (e['key'], e['tech']))
    return p


PLAN = C.hz_r14.load_tech_plan()[0]


def tech_name(t):
    if t in PLAN:
        return PLAN[t]['name']
    return C.refs()['techs'][t]['desc']


# ------------------------------------------------------------------ XML value helpers (RK pattern)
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


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def is_space(e):
    return e['cats'] != EARTH


URB, MPP, LFM = 'TECH_HZ_URBAN_MINING', 'TECH_HZ_MATERIAL_PASSPORTS', 'TECH_HZ_LANDFILL_MINING'
ORDER = [URB, MPP, LFM]
ECOLOGY = 'TECH_INDUSTRIAL_ECOLOGY'     # live, Information era: Freshkills Park's home (DECISIONS_R14 12)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[URB] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:4', '',
    'Antoine-Laurent Lavoisier, Traite elementaire de chimie (Paris, 1789), Part I ch. XIII, in the English of Robert '
    'Kerr, Elements of Chemistry; verbatim from Project Gutenberg eBook 30775 (fetched 2026-12-05)',
    "An urban mine is the store of metal locked in the things a society has already made and thrown away: copper in "
    "cables and motors, gold, silver and palladium on circuit boards, rare earths in magnets. The phrase was coined in "
    "the 1980s by a professor of the Research Institute of Mineral Dressing and Metallurgy at Tohoku "
    "University in Japan, and the idea grew with the electronics age. Switzerland set up the first national system for "
    "recycling electrical and electronic waste in 1991, beginning with old refrigerators. By 1997 recycled gold made up "
    "about a fifth of the gold supplied to the market, and in 2010 a Japanese government institute for materials "
    "science estimated that 6,800 tonnes of gold lay in the country's used electronic equipment. Urban mining treats "
    "such scrap as an ore body: devices are collected and taken apart, the parts shredded and separated by magnets, "
    "eddy currents and hand, and the metals won back by smelting and chemistry. Done carelessly, in backyards and "
    "open dumps, the same work poisons the people who do it.",
    '"...in all the operations of art and nature, nothing is created; an equal quantity of matter exists both before '
    'and after the experiment..." - Antoine Lavoisier',
    "Urban Mining brings the Scrap Sorting Hall, the Electronics Dismantling Works, the Community Repair Clinic, the "
    "Remanufacturing Plant, the Demolition Audit Office and the Tokyo Urban Mine Medals.",
    'A cracked-open mobile phone spilling small gold and copper flakes onto a dark plate, a horseshoe magnet above it. '
    'Gold, copper and graphite grey.')
TECHS[MPP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2', '',
    'Directive 2008/98/EC of the European Parliament and of the Council of 19 November 2008 on waste, Article 4(1) '
    '"Waste hierarchy"; verbatim from the EUR-Lex text (CELEX 32008L0098, fetched 2026-12-05); an honest epigraph from '
    'a primary document',
    "A material passport is a record of what a product or a building is made of: which materials, in which parts, in "
    "what quantity and quality, and how they can be taken apart again. The first academic study of such a passport was "
    "a thesis of 2012 at Utrecht University, 'A resources passport for a circular economy'. From September 2015 to "
    "February 2019 the European project Buildings As Material Banks, an innovation action of the Horizon 2020 "
    "programme, brought fifteen partners from seven countries together to develop materials passports and reversible "
    "building design, so that buildings would become banks of valuable materials instead of future waste. In 2024 the "
    "European Union made a digital product passport part of its law on sustainable products. Carried through to every "
    "beam, pane, cable and lift of a city, such records turn a demolition into a harvest: owners know what each "
    "building holds, buyers can bid for its parts before it comes down, and designers plan the second use of a "
    "component as carefully as the first. The passports of the game are that extrapolation.",
    '"The following waste hierarchy shall apply as a priority order...: prevention; preparing for re-use; recycling; '
    'other recovery, e.g. energy recovery; and disposal." - Directive 2008/98/EC, Article 4',
    "Material Passports brings the Materials Recovery Works, the Material Passport Registry, the Component Bank and the "
    "Secondary Materials Exchange, the thread's crowning institution.",
    'A slim card with a small chip lying across a steel I-beam, a faint grid of lines over both. Steel blue, white and '
    'leaf green.')
TECHS[LFM] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', '',
    'Charles Dickens, Our Mutual Friend (1864-65), Book I, chapter 2 "The Man from Somewhere" (words of the character '
    'Mortimer Lightwood); verbatim from Project Gutenberg eBook 883 (fetched 2026-12-05)',
    "A landfill need not be the end of what it holds. As early as 1953 the Hiriya landfill beside Tel Aviv took up "
    "the idea of mining its waste. Landfill mining digs the old waste out again: excavators and loaders feed "
    "conveyors, rotating trommel screens sort it by size, magnets pull out the iron, air classifiers part light "
    "material from heavy, and odour-control sprayers work beside the diggers. Many landfills hold aluminium in a "
    "higher concentration than bauxite, the ore it is made from. Older dumps laid down without liners leak their "
    "leachate into the ground water, and in the United States a closed landfill must be watched for at least thirty "
    "years, so digging one out can also clean it. Enhanced landfill mining, pioneered at the Remo landfill in Belgium, "
    "aims to win materials, energy and land together: more than 18 million tonnes of waste there are to be turned "
    "into materials and energy and the site restored to nature. The European Union has perhaps half a million landfill "
    "sites. Mining them, and the dumps of every industrial city, is still a proposal.",
    '"...he grew rich as a Dust Contractor, and lived in a hollow in a hilly country entirely composed of Dust." - '
    'Charles Dickens, Our Mutual Friend',
    "Landfill Mining brings the Landfill Mine and the Bioleaching Heap. Freshkills Park, the thread's second wonder, "
    "comes earlier with Industrial Ecology.",
    'An excavator bucket lifting a scoop of old rubbish beside a turning drum sieve on a grey-brown mound. Yellow, '
    'grey-brown and rust.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity; repl = the
# in-thread successor (ReplacementBuildings: the old building switches off once the successor stands in the city)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('repl', [])
    k.setdefault('splash', None)
    SPEC.append(k)


SORT, EDW, REPAIR, REMAN, AUDIT = ('BUILDING_HZ_SCRAP_SORTING_HALL', 'BUILDING_HZ_ELECTRONICS_DISMANTLING_WORKS',
                                   'BUILDING_HZ_COMMUNITY_REPAIR_CLINIC', 'BUILDING_HZ_REMANUFACTURING_PLANT',
                                   'BUILDING_HZ_DEMOLITION_AUDIT_OFFICE')
MRW, MPR, BANK, MINE, HEAP = ('BUILDING_HZ_MATERIALS_RECOVERY_WORKS', 'BUILDING_HZ_MATERIAL_PASSPORT_REGISTRY',
                              'BUILDING_HZ_COMPONENT_BANK', 'BUILDING_HZ_LANDFILL_MINE', 'BUILDING_HZ_BIOLEACHING_HEAP')
# live gate buildings (none of them is replaced by anything: checked in the installed XML, notes section 3)
SCRAP_LINE = ['BUILDING_RECYCLING_CENTER', 'BUILDING_JUNKYARD']
LANDFILLS = ['BUILDING_LANDFILL', 'BUILDING_BACTERIUM_LANDFILL']

# ------------------------------------------------------------------ Urban Mining (Atomic, column 126)
B(key='HZ_SCRAP_SORTING_HALL', kind='REG', name='Scrap Sorting Hall', tech=URB, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(SCRAP_LINE))], repl=[MRW],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2))],
  props=[], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+3 production, +2 gold; needs a Recycling Center or Junkyard; replaced by the Materials Recovery Works',
  pedia="A scrap sorting hall takes in the mixed metal of a city, cars at the end of their lives, old machines, cables "
        "and household goods, and parts it into grades that a smelter will buy. Shredders tear the scrap into pieces "
        "the size of a fist. Overhead magnets lift out the iron and steel; eddy-current separators, magnetic rotors "
        "spinning under the end of a conveyor, throw aluminium and copper off the belt; and workers on the picking "
        "line take out what the machines miss, by eye and by hand. Each grade is baled or loaded into containers of "
        "its own. Every load sold to a smelter is metal that need not be mined again, and the dust and noise of the "
        "work stay inside the hall.",
  strategy="Sorting a city's scrap into grades for the smelters adds production and gold to a city with a Recycling "
           "Center or a Junkyard. It gives way to the Materials Recovery Works.",
  icon='A big round electromagnet lifting a tangle of steel scrap above a conveyor belt. Rust orange, steel grey and '
       'electric blue.')

B(key='HZ_ELECTRONICS_DISMANTLING_WORKS', kind='REG', name='Electronics Dismantling Works', tech=URB,
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_ELECTRONIC_WASTE_RECYCLING_DEPOT']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(4))],
  props=[], flav=[('GOLD', 4), ('PRODUCTION', 2)],
  summary='+2 production, +4 gold; needs an Electronic Waste Recycling Depot',
  pedia="Discarded telephones, computers and television sets are small ore bodies of their own. An electronics "
        "dismantling works receives them by the truckload. Workers first take out the batteries, screens and parts "
        "that hold mercury or other hazards; then the devices are opened and their circuit boards, cables, casings "
        "and magnets sorted into separate streams, and the rest is shredded and separated by magnets and eddy "
        "currents. The boards, rich in copper, gold, silver and palladium, go to specialised smelters and refiners, "
        "which recover the precious metals by fire and chemistry. Done carelessly, by burning cables and dipping "
        "boards in acid in the open, as at the Agbogbloshie scrapyard in Ghana, the same work poisons people and "
        "land; done in a proper works, it returns metal that would otherwise be mined again.",
  strategy="Taking discarded electronics apart for their copper and precious metals adds gold and production to a city "
           "with an Electronic Waste Recycling Depot. The Tokyo Urban Mine Medals make every one of them richer.",
  icon='A green circuit board held in a gloved hand while a screwdriver lifts out a small gold-plated chip. Green, '
       'gold and white.')

B(key='HZ_COMMUNITY_REPAIR_CLINIC', kind='REG', name='Community Repair Clinic', tech=URB, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1)],
  props=[('EDUCATION', 3)], flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 happiness, +2 culture, education 3',
  pedia="On 18 October 2009 a free meeting was held in a theatre in the west of Amsterdam where people could bring a "
        "broken lamp, toaster, bicycle or jumper and mend it with the help of volunteers who knew how. The idea spread "
        "fast: in March 2016 more than a thousand such repair meetings were registered around the world, and by "
        "October 2025 more than 3,800. A community repair clinic is the same thing made permanent: a room with "
        "workbenches, soldering irons, sewing machines and a box of spare parts, run by volunteers in a library, a "
        "church hall or a school. Things that would have been thrown away are fixed and taken home again, neighbours "
        "learn to mend, and the city's rubbish grows a little smaller.",
  strategy="A volunteer repair room makes a city a little happier, adds culture and teaches its people to mend.",
  icon='A wooden workbench with an opened toaster, a soldering iron and a spool of thread under a warm desk lamp. '
       'Warm wood, copper and cream.')

B(key='HZ_REMANUFACTURING_PLANT', kind='REG', name='Remanufacturing Plant', tech=URB, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('YieldChanges', yields(0, 2)), ('YieldModifiers', yields(0, 5))],
  props=[], flav=[('PRODUCTION', 5)],
  summary='+2 production, +5 percent production; needs power and a Factory',
  pedia="Remanufacturing is more than repair. The first published report on the trade, in 1984, called it 'an "
        "industrial process in which worn-out products are restored to like-new condition'. Car parts, engines, "
        "photocopiers, toner and ink cartridges, cameras and computers come back to the plant as cores; each is "
        "stripped to its parts and cleaned, worn engine parts are recoated, every part is inspected and those that "
        "fail are replaced, and the product is reassembled, tested and sold with a warranty comparable to that of a "
        "new one. Railways rebuild whole locomotives the same way, keeping the frame and fitting a new engine. The industry of "
        "the United States grew by 15 percent between 2009 and 2011, and in 2020 it made about 2 percent of all the "
        "country's manufacturing.",
  strategy="Rebuilding worn engines and machines to the condition of new adds production and a production bonus to a "
           "powered city with a Factory.",
  icon='A gleaming rebuilt engine block on a stand beside a rusty worn one in a clean workshop. Silver, rust brown and '
       'blue.')

B(key='HZ_DEMOLITION_AUDIT_OFFICE', kind='REG', name='Demolition Audit Office', tech=URB, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[], repl=[MPR],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2))],
  props=[], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +2 gold; replaced by the Material Passport Registry',
  pedia="Building and demolition make a large part of a city's solid waste: in the United States alone, 548 million "
        "tons of construction and demolition waste arose in 2015, nine tenths of it from demolition. Before a "
        "building comes down, a demolition audit lists what it holds - bricks, timber, steel, glass, fittings and "
        "hazardous materials - how much of each, and how it can be taken out. With the list in hand a contractor can "
        "deconstruct instead of smashing: salvage doors, beams and stone for reuse, keep clean concrete and metal "
        "apart for recycling, and remove asbestos and other hazards safely first. A non-profit deconstruction firm "
        "founded in Buffalo, New York, in 2006 to take apart abandoned houses showed that the same care also makes "
        "work for the people of a city.",
  strategy="Listing what an old building holds before it comes down adds production and gold. It gives way to the "
           "Material Passport Registry.",
  icon='A clipboard checklist pinned to an old brick wall half taken down, neat stacks of saved bricks below. Brick '
       'red, paper white and grey.')

B(key='HZ_TOKYO_URBAN_MINE_MEDALS', kind='WW', name='Tokyo Urban Mine Medals', tech=URB, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([EDW]))],
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(6, 0, 10)), ('iHappiness', 3),
       ('GlobalBuildingExtraCommerces', gbec([(EDW, (2,)), (SORT, (1,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('GOLD', 3), ('PRODUCTION', 2)],
  nuke=False,
  summary='+5 production, +6 gold, +10 culture, +3 happiness, every Electronics Dismantling Works +2 gold and Scrap '
          'Sorting Hall +1 gold, Great Engineer points, tourism 5; needs pop 8 and an Electronics Dismantling Works',
  pedia="In February 2017 the organisers of the Olympic and Paralympic Games of Tokyo announced that the medals would "
        "be made from the metal of old electronics given by the public. From April 2017 collection boxes stood in "
        "more than 2,400 telephone shops and 350 local government offices in every prefecture of Japan, and schools "
        "joined in. The aim was about eight tonnes of raw metal, enough for two tonnes of pure gold, silver and "
        "bronze. The bronze was complete in November 2018 and the rest by March 2019: in all 78,985 tonnes of used "
        "devices, among them more than six million mobile telephones, laptops, cameras and handheld games. Every one "
        "of the roughly 5,000 medals was made of recycled metal, where at Rio in 2016 about 30 percent had been. The "
        "designs were unveiled on 24 July 2019, and the organisers called it a chance for children to learn "
        "about the existence and value of urban mines.",
  strategy="The medals of the urban mine bring culture, happiness and Great Engineers, and every Electronics Dismantling "
           "Works and Scrap Sorting Hall you own earns more. It needs an Electronics Dismantling Works in the city.",
  icon='A plain gold medal with no emblem on a ribbon resting on a heap of old mobile phones. Gold, black and crimson.',
  splash='A big sports hall in Tokyo: long tables piled with thousands of old mobile phones, laptops and cameras, '
         'volunteers in aprons sorting them into crates, while in the foreground a gleaming gold, a silver and a bronze '
         'medal, plain and without any emblem or rings, lie on a dark cloth. Gold, silver, bronze and phone black.')

# ------------------------------------------------------------------ Industrial Ecology (live, Information era)
B(key='HZ_FRESHKILLS_PARK', kind='WW', name='Freshkills Park', tech=ECOLOGY, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2), gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_LANDFILL']))],
  eff=[('CommerceChanges', commerce(0, 0, 15)), ('iHappiness', 4), ('iHealth', 3)],
  props=[('TOURISM', 8), ('AIR_POLLUTION', -20), ('WATER_POLLUTION', -20)],
  flav=[('GROWTH', 5), ('CULTURE', 4)], nuke=False,
  summary='+15 culture, +4 happiness, +3 health, tourism 8, air and water pollution -20 each; needs pop 10 and a '
          'Landfill',
  pedia="Fresh Kills on Staten Island took New York City's rubbish from 1948. By 1955 it was the largest landfill in "
        "the world, and at its peak in 1986 it received about 29,000 short tons a day; its four mounds hold some 150 "
        "million short tons of waste and rise to about 225 feet. A state law of 1996 ordered it closed, and the last "
        "barge of garbage arrived on 22 March 2001; after the attacks of 11 September that year, rubble from the "
        "World Trade Center was brought there to be searched. The mounds were sealed under impermeable caps, and a "
        "draft master plan of 2006 laid out a park of about 2,200 acres, some 890 hectares, almost three times the size of "
        "Central Park. Work began in October 2008, parts opened from 2012, and the whole park is planned for 2035 to "
        "2037. Grasshopper sparrows nest where the dump once grew.",
  strategy="The park on the old dump brings happiness, health, culture and visitors and cleans the city's air and "
           "water. It needs a Landfill in the city.",
  icon='Green grassy hills with a winding path and a wooden bird tower, a city skyline faint behind. Green, golden '
       'grass and pale blue.',
  splash='Rolling green and golden grass hills on Staten Island at sunset, once mounds of rubbish: a footpath winds to '
         'a wooden bird-watching tower, ospreys circle over a tidal creek, and the towers of Manhattan rise faintly on '
         'the horizon. Green, gold and pale blue.')

# ------------------------------------------------------------------ Material Passports (Transhuman, column 171)
B(key='HZ_MATERIALS_RECOVERY_WORKS', kind='REG', name='Materials Recovery Works', tech=MPP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist([SORT] + SCRAP_LINE))],
  eff=[('YieldChanges', yields(0, 6)), ('YieldModifiers', yields(0, 10))],
  props=[('AIR_POLLUTION', -15)], flav=[('PRODUCTION', 6)],
  summary='+6 production, +10 percent production, air pollution -15; needs a Scrap Sorting Hall, Recycling Center or '
          'Junkyard; replaces the Scrap Sorting Hall',
  pedia="A materials recovery works is the sorting hall grown into a precise industrial plant that knows in advance "
        "what is coming. The recovery facilities of today, more than three hundred "
        "of them in the United States alone, use screens, magnets, eddy currents and pickers to part a city's paper, "
        "cans, bottles and plastics. The works of a passport economy reads each incoming load against its record, "
        "routes components and alloys by composition, and checks them with sensors that tell metals and polymers "
        "apart on the moving belt. Steel goes back to the steelworks by grade, aluminium by alloy, copper free of "
        "solder, glass by colour and plastics by type. Clean material of known make fetches a better price than mixed "
        "scrap, and far less of it ends as slag, ash or landfill.",
  strategy="Sorting a city's waste by what it is made of adds production and a production bonus and cleans the air. "
           "It replaces the Scrap Sorting Hall.",
  icon='A long conveyor of sorted aluminium, copper and glass passing under a row of scanning lights. Silver, copper '
       'and cyan light.')

B(key='HZ_MATERIAL_PASSPORT_REGISTRY', kind='REG', name='Material Passport Registry', tech=MPP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist([AUDIT]))],
  eff=[('CommerceChanges', commerce(15, 10)), ('iMaintenanceModifier', -10)],
  props=[], flav=[('GOLD', 5), ('SCIENCE', 3)],
  summary='+15 gold, +10 research, -10 percent maintenance; needs a Demolition Audit Office (which it replaces)',
  pedia="A material passport registry keeps the record of every building in a city: the steel of its frame, the "
        "panes of its facades, the copper of its wiring, its lifts and pumps, with their grades and quantities and "
        "the way each can be taken out. Owners file a passport when they build and bring it up to date when they "
        "renovate; designers look up what a component has been through before they plan its next use; and when a "
        "building is to come down, the registry tells buyers what will be offered and when. The European project "
        "Buildings As Material Banks, which ran from 2015 to 2019, tried materials passports in six pilot projects. "
        "A city registry carries the idea to the whole building stock, and the demolition audit becomes a matter of "
        "looking up a file.",
  strategy="A register of what every building in the city holds adds gold and research and lowers the city's upkeep. "
           "It replaces the Demolition Audit Office.",
  icon='A tall cabinet of glowing index drawers, each marked with a tiny drawing of a beam, a window or a pipe. Dark '
       'wood, amber and blue.')

B(key='HZ_COMPONENT_BANK', kind='REG', name='Component Bank', tech=MPP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(8))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+12 production, +8 gold',
  pedia="A component bank keeps the parts of buildings between one life and the next. Steel beams cut free with their "
        "bolts, facade panels, windows, doors, raised floors, lifts and staircases are taken out of buildings that are "
        "being dismantled, checked, catalogued against their passports and stored in high warehouses until a new "
        "project needs them. A beam used again keeps all the energy that went into making it, where recycling must "
        "melt it down first. The pilot buildings of the European project Buildings As Material Banks, between 2015 "
        "and 2019, were designed so that their parts could be taken out and used again; a bank on the scale of a "
        "city, matching thousands of stored components to new designs, remains a proposal.",
  strategy="A warehouse of reusable beams, panels and fittings adds production and gold.",
  icon='Neat racks of numbered steel beams and stacked window frames in a tall warehouse. Steel grey, white and orange '
       'tags.')

B(key='HZ_CAPSTONE_SECOND_LIFE_OF_THINGS', kind='NW', name='Secondary Materials Exchange', tech=MPP,
  adv='ADVISOR_ECONOMY', capstone='SECOND_LIFE_OF_THINGS', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(EDW, 2), (REMAN, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(25, 8)), ('CommerceModifiers', commerce(20)), ('iTradeRoutes', 2),
       ('GlobalBuildingExtraCommerces', gbec([(EDW, (3,)), (REMAN, (3,)), (MRW, (4,)), (MPR, (0, 3)), (BANK, (4,))]))],
  gp=('UNIT_GREAT_ENGINEER', 4), props=[], flav=[('GOLD', 5), ('PRODUCTION', 4)],
  summary='capstone: every Electronics Dismantling Works and Remanufacturing Plant +3 gold, Materials Recovery Works '
          'and Component Bank +4 gold, Material Passport Registry +3 research; +25 gold, +8 research, +20 percent '
          'gold, +2 trade routes, Great Engineer points; needs 2 Electronics Dismantling Works and 2 Remanufacturing '
          'Plants (not scaled by map size)',
  pedia="A secondary materials exchange is a national market where used materials are bought and sold like new ones: "
        "steel by grade, aluminium by alloy, components by passport, each lot described by the record of where it came "
        "from. The idea grew out of industrial symbiosis. At Kalundborg in Denmark the first exchange between two "
        "firms began in 1972, when a pipeline brought gas to a plasterboard plant, and neighbouring works came to "
        "trade steam, water, gypsum and fly ash; in 1997 the power station there saved 30,000 tons of coal by burning "
        "the refinery's fuel gas, and 200,000 tons of fly ash and clinker were kept out of its landfill. An exchange "
        "that knows the passport of every lot does the same for a whole country: what one city takes apart, another "
        "builds with, and waste becomes the exception.",
  strategy="The national market for used materials strengthens every Electronics Dismantling Works, Remanufacturing "
           "Plant, Materials Recovery Works, Material Passport Registry and Component Bank you own. It needs two "
           "Electronics Dismantling Works and two Remanufacturing Plants in your empire.",
  icon='A round seal with a looped arrow circling a steel beam and a gear wheel. Leaf green, steel and gold.',
  splash='A bright modern trading hall: tall screens show steel beams, window panes and copper coils with their '
         'records, traders at long desks bid, and through a glass wall cranes lift salvaged beams onto lorries in a '
         'stockyard. Green, steel grey and white light.')

# ------------------------------------------------------------------ Landfill Mining (Transhuman, column 172)
B(key='HZ_LANDFILL_MINE', kind='REG', name='Landfill Mine', tech=LFM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(LANDFILLS))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(10)), ('iHealth', 2)],
  props=[('WATER_POLLUTION', -20)], flav=[('PRODUCTION', 5), ('GOLD', 4)],
  summary='+10 production, +10 gold, +2 health, water pollution -20; needs a Landfill or Bacterium Landfill',
  pedia="A landfill mine opens an old dump the way a quarry opens a hill. Excavators dig the waste out bench by bench "
        "and feed it to a plant of trommel screens, magnets and air classifiers, while sprayers keep the smell down. "
        "Metals go to the smelter, wood and plastics to recycling or to power, hazardous finds are taken away, and the "
        "fine, soil-like fraction left after the screens is cleaned and used again. When the pit is empty its floor is "
        "lined and either filled with modern waste that will not leak or given back to the city as building land and "
        "open space. Every landfill mined is one that no longer seeps into the ground water, and much of what was "
        "thrown away a century before returns to use.",
  strategy="Digging out the old dump adds production, gold and health and cleans the water. It needs a Landfill or a "
           "Bacterium Landfill in the city.",
  icon='A yellow excavator in a deep open pit cut into an old dump, its raised bucket dropping rubbish onto a conveyor. Yellow, grey-brown '
       'and pale sky.')

B(key='HZ_BIOLEACHING_HEAP', kind='REG', name='Bioleaching Heap', tech=LFM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(6))],
  props=[('WATER_POLLUTION', -10)], flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+10 production, +6 gold, water pollution -10',
  pedia="Some bacteria live by oxidising iron and sulphur, and as they do so they set metals free from rock. In 1951 "
        "Kenneth Temple and Arthur Colmer showed that the bacterium now called Acidithiobacillus ferrooxidans "
        "oxidises iron; industrial biomining began in the 1960s, and in the 1970s Canadian mines used such microbes to "
        "win more uranium from worked-out ground. Mine waste rich in copper, zinc and gold is the largest use today, "
        "and the recovery of gold from electronic scrap the most studied. A bioleaching heap turns the same patient "
        "chemistry on the waste of cities: ash, slag, shredder residue and the fines dug out of landfills are stacked "
        "on lined pads "
        "and trickled with weak acid in which the microbes thrive, and the metals that seep out are caught and "
        "recovered. A heap needs no furnace and little energy, only time and careful watching.",
  strategy="Letting microbes draw metals out of ash, slag and old waste adds production and gold and cleans the water.",
  icon='A long terraced heap of dark ash on a black liner, drip pipes along its top and a blue-green pool at its foot. '
       'Charcoal, copper green and black.')

HINTS = []      # round 14 writes no hints (AUTHOR_BRIEF_R14 "Write")


# ====================================================================================== WRITE
def main():
    import emit_nl as X
    want = set(t for t, r in PLAN.items() if r.get('thread') == BATCH)
    if want != set(TECHS):
        sys.exit('techs not matching the plan: %s' % sorted(want ^ set(TECHS)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-40s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_nl', sys.modules[__name__])
    main()
