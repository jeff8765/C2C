# -*- coding: ascii -*-
"""Generator for Horizons batch BE "Harbours" (round 9 "Firmament"): trade, freight, finance, travel and tourism
buildings for orbital cities - 33 slot buildings (28 ordinary, 5 National Wonders).

    python gen_be.py

ONE table (BLD below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BE_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BE_CIV4GameText.xml
  art_BE.tsv            (an icon per building, a splash per National Wonder)
  notes_BE.md           (_work\\notes_head.md by hand + the generated table and sources)
Edit here and re-run; never hand-edit the generated files.

Costs: the mod's cost table at the technology's cost_col (ROUND9_GUIDE 5), read through
content\\r9\\tools_wip\\hz_r9.py (SLOTS_R9.tsv + content\\r8\\cost_levels_r8.tsv): ordinary rule_REG, National Wonder
rule_NW.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BE = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BE))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402  (read-only tables)

SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
MER, ENV = 'SPECIALIST_MERCHANT', 'SPECIALIST_HZ_ENVOY'
TOU, CRI = 'PROPERTY_TOURISM', 'PROPERTY_CRIME'

BLD = []


def B(**k):
    BLD.append(k)


# ======================================================================================================== THE TABLE
# key: Type without BUILDING_HZ_; kind REG / NW; tech; adv; flav [(FLAVOR, n)]
# effects: g r c s (gold research culture espionage, flat), p (production), hap, hea, routes (+trade routes),
#   mod (one percent modifier: ('gold', n) CommerceModifiers / ('trm', n) iTradeRouteModifier /
#   ('ftrm', n) iForeignTradeRouteModifier), maint (iMaintenanceModifier), spec {specialist: n},
#   props [(property, per turn)], gp (Great Merchant points), gbec [(building, (g, r, c, s))]
# gates: req [building Types in the city], bonus (Bonus needed by the city)
# texts: name, pedia, strategy, ptype 'real' (90-160 words) / 'extra' (60-110), src (sources for notes), icon,
#   splash (NW)

# ------------------------------------------------------------------------------------------------ Nanotech
B(key='SPACEPLANE_ARRIVALS_HALL', kind='REG', tech='TECH_HYPERSONIC_FLIGHT', adv='ADVISOR_CULTURE',
  name='Spaceplane Arrivals Hall', flav=[('GOLD', 4), ('CULTURE', 3)],
  g=20, c=5, hap=1, spec={MER: 1}, props=[(TOU, 15)],
  ptype='extra',
  pedia="In 1967 the X-15 rocket plane flew at almost seven times the speed of sound; hypersonic flight then took "
        "decades to become ordinary. When it did, the cheapest way off Earth became a runway. Winged craft that "
        "climb on air-breathing engines before switching to rockets bring travellers to orbit by the planeload, "
        "and every habitat that wants visitors builds a hall to meet them: baggage halls, money changers, hotel "
        "and tour desks, and a long window where travellers watch the city turning for the first time. "
        "Its staff call the first ten minutes the most profitable of a visitor's stay.",
  strategy="Gold, a little culture, happiness and tourism from travellers who arrive by spaceplane, and a Merchant "
           "slot. A cheap early building for any orbital city; the Passenger Exchange Concourse of the Stellar era "
           "needs it.",
  src="X-15: fastest flight Mach 6.70, William J. Knight, 3 October 1967 (NASA Armstrong X-15 fact sheet).",
  icon="A long curved window wall in a habitat hub; beyond it a winged spaceplane with a black belly glides in to "
       "dock against the blue curve of Earth; inside, a few travellers with bags float toward the glass. Steel "
       "blue, white and warm cabin light.")

B(key='TIME_FREQUENCY_EXCHANGE', kind='REG', tech='TECH_MESH_NETWORKS', adv='ADVISOR_ECONOMY',
  name='Time and Frequency Exchange', flav=[('GOLD', 4), ('SCIENCE', 2)],
  g=15, r=10, mod=('gold', 3),
  ptype='extra',
  pedia="Trade runs on agreed time. British railways set their clocks to London time from the 1840s, and on 18 "
        "November 1883 the railways of North America replaced dozens of local times with a few standard zones. "
        "Between habitats the problem returns in a harder form: a signal needs more than a second to cross from "
        "Earth to the Moon and many minutes to reach Mars, so two traders never share a present. Over the mesh "
        "network the exchange stamps every bid, contract and bill of lading with when and where it was made, and "
        "settles the quarrels light-lag breeds over which offer came first.",
  strategy="Gold, some research and a small increase in all gold made in the city. Build it early in a trading "
           "city; the Quantum Money Mint of the Stellar era needs it.",
  src="Railway time in Britain from 1840 (Great Western Railway); North American standard time adopted by the "
      "railways on 18 November 1883 (Wikipedia 'Railway time', 'Standard time'); one-way light time Earth-Moon "
      "about 1.3 s, Earth-Mars about 3 to 22 min.",
  icon="A ring of glowing clock faces of different styles surrounding one bright atomic clock symbol, thin network "
       "lines linking them like a mesh. Midnight blue, silver and cyan.")

B(key='UNDERWRITERS_ROOM', kind='NW', tech='TECH_MEGACORPORATIONS', adv='ADVISOR_ECONOMY',
  name="Underwriters' Room", flav=[('GOLD', 8)],
  g=50, mod=('gold', 5), spec={MER: 2}, gp=2, req=['BUILDING_HZ_RING_BAZAAR'],
  ptype='extra',
  pedia="Genoese and Pisan merchants were insuring ships' cargoes by the 1340s, and the business grew up in "
        "harbour taverns: in the 1680s London's shipowners and underwriters met in Edward Lloyd's coffee "
        "house. Space insurance began in 1965 with a policy on the communications satellite Early Bird. When "
        "megacorporations put whole fleets and habitats at risk, cover could only come from a pool large enough to "
        "absorb the loss of a hull. The room is that pool: a floor where underwriters sign for a share of each "
        "risk, and where every collision in the system is posted within the hour.",
  strategy="A National Wonder of trade: much gold, a larger share of all gold made in the city, Merchant slots and "
           "Great Merchant points. Needs a Ring Bazaar; build it in your richest orbital market.",
  src="Genoese and Pisan insurance contracts of 1343 and 1347 (Piccinno and Iodice, Univ. of Genoa; review r9: the "
      "'oldest contract 1347' claim is contested, text says 'by the 1340s'); Edward Lloyd's coffee house, Tower "
      "Street, opened 1686 (Wikipedia 'Lloyd's Coffee House'); first space insurance "
      "policy: pre-launch cover for Intelsat I 'Early Bird', 1965 (Wikipedia 'Space insurance').",
  icon="An old-fashioned ledger lying open on a desk, its page showing a drawing of a ring habitat and a column of "
       "signatures, with a brass bell beside it. Mahogany brown, cream paper, brass.",
  splash="A tall two-storey trading floor inside a habitat: rows of wooden-looking desks where underwriters sign "
         "slips, a great board on the wall listing ships and habitats by name, and above it a curved window onto "
         "a busy harbour of docking craft against the stars.")

B(key='AUTOMATED_BONDED_STORE', kind='REG', tech='TECH_AUTOMATED_URBANIZATION', adv='ADVISOR_ECONOMY',
  name='Automated Bonded Store', flav=[('GOLD', 4), ('PRODUCTION', 2)],
  g=25, p=5, spec={MER: 1}, props=[(CRI, 10)],
  ptype='extra',
  pedia="A bonded store holds goods on which duty has not yet been paid; Britain's Warehousing Act of 1803 let "
        "merchants keep imports under lock in the London docks and pay only when they took them out. A habitat "
        "that sells on more than it consumes needs the same thing in vacuum: a sealed, unpressurised hold where "
        "cargo in transit waits between ships. In an automated city nobody works there. Robots shift containers "
        "along the hold's rails, the customs seal is a cryptographic record, and the only visitors are inspectors "
        "and, now and then, someone hoping to smuggle.",
  strategy="Gold, a little production and a Merchant slot - and a little crime, as in every free port. The "
           "Container Levitation Yard of the Transhuman era and the Loop Freight Wharf of the Stellar era need it.",
  src="Warehousing Act 1803 (43 Geo. III c.132), bonded warehouses in the London docks (Wikipedia 'Bonded "
      "warehouse'; West India Docks opened 1802).",
  icon="A dim vacuum hold lined with stacked cargo containers, a robot gantry moving one of them, and a glowing "
       "seal symbol on a container door. Dark steel, amber warning lights.")

B(key='MAGSAIL_FREIGHT_OFFICE', kind='REG', tech='TECH_MAGNETIC_SAILS', adv='ADVISOR_ECONOMY',
  name='Magsail Freight Office', flav=[('GOLD', 4), ('PRODUCTION', 2)],
  g=20, p=3, routes=1,
  ptype='real',
  pedia="In 1988 Robert Zubrin and Dana Andrews described the magnetic sail: a superconducting loop tens of "
        "kilometres across whose field deflects the solar wind and is pushed outward by it, with no propellant at "
        "all. A magsail is slow to start and cannot be hurried, but it never runs out of fuel, which makes it the "
        "bulk carrier of the inner system - water, metal and soil moved for the price of keeping a coil cold. The "
        "freight office is where a habitat books space on the sails. It gathers small consignments into full "
        "loads, issues bills of lading, and publishes the long, patient timetables of cargo that will arrive next "
        "year.",
  strategy="Gold, a little production and one more trade route - routes pay only in a city joined to other cities "
           "by trajectory routes. The Pulse Freighter Roadstead of the Transhuman era needs it.",
  src="D. G. Andrews and R. M. Zubrin, magnetic sail proposed 1988 ('Magnetic Sails and Interstellar Travel', "
      "IAF 1988, JBIS 43, 1990).",
  icon="A clerk's counter with a paper bill of lading on it; through the window behind, a faint glowing ring of a "
       "magnetic sail tows a cargo pod. Violet glow, steel grey, paper white.")

B(key='BEAMED_CHARGING_QUAY', kind='REG', tech='TECH_WIRELESS_ELECTRICITY', adv='ADVISOR_ECONOMY',
  name='Beamed Charging Quay', flav=[('GOLD', 3), ('PRODUCTION', 3)],
  g=20, p=8,
  ptype='extra',
  pedia="In 1964 William C. Brown flew a small helicopter powered by nothing but a microwave beam from the ground, "
        "and sending power without wires, which Nikola Tesla had chased at Wardenclyffe sixty years before, became "
        "engineering. A charging quay is the habitat port's version: berths where a visiting craft with its tanks "
        "and batteries low is topped up by a beam while it loads, instead of plugging into the hull. Turnaround "
        "falls from days to hours, and the quay sells power by the kilowatt-hour to anything that docks.",
  strategy="Gold and production from the power sold to visiting ships. A good second building for a port city.",
  src="William C. Brown, microwave-powered helicopter demonstrated 1964 (Raytheon; Wikipedia 'Wireless power "
      "transfer'); Tesla's Wardenclyffe tower 1901-1917.",
  icon="A small spacecraft docked at a quay arm, a pale beam of light falling on a flat receiving panel on its "
       "back, a power meter glowing beside it. Teal beam, white craft, black space.")

B(key='CARBON_WHARF', kind='REG', tech='TECH_HZ_CARBON_CAPTURE', adv='ADVISOR_ECONOMY',
  name='Carbon Wharf', flav=[('GOLD', 4), ('GROWTH', 2)],
  g=20, p=3, hea=2,
  ptype='extra',
  pedia="Lunar soil is rich in oxygen, silicon and metals and poor in almost everything life needs: it holds only "
        "about a hundred parts per million of carbon. The settlement studies of the 1970s concluded that habitats "
        "built of lunar rock would have to import carbon, nitrogen and hydrogen. Earth, meanwhile, learned to pull "
        "carbon dioxide out of its air and had to put it somewhere. The carbon wharf closes that loop at a profit: "
        "it buys captured carbon shipped up from Earth as compressed gas or solid carbonate, and sells it on to "
        "the city's soil makers and chemical works.",
  strategy="Gold, a little production and health from carbon bought from Earth for the city's soil. The Reclaimed "
           "Goods Exchange of the Stellar era needs it.",
  src="Lunar regolith carbon about 100 ppm (Heiken, Vaniman and French, Lunar Sourcebook, 1991); import of C, N, H "
      "from Earth: NASA SP-413 'Space Settlements: A Design Study' (1977, 1975 summer study).",
  icon="Pressurised tanks and sacks of black carbonate stacked on a wharf beside a docked cargo ship, a small green "
       "sprout drawn on the nearest tank. Charcoal black, leaf green, white.")

B(key='SPACEFARERS_REST', kind='REG', tech='TECH_HZ_SPACE_TETHERS', adv='ADVISOR_ECONOMY',
  name="Spacefarers' Rest", flav=[('GOLD', 4)],
  g=25, routes=1,
  ptype='real',
  pedia="In February 1856 the Missions to Seamen was founded in Britain to look after sailors in port, and "
        "seafarers' missions with beds, meals and a desk for letters have stood near harbours ever since. The crews "
        "of freighters calling at a habitat need the same and find less room. Their rest is built the cheapest way "
        "to make weight without a ring: two cabin modules joined by a long tether and set turning about each other, "
        "as the crew of Gemini 11 did in September 1966, when they tied their capsule to an Agena rocket with thirty "
        "metres of line and made the first faint artificial gravity. Crews sleep at full weight there, see a "
        "doctor, write home and spend their pay while their ship unloads, and shipowners send their ships where "
        "crews are treated well.",
  strategy="Gold and one more trade route: ships call where their crews are looked after. Routes pay only in a "
           "city joined to other cities by trajectory routes.",
  src="Missions to Seamen founded 28 February 1856 (Hull History Centre, 'Mission to Seafarers' research guide; "
      "Wikipedia 'The Mission to Seafarers'); Gemini 11, September 1966, Agena tethered with a line of about 30 m "
      "and the pair rotated for slight artificial gravity (Wikipedia 'Gemini 11'). Review r9: replaces the Tether "
      "Catch Wharf, a repeat of the live Tether Momentum Bank and Grand Skyhook Terminus.",
  icon="Two small cabin modules joined by a long thin tether, turning slowly about each other beside a docked "
       "freighter, warm light in their windows. Navy blue, warm yellow, a silver line.")

B(key='ORBITAL_USE_FEE_OFFICE', kind='REG', tech='TECH_ENVIRONMENTAL_ECONOMICS', adv='ADVISOR_ECONOMY',
  name='Orbital Use Fee Office', flav=[('GOLD', 4), ('GROWTH', 2)],
  g=25, hea=1, hap=1,
  ptype='real',
  pedia="In 1920 the economist Arthur Pigou argued in The Economics of Welfare that when one person's business "
        "harms others, a charge equal to the harm makes the market count it. A century later, in 2020, three "
        "economists proposed in the Proceedings of the National Academy of Sciences that every satellite pay a "
        "yearly fee for the risk of collision it adds to its orbit, and calculated that such a fee would make the "
        "whole industry about four times as valuable. Environmental economics turns the idea into a habitat's "
        "harbour dues. The fee office charges every craft parked near the city by the debris risk it creates, "
        "returns part of the charge when a vessel is removed at the end of its life, and pays the sweepers with "
        "the rest. Approaches stay clear and the collision alarms fall quiet.",
  strategy="Gold, a little happiness and health from approaches kept clear of debris. A sound building for any "
           "orbital city.",
  src="A. C. Pigou, The Economics of Welfare (1920), taxes and bounties to correct divergent social and private "
      "net product; A. Rao, M. G. Burgess, D. Kaffine, 'Orbital-use fees could more than quadruple the value of "
      "the space industry', PNAS 117 (2020) 12756-12762. Review r9: replaces the Heat Permit Exchange, a repeat of "
      "the live Orbital Emissions Exchange (which already trades radiator area and waste heat).",
  icon="A ring-shaped toll gate in orbit with small satellites queuing to pass it, a coin symbol and a crossed-out "
       "fragment of debris. Steel blue, amber, white.")

B(key='HULL_FERRY_TERMINAL', kind='REG', tech='TECH_SKYROADS', adv='ADVISOR_ECONOMY',
  name='Hull Ferry Terminal', flav=[('GOLD', 3), ('CULTURE', 2)],
  g=15, c=5, hap=1, routes=1,
  ptype='extra',
  pedia="Once habitats fly in clusters, the commute is a flight. Ferries shuttle between hulls a few kilometres "
        "apart along marked lanes - the skyroads of open space, lit by beacons and swept of debris - and match "
        "each hull's spin before they dock at its axis. The ferry terminal is the hull's front door: a "
        "non-rotating hub where passengers float from the ferry into a spinning lift, freight is sorted for "
        "neighbouring cities, and timetables follow the rhythm of the cluster rather than of any planet.",
  strategy="Gold, a little culture and happiness, and one more trade route; routes pay only in a city joined to "
           "other cities by trajectory routes. The Register of Space Vessels gives every ferry terminal of yours "
           "more gold.",
  src="Extrapolation; no historical claim.",
  icon="A small blunt ferry craft approaching the round docking hub at the end of a spinning cylinder, a line of "
       "beacon lights marking its lane. Yellow ferry, white beacons, deep blue.")

B(key='REGISTER_OF_SPACE_VESSELS', kind='NW', tech='TECH_ORBITAL_FLIGHT', adv='ADVISOR_ECONOMY',
  name='Register of Space Vessels', flav=[('GOLD', 7), ('ESPIONAGE', 2)],
  g=40, s=10, maint=-10, gp=2, req=['BUILDING_HZ_STANFORD_TORUS'],
  gbec=[('BUILDING_HZ_HULL_FERRY_TERMINAL', (4, 0, 0, 0))],
  ptype='real',
  pedia="Since 1962 the United Nations has kept a register of objects launched into space, and the Registration "
        "Convention, in force from 1976, obliges every launching state to record each object with its orbit and "
        "purpose. Ships at sea had long carried a flag, and with it a state that answered for them; orbital craft "
        "gained the same. The Register is the civilization's book of its own vessels: names, owners, builders, "
        "inspections and every transfer of title. A vessel that is not on it cannot insure a cargo, take a pilot "
        "or berth in a reputable port, so every shipowner takes care to stay there.",
  strategy="A National Wonder of shipping: gold, espionage, lower maintenance in this city, Great Merchant points, "
           "and more gold from every Hull Ferry Terminal you own. Needs a Stanford Torus.",
  src="UN register of launched objects from 1962 (GA resolution 1721 B (XVI), 1961); Convention on Registration of "
      "Objects Launched into Outer Space, adopted 1974 (GA res. 3235), in force 15 September 1976 (UNOOSA).",
  icon="A thick bound register with a stylised spacecraft embossed on its cover, an official seal hanging from a "
       "ribbon. Deep green leather, gold embossing, red seal.",
  splash="A long quiet hall of archives in a ring habitat: shelves curving up into the distance, clerks at tall "
         "desks, and on the end wall a vast illuminated table of ship names and their orbits, with a window "
         "showing a ship being lettered with its registry name.")

B(key='ORBITAL_ASSAY_OFFICE', kind='REG', tech='TECH_PLANETARY_ECONOMICS', adv='ADVISOR_ECONOMY',
  name='Orbital Assay Office', flav=[('GOLD', 4)],
  g=25, r=5, spec={MER: 2}, props=[(CRI, -10)],
  ptype='extra',
  pedia="In 1300 a statute of Edward I of England ordered that silver wares be tested by the wardens of the "
        "goldsmiths and stamped with a leopard's head before sale, and assay offices have guarded the honesty of "
        "metal ever since. When planetary economics put asteroid metal on the market, the old question returned: "
        "is this ingot what its seller says it is? The orbital assay office takes samples from every consignment, "
        "measures them by spectrometer and fire assay, and seals the result into the cargo's record. Its mark is "
        "worth more than any merchant's word.",
  strategy="Gold, a little research, two Merchant slots and less crime. The Interplanetary Standards Office needs "
           "one in its city, and it gives every assay office of yours more gold.",
  src="Statute of 1300 (28 Edw. I), assay by the wardens of the goldsmiths and the leopard's head mark (Goldsmiths' "
      "Company history; Wikipedia 'Hallmark').",
  icon="A small balance scale with a gleaming metal ingot on one pan and a stamped hallmark beside it, a jagged "
       "asteroid fragment in the background. Brass, steel, dark brown rock.")

B(key='VISITORS_BUREAU', kind='REG', tech='TECH_UNIVERSAL_TRANSLATOR', adv='ADVISOR_CULTURE',
  name="Visitors' Bureau", flav=[('CULTURE', 4), ('GOLD', 3)],
  g=15, c=10, hap=1, spec={ENV: 1}, props=[(TOU, 20)],
  ptype='extra',
  pedia="On 5 July 1841 Thomas Cook took some five hundred people by train from Leicester to a temperance meeting in "
        "Loughborough, and the organised tour was born. Tourism in orbit faced a harder obstacle than distance: "
        "habitats drift apart in speech within a few generations, and visitors from Earth arrive speaking dozens of "
        "languages. With universal translation the barrier falls. The bureau lends every visitor an interpreter in "
        "the ear, books berths, guides and spin-gravity acclimatisation, and keeps a quiet watch on those who "
        "wander into the machinery.",
  strategy="Culture, gold, happiness and tourism from welcomed visitors, and an Envoy slot. Build it where "
           "travellers arrive.",
  src="Thomas Cook's first excursion, Leicester to Loughborough, 5 July 1841, about 500 passengers (Wikipedia "
      "'Thomas Cook').",
  icon="A friendly desk under a sign with speech bubbles in many scripts, a visitor receiving a small earpiece from "
       "a clerk. Warm orange, cream, sky blue.")

B(key='LUNAR_MATERIALS_EXCHANGE', kind='REG', tech='TECH_LUNAR_TRADE', adv='ADVISOR_ECONOMY',
  name='Lunar Materials Exchange', flav=[('GOLD', 5)],
  g=30, mod=('trm', 3),
  ptype='extra',
  pedia="The Apollo crews brought home 382 kilograms of the Moon and found it to be nearly half oxygen by weight, "
        "bound in rock, with silicon, iron, aluminium and titanium in most of the rest. Once lunar trade is "
        "regular, those elements have prices, and a habitat that buys shielding, glass and oxygen from the Moon "
        "wants to know tomorrow's price as well as today's. The exchange trades lunar materials for present and "
        "future delivery, lets the mines sell next year's output before it is dug, and is the first place in a "
        "habitat to feel a strike on the far side.",
  strategy="Gold and a small increase in the income of the city's trade routes. Worth building in any city that "
           "trades with the Moon or its neighbours.",
  src="Apollo 11-17 returned 382 kg of lunar samples (NASA Lunar Sample Laboratory); regolith about 40-45 percent "
      "oxygen by mass (Lunar Sourcebook, 1991).",
  icon="A trading board of glowing price tiles, each marked with a small symbol for oxygen, glass, iron and "
       "titanium, in front of a large grey Moon. Silver grey, white, gold numerals.")

B(key='HARBOUR_COMMONS_BOARD', kind='REG', tech='TECH_HZ_COMMONS_GOVERNANCE', adv='ADVISOR_ECONOMY',
  name='Harbour Commons Board', flav=[('GOLD', 4), ('GROWTH', 2)],
  g=20, hap=1, maint=-5, props=[(CRI, -10)],
  ptype='extra',
  pedia="Elinor Ostrom, who received the economics Nobel prize in 2009, showed that people can govern a shared "
        "resource without either a state owner or private plots. One of her cases was the fishers of Alanya in "
        "Turkey, who drew lots for the fishing spots each season and rotated through them day by day. A "
        "habitat's harbour is such a commons: berths, approach windows and hours at the docks. The board is elected by those who use the harbour, allocates berths in the same rotating way, and "
        "fines the reckless.",
  strategy="Gold, a little happiness, lower maintenance and less crime in a harbour run by its users. A sound "
           "building for every orbital city.",
  src="E. Ostrom, Governing the Commons (1990), the Alanya inshore fishery (after F. Berkes, 1986); Nobel Memorial "
      "Prize in Economic Sciences 2009.",
  icon="A round table with a bowl of numbered tokens being drawn by several hands, a docking ring with numbered "
       "berths drawn on the wall behind. Sea green, wood brown, white tokens.")

# ------------------------------------------------------------------------------------------------ Transhuman
B(key='INTERPLANETARY_STANDARDS_OFFICE', kind='NW', tech='TECH_PLANETARY_TRADE', adv='ADVISOR_ECONOMY',
  name='Interplanetary Standards Office', flav=[('GOLD', 7), ('SCIENCE', 3)],
  g=80, r=20, mod=('ftrm', 8), gp=2, req=['BUILDING_HZ_ORBITAL_ASSAY_OFFICE'],
  gbec=[('BUILDING_HZ_ORBITAL_ASSAY_OFFICE', (3, 0, 0, 0))],
  ptype='extra',
  pedia="On 20 May 1875 seventeen nations signed the Metre Convention in Paris and set up a common bureau to keep "
        "the standards of length and mass. For more than a century the kilogram was a cylinder of platinum and "
        "iridium in a vault near Paris; in 2019 it was redefined through Planck's constant, a quantity that is the "
        "same on any world. Interplanetary trade made that change matter. The standards office certifies the "
        "scales, clocks and meters of the habitats, so that a tonne of water bought at Saturn is a tonne at the "
        "Moon.",
  strategy="A National Wonder of trade: gold and research, more income from trade routes with foreign cities, Great "
           "Merchant points, and more gold from every Orbital Assay Office you own. Needs an Orbital Assay Office "
           "in the city.",
  src="Metre Convention, Paris, 20 May 1875, 17 signatory states; International Prototype Kilogram (Sevres) 1889 to "
      "2019; SI redefinition through the Planck constant in force 20 May 2019 (BIPM).",
  icon="A gleaming cylinder kilogram standard under a glass bell jar, with a ringed planet reflected in the glass. "
       "Platinum silver, deep blue, gold.",
  splash="A bright vaulted laboratory in orbit: in the centre a glass case holding a set of reference weights and an "
         "atomic clock, around it inspectors calibrating scales brought from many habitats, and through a round "
         "window the rings of Saturn and the crescent of the Moon on opposite sides.")

B(key='CYCLER_CHANDLERY', kind='REG', tech='TECH_HZ_CYCLER_ORBITS', adv='ADVISOR_ECONOMY',
  name='Cycler Chandlery', flav=[('GOLD', 5)],
  g=30, s=5, routes=1,
  ptype='real',
  pedia="A ship chandler supplied a vessel in port with whatever the voyage would need: rope, lamp oil, biscuit, tar "
        "and spare canvas. In 1985 Buzz Aldrin described a ship that never comes into port at all: a cycler on an "
        "orbit that swings past the Earth and Mars again and again, met by small taxis as it passes. Everything it "
        "consumes - water, food, spare parts - must be sold to it on the fly, and the date of every encounter is "
        "known years ahead. The cycler chandlery is the habitat's supplier to the passing ships. It bids for their "
        "provisioning contracts, packs each order into the tight loads a taxi can carry, and keeps every cycler's "
        "manifests on its books, which tells the city a good deal about who travels and what they carry.",
  strategy="Gold, a little espionage from the cyclers' manifests, and one more trade route; routes pay only in a "
           "city joined to other cities by trajectory routes. The Express Liner Berth of the Stellar era needs it.",
  src="Aldrin cycler, E. E. Aldrin 1985 (Wikipedia 'Mars cycler'; live tech text of Cycler Orbits). The ship "
      "chandler's trade: general history. Review r9: replaces the Cycler Packet Office (berths, mails and taxis), "
      "a repeat of the live Cycler Berth, Cycler Taxi Port and The Aldrin Cyclers.",
  icon="A crowded chandler's counter with coiled cable, water canisters and labelled crates of spare parts, a chart "
       "on the wall of an orbit looping past a blue and a red planet. Brass, canvas brown, navy blue.")

B(key='TRAJECTORY_BREEDING_OFFICE', kind='REG', tech='TECH_ARTIFICIAL_EVOLUTION', adv='ADVISOR_ECONOMY',
  name='Trajectory Breeding Office', flav=[('GOLD', 4), ('SCIENCE', 3)],
  g=25, r=15, p=5, mod=('trm', 3),
  ptype='extra',
  pedia="In 1975 John Holland set out how to solve problems by evolution: a population of candidate answers is "
        "scored, the best are crossed and mutated, and the process repeats. NASA flew an antenna shaped this way "
        "on its Space Technology 5 satellites in 2006, and trajectory designers have competed with evolved "
        "methods since the European Space Agency's first trajectory contest in 2005. The breeding office applies the method "
        "to commerce: it evolves the routes, launch windows and gravity assists that move a habitat's freight for "
        "the least fuel, and sells its best schedules to other cities.",
  strategy="Gold, research and a little production, and a small increase in the income of trade routes. Good in "
           "any city with several routes.",
  src="J. H. Holland, Adaptation in Natural and Artificial Systems (1975); NASA ST5 evolved antenna, launched March "
      "2006; ESA Global Trajectory Optimisation Competition, first held 2005 by the Advanced Concepts Team.",
  icon="A family tree of branching orbit curves, the best branch glowing gold and ending at a small planet. "
       "Black, pale green branches, gold.")

B(key='FREE_FALL_RESORT', kind='REG', tech='TECH_WEIGHTLESS_FLIGHT', adv='ADVISOR_CULTURE',
  name='Free-Fall Resort', flav=[('CULTURE', 5), ('GOLD', 3)],
  g=30, c=15, hap=2, hea=1, props=[(TOU, 25)],
  ptype='extra',
  pedia="Since the 1950s aircraft flying parabolic arcs have given people about twenty-five seconds of "
        "weightlessness at a time, and almost all of them asked for more. A free-fall resort sells it by the week. "
        "Its rooms are padded spheres at the habitat's axis; its pools are globes of water held in nets, entered "
        "with a push and a held breath; its restaurants serve food in bites that float, and its dances use all "
        "three dimensions. Physicians limit stays, because bone and muscle begin to weaken, which only "
        "makes the place more exclusive.",
  # review r9: "Guests learn to fly with small wings" removed (the live Axial Park is the wing-flying park)
  strategy="Culture, gold, happiness, health and tourism. The Variable-Gravity Resort and the Office of the "
           "Planetary Tour need one in their city, and that Office gives every Free-Fall Resort of yours more gold "
           "and culture.",
  src="Parabolic flights give about 20-25 s of weightlessness per parabola, flown since the 1950s (NASA reduced "
      "gravity program; Wikipedia 'Reduced-gravity aircraft').",
  icon="A guest floating in a padded spherical room beside a wobbling globe of water held in a net. Turquoise "
       "water, soft peach walls, white.")

B(key='FIELD_LIFT_HIRE_DEPOT', kind='REG', tech='TECH_ANTI_GRAVITY_FIELDS', adv='ADVISOR_ECONOMY',
  name='Field-Lift Hire Depot', flav=[('GOLD', 4), ('PRODUCTION', 3)],
  g=30, p=10, spec={MER: 1},
  ptype='extra',
  pedia="In 1997 physicists at Nijmegen floated a live frog inside a powerful magnet: water and flesh are weakly "
        "repelled by a strong enough field, and nothing else is needed. What the age called anti-gravity fields "
        "were the industrial heirs of that trick, superconducting frames and engineered magnetic fields strong "
        "enough to float a hundred tonnes a hand's width off a deck. Few builders can afford such rigs, so they "
        "rent them. The hire depot keeps the city's lifting frames, sends them with their crews to any yard or deck "
        "that has a heavy load to move, and charges by the hour.",
  strategy="Gold, production and a Merchant slot from lifting gear hired out to the city's builders. Build it in a "
           "city that builds a great deal.",
  src="M. V. Berry and A. K. Geim, 'Of flying frogs and levitrons', European Journal of Physics 18 (1997): a live "
      "frog levitated in a 16 T solenoid at Nijmegen. Review r9: replaces the Field-Lift Freight Hall, which "
      "repeated this batch's own Container Levitation Yard (maglev cargo handling).",
  icon="A row of flat glowing lifting frames parked in a depot bay, one carrying a huge steel girder floating a "
       "little above the floor, a clerk with a hire ledger. Steel grey, blue field glow, orange tags.")

B(key='BEAMED_VISITORS_HALL', kind='REG', tech='TECH_MIND_UPLOADING', adv='ADVISOR_CULTURE',
  name="Beamed Visitors' Hall", flav=[('CULTURE', 4), ('GOLD', 3)],
  g=30, c=10, hap=1, props=[(TOU, 20)],
  ptype='extra',
  pedia="Marvin Minsky's essay of 1980 made the word telepresence known: working through a distant robot as if one "
        "were there. Once minds can be copied, the idea goes further: a traveller sends a copy of themselves across the "
        "system at the speed of light, lives a week in a rented body, and is merged back on the return. The hall "
        "receives such visitors. It keeps bodies of many sizes ready, checks every arriving mind against its "
        "sender's consent, and returns each guest's memories before the body is made ready for the next. Visitors "
        "who travel as light spend freely, having nothing to carry home.",
  strategy="Gold, culture, a little happiness and tourism from travellers who arrive as signals. Good in any city "
           "that has visitors.",
  src="M. Minsky, 'Telepresence', Omni, June 1980 (Minsky credits the word to Patrick Gunkel, so 'made known', "
      "not 'coined': mit.edu copy of the essay).",
  icon="A row of upright pods holding sleeping synthetic bodies, one opening as a beam of light enters it from "
       "above. Pearl white, violet light.")

B(key='CONTAINER_LEVITATION_YARD', kind='REG', tech='TECH_FRICTIONLESS_FLIGHT', adv='ADVISOR_ECONOMY',
  name='Container Levitation Yard', flav=[('GOLD', 4), ('PRODUCTION', 3)],
  g=35, p=8, mod=('trm', 3), req=['BUILDING_HZ_AUTOMATED_BONDED_STORE'],
  ptype='extra',
  pedia="On 26 April 1956 the converted tanker Ideal-X sailed from Newark to Houston with 58 metal boxes on her deck, and the "
        "shipping container began to make freight cheap everywhere. Frictionless flight carries the idea to its "
        "limit. In the levitation yard containers ride superconducting tracks from berth to bonded store without "
        "touching anything; nothing wears, nothing jams, and one supervisor watches thousands of boxes glide past "
        "the window. The yard handles the cargo of a dozen neighbouring cities, and its fees are a habitat's "
        "dullest and steadiest income.",
  strategy="Gold and production and a small increase in the income of trade routes. Needs an Automated Bonded "
           "Store.",
  src="Ideal-X, Newark to Houston, 26 April 1956, 58 containers, Malcolm McLean (Wikipedia 'SS Ideal X').",
  icon="Rows of coloured shipping containers floating in neat lines above glowing rails, receding into a curved "
       "habitat hall. Red, blue and orange boxes, cyan rails.")

B(key='EXPERTISE_EXPORT_OFFICE', kind='REG', tech='TECH_KNOWLEDGE_MERCANTILISM', adv='ADVISOR_ECONOMY',
  name='Expertise Export Office', flav=[('GOLD', 4), ('SCIENCE', 3)],
  g=30, r=15, mod=('gold', 3),
  ptype='real',
  pedia="In the eighteenth century Britain tried to keep its industrial knowledge at home: skilled artisans were "
        "forbidden to emigrate and the export of textile machinery was banned, and the ban on emigration was "
        "lifted only in 1824. In 1789 Samuel Slater slipped away to America with Arkwright's spinning machines in "
        "his head and built them again from memory. Knowledge mercantilism returns to that policy with better "
        "tools: a nation sells what its people know, but on its own terms. The export office hires out the city's "
        "engineers, physicians and designers to foreign habitats as consultants who work from home across the "
        "light-lag, licenses what they may teach, and collects the fees. What the experts learn abroad comes home "
        "with them.",
  strategy="Gold, research and a slightly larger share of all gold made in the city. Good in any trading city of "
           "the Transhuman era.",
  src="British laws of 1695-1799 against the emigration of artisans and the export of machinery; emigration ban "
      "repealed 1824 (5 Geo. 4 c. 97), machinery controls to 1843 (Business History Review, 'British textile "
      "technology transmission to the United States'; Encyclopedia.com); Samuel Slater left England 1789 and "
      "rebuilt Arkwright's machines from memory, first mill December 1790 (Britannica; Spartacus Educational). "
      "Review r9: replaces the Pattern Freight Office (design licences and royalties), a repeat of the live Patent "
      "Concordat Office on the same technology.",
  icon="A traveller's case open on a desk, holding not goods but glowing blueprints and a small headset, a stamped "
       "export licence beside it. Navy blue, gold, parchment.")

B(key='LIGHTSAIL_REGATTA_CLUB', kind='REG', tech='TECH_HZ_BEAMED_PROPULSION', adv='ADVISOR_ECONOMY',
  name='Lightsail Regatta Club', flav=[('GOLD', 5), ('CULTURE', 2)],
  g=35, c=5, routes=1, props=[(TOU, 15)], bonus='BONUS_HZ_LIGHTSAIL_FILM',
  ptype='real',
  pedia="People have raced boats for as long as they have sailed them, and the first sailors of light meant to race "
        "too: for the five-hundredth anniversary of Columbus's voyage, a race of solar sails to the Moon and Mars "
        "was planned for 1992, with entries from several countries. It never flew; the first sail to cross "
        "between the planets was Japan's IKAROS, in 2010. Beamed propulsion makes such a race worth watching. "
        "Light yachts with sails of thin film ride the city's public laser beams around courses laid out among the "
        "neighbouring habitats, and a regatta week fills the port with visiting yachts, spectators and the traders "
        "who follow crowds. The club keeps the boats, the courses and the rules.",
  strategy="Gold, culture, tourism and one more trade route, which pays only in a city joined to other cities by "
           "trajectory routes. Needs Lightsail Film.",
  src="Columbus 500 Space Sail Cup, planned for 1992 with the backing of the Columbus Quincentenary Jubilee "
      "Commission, never flown (Roanoke Times 27 May 1990; Christian Science Monitor 4 Dec 1990; Nature 433 (2005) "
      "'talk of an international solar-sailing regatta'); IKAROS (JAXA), launched May 2010, first solar sail in "
      "interplanetary space (Wikipedia 'IKAROS', JAXA press release 11 June 2010). Review r9: replaces the Sail "
      "Liner Terminal, a repeat of the live Beamrider Terminal (same technology, same Forward 1984 deceleration "
      "idea, same emitter/sail-loft terminal).",
  icon="Three small yachts with huge square silver sails racing past a ring habitat, thin coloured beams of light "
       "striking the sails, a glowing finishing buoy. Silver, coral red, deep blue.")

B(key='PULSE_FREIGHTER_ROADSTEAD', kind='REG', tech='TECH_NUCLEAR_PULSE_PROPULSION', adv='ADVISOR_ECONOMY',
  name='Pulse Freighter Roadstead', flav=[('GOLD', 4), ('PRODUCTION', 3)],
  g=40, p=10, routes=1, req=['BUILDING_HZ_MAGSAIL_FREIGHT_OFFICE'],
  ptype='real',
  pedia="Project Orion, led from 1958 by Ted Taylor with Freeman Dyson among its physicists and cancelled in the "
        "mid-1960s, designed a ship driven by a series of small nuclear explosions behind a heavy pusher plate; in "
        "1959 a model propelled by chemical charges rose 56 metres. Pulse propulsion is crude, but it moves enormous masses quickly, "
        "and it is how the heavy freight of the outer system travels. Pulse ships are never let near a habitat. "
        "They wait in a roadstead, an anchorage some thousands of kilometres off, where tenders unload them and "
        "the roadstead office collects the dues and keeps the anchorage in order.",
  strategy="Gold, production and one more trade route; routes pay only in a city joined to other cities by "
           "trajectory routes. Needs a Magsail Freight Office.",
  src="Project Orion from 1958 (DARPA sponsorship July 1958), cancelled 1964/65 (sources differ), General Atomics, T. B. Taylor and F. J. Dyson; 1959 'Hot Rod' model flight to about "
      "56 m on chemical charges (G. Dyson, Project Orion, 2002; Wikipedia 'Project Orion (nuclear propulsion)').",
  icon="A massive blunt freighter with a round pusher plate at its stern, waiting far off a small habitat, a tender "
       "craft between them. Dark steel, orange warning stripes, black.")

# ------------------------------------------------------------------------------------------------ Stellar
B(key='LOOP_FREIGHT_WHARF', kind='REG', tech='TECH_HZ_LAUNCH_LOOPS', adv='ADVISOR_ECONOMY',
  name='Loop Freight Wharf', flav=[('GOLD', 5), ('PRODUCTION', 3)],
  g=50, p=15, routes=1, req=['BUILDING_HZ_AUTOMATED_BONDED_STORE'],
  ptype='real',
  pedia="In 1981 Keith Lofstrom described the launch loop: an iron belt racing inside a sheath around a "
        "loop some two thousand kilometres long, its momentum holding the upper run about eighty kilometres above "
        "the ground, so that payloads riding magnetically along it reach orbital speed and more on electricity "
        "alone. Once such loops stand on Earth, cargo leaves the planet for the price of power, and freight bound "
        "for the habitats comes up in steady streams of small capsules. The loop wharf catches and sorts them, "
        "settles the shippers' accounts, and sends the capsules back down empty.",
  strategy="Gold, production and one more trade route; routes pay only in a city joined to other cities by "
           "trajectory routes. Needs an Automated Bonded Store.",
  src="K. Lofstrom, launch loop (1981 proposal; 'The Launch Loop', AIAA paper 85-1368, 1985): about 2,000 km long, "
      "upper run about 80 km high.",
  icon="A stream of small capsules arriving one after another along a dotted arc from Earth into a net-like catcher "
       "on a habitat dock. Blue Earth, orange capsules, white net.")

B(key='PASSENGER_EXCHANGE_CONCOURSE', kind='REG', tech='TECH_LAUNCH_ARCOLOGY', adv='ADVISOR_CULTURE',
  name='Passenger Exchange Concourse', flav=[('GOLD', 4), ('CULTURE', 4)],
  g=50, c=15, hap=2, spec={MER: 2}, props=[(TOU, 25)], req=['BUILDING_HZ_SPACEPLANE_ARRIVALS_HALL'],
  ptype='extra',
  pedia="When Grand Central Terminal opened in New York in 1913 it was built on the conviction that a station is a "
        "public room, not a shed. A launch arcology - a city grown around its launchers - carries that conviction "
        "into space. The concourse is where passengers from every line change ships: a hall kilometres long under "
        "a vault of spin gravity, with hotels, markets and theatres for those whose connection leaves next week. "
        "Many never board their onward ship. Half the concourse's shops are run by travellers who stayed.",
  strategy="Gold, culture, happiness, tourism and two Merchant slots. Needs a Spaceplane Arrivals Hall.",
  src="Grand Central Terminal opened 2 February 1913 (Wikipedia 'Grand Central Terminal').",
  icon="A vast vaulted hall curving upward, crowds of travellers under a great departures board, a huge round "
       "window full of stars at the far end. Warm marble cream, gold light, starry blue.")

B(key='RECLAIMED_GOODS_EXCHANGE', kind='REG', tech='TECH_CLOSED_ECONOMIES', adv='ADVISOR_ECONOMY',
  name='Reclaimed Goods Exchange', flav=[('GOLD', 4), ('PRODUCTION', 3)],
  g=45, p=15, hea=1, mod=('gold', 3), req=['BUILDING_HZ_CARBON_WHARF'],
  ptype='extra',
  pedia="In 2023 the water system of the International Space Station reached a recovery of about 98 percent of the "
        "water its crews used, sweat and urine included. A closed economy applies the same discipline to everything: no object is "
        "thrown away, only sold back. The exchange is the market of that loop. It buys worn tools, old hull plate, "
        "spent catalysts and outdated machines by weight and by kind, grades them, and sells them on to the "
        "fabricators who will remake them. Its traders know the history of half the metal in the city.",
  strategy="Gold, production, a little health and a slightly larger share of all gold made in the city. Needs a "
           "Carbon Wharf.",
  src="ISS Environmental Control and Life Support System reached about 98 percent water recovery, June 2023 (NASA).",
  icon="Bins of sorted scrap - gears, plates, cables - on a market floor under price tags, with a circular arrow "
       "symbol above them. Copper, steel grey, green arrow.")

B(key='OFFICE_OF_THE_PLANETARY_TOUR', kind='NW', tech='TECH_FUSION_SPACECRAFT', adv='ADVISOR_CULTURE',
  name='Office of the Planetary Tour', flav=[('CULTURE', 6), ('GOLD', 6)],
  g=110, c=60, hap=3, props=[(TOU, 35)], gp=3, req=['BUILDING_HZ_FREE_FALL_RESORT'],
  gbec=[('BUILDING_HZ_FREE_FALL_RESORT', (3, 0, 2, 0))],
  ptype='real',
  pedia="In the mid-1960s Gary Flandro, a graduate student working at the Jet Propulsion Laboratory, found that the "
        "outer planets would line up in the late 1970s so that one probe could visit them all, an alignment that "
        "recurs only about every 175 years; his first report on it appeared in 1965. Voyager 2 made that grand tour, passing Jupiter, Saturn, Uranus and Neptune between 1979 "
        "and 1989. With fusion ships the tour no longer waits for the planets: a traveller can see the rings of "
        "Saturn, the ice of Europa and the sunrise over Mercury within a year. The office plans and licenses these "
        "voyages for the whole nation and has made the tour the education of a generation.",
  strategy="A National Wonder of travel: much gold and culture, happiness, tourism, Great Merchant points, and more "
           "gold and culture from every Free-Fall Resort you own. Needs a Free-Fall Resort in the city.",
  src="Flandro's discovery: 1964 (Wikipedia 'Gary Flandro', summer student) or 1965 (Caltech alumni award, PBS) - "
      "text says 'mid-1960s'; first report JPL Space Programs Summary 37-35, 31 Oct 1965, and 'Fast reconnaissance "
      "missions to the outer solar system utilizing energy derived from "
      "the gravitational field of Jupiter' (Astronautica Acta 1966); alignment every 175 years; Voyager 2 flybys "
      "Jupiter 1979, Saturn 1981, Uranus 1986, Neptune 1989 (NASA JPL).",
  icon="A travel poster emblem: a fusion liner sweeping past a ringed planet, with a curved ribbon of small planet "
       "symbols beneath. Sunset orange, deep teal, cream.",
  splash="The panoramic window lounge of a fusion liner sliding past Saturn: elegantly dressed travellers in "
         "silhouette against the vast tilted rings, a guide pointing out a small icy moon, and the liner's long "
         "radiator fins glowing faintly outside.")

B(key='QUANTUM_MONEY_MINT', kind='REG', tech='TECH_TELEPORTATION', adv='ADVISOR_ECONOMY',
  name='Quantum Money Mint', flav=[('GOLD', 5), ('ESPIONAGE', 2)],
  g=55, s=15, props=[(CRI, -20)], req=['BUILDING_HZ_TIME_FREQUENCY_EXCHANGE'],
  ptype='real',
  pedia="Around 1970 Stephen Wiesner proposed banknotes that cannot be forged: each would carry particles of light "
        "in quantum states that no counterfeiter can measure without disturbing them, so that only the issuing "
        "bank, knowing how they were prepared, can check them. His paper was published in 1983 and founded "
        "quantum cryptography; quantum teleportation, proposed ten years later, showed how such states can be "
        "passed between distant places without being read, though never faster than light. The mint issues the "
        "city's quantum money and verifies it by teleported checks, so that a payment made at Neptune is as "
        "certain as one made across the counter.",
  strategy="Gold, espionage and much less crime: money that cannot be forged. Needs a Time and Frequency "
           "Exchange.",
  src="S. Wiesner, 'Conjugate Coding', written about 1970, published SIGACT News 15 (1983); C. H. Bennett et al., "
      "quantum teleportation, Physical Review Letters 70 (1993).",
  icon="A coin-like disc of glowing light with a tiny wave symbol at its centre, held in tongs inside a dark mint "
       "press. Gold, violet glow, black.")

B(key='EXPRESS_LINER_BERTH', kind='REG', tech='TECH_ACNP_PROPULSION', adv='ADVISOR_ECONOMY',
  name='Express Liner Berth', flav=[('GOLD', 5), ('CULTURE', 2)],
  g=50, c=10, hap=1, routes=1, req=['BUILDING_HZ_CYCLER_CHANDLERY'],
  ptype='extra',
  pedia="In the 1990s physicists at Pennsylvania State University studied antimatter-catalysed nuclear pulse "
        "propulsion, in which a small dose of antiprotons triggers fission and fusion in a pellet: the push of a "
        "pulse ship with a tiny fraction of its bulk. It made fast passenger travel between the planets "
        "affordable. Express liners cross from the Moon to Mars in weeks, carrying the mail, the urgent and the "
        "rich. Their berth is the most guarded part of a habitat's port, because of the antimatter traps aboard, "
        "and the most crowded, because of everyone else.",
  strategy="Gold, culture, a little happiness and one more trade route; routes pay only in a city joined to other "
           "cities by trajectory routes. Needs a Cycler Chandlery; the Guild of Harbour Pilots needs one.",
  src="Antimatter-catalysed micro-fission/fusion (ACMF) and ICAN studies, Penn State University, G. A. Smith, "
      "R. A. Lewis et al., 1990s (Wikipedia 'Antimatter-catalyzed nuclear pulse propulsion').",
  icon="A sleek white liner nosing into a berth ringed with red warning lights, a small glowing magnetic trap "
       "symbol on its hull. White, red, deep black.")

B(key='VARIABLE_GRAVITY_RESORT', kind='REG', tech='TECH_GRAVITY_CONTROL', adv='ADVISOR_CULTURE',
  name='Variable-Gravity Resort', flav=[('CULTURE', 5), ('GOLD', 3)],
  g=45, c=20, hap=3, hea=2, props=[(TOU, 30)], req=['BUILDING_HZ_FREE_FALL_RESORT'],
  ptype='extra',
  pedia="In the 1960s Ashton Graybiel's slow rotation room at Pensacola showed that people could adapt to living in "
        "a turning room, if it turned slowly enough, and spin has set the weight of every habitat since. Gravity "
        "control frees a resort from the radius of its hull. Each of its halls is held at a different weight: one "
        "at the Moon's sixth of a gravity for dancing, one at the weight of Mars for climbing, one at full Earth "
        "gravity where visitors from the planets come to feel at home and residents come to train. Guests walk "
        "from hall to hall and choose their weight by the day.",
  strategy="Culture, gold, happiness, health and much tourism. Needs a Free-Fall Resort.",
  src="A. Graybiel, Pensacola Slow Rotation Room experiments, US Naval School of Aviation Medicine, 1960s "
      "(Wikipedia 'Artificial gravity').",
  icon="Three nested rings of different sizes spinning around one axis, tiny figures dancing on the smallest, "
       "climbing on the middle one, walking on the largest. Rose, amber and blue rings on black.")

B(key='GUILD_OF_HARBOUR_PILOTS', kind='NW', tech='TECH_ANTIMATTER_ROCKETS', adv='ADVISOR_ECONOMY',
  name='Guild of Harbour Pilots', flav=[('GOLD', 6), ('PRODUCTION', 4)],
  g=120, p=30, mod=('trm', 8), gp=2, req=['BUILDING_HZ_EXPRESS_LINER_BERTH'],
  gbec=[('BUILDING_HZ_EXPRESS_LINER_BERTH', (5, 0, 0, 0))],
  ptype='extra',
  pedia="In 1514 Henry VIII chartered a guild of mariners at Deptford, who had asked to regulate the pilots of the "
        "Thames, and harbours have trusted their approaches to licensed pilots ever since. Antimatter "
        "rockets brought the need back with force. A ship arriving at hundreds of kilometres a second, with "
        "antimatter in magnetic traps aboard, may not approach a city on its own reckoning. The guild trains, "
        "examines and licenses the pilots who take the conn for the last thousand kilometres, keeps the approach "
        "lanes and beacons, and answers for every berth in the nation.",
  strategy="A National Wonder of shipping: much gold and production, more income from every trade route of the "
           "city, Great Merchant points, and more gold from every Express Liner Berth you own. Needs an Express "
           "Liner Berth in the city.",
  src="Trinity House, chartered by Henry VIII on 20 May 1514 as a guild of mariners at Deptford Strond (Wikipedia "
      "'Trinity House').",
  icon="A heraldic badge: a ship's wheel encircling a small star-shaped beacon, with crossed pilot flags behind. "
       "Navy blue, gold, white.",
  splash="A pilot boat with a bright beacon on its mast leading a huge antimatter liner along a lane of lit buoys "
         "toward a habitat harbour, the pilot visible in a domed cockpit, the Sun a small hard star behind.")


# ======================================================================================================== EMIT
def tech_row(t):
    return SLOTS[t]


def cost(e):
    return COSTS[tech_row(e['tech'])['cost_col']][e['kind']]


def era(e):
    return tech_row(e['tech'])['era']


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def commerce_list(vals):
    return [('iCommerce', x) for x in trim(vals)]


def building_xml(e):
    t = 'BUILDING_HZ_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in ORBITAL]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] == 'NW':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + e['key']))
    L.append(('fVisibilityPriority', 1))
    L.append(('PrereqTech', e['tech']))
    if e.get('bonus'):
        L.append(('Bonus', e['bonus']))
    if e.get('req'):
        L.append(('PrereqInCityBuildings', [('BuildingType', b) for b in e['req']]))
    sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1)}[e['kind']]
    L += [('iCost', cost(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 10000)]
    if e.get('hap'):
        L.append(('iHappiness', e['hap']))
    if e.get('hea'):
        L.append(('iHealth', e['hea']))
    if e.get('maint'):
        L.append(('iMaintenanceModifier', e['maint']))
    if e.get('routes'):
        L.append(('iTradeRoutes', e['routes']))
    mod = e.get('mod')
    if mod and mod[0] == 'trm':
        L.append(('iTradeRouteModifier', mod[1]))
    if mod and mod[0] == 'ftrm':
        L.append(('iForeignTradeRouteModifier', mod[1]))
    if e.get('p'):
        L.append(('YieldChanges', [('iYield', 0), ('iYield', e['p'])]))
    com = [e.get('g', 0), e.get('r', 0), e.get('c', 0), e.get('s', 0)]
    if any(com):
        L.append(('CommerceChanges', commerce_list(com)))
    if mod and mod[0] == 'gold':
        L.append(('CommerceModifiers', commerce_list([mod[1]])))
    if e.get('spec'):
        L.append(('SpecialistCounts', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)])
                                       for s, n in sorted(e['spec'].items())]))
    if e.get('gbec'):
        L.append(('GlobalBuildingExtraCommerces',
                  [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce_list(c))])
                   for b, c in e['gbec']]))
    if e.get('props'):
        L.append(('PropertyManipulators',
                  [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', pr),
                                       ('iAmountPerTurn', v)]) for pr, v in e['props']]))
    if e.get('gp'):
        L += [('GreatPeopleUnitType', 'UNIT_MERCHANT'), ('iGreatPeopleRateChange', e['gp'])]
    L.append(('iAsset', {'NW': 10, 'REG': 4}[e['kind']]))
    L.append(('Flavors', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in e['flav']]))
    if e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def check_text(s, where):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as ex:
        raise SystemExit('non-ASCII in %s: %r' % (where, s[max(0, ex.start - 20):ex.start + 20]))
    for ch in '%<>&':
        if ch in s:
            raise SystemExit('forbidden character %r in %s' % (ch, where))


def summary(e):
    eff = []
    names = ('gold', 'research', 'culture', 'espionage')
    for k, nm in zip('grcs', names):
        if e.get(k):
            eff.append('+%d %s' % (e[k], nm))
    if e.get('p'):
        eff.append('+%d production' % e['p'])
    if e.get('hap'):
        eff.append('+%d happy' % e['hap'])
    if e.get('hea'):
        eff.append('+%d health' % e['hea'])
    if e.get('routes'):
        eff.append('+%d trade route' % e['routes'])
    mod = e.get('mod')
    if mod:
        eff.append({'gold': '+%d percent gold', 'trm': '+%d percent trade route yield',
                    'ftrm': '+%d percent foreign trade route yield'}[mod[0]] % mod[1])
    if e.get('maint'):
        eff.append('maintenance %d percent' % e['maint'])
    for s, n in sorted(e.get('spec', {}).items()):
        eff.append('%d %s slot%s' % (n, s.replace('SPECIALIST_', '').replace('HZ_', '').lower(), 's' if n > 1 else ''))
    for pr, v in e.get('props', []):
        eff.append('%s %+d per turn' % (pr.replace('PROPERTY_', '').lower(), v))
    if e.get('gp'):
        eff.append('%d Great Merchant points' % e['gp'])
    for b, c in e.get('gbec', []):
        eff.append('every %s you own +%s' % (name_of(b), ' +'.join('%d %s' % (v, nm) for v, nm in zip(c, names) if v)))
    if e.get('bonus'):
        eff.append('needs %s' % e['bonus'].replace('BONUS_HZ_', '').replace('_', ' ').title())
    for b in e.get('req', []):
        eff.append('needs %s' % name_of(b))
    return '; '.join(eff)


def name_of(t):
    for e in BLD:
        if 'BUILDING_HZ_' + e['key'] == t:
            return e['name']
    return t.replace('BUILDING_HZ_', '').replace('_', ' ').title()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)
    print('wrote %s (%d bytes)' % (os.path.relpath(path, BE), len(text)))


def main():
    keys = [e['key'] for e in BLD]
    assert len(keys) == len(set(keys)), 'duplicate key'
    for e in BLD:
        assert e['tech'] in SLOTS, e['key']
        for f in ('name', 'pedia', 'strategy', 'icon', 'src'):
            check_text(e[f], e['key'] + ' ' + f)
        if e.get('splash'):
            check_text(e['splash'], e['key'] + ' splash')
        n = len(e['pedia'].split())
        lo, hi = (90, 160) if e['ptype'] == 'real' else (60, 110)    # ROUND9_GUIDE 5 "Texts"
        assert lo <= n <= hi, '%s: pedia %d words, %s wants %d-%d' % (e['key'], n, e['ptype'], lo, hi)
    order = sorted(BLD, key=lambda e: (tech_row(e['tech'])['cost_col'], tech_row(e['tech'])['x'], e['key']))

    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch BE (round 9 "Firmament", Harbours): trade, freight, finance, travel and tourism '
         'for orbital cities - %d ordinary buildings and %d National Wonders. Generated by '
         'HorizonsDev/staging/BE/_work/gen_be.py - do not edit by hand. -->'
         % (sum(1 for e in BLD if e['kind'] == 'REG'), sum(1 for e in BLD if e['kind'] == 'NW')),
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         '\t<BuildingInfos>']
    for e in order:
        x += building_xml(e)
    x += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BE, 'Modules', 'Horizons', 'Horizons_BE_CIV4BuildingInfos.xml'), '\n'.join(x))

    g = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in order:
        t = 'BUILDING_HZ_' + e['key']
        for suf, val in (('', e['name']), ('_PEDIA', e['pedia']), ('_STRATEGY', e['strategy'])):
            g += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_%s%s</Tag>' % (t, suf), '\t\t<English>%s</English>' % val, '\t</TEXT>']
    g += ['</Civ4GameText>', '']
    write(os.path.join(BE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BE_CIV4GameText.xml'), '\n'.join(g))

    art = ['id\tkind\tsubject\tbrief']
    for e in order:
        aid = 'hz_' + e['key'].lower()
        art.append('\t'.join([aid, 'icon', e['name'], e['icon']]))
        if e.get('splash'):
            art.append('\t'.join([aid, 'splash', e['name'], e['splash']]))
    write(os.path.join(BE, 'art_BE.tsv'), '\n'.join(art) + '\n')

    head_path = os.path.join(HERE, 'notes_head.md')
    head = io.open(head_path, encoding='ascii').read() if os.path.exists(head_path) else '# Batch BE "Harbours"\n'
    tab = ['| # | building | class | era | technology (cost col) | cost | effect |', '|---|---|---|---|---|---|---|']
    for i, e in enumerate(order, 1):
        r = tech_row(e['tech'])
        tab.append('| %d | %s | %s | %s | %s (%d) | %d | %s |' % (i, e['name'], e['kind'], r['era'], r['name'],
                                                                r['cost_col'], cost(e), summary(e)))
    src = ['| building | text | sources of the facts in its pedia |', '|---|---|---|']
    for e in order:
        src.append('| %s | %s, %d words | %s |' % (e['name'], 'real proposal' if e['ptype'] == 'real' else
                                                    'extrapolated', len(e['pedia'].split()), e['src']))
    write(os.path.join(BE, 'notes_BE.md'), head.rstrip() + '\n\n## The buildings (generated by gen_be.py)\n\n' +
          '\n'.join(tab) + '\n\n## Sources (generated)\n\n' + '\n'.join(src) + '\n')
    print('%d buildings (%d NW)' % (len(BLD), sum(1 for e in BLD if e['kind'] == 'NW')))


if __name__ == '__main__':
    main()
