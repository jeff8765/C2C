# -*- coding: utf-8 -*-
# Generator for Horizons batch TO (round 7 "Tapestry", thread "the Orbit": living off the Earth).
# ONE table (TECHS, BLD, REHOME, GP, HINTS) holds every name, number and text; everything else is written from it.
#   python gen_to.py      -> techs_TO.tsv, Modules\Horizons\Horizons_TO_CIV4BuildingInfos.xml,
#                            XML\GameText\Modules\Horizons\Horizons_TO_CIV4GameText.xml, art_TO.tsv,
#                            rehome_TO.tsv, gp_names_TO.tsv, hints_TO.json
# Costs: the mod's cost table (survey\house_cost_rule.txt) at the technology's cost_col of TECH_PLAN_R7.tsv
# (ordinary x1, National Wonder x2, World Wonder x6); space buildings iHurryCostModifier 10000.
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

CIS = ['MAPCATEGORY_CISLUNAR']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
ORB = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
LUNAR = ['MAPCATEGORY_LUNAR']
MARS = ['MAPCATEGORY_MARTIAN']
EARTH = ['MAPCATEGORY_EARTH']

# cost table base at the plan's cost_col of each technology of the thread
COST_COL = {'TECH_HZ_IN_SITU_RESOURCES': 101, 'TECH_HZ_HELIUM3_MINING': 104, 'TECH_HZ_SPIN_GRAVITY': 105,
            'TECH_HZ_SPACE_TETHERS': 106, 'TECH_HZ_COMET_HARVESTING': 117}
BASE = {101: 3385, 104: 3805, 105: 3975, 106: 4145, 117: 6405}
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def cost(tech, cls):
    return BASE[COST_COL[tech]] * MULT[cls]


# ====================================================================================== technologies
# type, name (plan), advisor, flavors, effect, quote, quote_source, pedia, strategy, icon brief
TECHS = [
    dict(type='TECH_HZ_IN_SITU_RESOURCES', name='In-Situ Resources', adv='ADVISOR_ECONOMY',
         flav='FLAVOR_PRODUCTION:6;FLAVOR_GROWTH:4', eff='',
         quote='"If God wanted man to become a spacefaring species, he would have given man a moon." - Krafft Ehricke',
         qsrc='Krafft A. Ehricke (1917-1984), as printed in Lunar Bases and Space Activities of the 21st Century '
              '(Lunar and Planetary Institute, 1985); Wikipedia dates the remark to 1984',
         pedia="Every kilogram lifted from the Earth costs dearly in energy, so the first rule of living in space is to "
               "use what is already there. Lunar soil is about 45 percent oxygen by weight, locked in its minerals, and "
               "more than twenty ways of freeing it have been proposed; the simplest heats iron-bearing soil above 900 "
               "degrees Celsius in hydrogen to make water. In the 1990s the Clementine probe found signs of hydrogen near "
               "the lunar poles, and in 2009 the LCROSS impactor struck the shadowed crater Cabeus and threw up water. On "
               "Mars the method is chemistry from 1897: the Sabatier reaction turns the carbon dioxide of the air and a "
               "little hydrogen into methane and water. In April 2021 the MOXIE experiment aboard the rover Perseverance "
               "split Martian carbon dioxide and made 5.37 grams of oxygen, the first ever produced on another world; by "
               "its last run in August 2023 it had made 122 grams. The closed loops of Advanced Environmental Systems "
               "keep a crew alive; In-Situ Resources lets a colony grow, and leads on to Lunar Manufacturing.",
         strat="Opens the first buildings that live off the land: propellant plants on Mars and kilns that bake water out "
               "of near-Earth asteroids, and the lunar city of Selenopolis.",
         icon='A miner\'s pick crossed with a gas flask over a grey lunar boulder, a single blue drop of water falling '
              'from the rock. Grey, white and bright blue.'),
    dict(type='TECH_HZ_HELIUM3_MINING', name='Helium-3 Mining', adv='ADVISOR_ECONOMY',
         flav='FLAVOR_GOLD:5;FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:3', eff='',
         quote='"The surface is fine and powdery. I can kick it up loosely with my toe." - Neil Armstrong',
         qsrc='Neil Armstrong on the lunar surface, Apollo 11, 20 July 1969, mission time 109:24:48 (Apollo Lunar Surface '
              'Journal transcript; the word "Yes," that opens the sentence is left out)',
         pedia="Helium-3 is the light, rare isotope of helium: two protons and a single neutron. The Earth keeps almost "
               "none of it, and nearly all the helium-3 used today comes from the slow decay of tritium stored in "
               "nuclear weapons. It is the working fluid of dilution refrigerators, which cool quantum computers to a few "
               "thousandths of a degree above absolute zero, and the converter gas of neutron detectors; when demand "
               "outran supply in 2008, the price at auction rose from about 100 to as much as 2,000 dollars a liter. The "
               "Moon holds far more. For billions of years the solar wind has driven helium-3 into its bare soil, where "
               "it lies at a few parts per billion, so that more than 150 tonnes of regolith must be dug and heated for "
               "every gram. Proposals to mine it as fusion fuel date from 1986: deuterium and helium-3 fuse mostly into "
               "charged particles rather than neutrons, though they need a far hotter plasma. The giant planets hold "
               "still more; the Galileo probe found about one atom of helium-3 for every 6,000 of helium-4 at Jupiter."
               "The craft follows Planetary Extraction and opens Lunar Trade.",
         strat="Brings the cold science of helium-3 to orbital cities and the great helium works on the lunar seas; "
               "fusion fuel and research follow wherever the gas is traded.",
         icon='A small glass vial glowing pale gold, held above a crescent Moon of grey dust; three tiny dots circle '
              'in the vial (two protons, one neutron). Gold, grey and black.'),
    dict(type='TECH_HZ_SPIN_GRAVITY', name='Spin Gravity', adv='ADVISOR_GROWTH',
         flav='FLAVOR_GROWTH:6;FLAVOR_SCIENCE:3', eff='',
         quote='"Is the surface of a planet really the right place for an expanding technological civilization?" - Gerard K. O\'Neill',
         qsrc="Gerard K. O'Neill (1927-1992), interview with Stewart Brand, July 1975, printed in Space Colonies (CoEvolution Book, 1977); text as on settlement.nss.org/CoEvolutionBook/Interview.HTML",
         pedia="Weightlessness slowly takes a body apart: blood shifts, muscle wastes and bone thins. A turning habitat "
               "answers with a floor that presses outward, the way a bucket of water swung on a rope keeps its water. "
               "Herman Potocnik, writing as Hermann Noordung, drew a rotating wheel station in 1929; Wernher von Braun and "
               "Willy Ley made the idea famous in Collier's in 1952 as a wheel 76 meters across, turning three times a "
               "minute for a third of Earth's weight. In 1966 the crew of Gemini 11 tied their capsule to an Agena "
               "rocket and spun the pair, producing about 0.00015 g, too little to feel. In 1977 the Soviet satellite Kosmos 936 flew rats in centrifuges, and they came home "
               "with denser bones than their weightless companions. The limit is the Coriolis effect, which makes a "
               "turning head dizzy: about two turns a minute is generally thought harmless, so a full Earth weight needs "
               "a wheel hundreds of meters across, like the 1.8 km Stanford torus of the 1975 NASA summer study, turning "
               "once a minute for 10,000 people. Spin Gravity follows Planetary Manufacturing and makes Deep Space "
               "Colonies possible.",
         strat="Opens the docking hubs and nurseries of turning habitats and the "
               "Lunar and Planetary Institute, the thread's capstone.",
         icon='A white wheel-shaped space station seen at an angle, four spokes to a hub, with a curved arrow around '
              'its rim showing the spin. White, steel blue on black.'),
    dict(type='TECH_HZ_SPACE_TETHERS', name='Space Tethers', adv='ADVISOR_ECONOMY',
         flav='FLAVOR_PRODUCTION:5;FLAVOR_GOLD:4', eff='',
         quote='"We don\'t need magic materials like Buckminster-Fuller-carbon-nanotubes to make the space tether facility '
               'for a HASTOL system. Existing materials will do." - Bogar, Bangham, Forward and Lewis',
         qsrc='T. J. Bogar, M. E. Bangham, R. L. Forward, M. J. Lewis, Hypersonic Airplane Space Tether Orbital Launch '
              'System, NIAC Phase I Final Report, 7 January 2000, section on tether materials (inner quotation marks '
              'around the nanotube phrase dropped)',
         pedia="A tether is the simplest machine in orbit: a long cable that lets two bodies trade momentum. Konstantin "
               "Tsiolkovsky imagined a tower reaching into space in 1895. Yuri Artsutanov turned it upside down in 1960, "
               "a cable hung from a satellite above the Equator, and John Isaacs and colleagues described the same "
               "sky-hook in Science in 1966. In 1975 Jerome Pearson worked out an orbital tower driven by the Earth's own "
               "rotation, and in 1977 a shorter idea appeared: a cable that spins as it orbits, its lower tip dipping to "
               "a near standstill above the air to pluck up a payload and fling it from the top of the turn. A Boeing "
               "study for NASA in 2000 matched such a tether with a hypersonic airplane. Gemini 11 flew tied to an Agena rocket in 1966; in 1996 the Italian tethered satellite of the Shuttle "
               "flight STS-75 reached 19.7 km before a discharge cut its cable; in 2007 the student satellite "
               "YES2 unreeled 31.7 km. A tether that throws loses momentum and can win it back by driving a current "
               "against the Earth's magnetic field. Superstrong Alloys and the Mass Driver lead here; the tethers open "
               "Orbital Flight.",
         strat="Moves cargo without rockets: cislunar momentum banks and orbital ropewalks add production and trade, "
               "and every skyhook and tether of the age belongs here.",
         icon='A long thin cable drawn diagonally across a dark blue sky, a small capsule at its lower tip and the '
              'curve of the Earth below. Silver cable, blue and white.'),
    dict(type='TECH_HZ_COMET_HARVESTING', name='Comet Harvesting', adv='ADVISOR_GROWTH',
         flav='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:4', eff='',
         quote='"In fact, it is likely that the space around the solar system is populated by huge numbers of comets, '
               'small worlds a few miles in diameter, rich in water and the other chemicals essential to life." - Freeman Dyson',
         qsrc='Freeman Dyson (1923-2020), "The World, the Flesh, and the Devil", J. D. Bernal Lecture 1972, reprinted in '
              'The Scientist as Rebel (2006), ch. 24 (as sourced on Wikiquote)',
         pedia="A comet nucleus is a few kilometers of rock, dust and ice: frozen water, carbon dioxide, carbon monoxide, "
               "methane and ammonia, the very compounds that are scarce on the dry Moon and the stony asteroids. Fred "
               "Whipple called it an icy conglomerate in 1950, and the picture was largely confirmed when the Giotto "
               "probe photographed the nucleus of Halley's Comet in 1986. Later craft went closer: Deep Impact struck "
               "Comet Tempel 1 in 2005, NASA's Stardust brought home comet dust in which the amino acid glycine was "
               "confirmed in 2009, and in 2014 the Rosetta mission set its lander Philae down on Comet 67P, the first "
               "landing on a comet. Short-period comets come from the Kuiper belt beyond Neptune, long-period ones from "
               "the Oort cloud, which may hold a trillion of them. Harvesting means meeting a nucleus far from the Sun, "
               "while its ices are still hard, and bringing water, nitrogen and carbon home to the habitats. The craft "
               "follows Frictionless Flight and Kuiper Belt Exploration and leads to Asteroid Extraction: volatiles "
               "first, then metal.",
         strat="Feeds the great orbital cities: nitrogen stills turn comet ice into air and fertilizer, and the Whipple "
               "Ice Harbor sends water to every habitat.",
         icon='A comet nucleus like a dark potato with a short bright tail, a small harpoon line hooked into it. '
              'Charcoal, ice white and pale cyan.'),
]

# ====================================================================================== buildings
# key (Type without BUILDING_), cls REG/NW/WW, name, cats, tech, adv, sound, flav, effect keys, pedia, strategy,
# art (icon brief, splash brief or None)
BLD = [
    # ---------------------------------------------------------------- In-Situ Resources (x101)
    dict(key='HZ_SABATIER_PROPELLANT_PLANT', cls='REG', name='Sabatier Propellant Plant', cats=MARS,
         tech='TECH_HZ_IN_SITU_RESOURCES', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 6), ('FLAVOR_GOLD', 3)],
         ints=[('iHealth', 1)], yields=(0, 10, 0), commerce=(15, 0, 0, 0), freebonus=[('BONUS_ROCKET_FUEL', 1)],
         pedia="In 1897 the French chemists Paul Sabatier and Jean-Baptiste Senderens found that carbon dioxide and "
               "hydrogen passed over hot nickel turn into methane and water; Sabatier shared the Nobel Prize in Chemistry "
               "in 1912. The same reaction now recovers water from the breath of astronauts aboard the International "
               "Space Station. On Mars it does more. The thin air is almost all carbon dioxide, so a plant needs only "
               "hydrogen, brought in tanks or split from local ice, to make methane fuel, and splitting the water it "
               "yields gives oxygen to burn the fuel with and to breathe. A ship that lands on Mars can fill its own "
               "tanks for the flight home.",
         strat="A Martian city makes its own rocket fuel and a little oxygen: more production and gold, slightly "
               "better health, and Rocket Fuel for the empire.",
         icon='A squat steel reactor drum on red Martian sand with two pipes, one labelled by colour blue (oxygen) and '
              'one orange (methane), venting a thin plume. Rust red, steel grey, blue and orange.', splash=None),
    dict(key='HZ_ASTEROID_BAKEOUT_KILNS', cls='REG', name='Asteroid Bakeout Kilns', cats=ORB,
         tech='TECH_HZ_IN_SITU_RESOURCES', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_GROWTH', 5), ('FLAVOR_PRODUCTION', 4)], feature=['FEATURE_ASTEROIDS'],
         ints=[('iHealth', 1)], yields=(8, 8, 0), freebonus=[('BONUS_HZ_WATER_ICE', 1)],
         pedia="Some asteroids are dry rock and metal, but the dark, carbon-rich ones carry water locked in the clay "
               "minerals of their stone. The kilns take rubble brought in from nearby asteroids, crush it and bake it "
               "in sealed ovens heated by focused sunlight; the water driven off is frozen into blocks of clean ice for "
               "drinking, farming and fuel, and the baked residue is pressed into shielding. It is the lime kiln of the "
               "space age: a hot box, a supply of rock and patience.",
         strat="Needs asteroids within the city's reach. Bakes water out of rock: food, production and health for the "
               "habitat, and Water Ice for the empire.",
         icon='A black boulder sliced open inside a glowing orange oven door, beads of water ice condensing on a cold '
              'plate beside it. Black, orange and icy blue.', splash=None),
    dict(key='HZ_SELENOPOLIS', cls='WW', name='Selenopolis', cats=LUNAR,
         tech='TECH_HZ_IN_SITU_RESOURCES', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_PRODUCTION', 6)], incity=['BUILDING_SPACE_COLONY_LUNAR_BASE'], prereqpop=8,
         ints=[('iHappiness', 2)], yields=(15, 40, 0), commerce=(0, 0, 25, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         gbec=[('BUILDING_SPACE_COLONY_LUNAR_BASE', (5, 0, 0, 0))],
         pedia="Krafft Ehricke (1917-1984) worked on rocket propulsion at Peenemunde, came to the United States in 1947 "
               "and at Convair designed the Centaur, the first upper stage to burn liquid hydrogen and oxygen. His later "
               "years went into an argument he called the extraterrestrial imperative: the Earth is a closed system, and "
               "a growing civilization must draw on the energy and materials of the Solar System. The Moon, to him, was "
               "the Earth's seventh continent, and its industry the first step outward. The capital of that continent "
               "in his writings was Selenopolis, a city on the Moon powered by fusion energy. He died in 1984, long "
               "before anyone went back. The wonder is his city, built at last of the Moon's own rock.",
         strat="Needs a lunar city of some size while it is built. A great lunar city of food, production and culture "
               "that also makes every lunar colony of the empire pay a little gold.",
         icon='A cluster of low domes and a tall tower on the grey Moon, the blue Earth hanging above. Grey, white, '
              'blue.',
         splash='A wide lunar plain at dawn with a city of glass domes, terraces cut into a crater wall and a slender '
                'central tower, the crescent Earth high in a black sky; small figures in suits on a ramp in the '
                'foreground. Grey, gold sunlight, deep blue Earth.'),
    # ---------------------------------------------------------------- Helium-3 Mining (x104)
    dict(key='HZ_DILUTION_CRYOSTAT_HALL', cls='REG', name='Dilution Cryostat Hall', cats=ORB,
         tech='TECH_HZ_HELIUM3_MINING', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
         flav=[('FLAVOR_SCIENCE', 7)], commerce=(0, 15, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)],
         bcpc=[('BONUS_HELIUM_3', (0, 15, 0, 0))],
         pedia="Helium-3 does something no other substance can: dissolved into ordinary helium-4 at very low "
               "temperatures, it absorbs heat as it crosses from one liquid phase into the other. Heinz London proposed "
               "a refrigerator built on the effect in the early 1950s, and the first was made to work at Leiden "
               "University in 1964. Such machines cool continuously to a few thousandths of a kelvin with no moving parts "
               "in the cold region, and today they hold the chips of superconducting quantum computers. The hall gathers "
               "dozens of them in the shade of an orbital city, where helium-3 is no longer scarce.",
         strat="Research and a scientist's post for an orbital city; the research grows further while the city has "
               "Helium-3.",
         icon='A tall gold chandelier-like cryostat of stacked plates and thin pipes, a snowflake at its base. Gold, '
              'copper and white on dark grey.', splash=None),
    dict(key='HZ_TRANQUILLITY_HELIUM_WORKS', cls='WW', name='Tranquillity Helium Works', cats=LUNAR,
         tech='TECH_HZ_HELIUM3_MINING', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_SCIENCE', 4)], incity=['BUILDING_SPACE_COLONY_LUNAR_BASE'],
         terrain=['TERRAIN_LUNAR_MARE'], ints=[('iTradeRoutes', 1)], commerce=(50, 0, 15, 0),
         freebonus=[('BONUS_HELIUM_3', 2)],
         pedia="Apollo 11 landed on the Sea of Tranquility in July 1969, and among the rocks its crew brought home was a "
               "titanium-rich mineral new to science, named armalcolite after Armstrong, Aldrin and Collins. The Helium "
               "Works is the industry those first samples promised: crawlers that strip the old soil of the mare a few "
               "meters deep, sieve out the finest grains and roast them to drive off the gases the solar wind planted "
               "there, sending the helium-3 to a cold separation plant and the hydrogen, nitrogen and carbon to the lunar "
               "cities. The landing site itself is left untouched, a fenced island in the worked plain.",
         strat="Needs a lunar city beside a lunar sea. Supplies the empire with Helium-3 and earns gold and a trade route.",
         icon='A boxy tracked crawler on grey plain with a glowing gold canister on its back. Grey, gold and black.',
         splash='A flat grey lunar sea under black sky, lines of tracked crawlers leaving long dark stripes in the soil, '
                'a row of separation towers with frost on their pipes, and far off a small fenced patch with the '
                'old descent stage of a lander and a flag. Grey, white frost, gold light.'),
    # ---------------------------------------------------------------- Spin Gravity (x105)
    dict(key='HZ_DESPUN_DOCKING_HUB', cls='REG', name='Despun Docking Hub', cats=ORB,
         tech='TECH_HZ_SPIN_GRAVITY', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 6), ('FLAVOR_PRODUCTION', 3)], ints=[('iTradeRoutes', 1)],
         yields=(0, 5, 0), commerce=(20, 0, 0, 0),
         pedia="A spinning habitat has one place that hardly moves: its axis. The 1975 NASA summer study at Stanford put "
               "the docking port of its torus there, a non-rotating module fifteen meters wide on the hub, where ships "
               "could berth without chasing a turning wall. The hub of an orbital city does the same work on a larger "
               "scale: freighters moor to the still core, cargo rides down the spokes into weight, and the great bearing "
               "between the turning and the still parts is the most carefully watched machine in the habitat.",
         strat="The harbor of a turning habitat: gold, a trade route and a little production.",
         icon='A stationary cylinder at the centre of a spinning ring, a small ship docking at its end. Steel grey, '
              'white, amber lights.', splash=None),
    dict(key='HZ_SPIN_NURSERY', cls='REG', name='Spin Nursery', cats=ORB,
         tech='TECH_HZ_SPIN_GRAVITY', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 6)], ints=[('iHealth', 2), ('iHealthPercentPerPopulation', 3), ('iHappiness', 1)],
         pedia="Nobody yet knows whether a child can grow normally without weight. The rats of Kosmos 936, spun in "
               "centrifuges in orbit in 1977, kept stronger bones than those left weightless, and studies of animals "
               "raised in space are still few. A spin nursery takes no chances. It is a ring on the outer rim of a "
               "habitat, turned to give a full Earth weight, where mothers late in pregnancy and children in their "
               "first years live, play and go to school, with physicians who measure their bones as carefully as "
               "their height.",
         strat="Health that grows with the city and a little happiness: build it as an orbital city starts to grow.",
         icon='A cradle standing on the curved floor of a turning ring, a small arrow of spin around it. Soft yellow, '
              'white and pale blue.', splash=None),
    dict(key='HZ_LUNAR_AND_PLANETARY_INSTITUTE', cls='NW', name='Lunar and Planetary Institute', cats=EARTH,
         tech='TECH_HZ_SPIN_GRAVITY', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY', hurry=100,
         flav=[('FLAVOR_SCIENCE', 10)], noscale=True,
         amount=[('BUILDING_HZ_DILUTION_CRYOSTAT_HALL', 2), ('BUILDING_HZ_DESPUN_DOCKING_HUB', 2)],
         commerce=(0, 25, 10, 0), specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 2),
         gbec=[('BUILDING_HZ_DILUTION_CRYOSTAT_HALL', (0, 5, 0, 0)), ('BUILDING_HZ_ASTEROID_BAKEOUT_KILNS', (0, 3, 0, 0)),
               ('BUILDING_HZ_DESPUN_DOCKING_HUB', (4, 0, 0, 0))],
         props=[('PROPERTY_EDUCATION', 10)],
         pedia="In March 1968, with the first Moon landing more than a year away, President Lyndon B. Johnson announced a "
               "Lunar Science Institute at the Manned Spacecraft Center in Houston, so that scientists from outside NASA "
               "could work with the lunar samples, photographs and laboratories. The National Academy of Sciences ran it "
               "at first; the Universities Space Research Association took it over in December 1969, and it was "
               "dedicated in a mansion beside the space center in January 1970. Under director Thomas McGetchin it "
               "widened its field to the whole Solar System and became the Lunar and Planetary Institute. Each March it "
               "hosts the Lunar and Planetary Science Conference, which grew out of the Apollo sample studies and has met "
               "for more than fifty years, and with the University of Arizona Press it produced reference volumes such "
               "as Asteroids III and Comets II.",
         strat="The capstone of the Orbit: needs cryostat halls and docking hubs in your orbital cities, then gives "
               "research and scientists and makes every cryostat hall, bakeout kiln and docking hub of the empire pay more.",
         icon='A low modern institute building with a Moon globe on a plinth in front of it. Sandstone, white and grey.',
         splash='A reading room lined with sample cabinets and lunar maps, scientists bent over a glass case holding a '
                'grey Moon rock, a large photograph of the lunar surface on the far wall; Gulf Coast sunlight through '
                'tall windows. Warm wood, white and grey.'),
    # ---------------------------------------------------------------- Space Tethers (x106)
    dict(key='HZ_TETHER_MOMENTUM_BANK', cls='REG', name='Tether Momentum Bank', cats=CIS,
         tech='TECH_HZ_SPACE_TETHERS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 6), ('FLAVOR_GOLD', 4)], yields=(0, 15, 0), commerce=(15, 0, 0, 0),
         pedia="Every payload a spinning tether throws upward takes momentum with it, and the tether sinks a little lower "
               "each time. A momentum bank pays it back. Conducting strands along the cable carry a strong current, "
               "powered by sunlight, which pushes against the Earth's magnetic field and raises the orbit again without "
               "burning any propellant. The station is the counting house of the tethers: it schedules throws and "
               "catches so that cargo going up is balanced by cargo coming down, and the books stay even.",
         strat="Near-Earth space only. Production and gold from cargo moved without rockets.",
         icon='A balance scale whose beam is a long cable, a small capsule on one pan and a lightning bolt on the '
              'other. Silver, gold and electric blue.', splash=None),
    dict(key='HZ_TETHER_ROPEWALK', cls='REG', name='Tether Ropewalk', cats=ORB,
         tech='TECH_HZ_SPACE_TETHERS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 7)], yields=(0, 10, 0),
         bym=[('BONUS_NANOTUBES', (0, 10, 0)), ('BONUS_SUPERSTRONG_ALLOYS', (0, 10, 0))],
         pedia="For centuries rope was made in ropewalks, sheds hundreds of meters long where spinners walked backward "
               "twisting fiber into yarn. A tether is rope again, tens of kilometers of it, and it is woven rather than "
               "twisted: many thin strands linked into an open net, so that a speck of dust that cuts one strand cannot "
               "sever the line. The ropewalk of an orbital city spins and braids those strands in free fall from the "
               "strongest fibers its foundries can supply, and inspects every meter before it is spooled.",
         strat="Production for an orbital city, more of it with Nanotubes or Superstrong Alloys.",
         icon='A spool wound with a fine silver net-like cable, one loose end trailing into black space. Silver, '
              'steel grey and black.', splash=None),
    # ---------------------------------------------------------------- Comet Harvesting (x117)
    dict(key='HZ_COMETARY_NITROGEN_STILL', cls='REG', name='Cometary Nitrogen Still', cats=ORB,
         tech='TECH_HZ_COMET_HARVESTING', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_GROWTH', 7)], ints=[('iHealth', 2)], ypp=(40, 0, 0), freebonus=[('BONUS_FERTILIZERS', 1)],
         pedia="The Moon and the stony asteroids are rich in oxygen and metals but poor in nitrogen, which every breath "
               "of air and every crop needs. Comets carry it frozen as ammonia. The still receives blocks of comet ice, "
               "melts them under pressure and separates the ammonia from the water by distillation, as a refinery "
               "separates fuels; the nitrogen goes into the habitat's air, and much of the ammonia to its farms as "
               "fertilizer. A habitat with a still no longer counts every breath of nitrogen it loses through its "
               "airlocks.",
         strat="Food that grows with the city's population, some health, and Fertilizers for the empire: a mainstay "
               "of large orbital cities.",
         icon='A copper still with a coiled pipe dripping into a flask, a small comet with a tail behind it. Copper, '
              'ice white and green.', splash=None),
    dict(key='HZ_WHIPPLE_ICE_HARBOR', cls='WW', name='Whipple Ice Harbor', cats=DEEP,
         tech='TECH_HZ_COMET_HARVESTING', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_PRODUCTION', 4)], incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         terrain=['TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT'],
         ints=[('iGlobalHealth', 2)], yields=(60, 0, 0), commerce=(0, 0, 30, 0),
         freebonus=[('BONUS_HZ_WATER_ICE', 2), ('BONUS_ORGANIC_VOLATILES', 1)],
         pedia="Fred Whipple (1906-2004) of the Harvard College Observatory argued in 1950, in a paper on the motion of "
               "Comet Encke, that the heart of a comet is an icy conglomerate of frozen gases and dust, soon nicknamed "
               "a dirty snowball. The idea was doubted until the Giotto probe photographed the nucleus of Halley's "
               "Comet in 1986. Whipple had also invented, in 1946, the thin bumper shield that still protects "
               "spacecraft from dust. The harbor named for him is an engineer's answer to the comets he explained: a "
               "station far out in the cold where captured nuclei are parked in shadow and quarried slowly, their ice "
               "cut into blocks, melted, separated into water, ammonia and carbon compounds and shipped sunward to "
               "habitats that cannot grow without them.",
         strat="Needs a deep-space city in the outer system or beyond. Food for the harbor city, better health in "
               "every city, and Water Ice and Organic Volatiles for the empire.",
         icon='A dark comet nucleus held in a cradle of girders, a small ship towing an ice block away. Charcoal, '
              'white and pale blue.',
         splash='Deep black space with a faint Sun far away, a dark lumpy comet nucleus held in a lattice of girders and '
                'floodlights, cutting machines carving clean blue-white blocks of ice that tugs carry off in a line '
                'toward a distant habitat. Black, ice blue, warm floodlight yellow.'),
]

# ====================================================================================== re-homes (proposals)
# type, kind, old_tech, new_tech, why (incl. the verdict of tools\rehome_check.py, 2026-11-14)
REHOME = [
    ('BUILDING_LUNAR_WATER_EXTRACTION_FACILITY', 'building', 'TECH_LUNAR_COLONIZATION', 'TECH_HZ_IN_SITU_RESOURCES',
     'water from lunar soil is the plan note of In-Situ Resources itself; SAFE-SAME (column 101 to 101)'),
    ('BUILDING_FB4_LUNAR_OXYGEN_WORKS', 'building', 'TECH_NOVUS_CHEMISTRY', 'TECH_HZ_IN_SITU_RESOURCES',
     'oxygen reduced out of regolith is the textbook ISRU process; SAFE-EARLIER by 3'),
    ('BUILDING_HZ_POLAR_ICE_MINE', 'building', 'TECH_LUNAR_COLONIZATION', 'TECH_HZ_IN_SITU_RESOURCES',
     'mining the polar crater ice of the Moon is in-situ resource use; SAFE-SAME (101 to 101)'),
    ('BUILDING_FB4_REGOLITH_SINTER_WORKS', 'building', 'TECH_NANO_ARCHITECTURE', 'TECH_HZ_IN_SITU_RESOURCES',
     'building material sintered from local regolith; SAFE-LATER by 1, nothing stranded'),
    ('BUILDING_HZ_REGOLITH_KILNS', 'building', 'TECH_LUNAR_MANUFACTURING', 'TECH_HZ_IN_SITU_RESOURCES',
     'sintered regolith goods; needs the Sintering Works in the city, which moves with it; SAFE-EARLIER by 1'),
    ('BUILDING_MARTIAN_WATER_EXTRACTION', 'building', 'TECH_PLANETARY_EXTRACTION', 'TECH_HZ_IN_SITU_RESOURCES',
     'water won from Martian ground; SAFE-EARLIER by 2 (waits for the Martian colony core at 102)'),
    ('BUILDING_LUNAR_HE3_EXTRACTION_FACILITY', 'building', 'TECH_NANOMINING', 'TECH_HZ_HELIUM3_MINING',
     'helium-3 from lunar soil is exactly the technology; keeps its second tech Lunar Trade; SAFE-EARLIER by 11 (exists from 109)'),
    ('BUILDING_FB5_HELIUM_THREE_SCOOP', 'building', 'TECH_FUSION', 'TECH_HZ_HELIUM3_MINING',
     'helium-3 scooped from a giant planet; SAFE-LATER by 4, nothing stranded (He-3 bonus available from 85 anyway)'),
    ('BUILDING_FB7_JOVIAN_HELIUM_SEPARATION', 'building', 'TECH_ION_BEAMS', 'TECH_HZ_HELIUM3_MINING',
     'separating helium-3 from helium-4; SAFE-EARLIER by 3'),
    ('BUILDING_URANUS_HELIUM_3_MINE', 'building', 'TECH_NUCLEAR_PULSE_PROPULSION', 'TECH_HZ_HELIUM3_MINING',
     'helium-3 mined at Uranus; SAFE-EARLIER by 18 (waits for the Umbriel colony at 112)'),
    ('BUILDING_SKYHOOK', 'building', 'TECH_HYPERSONIC_FLIGHT', 'TECH_HZ_SPACE_TETHERS',
     'the skyhook is the rotating tether of the plan note; SAFE-LATER by 5.5, nothing stranded'),
    ('BUILDING_FB10_SKYHOOK_TERMINUS', 'building', 'TECH_SUPERSTRONG_ALLOYS', 'TECH_HZ_SPACE_TETHERS',
     'skyhook wonder; SAFE-SAME (106 to 106.5)'),
    ('BUILDING_MARTIAN_SKYHOOK', 'building', 'TECH_WEIGHTLESS_FLIGHT', 'TECH_HZ_SPACE_TETHERS',
     'skyhook at Mars; SAFE-EARLIER by 6.5 (waits for Martian Metropolis and Spaceport at 112)'),
    ('BUILDING_FB4_LUNAR_ANCHOR_TETHER', 'building', 'TECH_ANTI_GRAVITY_FIELDS', 'TECH_HZ_SPACE_TETHERS',
     'a tether anchored on the Moon (Pearson 1979) has nothing to do with anti-gravity; SAFE-EARLIER by 7.5'),
    ('BUILDING_KUIPER_BELT_TETHER', 'building', 'TECH_ASTEROID_EXTRACTION', 'TECH_HZ_SPACE_TETHERS',
     'a tether; SAFE-EARLIER by 12.5 (waits for the Kuiper Belt Outpost at 119, so nothing changes in play)'),
    ('BUILDING_FB5_MAGNETOSPHERE_TETHER', 'building', 'TECH_HYPERMAGNETICS', 'TECH_HZ_SPACE_TETHERS',
     'electrodynamic tethers in a magnetosphere; SAFE-EARLIER by 5.5'),
    ('BUILDING_LUNAR_CENTRIFUGAL_HABITAT', 'building', 'TECH_HYPERMAGNETICS', 'TECH_HZ_SPIN_GRAVITY',
     'a centrifuge habitat is spin gravity; SAFE-EARLIER by 7'),
    ('BUILDING_HZ_NOORDUNGS_WHEEL', 'building', 'TECH_MESH_NETWORKS', 'TECH_HZ_SPIN_GRAVITY',
     'the first engineered rotating wheel station (1929); Mesh Networks is no home for it; SAFE-LATER by 4, nothing stranded'),
    ('BUILDING_HZ_CORIOLIS_CLINIC', 'building', 'TECH_SPECULATIVE_PHYSIOLOGY', 'TECH_HZ_SPIN_GRAVITY',
     'medicine of life in turning habitats; SAFE-EARLIER by 11'),
    # BUILDING_FB5_COMETARY_VOLATILE_REFINERY -> Comet Harvesting was proposed and REJECTED by the coordinator
    # (2026-11-14): a net delay of five columns for a building outer cities rely on.
    ('BUILDING_OORT_CLOUD_COMET_DISASSEMBLY', 'building', 'TECH_PLANET_CRACKING', 'TECH_HZ_COMET_HARVESTING',
     'taking comets apart for their volatiles; SAFE-EARLIER by 13'),
    ('UNIT_CAPTURED_COMET', 'unit', 'TECH_ASTEROID_EXTRACTION', 'TECH_HZ_COMET_HARVESTING',
     'a comet nucleus brought in for its ice; SAFE-EARLIER by 2 (waits for the Kuiper Belt Outpost)'),
]

# ====================================================================================== great people, hints
GP = [
    ('UNIT_SCIENTIST', 'Fred Whipple', 'American astronomer (1906-2004): icy-conglomerate comet model 1950, Whipple shield 1946'),
    ('UNIT_SCIENTIST', 'Paul Sabatier', 'French chemist (1854-1941): CO2 + H2 to methane reaction 1897, Nobel Prize 1912'),
    ('UNIT_SCIENTIST', 'Heinz London', 'German-British physicist (1907-1970): proposed the helium-3 dilution refrigerator'),
    ('UNIT_SCIENTIST', 'Giuseppe Colombo', 'Italian scientist (1920-1984): invented tethers tying satellites together; Mercury resonance'),
    ('UNIT_SCIENTIST', 'Jean-Baptiste Senderens', 'French chemist (1856-1937): co-discoverer with Sabatier of the methanation reaction, 1897'),
    ('UNIT_SCIENTIST', 'John D. Isaacs', 'American oceanographer (1913-1980): co-author of the 1966 Science sky-hook paper'),
    ('UNIT_GREAT_ENGINEER', 'Yuri Artsutanov', 'Russian engineer (1929-2019): space elevator article, Komsomolskaya Pravda 1960'),
    ('UNIT_GREAT_ENGINEER', 'Jerome Pearson', 'American engineer (1938-2021): orbital tower 1975, anchored lunar satellites 1979'),
    ('UNIT_GREAT_ENGINEER', 'Willy Ley', 'German-American rocket pioneer and writer (1906-1969): von Braun wheel in Collier\'s 1952'),
]
HINTS = [
    "A Despun Docking Hub and a Dilution Cryostat Hall in two orbital cities each unlock the Lunar and Planetary "
    "Institute, which then makes every cryostat hall, bakeout kiln and docking hub of your empire pay more.",
    "Space Tethers moves the Skyhook, the tether wonders and the lunar anchor tether onto one technology: research it "
    "and your cislunar cities can move cargo without burning fuel.",
]


# ====================================================================================== writers
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def vec(tag, child, vals, ind=3):
    out = ['\t' * ind + '<%s>' % tag]
    for v in vals:
        out.append(tagline(ind + 1, child, v))
    out.append('\t' * ind + '</%s>' % tag)
    return out


def building_xml(b):
    t = 'BUILDING_' + b['key']
    cls = b['cls']
    ww, nw = cls == 'WW', cls == 'NW'
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    if ww:
        L.append(tagline(3, 'iMaxGlobalInstances', 1))
    if nw:
        L.append(tagline(3, 'iMaxPlayerInstances', 1))
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t)]
    if ww or nw:
        L.append(tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']))
    L.append(tagline(3, 'PrereqTech', b['tech']))
    if nw:
        L.append(tagline(3, 'bNeverCapture', 1))
    L.append(tagline(3, 'iCost', cost(b['tech'], cls)))
    cm = (3, 0, 1, 2) if ww else ((1, 0, 0, 1) if nw else (1, 1, 1, 1))
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), cm):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', b.get('hurry', 10000)))
    L.append(tagline(3, 'iConquestProb', 100 if ww else 66))
    L += vec('MapCategoryTypes', 'MapCategoryType', b['cats'])
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    if b.get('feature'):
        L.append('\t\t\t<PrereqOrFeature>')
        for fe in b['feature']:
            L += ['\t\t\t\t<PrereqFeature>', tagline(5, 'FeatureType', fe), tagline(5, 'bPrereqFeature', 1),
                  '\t\t\t\t</PrereqFeature>']
        L.append('\t\t\t</PrereqOrFeature>')
    if b.get('incity'):
        L += vec('PrereqInCityBuildings', 'BuildingType', b['incity'])
    if b.get('noscale'):
        L.append(tagline(3, 'bForceNoPrereqScaling', 1))
    if b.get('amount'):
        L.append('\t\t\t<PrereqAmountBuildings>')
        for x, n in b['amount']:
            L += ['\t\t\t\t<PrereqBuilding>', tagline(5, 'BuildingType', x), tagline(5, 'iNumBuildingNeeded', n),
                  '\t\t\t\t</PrereqBuilding>']
        L.append('\t\t\t</PrereqAmountBuildings>')
    if b.get('prereqpop'):
        # one-time gate while it is built (ROUND3_GUIDE): "more than N-1" = N and up
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
              tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'), tagline(5, 'Constant', b['prereqpop'] - 1),
              '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iAsset', 20 if ww else (10 if nw else 6)))
    L.append(tagline(3, 'fVisibilityPriority', 1))
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('ypp'):
        L += vec('YieldPerPopChanges', 'iYield', b['ypp'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('freebonus'):
        L.append('\t\t\t<ExtraFreeBonuses>')
        for x, n in b['freebonus']:
            L += ['\t\t\t\t<ExtraFreeBonus>', tagline(5, 'FreeBonus', x), tagline(5, 'iNumFreeBonuses', n),
                  '\t\t\t\t</ExtraFreeBonus>']
        L.append('\t\t\t</ExtraFreeBonuses>')
    if b.get('bym'):
        L.append('\t\t\t<BonusYieldModifiers>')
        for x, ys in b['bym']:
            L += ['\t\t\t\t<BonusYieldModifier>', tagline(5, 'BonusType', x)] + vec('YieldModifiers', 'iYield', ys, 5) + \
                 ['\t\t\t\t</BonusYieldModifier>']
        L.append('\t\t\t</BonusYieldModifiers>')
    if b.get('bcpc'):
        L.append('\t\t\t<BonusCommercePercentChanges>')
        for x, cs in b['bcpc']:
            L += ['\t\t\t\t<BonusCommercePercentChange>', tagline(5, 'BonusType', x)] + \
                 vec('CommercePercents', 'iCommercePercent', cs, 5) + ['\t\t\t\t</BonusCommercePercentChange>']
        L.append('\t\t\t</BonusCommercePercentChanges>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', x)] + \
                 vec('CommerceChanges', 'iCommerce', cs, 5) + ['\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def all_texts():
    """(key, text) of every game text of the batch, in file order."""
    out = []
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        out += [(k, t['name']), (k + '_PEDIA', t['pedia']), (k + '_QUOTE', t['quote']), (k + '_STRATEGY', t['strat'])]
    for b in BLD:
        k = 'TXT_KEY_BUILDING_' + b['key']
        out += [(k, b['name']), (k + '_PEDIA', b['pedia']), (k + '_STRATEGY', b['strat'])]
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def main():
    for k, s in all_texts():
        assert all(ord(ch) < 128 for ch in s), (k, s)
        for bad in ('%', '<', '>', '&'):
            assert bad not in s, (k, bad)
    # building file
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch TO (round 7 "Tapestry", thread the Orbit: living off the Earth). '
          'Generated by staging/TO/_work/gen_to.py -->',
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in BLD:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_TO_CIV4BuildingInfos.xml'), '\n'.join(bx))
    # game text
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in all_texts():
        tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TO_CIV4GameText.xml'), '\n'.join(tx))
    # techs_TO.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join((t['type'], t['adv'], t['flav'], t['eff'], t['qsrc'])))
    write(os.path.join(OUT, 'techs_TO.tsv'), '\n'.join(rows) + '\n')
    # art_TO.tsv
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon', t['name'] + ' (technology)', t['icon'])))
    for b in BLD:
        i = b['key'].lower()
        kind = {'REG': 'building', 'NW': 'National Wonder', 'WW': 'World Wonder'}[b['cls']]
        rows.append('\t'.join((i, 'icon', '%s (%s)' % (b['name'], kind), b['icon'])))
        if b['cls'] != 'REG':
            rows.append('\t'.join((i, 'splash', '%s (%s)' % (b['name'], kind), b['splash'])))
    write(os.path.join(OUT, 'art_TO.tsv'), '\n'.join(rows) + '\n')
    # rehome_TO.tsv
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(OUT, 'rehome_TO.tsv'), '\n'.join(rows) + '\n')
    # gp_names_TO.tsv, hints_TO.json
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(OUT, 'gp_names_TO.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(OUT, 'hints_TO.json'), json.dumps(HINTS, indent=1) + '\n')
    # report
    print('technologies %d, buildings %d (REG %d, WW %d, NW %d), re-homes %d, gp names %d'
          % (len(TECHS), len(BLD), sum(b['cls'] == 'REG' for b in BLD), sum(b['cls'] == 'WW' for b in BLD),
             sum(b['cls'] == 'NW' for b in BLD), len(REHOME), len(GP)))
    for t in TECHS:
        print('%-28s pedia %3d words  quote %3d chars  strat %2d words'
              % (t['type'], len(t['pedia'].split()), len(t['quote']), len(t['strat'].split())))
    for b in BLD:
        print('%-36s %s %-26s cost %6d  pedia %3d words  strat %2d words'
              % (b['key'], b['cls'], b['tech'], cost(b['tech'], b['cls']), len(b['pedia'].split()), len(b['strat'].split())))


if __name__ == '__main__':
    main()
