"""Generator of batch ZN (round 14 "Cavalcade", Part II infill F6): 16 ordinary buildings on thin live pack
technologies of the Nanotech and Transhuman eras (columns 150-166); 5 on Earth, 11 in space (round-9 caps).

    python gen_zn.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_ZN_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_ZN_CIV4GameText.xml,
  _work\\art_ZN.tsv
Prices come from content\\r14\\tools\\cost_r14.py (house rule, cost_col of the live technology) at every run.
Space buildings (cats=SPACE) get ratings 1/1/1/1, iHurryCostModifier 10000, iConquestProb 66 from the writer.
Edit here and re-run; never hand-edit the generated files. notes_ZN.md is by hand (sources, neighbours, doubts).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_infill import *  # noqa: F401,F403  (helpers only)
import emit_infill as X

BATCH, PLAN_CODE = 'ZN', 'F6'
ROOT = os.path.dirname(HERE)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('sizes', (1, 1, 1, 1))
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


# ================================================================== EARTH
B(key='HZ_KEY_MANAGEMENT_VAULT', name='Key Management Vault', tech='TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY',
  adv='ADVISOR_MILITARY', gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(-2, 0, 0, 6)), ('iEspionageDefense', 10)],
  props=[('CRIME', -5)], flav=[('ESPIONAGE', 3), ('MILITARY', 1)],
  summary='+6 espionage, -2 gold, espionage defence 10, crime -5; needs power',
  pedia="Every cipher is only as safe as its keys. Key management covers their whole life: generation, exchange, "
        "storage, use, destruction by crypto-shredding, and replacement. Public keys may be shared openly, but "
        "symmetric keys must travel over a secure channel, and exchanging them was once so troublesome that "
        "secure channels such as the diplomatic bag were a great relief. Today the keys are kept in hardware security modules, devices "
        "that guard digital keys and perform encryption and signing themselves. Their packaging shows any "
        "tampering, resists it, or answers it by erasing the keys, and the FIPS 140 standards rate them at four "
        "rising levels of security. A vault of such modules, with guarded rooms and logged access, is where a "
        "state keeps the keys that protect everything else.",
  strategy="A guarded vault for the city's cryptographic keys raises espionage and protects the city against enemy "
           "spies; needs power.",
  icon='A heavy steel vault door ajar, inside it rows of slim black modules with small green lights. Steel grey, '
       'black and signal green.')

B(key='HZ_ANCIENT_DNA_CLEAN_LAB', name='Ancient DNA Clean Lab', tech='TECH_HZ_ANCIENT_DNA', adv='ADVISOR_SCIENCE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 4, 2))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+4 research, +2 culture, education 6; needs a University',
  pedia="The study of ancient DNA began in 1984, when a team at the University of California, Berkeley, showed that "
        "traces of DNA survived in a museum specimen of the quagga more than 150 years after the animal died. A run "
        "of claims followed of DNA millions of years old, even from dinosaur bones, and a better grasp of how DNA "
        "decays and how easily samples are contaminated led the field to doubt them. Modern human DNA and microbial "
        "DNA get into every bone and tooth, so every result must be guarded against them, and the field set itself "
        "stricter criteria for judging results. Since 2009 cheaper methods have transformed it, and since 2010 "
        "complete genomes of ancient humans have been read.",
  strategy="A clean laboratory that reads DNA from old bones adds research and culture, in a city with a "
           "University.",
  icon='A white clean room with a researcher in a full white suit and mask holding a small brown bone fragment '
       'under a hood. White, pale blue and bone brown.')

B(key='HZ_SEDIMENT_CORE_DNA_STORE', name='Sediment Core DNA Store', tech='TECH_HZ_ANCIENT_DNA',
  adv='ADVISOR_SCIENCE', gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 5))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 4)],
  summary='+5 research, education 4; needs power',
  pedia="Living things shed DNA into the soil, water and ice around them, and this environmental DNA can be read "
        "without ever seeing the creature. Samples are taken from soil, permafrost, fresh water and sea water, and "
        "from the sediments of rivers, lakes, ponds and the ocean floor. DNA recovered from old terrestrial "
        "sediments is called sedimentary ancient DNA, or dirt DNA, and drilling ships and coring rigs bring up long "
        "cores of mud in which the layers record the plants and animals of the past. On 7 December 2022 a study in "
        "Nature reported DNA two million years old from sediments in Greenland, the oldest yet sequenced.",
  strategy="A frozen store of sediment cores feeds research for years; needs power.",
  icon='Long clear tubes of layered brown and grey mud in racks inside a frosted freezer room. Mud brown, frost '
       'white and steel.')

B(key='HZ_REMOTE_SURGERY_THEATRE', name='Remote Surgery Theatre', tech='TECH_HZ_TELEROBOTICS',
  adv='ADVISOR_GROWTH',
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(-3))],
  props=[('DISEASE', -8)], flav=[('GROWTH', 3)],
  summary='+3 health, -3 gold, disease -8; needs a Hospital and power',
  pedia="On 7 September 2001 a team of French surgeons in New York removed the gall bladder of a 68-year-old woman "
        "lying in the civil hospital of Strasbourg, several thousand miles away. From New York the lead surgeon "
        "moved the arms of a robotic surgical system in the French operating room, linked to it by a high-speed "
        "fibre-optic service. The operation took 45 minutes. It was the first time that the delay of a long-distance "
        "link had been made short enough for such surgery, and it was named the Lindbergh operation after the first "
        "person to fly solo across the Atlantic. A theatre equipped for remote surgery lets a city's patients be "
        "treated by specialists who could never travel to them.",
  strategy="An operating theatre that specialists anywhere can work in makes the city healthier, in a city with a "
           "Hospital and power.",
  icon='A bright operating table under round lamps, three slim robotic arms bent over it, a screen showing a '
       'distant surgeon\'s hands. White, steel and surgical green.')

B(key='HZ_GENE_DRIVE_MONITORING_STATION', name='Gene Drive Monitoring Station', tech='TECH_HZ_GENE_DRIVES',
  adv='ADVISOR_GROWTH',
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 4))],
  props=[('DISEASE', -15)], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+2 health, +4 research, disease -15',
  pedia="Normally a gene has a fifty per cent chance of passing to each offspring. A gene drive alters that chance, so "
        "that a chosen set of genes spreads through a whole population. Scientists insert the drive into an "
        "organism's DNA together with the CRISPR-Cas9 machinery; when the organism mates, the tool cuts the "
        "partner's DNA at the same place, and the drive is copied, so that every offspring inherits it. Most drives "
        "have been built in mosquitoes, with the aim of stopping the spread of malaria, dengue and zika; others "
        "could control invasive species. The danger is that a drive meant for one local population may spread "
        "across a whole species, so any release must be watched by field stations that trap, sample and count.",
  strategy="Field stations that track released gene-drive insects cut disease and add research.",
  icon='A small field hut with a white insect trap on a pole, a technician holding up a sample tube against a green '
       'wetland. Green, white and amber.')

# ================================================================== SPACE (round-9 caps: Nanotech / Transhuman)
B(key='HZ_COMMUNITY_LAND_TRUST', name='Community Land Trust', tech='TECH_HZ_COMMONS_GOVERNANCE',
  adv='ADVISOR_GROWTH', cats=SPACE,
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(8))],
  props=[('CRIME', -10)], flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+2 happiness, +8 gold, crime -10 (space)',
  pedia="A community land trust keeps the land and leases it on long terms to the households, co-operatives and "
        "groups that own the buildings on it, balancing secure tenure for each resident against homes that stay "
        "affordable for the next. The first in the United States was New Communities, founded in 1969 near Albany, "
        "Georgia, by civil rights organisers. In a habitat, where every square metre was built at great cost, such a "
        "trust can hold the deck space in common for good.",
  strategy="A trust that holds habitat space in common keeps homes affordable: happier and safer space cities and "
           "some gold.",
  icon='A ring of small terraced homes along a curved habitat floor, a shared garden in the middle. Warm white, '
       'green and soft orange.')

B(key='HZ_ZERO_BOIL_OFF_TANK_FARM', name='Zero Boil-Off Tank Farm', tech='TECH_HZ_ORBITAL_REFUELING',
  adv='ADVISOR_ECONOMY', cats=SPACE,
  # reviewer: add-on of the live Propellant Transfer Bay (same tech; it already sells and keeps the fuel)
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PROPELLANT_TRANSFER_BAY']))],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(8))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+6 production, +8 gold; needs a Propellant Transfer Bay (space)',
  pedia="Large rocket stages burn cryogenic propellants, liquid hydrogen and liquid oxygen, for their high "
        "efficiency, but must deal with boil-off: the fuel slowly warms and evaporates. A few days of delay can "
        "leave too little fuel for the planned orbit, and lunar or Mars missions that gather tens or hundreds of "
        "tonnes of propellant over weeks or months need equipment to stop it. A tank farm in orbit that keeps its "
        "propellant chilled loses none, and becomes a filling station for every ship that passes.",
  strategy="Cooled propellant tanks beside a transfer bay fuel ships and industry: production and gold for a "
           "space city.",
  icon='Three white spherical tanks wrapped in gold foil on an open truss, a small radiator panel beside each, '
       'against black space. White, gold and black.')

B(key='HZ_LANDING_BEACON_ARRAY', name='Landing Beacon Array', tech='TECH_HZ_LUNAR_LANDING_FIELDS',
  adv='ADVISOR_ECONOMY', cats=SPACE,
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(10))],
  props=[('HZ_PREPAREDNESS', 10)], flav=[('GOLD', 2), ('PRODUCTION', 2)],
  summary='+4 production, +10 gold, preparedness 10 (space)',
  pedia="On Earth an instrument landing system guides aircraft to a runway at night or in bad weather with two "
        "directional radio signals, the localizer for left and right and the glideslope for height, down to a point "
        "where the pilot must see the runway or turn away. Radio landing systems of this kind were developed "
        "between the 1920s and 1940s. A ring of beacons round a landing field does the same for landers, letting "
        "traffic come and go whatever the dust or the dark.",
  strategy="Radio beacons that guide landers in keep the traffic moving: production, gold and readiness for a "
           "space city.",
  icon='A ring of short white beacon masts with blinking red tips around a grey landing pad, a lander descending. '
       'Grey, white and red.')

B(key='HZ_HABITAT_MOCKUP_HALL', name='Habitat Mock-up Hall', tech='TECH_HZ_SPACE_SETTLEMENT_DESIGN',
  adv='ADVISOR_SCIENCE', cats=SPACE,
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 8))],
  flav=[('SCIENCE', 2), ('PRODUCTION', 2)],
  summary='+1 happiness, +6 production, +8 research (space)',
  pedia="Inside Building 9 of the Johnson Space Center in Houston, the Space Vehicle Mockup Facility holds full-scale "
        "mock-ups of most of the pressurised modules of the International Space Station, some close copies and "
        "some rough. Astronauts train in them and learn the systems before they fly, and an industrial door and "
        "overhead cranes let new mock-ups be brought in. A hall where a whole habitat section is built at full size "
        "lets its future residents try it before it is made.",
  strategy="Full-size habitat sections built for trials add production, research and a little happiness to a "
           "space city.",
  icon='A vast hall with a full-size cylindrical habitat module on stands, small figures and a crane above. '
       'Industrial grey, white and safety yellow.')

B(key='HZ_RADIATION_SHIELDING_TEST_CELL', name='Radiation Shielding Test Cell',
  tech='TECH_HZ_SPACE_SETTLEMENT_DESIGN', adv='ADVISOR_GROWTH', cats=SPACE,
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 10))],
  flav=[('GROWTH', 3), ('SCIENCE', 2)],
  summary='+3 health, +10 research (space)',
  pedia="Outside the Earth's protection, galactic cosmic rays, mostly very energetic protons with a few heavy ions, "
        "and bursts of particles from the Sun pass through every hull. There are three ways to cut the dose: more "
        "distance from the source, less time exposed, and shielding. Shielding is the obvious answer, but every "
        "tonne of it must be launched, so it has been prohibitively costly. A test cell where wall materials are "
        "measured against real radiation lets designers spend that mass where it saves the most.",
  strategy="Testing habitat walls against cosmic radiation makes a space city healthier and adds research.",
  icon='A thick-walled chamber with layered panels of grey, white and blue material, a beam port in the wall and '
       'dosimeters on stands. Lead grey, white and cobalt blue.')

B(key='HZ_DIGITAL_CONTINUITY_OFFICE', name='Digital Continuity Office', tech='TECH_HZ_DIGITAL_STATEHOOD',
  adv='ADVISOR_ECONOMY', cats=SPACE,
  # reviewer: add-on of the live State Data Exchange (same tech; its text already keeps copies of the registries
  # on other worlds)
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_STATE_DATA_EXCHANGE']))],
  eff=[('CommerceChanges', commerce(8, 0, 0, 4)), ('iMaintenanceModifier', -5), ('iEspionageDefense', 10)],
  flav=[('GOLD', 3), ('ESPIONAGE', 1)],
  summary='+8 gold, +4 espionage, -5 percent maintenance, espionage defence 10; needs a State Data Exchange '
          '(space)',
  pedia="In 2007 cyberattacks disrupted the websites of Estonia's parliament, newspapers and banks. Estonia runs its "
        "state almost without paper, so many vital registers exist only as data, and its ministries looked for a "
        "way to keep them alive even if the state could no longer govern from inside its borders. On 20 June 2017 "
        "Estonia and Luxembourg agreed to set up an Estonian data embassy in Luxembourg: servers holding Estonian "
        "data under Estonian law on foreign soil.",
  strategy="An office that keeps the state's records running through any crisis lowers upkeep and guards against "
           "spies in a space city.",
  icon='Two identical server racks in separate rooms joined by a glowing line, a small national seal on each. '
       'Dark blue, white and cyan.')

B(key='HZ_FUTURE_GENERATIONS_OFFICE', name='Future Generations Office',
  tech='TECH_HZ_INTERGENERATIONAL_REPRESENTATION', adv='ADVISOR_CULTURE', cats=SPACE,
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 10))],
  # reviewer: add-on of the live Generations Chamber (same tech, the same idea and the same air line)
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_GENERATIONS_CHAMBER']))],
  props=[('AIR_POLLUTION', -15)], flav=[('CULTURE', 2), ('GROWTH', 2)],
  summary='+2 happiness, +10 culture, air pollution -15; needs a Generations Chamber (space)',
  pedia="The Well-being of Future Generations (Wales) Act 2015 received royal assent on 29 April 2015. It set seven "
        "well-being goals, placed duties on Welsh ministers, local authorities and health boards, and created a "
        "Future Generations Commissioner to review public bodies and make recommendations, with a panel to advise. "
        "The commissioner's work is politically independent. A habitat that must last for centuries keeps such an "
        "office to speak for residents not yet born.",
  strategy="An office that speaks for those not yet born makes a space city happier and cleaner and adds culture.",
  icon='A calm round office with a long window onto a garden ring, an empty chair at the head of the table. Soft '
       'green, wood and white.')

B(key='HZ_LOW_GRAVITY_PAEDIATRIC_CLINIC', name='Low-Gravity Paediatric Clinic', tech='TECH_HZ_SPACEBORN_CHILDHOOD',
  adv='ADVISOR_GROWTH', cats=SPACE,
  eff=[('iHealth', 3), ('iHappiness', 1), ('CommerceChanges', commerce(0, 4))],
  props=[('EDUCATION', 12)], flav=[('GROWTH', 4)],
  summary='+3 health, +1 happiness, +4 research, education 12 (space)',
  pedia="Long stays in weightlessness waste muscle and weaken the skeleton, a loss called spaceflight osteopenia. "
        "Body fluids move towards the head, the sense of the body's position is lost, and the immune system and "
        "eyesight can suffer. Children raised under low gravity would grow up with these effects. A clinic that follows their bones, muscles and growth from birth gives them their best chance.",
  strategy="A clinic for children growing up in low gravity makes a space city healthier and teaches its young.",
  icon='A bright clinic room with padded walls and handholds, a child floating gently beside a smiling doctor with '
       'a tablet. Pastel yellow, white and teal.')

B(key='HZ_GENETIC_DIVERSITY_REGISTRY', name='Genetic Diversity Registry', tech='TECH_HZ_FOUNDER_POPULATIONS',
  adv='ADVISOR_GROWTH', cats=SPACE,
  # reviewer: add-on of the live Settler Exchange (same tech; its records of descent are this registry's work)
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SETTLER_EXCHANGE']))],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 10))],
  flav=[('GROWTH', 3), ('SCIENCE', 2)],
  summary='+3 health, +10 research; needs a Settler Exchange (space)',
  pedia="When a new population is founded by very few individuals it loses genetic variation: this founder effect "
        "was first fully set out by Ernst Mayr in 1942. Such a small population is more exposed to genetic drift and "
        "inbreeding and may drift quickly away from its parent stock. Biologists say there is no single minimum "
        "viable population, because survival also depends on chance. A registry that records the colony's genetic "
        "diversity helps keep it wide.",
  strategy="A registry that guards the genetic diversity of a small colony makes a space city healthier and adds "
           "research.",
  icon='A wall of glowing coloured strands branching like a family tree, a researcher pointing at one branch. Deep '
       'blue, gold and white.')

B(key='HZ_BIOMINING_LEACH_HEAP', name='Biomining Leach Heap', tech='TECH_HZ_EXTREMOPHILE_ENGINEERING',
  adv='ADVISOR_ECONOMY', cats=SPACE,
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(8))],
  props=[('WATER_POLLUTION', 5)], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+8 production, +8 gold, water pollution 5 (space)',
  pedia="Biomining uses microbes to free metals from rock. In bioleaching, crushed ore is inoculated with bacteria "
        "and an acid solution, and the liquid that drains from it is collected and processed for its metals. It is "
        "slow but in principle cheap, and is used mainly for copper and gold from low-grade ores and for mining "
        "waste. An experiment on the International Space Station showed microbes extracting rare earth elements in "
        "microgravity and Mars gravity; space biomining is still at the stage of concept.",
  strategy="Heaps of crushed rock leached by microbes add production and gold to a space city, with some water "
           "pollution.",
  icon='A terraced heap of crushed grey rock under a dome, drip lines feeding it and a green pool of solution at '
       'its foot. Rock grey, acid green and copper.')

B(key='HZ_SPIRULINA_BIOREACTOR', name='Spirulina Bioreactor', tech='TECH_HZ_HABITAT_AQUACULTURE',
  adv='ADVISOR_GROWTH', cats=SPACE,
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 6))],
  props=[('AIR_POLLUTION', -10)], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+3 health, +6 research, air pollution -10 (space)',
  pedia="Spirulina was a food of the Aztecs, who harvested it from Lake Texcoco and called it tecuitlatl. The "
        "European Space Agency's MELiSSA project, begun in 1989, aims at a closed life-support loop that recycles "
        "waste into oxygen, water and food with only energy put in. Its fourth compartment holds the cyanobacterium "
        "Arthrospira platensis, spirulina, beside higher plants. A photobioreactor of spirulina cleans a habitat's "
        "air and adds to its diet.",
  strategy="Tanks of spirulina under light clean a space city's air and keep its people healthier.",
  icon='Tall clear tubes of bright green liquid glowing under lamps in a row, bubbles rising. Bright green, glass '
       'and white.')

RENAMED = {}
MOVED = {}
DROPPED = {}


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_zn', sys.modules[__name__])
    main()
