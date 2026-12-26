# -*- coding: ascii -*-
"""Generator for Horizons batch NR (round 14 "Cavalcade"): the thread "the Reef" - reefs, oyster beds, seagrass and
mangroves rebuilt by hand, the sea's chemistry mended, and the frozen ark of reef life.

    python gen_nr.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_NR_CIV4BuildingInfos.xml          10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_NR_CIV4GameText.xml    buildings and the four texts of the 4 technologies
  techs_NR.tsv, _work\\art_NR.tsv
Prices: content\\r14\\tools\\cost_r14.py at every run. The technology rows (Type, cell, prerequisites, cost) are the
plan's, not written here. Pattern: HZ\\staging\\RK\\_work\\gen_rk.py (writer shared in form with NL's emit_nl.py).
Edit here and re-run; never hand-edit the generated files.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402

BATCH = 'NR'
TITLE = 'the Reef'
EARTH = ['MAPCATEGORY_EARTH']
LUNAR = ['MAPCATEGORY_LUNAR']


def cost(e):
    p = C.price(e['kind'], e['tech'])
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


def features(items):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in items])


def terrain(items, f=0, p=0, c=0):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(f, p, c))]) for t in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def is_space(e):
    return e['cats'] != EARTH


REEF, OAE, AEV, LUN = ('TECH_HZ_REEF_RESTORATION', 'TECH_HZ_OCEAN_ALKALINITY_ENHANCEMENT', 'TECH_HZ_ASSISTED_EVOLUTION',
                       'TECH_HZ_LUNAR_BIOREPOSITORY')
ORDER = [REEF, OAE, AEV, LUN]
MARINE_ARCH = 'TECH_MARINE_ARCHITECTURE'   # live, Information era, after Reef Restoration: Harris Creek's home (notes 2)
COAST = ['TERRAIN_COAST', 'TERRAIN_COAST_TROPICAL', 'TERRAIN_COAST_POLAR']
REEFS = ['FEATURE_CORAL_REEF', 'FEATURE_REEF', 'FEATURE_CORAL_REEF_BEACON', 'FEATURE_CORAL_REEF_LIGHTHOUSE',
         'FEATURE_REEF_BEACON', 'FEATURE_REEF_LIGHTHOUSE', 'FEATURE_GREAT_BARRIER_REEF_BEACON',
         'FEATURE_GREAT_BARRIER_REEF_LIGHTHOUSE']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[REEF] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:2;FLAVOR_GOLD:2', '',
    'Charles Darwin, Journal of Researches (The Voyage of the Beagle), chapter XX, Keeling Island - Coral Formations; '
    'verbatim from Project Gutenberg eBook 944 (fetched 2026-12-05)',
    "Coral reefs are built by small soft animals, and Charles Darwin, who saw the atolls of the Keeling Islands on the "
    "voyage of the Beagle, marvelled that such creatures could raise mountains of stone. By the late twentieth "
    "century reefs, oyster beds, seagrass meadows and mangrove forests were being lost faster than they could "
    "recover, and ecologists began to rebuild them by hand. In 1995 a paper in the journal Restoration Ecology "
    "proposed coral gardening: fragments of coral are raised in nurseries, in the sea on ropes, frames and tree-like "
    "structures or in tanks on land, until they are large enough to be planted out on a damaged reef. From 2006 "
    "micro-fragmentation, cutting slow-growing massive corals into tiny pieces that grow back quickly, sped the work "
    "up. The same idea spread along the shore: oyster larvae are raised in hatcheries and set on old shell, eelgrass "
    "seed is gathered and sown on bare lagoon floors, and mangrove propagules are planted on eroding coasts, best of "
    "all by the people who live there. Restoration cannot by itself undo a warming sea, but it brings back fish, "
    "clearer water and shelter from storms.",
    '"...how utterly insignificant are the greatest of these, when compared to these mountains of stone accumulated '
    'by the agency of various minute and tender animals!" - Charles Darwin',
    "Reef Restoration brings the Coral Nursery, the Oyster Spat Hatchery, the Seagrass Seed Station, the Mangrove "
    "Planting Camp, the Artificial Reef Yard and the Virginia Eelgrass Meadows; Marine Architecture brings the Harris "
    "Creek Oyster Sanctuary.",
    'A gloved diving hand pressing a small coral fragment onto bare reef rock, little fish around it. Coral pink, turquoise and '
    'white.')
TECHS[OAE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:3;FLAVOR_PRODUCTION:2', '',
    'Roger Revelle and Hans E. Suess, "Carbon dioxide exchange between atmosphere and ocean and the question of an '
    'increase of atmospheric CO2 during the past decades", Tellus 9 (1957); verbatim as quoted in Wikipedia "Roger '
    'Revelle" (fetched 2026-12-05)',
    "The sea takes up much of the carbon dioxide that people release, and as the gas dissolves it forms carbonic "
    "acid; most of it splits into bicarbonate and hydrogen ions, and the hydrogen lowers the pH of the ocean. In 1957 "
    "two scientists warned that mankind was carrying out a vast geophysical experiment, and by 2024 the air held more "
    "than 422 parts per million of carbon dioxide, against about 280 before industry. The ability of water to resist "
    "acidification is its alkalinity, and ocean alkalinity enhancement proposes to add more of it, copying the slow "
    "weathering of rock that has always washed alkaline minerals into the sea. An article in the journal Energy in "
    "1995 examined sequestering atmospheric carbon dioxide by increasing ocean alkalinity. Finely ground limestone, "
    "brucite, olivine or quicklime would be spread at sea or added at the coast, buffering the water against falling "
    "pH and letting it hold more carbon. The sixth assessment of the IPCC put the cost at about 20 to 50 US dollars "
    "a tonne of carbon dioxide. Mining, grinding and shipping on that scale would be a world industry, and its "
    "effects on sea life must be watched; it remains a proposal.",
    '"Human beings are now carrying out a large scale geophysical experiment of a kind that could not have happened '
    'in the past nor be reproduced in the future." - Roger Revelle and Hans Suess',
    "Ocean Alkalinity Enhancement brings the Alkalinity Works and the Ocean Chemistry Fleet Base, which clean the air "
    "and the water of coastal cities.",
    'A ship spreading a pale plume of white powder over dark blue water under a hazy sky. Navy, chalk white and '
    'sea green.')
TECHS[AEV] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3', '',
    'Charles Darwin, On the Origin of Species (1859), chapter XIV "Recapitulation and Conclusion"; verbatim from Project Gutenberg '
    'eBook 1228, the first edition (fetched 2026-12-05)',
    "People have improved wild plants and animals for traits that serve them for thousands of years, but such "
    "genetic improvement was rarely tried for conservation. In February 2015 four marine biologists proposed it for "
    "corals in the Proceedings of the National Academy of Sciences. Warmer and more acid seas, more frequent storms "
    "and local damage had caused massive declines on reefs, and there was great concern that change was outrunning "
    "the corals' own capacity to adapt. They called their approach human-assisted evolution: the acceleration of "
    "processes that already happen in nature, to develop coral stocks with greater tolerance of stress. They "
    "advocated a series of experiments to test whether it was feasible, together with a public dialogue on its risks "
    "and benefits. Nurseries on land can now bring corals to spawn by mimicking the signals of the sea, so that "
    "restoration can start from crossed larvae instead of clones, and corals from naturally hot waters that survive "
    "around 36 degrees, some ten degrees more than most, are studied for breeding. Breeding whole reefs to survive a "
    "warmer century remains a proposal.",
    '"...man can and does select the variations given to him by nature, and thus accumulate them in any desired '
    'manner." - Charles Darwin, On the Origin of Species',
    "Assisted Evolution brings the Coral Breeding Station, which replaces the Coral Nursery, the Coral Cryobank and "
    "the Marine Restoration Institute, the thread's crowning institution.",
    'A glass tank with tiny glowing coral larvae drifting over a branching coral, a thermometer at its side. Teal, '
    'coral orange and amber.')
TECHS[LUN] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:3', '',
    'Genesis 6:19, King James Version (1611); verbatim from Project Gutenberg eBook 10 (fetched 2026-12-05)',
    "Seed vaults and frozen zoos on Earth keep samples of living things against loss, but they depend on power, "
    "liquid nitrogen and people to tend them. In July 2024 scientists of the Smithsonian Institution and partner "
    "bodies proposed in the journal BioScience a passive lunar biorepository for the long-term storage of live "
    "cryopreserved samples of threatened species, to safeguard Earth's biodiversity and support future exploration. "
    "The two key needs are protection from radiation and a temperature near minus 196 degrees Celsius, and certain "
    "lunar sites near the poles may meet them without any machinery at all. In 2009 the Lunar Reconnaissance Orbiter "
    "measured 26 kelvin in Hermite crater near the Moon's north pole, the coldest temperature then recorded in the "
    "Solar System. The first exemplar was fin tissue of a small reef fish, the starry goby, grown into fibroblast "
    "cells and frozen again; samples are to be tested in a laboratory on Earth for packaging and radiation, then if "
    "possible on the International Space Station, before any storage on the Moon. The authors called it an open "
    "call to a decades-long programme. It is a proposal.",
    '"And of every living thing of all flesh, two of every sort shalt thou bring into the ark, to keep them alive with '
    'thee..." - Genesis 6:19',
    "Lunar Biorepository brings the Lunar Cell Vault to a city on the Moon.",
    'A small silver canister of frozen vials half buried in grey lunar soil inside a deep black shadow, the curved '
    'Moon horizon lit beyond. Silver, charcoal and icy blue.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('repl', [])
    k.setdefault('splash', None)
    SPEC.append(k)


NURSERY, SPAT, SEED, MANGROVE, YARD = ('BUILDING_HZ_CORAL_NURSERY', 'BUILDING_HZ_OYSTER_SPAT_HATCHERY',
                                       'BUILDING_HZ_SEAGRASS_SEED_STATION', 'BUILDING_HZ_MANGROVE_PLANTING_CAMP',
                                       'BUILDING_HZ_ARTIFICIAL_REEF_YARD')
BREED, CRYO, ALK, FLEET, VAULT = ('BUILDING_HZ_CORAL_BREEDING_STATION', 'BUILDING_HZ_CORAL_CRYOBANK',
                                  'BUILDING_HZ_ALKALINITY_WORKS', 'BUILDING_HZ_OCEAN_CHEMISTRY_FLEET_BASE',
                                  'BUILDING_HZ_LUNAR_CELL_VAULT')
COASTAL = ('bWater', 1)

# ------------------------------------------------------------------ Reef Restoration (Information, column 140)
B(key='HZ_CORAL_NURSERY', kind='REG', name='Coral Nursery', tech=REEF, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[COASTAL, ('PrereqOrFeature', features(REEFS))], repl=[BREED],
  eff=[('iHealth', 1), ('TerrainYieldChanges', terrain(COAST, 0, 0, 1))],
  props=[('TOURISM', 3)], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+1 commerce on coast plots, +1 health, tourism 3; coastal city with a reef; replaced by the Coral Breeding '
          'Station',
  pedia="A coral nursery grows reef the way a forester grows trees. Divers cut small fragments from healthy colonies, "
        "or gather pieces that a storm has broken off and that would soon die, and tie or glue them to nursery structures: ropes strung "
        "between buoys, frames like the branches of a tree hung in open water, or fixed tables on the sea floor. Some "
        "nurseries are tanks on land. Kept off the bottom, clean of weed and safe from predators, the fragments grow "
        "for months until they are large enough to be planted out on a damaged reef and fixed in place. "
        "The method, called coral gardening, was proposed in 1995; from 2006 cutting corals into "
        "very small pieces that grow back fast let slow massive corals be raised too. Fish return to the planted "
        "reef, and divers come to see it.",
  strategy="Coral gardens on a reef near the city add commerce to its coastal waters, a little health and visitors. "
           "It gives way to the Coral Breeding Station.",
  icon='A white tree-shaped frame underwater hung with small coral fragments, a diver at its side. Turquoise, coral '
       'pink and white.')

B(key='HZ_OYSTER_SPAT_HATCHERY', kind='REG', name='Oyster Spat Hatchery', tech=REEF, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[COASTAL],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(2))],
  props=[('WATER_POLLUTION', -15)], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+2 health, +2 gold, water pollution -15; coastal',
  pedia="Oysters build reefs of their own shell, and the larvae of each new generation settle on the old. Where reefs "
        "have been dredged away there is nothing for them to settle on, and the parents are too few to fill the water "
        "with larvae. An oyster hatchery breeds them by the million. Adult oysters are brought to spawn in tanks, "
        "the swimming larvae are raised until they are ready to settle, and then they are let into "
        "tanks of clean old shell, where each one cements itself down as a tiny oyster called spat. The spat on shell "
        "is carried out by boat and sprayed over remnant reefs or over new reef bases of rock and shell. In Maryland the Horn Point hatchery of the University "
        "of Maryland grew the spat for the great restorations of the Chesapeake Bay. Oyster reefs filter the water "
        "and shelter crabs and fish.",
  strategy="Breeding young oysters for the reefs adds health and some gold and cleans the water of a coastal city.",
  icon='A cupped hand holding an old oyster shell dotted with tiny new oysters, water behind. Shell grey, cream and '
       'bay green.')

B(key='HZ_SEAGRASS_SEED_STATION', kind='REG', name='Seagrass Seed Station', tech=REEF, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[COASTAL],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 3))],
  props=[('WATER_POLLUTION', -10)], flav=[('SCIENCE', 3), ('GROWTH', 3)],
  summary='+1 health, +3 research, water pollution -10; coastal',
  pedia="Eelgrass, Zostera marina, is a flowering plant of the sea. Its meadows shelter fish and small animals, "
        "calm the waves, hold the sediment and keep the water clear. A single meadow can produce several thousand "
        "seeds on each square metre, but when a meadow is lost entirely no seed is left to bring it back. A seagrass "
        "seed station closes the gap. In the flowering season divers and volunteers gather the shoots that carry "
        "seed, and the seed is collected, kept and sown by hand or from boats over bare bottom, where it may become "
        "a new meadow. On the seaside lagoons of Virginia, empty for more than half a century, seeding from 1999 "
        "started a recovery that also brought back fish, invertebrates and clear water and buried carbon and "
        "nitrogen in the sediment.",
  strategy="Gathering and sowing seagrass seed adds research and health and cleans the water of a coastal city.",
  icon='A glass jar of small dark seeds held over a meadow of long green blades swaying underwater. Sea green, amber '
       'and sand.')

B(key='HZ_MANGROVE_PLANTING_CAMP', kind='REG', name='Mangrove Planting Camp', tech=REEF, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[COASTAL],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(1))],
  props=[('HZ_PREPAREDNESS', 6)], flav=[('GROWTH', 4), ('GOLD', 1)],
  summary='+1 health, +1 gold, preparedness 6; coastal',
  pedia="Mangroves are trees that stand in salt water between the tides, from about thirty degrees north to "
        "thirty-seven south, in some 120 countries. Their tangled roots shelter young fish, hold mud and sand, and "
        "break the force of waves, guarding the shore against erosion, rising seas and storm surges; they also take "
        "up and store carbon. At least a third of the world's mangroves have been lost, much of "
        "them cleared for shrimp farms, rice paddies, industry, housing and tourism, and the loss goes on at one or two parts in a "
        "hundred each year. A mangrove planting camp gathers and spreads seed and plants seedlings where the old "
        "ground and tides suit them, growing in water where the tide rises one to four metres. Restoration lasts best when the people of the "
        "coast take part and share in what the forest gives.",
  strategy="Replanting the mangroves makes a coastal city better prepared for storms and floods and adds a little "
           "health and gold.",
  icon='Young mangrove saplings standing on arched roots in shallow water, a rising sun behind. Leaf green, mud brown '
       'and gold.')

B(key='HZ_ARTIFICIAL_REEF_YARD', kind='REG', name='Artificial Reef Yard', tech=REEF, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[COASTAL],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(3))],
  props=[('TOURISM', 3)], flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='+2 production, +3 gold, tourism 3; coastal',
  pedia="People have made reefs on purpose for centuries: in Japan rubble and rocks were sunk to grow kelp no later "
        "than the seventeenth century, and in the United States logs were sunk to draw fish in the 1830s. Later reefs "
        "used scuttled ships, old oil rigs, subway cars and concrete modules cast in hollow domes pierced with holes. "
        "Not every attempt was wise: in the early 1970s bundles of waste tyres were dropped off Florida, and storms "
        "broke them loose to scour the living reefs nearby. An artificial reef yard casts clean modules of concrete "
        "and stone, designed for the place where they will lie, loads them on barges and sets them on the sea floor. "
        "Corals, sponges and oysters soon settle on them, fish gather, and anglers and divers follow.",
  strategy="Casting reef modules and sinking them off the coast adds production, gold and visitors to a coastal city.",
  icon='A crane lowering a grey dome-shaped concrete block with round holes into blue water. Concrete grey, sea blue '
       'and yellow.')

B(key='HZ_VIRGINIA_EELGRASS_MEADOWS', kind='WW', name='Virginia Eelgrass Meadows', tech=REEF, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[COASTAL, ('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([SEED]))],
  eff=[('CommerceChanges', commerce(0, 10)), ('iHealth', 4), ('TerrainYieldChanges', terrain(COAST, 0, 0, 1)),
       ('GlobalBuildingExtraCommerces', gbec([(SEED, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('WATER_POLLUTION', -30), ('TOURISM', 5)],
  flav=[('SCIENCE', 5), ('GROWTH', 4)],
  summary='+10 research, +4 health, +1 commerce on coast plots, every Seagrass Seed Station +2 research, Great '
          'Scientist points, water pollution -30, tourism 5; coastal, pop 8, Seagrass Seed Station',
  pedia="Eelgrass once carpeted the shallow lagoons behind the barrier islands of Virginia's Eastern Shore. In the "
        "1930s a wasting disease and a hurricane destroyed it, and with no seed-bearing plants left nearby the "
        "lagoons stayed almost bare for more than half a century, though the water was good enough for it to grow. In "
        "1999 marine scientists of the Virginia Institute of Marine Science began sowing seed and planting shoots. "
        "Over two decades scientists and volunteers broadcast more than 70 million seeds into four barren lagoons, "
        "and the meadows spread on their own to almost 9,000 acres, some 3,600 hectares, the largest eelgrass "
        "habitat between North Carolina and Long Island Sound. Fish and shellfish came back, the water cleared, and the "
        "meadows began to bury carbon and nitrogen in the sea floor - benefits nobody had planned for when the work "
        "began.",
  strategy="The restored meadows bring research, health, Great Scientists and richer coastal waters, and every "
           "Seagrass Seed Station you own earns more research. It needs a Seagrass Seed Station in a coastal city.",
  icon='Long green blades of eelgrass waving in clear shallow water with a small scallop between them. Sea green, sand '
       'and sky blue.',
  splash='A wide shallow lagoon behind a low barrier island on a bright day: through crystal water a vast green '
         'meadow of eelgrass sways, scallops and small fish between the blades, a small boat with seed-sowers in the '
         'distance. Green, turquoise and sand.')

# ------------------------------------------------------------------ Marine Architecture (live, Information era)
B(key='HZ_HARRIS_CREEK_OYSTER_SANCTUARY', kind='WW', name='Harris Creek Oyster Sanctuary', tech=MARINE_ARCH,
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2), gates=[COASTAL, ('iPrereqPopulation', 8),
                                                    ('PrereqInCityBuildings', blist([SPAT]))],
  eff=[('CommerceChanges', commerce(10, 0, 5)), ('iHealth', 3), ('iHappiness', 2),
       ('GlobalBuildingExtraCommerces', gbec([(SPAT, (2,))]))],
  props=[('WATER_POLLUTION', -40), ('TOURISM', 5)], flav=[('GROWTH', 5), ('GOLD', 3)],
  summary='+10 gold, +5 culture, +3 health, +2 happiness, every Oyster Spat Hatchery +2 gold, water pollution -40, '
          'tourism 5; coastal, pop 8, Oyster Spat Hatchery',
  pedia="Harris Creek is a tributary of the Choptank River in Talbot County, Maryland, on the eastern shore of the "
        "Chesapeake Bay. Large-scale restoration began there in 2011, the first of ten tributaries of the bay to be restored. "
        "Engineers laid new reef bases of rock and old shell - 42,536 tons of fossil shell in 2013 alone - and boats "
        "planted spat on shell grown at the University of Maryland's Horn Point hatchery. By 2015 the first phase "
        "was complete: 348 acres of reef in 90 separate reefs, planted with more than two billion young oysters, "
        "one of the largest oyster restoration projects in the world. Surveys later judged the creek fully restored by the "
        "programme's own measures, the oysters living, growing and filtering the water.",
  strategy="The great oyster sanctuary brings gold, culture, health and happiness and cleans the water, and every "
           "Oyster Spat Hatchery you own earns more gold. It needs an Oyster Spat Hatchery in a coastal city.",
  icon='A big clump of living oysters on a rocky reef base, a little crab beside it. Oyster grey, bay green and '
       'cream.',
  splash='A calm tidal creek of the Chesapeake Bay at morning, low wooded shores: a work boat washes spat-covered '
         'shells over its side onto the water, and below the surface great mounds of living oyster reef teem with '
         'small fish and crabs. Bay green, oyster grey and dawn gold.')

# ------------------------------------------------------------------ Ocean Alkalinity Enhancement (Transhuman, column 166)
B(key='HZ_ALKALINITY_WORKS', kind='REG', name='Alkalinity Works', tech=OAE, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[COASTAL],
  eff=[('iHealth', 2), ('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(4))],
  props=[('AIR_POLLUTION', -30)], flav=[('GROWTH', 3), ('PRODUCTION', 3)],
  summary='+2 health, +4 production, +4 gold, air pollution -30; coastal',
  pedia="An alkalinity works is the shore end of ocean alkalinity enhancement. Quarried limestone is burned to "
        "quicklime, or olivine and brucite rock are crushed and milled to a fine powder, and the product is stored in "
        "silos by the harbour for the dosing ships, or fed straight into the outflows where the city's water meets "
        "the sea. Dissolved in sea water, the minerals raise its alkalinity, the capacity to resist acidification, "
        "so that the sea can hold more carbon from the air as bicarbonate. In 1995 an article in the journal Energy "
        "first examined the idea at the scale of the world, and the sixth assessment of the IPCC put its cost at "
        "about 20 to 50 US dollars for each tonne of carbon dioxide. A full-scale works remains a proposal.",
  strategy="Grinding and dosing alkaline minerals into the sea draws pollution from the air and adds health, "
           "production and gold to a coastal city.",
  icon='A tall silo and a conveyor pouring white powder into a ship at a quay. Chalk white, steel grey and sea blue.')

B(key='HZ_OCEAN_CHEMISTRY_FLEET_BASE', kind='REG', name='Ocean Chemistry Fleet Base', tech=OAE,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), gates=[COASTAL],
  eff=[('CommerceChanges', commerce(4, 8))],
  props=[('WATER_POLLUTION', -30)], flav=[('SCIENCE', 4), ('GROWTH', 2)],
  summary='+4 gold, +8 research, water pollution -30; coastal',
  pedia="Changing the chemistry of the sea is only safe if it is measured. The ocean chemistry fleet base is home "
        "to the dosing ships that spread alkaline minerals at sea and to the survey vessels, floating buoys and "
        "underwater gliders that follow them, sampling the pH, alkalinity and dissolved carbon of the water and "
        "watching the plankton, shellfish and corals living in it. Since the industrial age the sea has absorbed much "
        "of the carbon dioxide people have released, and its pH has fallen; the fleet's records show how much of the "
        "added alkalinity truly holds carbon and whether any harm follows. Its laboratories and data rooms make the "
        "base a centre of marine chemistry in its own right. A fleet of this kind remains a proposal.",
  strategy="Dosing ships and their monitoring fleet add research and gold and clean the water of a coastal city.",
  icon='A white research ship with a yellow buoy and an underwater glider on its deck. White, safety yellow and navy.')

# ------------------------------------------------------------------ Assisted Evolution (Transhuman, column 173)
B(key='HZ_CORAL_BREEDING_STATION', kind='REG', name='Coral Breeding Station', tech=AEV, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[COASTAL, ('PrereqOrBuildings', blist([NURSERY, YARD]))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 8)), ('TerrainYieldChanges', terrain(COAST, 0, 0, 2))],
  props=[('TOURISM', 5)], flav=[('SCIENCE', 4), ('GROWTH', 3)],
  summary='+2 commerce on coast plots, +8 research, +2 health, tourism 5; coastal, needs a Coral Nursery or '
          'Artificial Reef Yard; replaces the Coral Nursery',
  pedia="A coral breeding station raises reefs for a warmer sea. In tanks on land the keepers mimic the signals of "
        "the ocean - most corals spawn at the same time of evening, following the cycles of the "
        "moon - so that they spawn on cue. Eggs and sperm from colonies of different reefs are crossed, and the larvae "
        "settle on small tiles before they are planted out, so that restoration starts from varied offspring instead "
        "of clones. The station tests its corals for tolerance of heat, and breeds from the survivors and from corals "
        "of naturally hot waters that live at around 36 degrees, some ten degrees warmer than most reefs can bear. "
        "This is the human-assisted evolution proposed for corals in 2015, carried from laboratory trials to the "
        "scale of whole coastlines.",
  strategy="Breeding hardier corals adds research and health and makes a coastal city's waters richer. It replaces "
           "the Coral Nursery.",
  icon='A row of glowing aquarium tanks with small coral colonies on tiles, a moon symbol above. Deep blue, coral '
       'orange and violet light.')

B(key='HZ_CORAL_CRYOBANK', kind='REG', name='Coral Cryobank', tech=AEV, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_CRYOBANK']))],
  eff=[('CommerceChanges', commerce(0, 12)), ('SpecialistCounts', ('raw', [('SpecialistCount', [
      ('SpecialistType', 'SPECIALIST_SCIENTIST'), ('iSpecialistCount', 1)])]))],
  props=[], flav=[('SCIENCE', 5)],
  summary='+12 research, 1 Scientist; needs a Cryobank',
  pedia="In late November 2011, during the yearly spawning on the Great Barrier Reef, scientists of the Smithsonian "
        "Conservation Biology Institute, the Hawaii Institute of Marine Biology, the Taronga Conservation Society, "
        "the Australian Institute of Marine Science and Monash University spent two weeks collecting sperm and "
        "embryonic cells from two species of coral. Frozen in liquid nitrogen, they founded the first frozen "
        "repository for the Great Barrier Reef, kept at Taronga Western Plains Zoo in Dubbo, far inland. Larvae made "
        "with thawed sperm settled and grew into polyps, and in theory frozen material could be thawed a thousand "
        "years later. A coral cryobank keeps such reserves for every reef of a country, insurance against bleaching "
        "that could some day restore a species or diversify a population.",
  strategy="A frozen bank of coral sperm and cells adds research and a Scientist to a city with a Cryobank.",
  icon='A steaming steel dewar of liquid nitrogen with a rack of vials, a small coral branch drawn on its side. '
       'Steel, icy blue and coral pink.')

B(key='HZ_CAPSTONE_REEF', kind='NW', name='Marine Restoration Institute', tech=AEV, adv='ADVISOR_SCIENCE',
  capstone='REEF', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(SPAT, 2), (SEED, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 25)), ('CommerceModifiers', commerce(0, 15)), ('iHealth', 4),
       ('GlobalBuildingExtraCommerces', gbec([(BREED, (0, 5)), (CRYO, (0, 5)), (SPAT, (3,)), (SEED, (0, 3)),
                                              (MANGROVE, (0, 0, 3)), (ALK, (3,)), (FLEET, (0, 3))]))],
  gp=('UNIT_SCIENTIST', 2), props=[], flav=[('SCIENCE', 5), ('GROWTH', 4)],
  summary='capstone: every Coral Breeding Station and Coral Cryobank +5 research, Seagrass Seed Station and Ocean '
          'Chemistry Fleet Base +3 research, Oyster Spat Hatchery and Alkalinity Works +3 gold, Mangrove Planting '
          'Camp +3 culture; +25 research, +15 percent research, +4 health, Great Scientist points; needs 2 Oyster Spat Hatcheries and 2 '
          'Seagrass Seed Stations (not scaled by map size)',
  pedia="A marine restoration institute is the national centre of the work of rebuilding the sea's living "
        "structures: it trains the divers and hatchery keepers, breeds and banks corals, keeps the records of every "
        "planted reef and meadow and sets the measures by which success is judged. Its model is the Australian "
        "Institute of Marine Science, founded in 1972 at Cape Ferguson, about fifty kilometres from Townsville on the "
        "coast of the Great Barrier Reef, whose laboratories and sea tanks helped found the first frozen coral "
        "repository in 2011. An institute of this kind joins coral gardens, oyster hatcheries, seed stations and "
        "mangrove camps into a single programme for a whole coastline, so that each restoration learns from all the "
        "others and the gains of one shore are carried to the next.",
  strategy="The national centre of marine restoration strengthens every Coral Breeding Station, Coral Cryobank, Oyster "
           "Spat Hatchery, Seagrass Seed Station, Mangrove Planting Camp, Alkalinity Works and Ocean Chemistry Fleet "
           "Base you own. It needs two Oyster Spat Hatcheries and two Seagrass Seed Stations in your empire.",
  icon='A round seal with a coral branch, an oyster shell and a blade of seagrass circling a wave. Coral, sea green '
       'and navy.',
  splash='A long white research campus on a tropical shore at dusk: rows of glowing sea tanks with coral inside, a '
         'jetty with research boats, divers carrying frames of young coral down to clear water over a reef. White, '
         'turquoise and coral pink.')

# ------------------------------------------------------------------ Lunar Biorepository (Stellar, column 181), Moon
B(key='HZ_LUNAR_CELL_VAULT', kind='REG', name='Lunar Cell Vault', tech=LUN, adv='ADVISOR_SCIENCE', cats=LUNAR,
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_LUNAR_BASE']))],
  eff=[('CommerceChanges', commerce(0, 12, 8))],
  props=[], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='+12 research, +8 culture; Moon city with a Lunar Base',
  pedia="A lunar cell vault is the biorepository proposed in 2024 by scientists of the Smithsonian and their "
        "partners, built. Cryopreserved cells of threatened species are packed against radiation and set in a "
        "permanently shadowed crater near a lunar pole, where the cold alone keeps them near minus 196 degrees "
        "Celsius; in Hermite crater the Lunar Reconnaissance Orbiter measured 26 kelvin. No power, pumps or liquid "
        "nitrogen are needed, and no keeper need stay. The first samples were to be fin cells of the starry goby, a "
        "small reef fish. It remains a proposal.",
  strategy="A cold vault of living cells in a shadowed crater adds research and culture to a city on the Moon.",
  icon='A low silver vault door set into a crater wall in deep black shadow, frost on its edges. Silver, charcoal and '
       'icy blue.')

HINTS = []      # round 14 writes no hints (AUTHOR_BRIEF_R14 "Write")


# ====================================================================================== WRITE
def main():
    import emit_nr as X
    want = set(t for t, r in PLAN.items() if r.get('thread') == BATCH)
    if want != set(TECHS):
        sys.exit('techs not matching the plan: %s' % sorted(want ^ set(TECHS)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-40s %-36s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_nr', sys.modules[__name__])
    main()
