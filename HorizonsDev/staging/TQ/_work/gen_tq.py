# -*- coding: utf-8 -*-
"""gen_tq.py - single source of truth for Horizons batch TQ (round 7 "Tapestry", thread "the Keel": ships and the sea).

ONE table (TECHS + B below) holds every name, number and text. Writes, relative to the batch folder (parent of _work):
    techs_TQ.tsv
    Modules/Horizons/Horizons_TQ_CIV4BuildingInfos.xml
    XML/GameText/Modules/Horizons/Horizons_TQ_CIV4GameText.xml   (technology texts included)
    art_TQ.tsv, rehome_TQ.tsv, gp_names_TQ.tsv, hints_TQ.json
Run:  python gen_tq.py          (then python verify_tq.py and tools\\hz_validate.py staging\\TQ)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BATCH = 'TQ'

OC, MS, LS = 'TECH_HZ_OUTRIGGER_CANOES', 'TECH_HZ_MONSOON_SAILING', 'TECH_HZ_LATEEN_SAIL'
FRS, OCE, CON = 'TECH_HZ_FULL_RIGGED_SHIPS', 'TECH_HZ_OCEANOGRAPHY', 'TECH_HZ_CONTAINERIZATION'
# cost columns from content\r7\TECH_PLAN_R7.tsv (cost_col) -> house cost table (survey\house_cost_rule.txt)
COSTCOL = {OC: 14, MS: 36, LS: 42, FRS: 51, OCE: 63, CON: 76}
TABLE = {14: 80, 36: 243, 42: 300, 51: 410, 63: 655, 76: 1130}      # base (ordinary) cost at that column
MULT = {'B': 1, 'NW': 2, 'WW': 6}

PORTS = ['BUILDING_HARBOR', 'BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT',
         'BUILDING_OCEAN_ADMINISTRATION']
YARDS = ['BUILDING_SHIPYARD', 'BUILDING_DRYDOCK', 'BUILDING_NAVAL_YARD']
SEAFOOD = ['BONUS_FISH', 'BONUS_CRAB', 'BONUS_CLAM', 'BONUS_SHRIMP', 'BONUS_LOBSTER']

# ============================================================================================ TECHNOLOGIES
TECHS = [
    dict(type=OC, name='Outrigger Canoes', advisor='ADVISOR_GROWTH',
         flavors='FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:2;FLAVOR_MILITARY:2', effects='bGoodyTech:1',
         quote_source='Antonio Pigafetta, account of the first voyage round the world, on the outrigger canoes of the '
                      'Mariana Islands (the Ladrones), March 1521; translated by James Alexander Robertson in Blair and '
                      'Robertson, The Philippine Islands 1493-1898, vol. 33 (1906), Project Gutenberg ebook 42884',
         quote='"At the side opposite the sail, they have a large piece of wood pointed at the top, with poles laid '
               'across it and resting on the water, in order that the boats may sail more safely." - Antonio Pigafetta',
         pedia="An outrigger is a float or a second hull fixed to the side of a canoe by cross-booms, so that a narrow "
               "hull can carry a sail without capsizing. It belongs to the Austronesian peoples of Island Southeast "
               "Asia, whose expansion out of Taiwan began around 3000 BC. Their canoes, hollowed out of logs as the "
               "first boat builders had always done, carried a triangular crab claw sail of plaited matting between "
               "two spars; scholars now think the double-hulled canoe came first and the single outrigger grew out of "
               "it. In such craft families crossed open water with pigs, dogs, chickens and planting stock. Their "
               "descendants settled Madagascar in the west and the farthest islands of Polynesia in the east, the last "
               "of them, Hawaii, Rapa Nui and Aotearoa, between about a thousand and seven hundred years ago - before "
               "the sixteenth century no language family was spoken across so much of the globe. The sailing craft of "
               "every later age begins with the lesson these canoes taught: a hull must be stable before it can be "
               "driven by the wind.",
         strategy="Brings the Canoe House, where boats are built and sailors trained, and may be found in a goody hut. "
                  "Coastal and island starts should take it early."),
    dict(type=MS, name='Monsoon Sailing', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_GOLD:6;FLAVOR_GROWTH:2', effects='',
         quote_source='Periplus of the Erythraean Sea (Greek, 1st century AD), section 57, translated by Wilfred H. '
                      'Schoff (1912)',
         quote='"Hippalus was the pilot who by observing the location of the ports and the conditions of the sea, '
               'first discovered how to lay his course straight across the ocean." - Periplus of the Erythraean Sea',
         pedia="In the Indian Ocean the wind keeps a calendar. From about June to September the south-west monsoon "
               "blows steadily from Africa and Arabia towards India; in the winter months the north-east monsoon "
               "blows back. Arab and Indian sailors certainly knew it long before any Greek wrote about it, but the "
               "Periplus of the Erythraean Sea, a merchant's handbook of the first century AD, credits a pilot named "
               "Hippalus with first laying a course straight across the open ocean instead of creeping along the "
               "coasts, and Pliny the Elder says the south-west wind itself was called Hippalus. Ships from Red Sea "
               "ports such as Berenike crossed with the summer wind to the pepper ports of the Malabar Coast and came "
               "home with the winter one; Pliny puts the run from Ocelis to Muziris at forty days. A papyrus of the "
               "second century records one cargo from Muziris, carried in the ship Hermapollon, worth about nine "
               "million sesterces. The crossing grew out of the spice trade and carried the drug trade that followed; "
               "Persian, Indian and later Chinese ships sailed on the same winds.",
         strategy="Opens the sea road of the spice trade: the Spice Emporium for coastal market towns and the Red Sea "
                  "port of Berenike, a wonder of foreign trade."),
    dict(type=LS, name='Lateen Sail', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', effects='',
         quote_source='Marco Polo, The Travels (dictated 1298), book 1, chapter 19, on the ships of Hormuz, translated '
                      'by Henry Yule (1871; Yule-Cordier edition 1903)',
         quote='"They have one mast, one sail, and one rudder, and have no deck, but only a cover spread over the '
               'cargo when loaded." - Marco Polo',
         pedia="The lateen is a triangular sail hung from a long yard set at a slant to the mast. It appears in the "
               "Mediterranean as early as the second century AD, became common there in the fifth century and by the "
               "sixth had largely replaced the square sail; it was the rig of the Byzantine dromon. Experiments "
               "suggest that it sailed about as well as a square sail, so its spread was probably a matter of cost "
               "and handling rather than speed. After the Muslim conquests Arab seamen took it up, it spread to the "
               "feluccas of the Nile, and from about 1500 the lateen-rigged dhow became the ship of the western "
               "Indian Ocean, sailing the monsoon routes that older square-rigged ships had opened. In the late "
               "Middle Ages northern and Iberian shipwrights adopted it as well; the caravels of the Portuguese "
               "voyages along Africa carried lateens, and the carrack kept one on its mizzen mast. The sail that "
               "began on Mediterranean coasting craft thus became part of the full-rigged ship and of the whaling "
               "fleets that followed.",
         strategy="Brings the Sail Loft, which speeds the building of ships and adds a little production and gold. "
                  "Coastal trading empires want it early."),
    dict(type=FRS, name='Full-Rigged Ships', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:3', effects='',
         quote_source='Luis de Camoes, Os Lusiadas (Lisbon, 1572), canto I, stanza 1, line 3: "Por mares nunca de '
                      'antes navegados"; literal English translation by the batch author',
         quote='"Through seas never sailed before." - Luis de Camoes, The Lusiads',
         pedia="A full-rigged ship carries square sails on three or more masts. Its ancestor, the carrack, grew up in "
               "the fourteenth and fifteenth centuries, above all in Portugal and Spain, by joining the stout hull and "
               "square sail of the northern cog to the lateen of the Mediterranean: square sails on the fore and main "
               "masts drove the ship before the wind, a lateen on the mizzen helped to steer and balance it. Such "
               "ships were big enough to carry a crew, its water and a cargo for months at sea. Columbus sailed in the "
               "carrack Santa Maria in 1492 and Vasco da Gama in the Sao Gabriel in 1497; from 1498 Portugal kept up "
               "a regular route to India round the Cape of Good Hope, a voyage of about six months, and the Victoria "
               "of Magellan's expedition was the first ship to sail round the world (1519-1522). In the middle of the "
               "sixteenth century the galleon grew out of the carrack. Ocean shipping on this scale made colonial "
               "empires possible, and it needed miles of rope and acres of canvas from the yards ashore.",
         strategy="The age of ocean shipping: the Ropewalk, the royal shipyards of the Ribeira das Naus and Trinity "
                  "House, the guild of pilots and lighthouses that crowns the thread."),
    dict(type=OCE, name='Oceanography', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', effects='',
         quote_source='Matthew Fontaine Maury, The Physical Geography of the Sea (New York, 1855), chapter 1 "The Gulf '
                      'Stream", section 1',
         quote='"There is a river in the ocean. In the severest of droughts it never fails, and in the mightiest '
               'floods it never overflows." - Matthew Fontaine Maury',
         pedia="Oceanography is the science of the sea as a whole: its currents and tides, its depths and floor, its "
               "water and its life. Its founders were practical men. Matthew Fontaine Maury, in charge of the United "
               "States Navy's Depot of Charts and Instruments from 1842, gathered thousands of ships' logs into Wind "
               "and Current Charts that shortened passages, represented his country at the Brussels conference of "
               "1853 on shared observations at sea, and published The Physical Geography of the Sea in 1855, often called the first "
               "textbook of the subject; his soundings also guided the first Atlantic telegraph cable. William "
               "Thomson, later Lord Kelvin, worked out the harmonic analysis of tides and in 1872 built a machine that "
               "predicted them. From 1872 to 1876 HMS Challenger sailed about 68,890 nautical miles, sounded the "
               "ocean at 360 stations and found some 4,700 new species. In 1902 eight nations founded the "
               "International Council for the Exploration of the Sea to study their fisheries together. Oceanography "
               "grew out of marine biology and fed meteorology and the first efforts to conserve wildlife.",
         strategy="Science from the sea: Fisheries Laboratories feed coastal cities, Tide Gauge Stations make harbours "
                  "safer for trade, and the Oceanographic Museum of Monaco is a centre of research and tourism."),
    dict(type=CON, name='Containerization', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_GOLD:7;FLAVOR_PRODUCTION:4', effects='iGlobalForeignTradeModifier:10',
         quote_source='Malcolm P. McLean, US Patent 2,853,968 "Apparatus for shipping freight", filed 26 August 1954, '
                      'granted 30 September 1958, first sentence of the description (primary-document epigraph)',
         quote='"My present invention relates to water-borne freight movements and more particularly to a means for '
               'stowing cargo aboard an otherwise single purpose vessel." - Malcolm P. McLean, patent of 1958',
         pedia="For centuries a ship's cargo was carried aboard piece by piece: sacks, barrels and crates swung in "
               "by derricks and stowed by hand by gangs of longshoremen, so that a ship could spend longer in port "
               "than at sea. On 26 April 1956 the North Carolina trucking owner Malcom McLean sent the converted "
               "tanker Ideal X from Port Newark to Houston with 58 trailer bodies on her deck. The idea was not to "
               "handle the goods at all: pack them once into a standard steel box, lift the box between truck, train "
               "and ship, and open it only at the end. His engineer Keith Tantlinger designed the corner fittings and "
               "the twistlock that hold the boxes together; in 1959 the first purpose-built container crane was put "
               "up at Alameda, California, and in 1965 the corner fitting became an American and then an "
               "international standard, followed in 1968 by the ISO standard for container sizes. Freight costs "
               "fell so far that factories could be placed on the other side of the world. Containerization grew "
               "out of logistics and opened the way to modern manufacturing and globalization.",
         strategy="The box: Container Terminals in port cities and Inland Dry Ports away from the coast, the Port of "
                  "Rotterdam as the hub of them all, and richer foreign trade routes everywhere."),
]

# ============================================================================================ BUILDINGS
# key = Type without BUILDING_; cls B (ordinary) / NW / WW. Yields (food, production, commerce);
# commerces (gold, research, culture, espionage).
B = [
    dict(key='HZ_CANOE_HOUSE', cls='B', name='Canoe House', tech=OC, adv='ADVISOR_MILITARY',
         sound='AS2D_BUILD_HARBOR', flav=[('FLAVOR_PRODUCTION', 4), ('FLAVOR_GROWTH', 2)],
         water=True, orbonus=['BONUS_WOOD', 'BONUS_BAMBOO', 'BONUS_PRIME_TIMBER'], obsolete='TECH_STEAM_POWER',
         commerce=(1, 0, 0, 0), domprod=10, domxp=1, unitprod=[('UNIT_OUTRIGGER', 25)], conquest=66,
         pedia="All across the Pacific a voyaging canoe was the most valuable thing a community owned, the work of "
               "many hands and many months. It was kept out of the sun and rain in a long shed of posts and thatch "
               "drawn up above the beach. There hulls were hollowed and shaped, outriggers and cross-booms were "
               "lashed with cord twisted from coconut fibre, sails of plaited pandanus leaves were stored, and the "
               "lashings were renewed before every long voyage. The canoe house was also where the crews gathered, "
               "where the older sailors taught the younger ones, and where a community kept the boats on which its "
               "fishing, its trade and its survival depended.",
         strategy="Coastal towns build boats a little faster here, train their sailors and earn a little gold. "
                  "Outriggers are built much faster."),
    dict(key='HZ_SPICE_EMPORIUM', cls='B', name='Spice Emporium', tech=MS, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_MARKETPLACE', flav=[('FLAVOR_GOLD', 6)], water=True, orbuild=PORTS,
         commerce=(2, 0, 0, 0), ints=[('iTradeRouteModifier', 5), ('iForeignTradeRouteModifier', 15)],
         specs=[('SPECIALIST_MERCHANT', 1)], bhappy=[('BONUS_SPICES', 1)], conquest=100,
         pedia="Emporion was the Greek word for a market port, and the merchant's handbook called the Periplus of "
               "the Erythraean Sea lists the emporia of every coast from Egypt to India: which ones were lawful "
               "markets, what each sold and what each wanted to buy. Pliny the Elder called Muziris on the Malabar "
               "Coast the first emporium of India. Shallows kept the big ships off the river mouth, so pepper, "
               "spices, pearls, ivory and silk came down to them in smaller boats, and Roman gold coins, wine, copper "
               "and tin went the other way. Excavations at Pattanam in Kerala, which may be the site of Muziris, have "
               "found a brick wharf with nine bollards and a canoe six metres long.",
         strategy="A coastal market house for the monsoon trade: more gold from foreign trade routes, a merchant, and "
                  "extra happiness when the city has spices."),
    dict(key='HZ_SAIL_LOFT', cls='B', name='Sail Loft', tech=LS, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_HARBOR', flav=[('FLAVOR_PRODUCTION', 5), ('FLAVOR_GOLD', 2)], water=True,
         bonus='BONUS_CLOTH', incity=['BUILDING_HARBORMASTERS_OFFICE'],
         yields=(0, 1, 0), commerce=(1, 0, 0, 0), domprod=15, conquest=75,
         pedia="A sail loft is the long upper floor of a harbour building where sails are cut and sewn. It has to be "
               "wide and clear, because a sail is drawn out full size on the floorboards before the cloth is cut, "
               "and well lit, because the seams are sewn by hand. Sailmakers worked with heavy cloth of flax, hemp "
               "or cotton, leather palms to push the needle, beeswax for the thread and bolt-rope sewn round "
               "the edges to take the strain. A lateen, cut as one great triangle for a yard longer than the ship, "
               "needed the whole floor. Every port that fitted out ships had sail lofts, and the trade passed from "
               "masters to apprentices in the same way for centuries.",
         strategy="Ships are built faster in this port, which also gains a little production and gold. Needs cloth "
                  "and a Harbormaster's Office."),
    dict(key='HZ_ROPEWALK', cls='B', name='Ropewalk', tech=FRS, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_PRODUCTION', 5)], water=True, orbuild=YARDS,
         orbonus=['BONUS_HEMP_FIBERS', 'BONUS_COTTON_FIBERS'], obsolete='TECH_POLYMERIZATION',
         yields=(0, 2, 0), domprod=10, sprops=[('PROPERTY_FLAMMABILITY', 3)],
         conquest=75,
         pedia="A full-rigged ship needed a great deal of rope, and the longest ropes had to be made in one piece. A "
               "ropewalk is the long, narrow shed where that was done: hemp was combed, spun into yarn and tarred, "
               "then the yarns were twisted into strands and the strands laid together into rope by men walking the "
               "length of the building. The standard length of a British naval rope was 1,000 feet. The ropery of "
               "Chatham Dockyard, built in 1790, is 1,135 feet long inside and was then the longest brick building "
               "in Europe; before steam power arrived in 1836, more than 200 men were needed to close one cable 20 "
               "inches round. Hemp dust burns easily, and ropewalks often caught fire.",
         strategy="Adds production and speeds the building of ships near a shipyard; the hemp dust raises the risk "
                  "of fire. Needs hemp or cotton fibres."),
    dict(key='HZ_FISHERIES_LABORATORY', cls='B', name='Fisheries Laboratory', tech=OCE, adv='ADVISOR_GROWTH',
         sound='AS2D_BUILD_UNIVERSITY', flav=[('FLAVOR_GROWTH', 5), ('FLAVOR_SCIENCE', 3)], water=True,
         orbuild=PORTS, commerce=(0, 2, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)],
         byield=[(b, (1, 0, 0)) for b in SEAFOOD], props=[('PROPERTY_EDUCATION', 3)], conquest=66,
         pedia="Fishermen had always argued about why the herring and the cod came in great numbers in one year "
               "and failed in the next. At the end of the nineteenth century governments began to pay scientists to "
               "find out. Their laboratories stood on the harbour front next to the fish market: they measured "
               "catches, counted eggs and larvae in samples from research ships, read the age of fish from their "
               "scales and ear bones, and followed the shoals on charts. In 1902 eight nations founded the "
               "International Council for the Exploration of the Sea in Copenhagen to do this work together, and its "
               "Norwegian member Johan Hjort showed that a fishery rises and falls with the strength of each "
               "year's brood.",
         strategy="Makes the city's fish, crabs, clams, shrimps and lobsters yield more food, and adds research and a "
                  "scientist."),
    dict(key='HZ_TIDE_GAUGE_STATION', cls='B', name='Tide Gauge Station', tech=OCE, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_HARBOR', flav=[('FLAVOR_GOLD', 4), ('FLAVOR_SCIENCE', 2)], water=True, orbuild=PORTS,
         commerce=(0, 1, 0, 0), ints=[('iTradeRouteModifier', 10), ('iForeignTradeRouteModifier', 5)],
         heal=4, conquest=66,
         pedia="A tide gauge records the height of the sea at one harbour, hour by hour, year after year. William "
               "Thomson, later Lord Kelvin, showed in the 1860s that such a record could be broken into a sum of "
               "regular waves, each tied to the motions of the Moon and the Sun, and in 1872 he built a machine of "
               "pulleys and a chain that added the waves together and drew the tide curve of a whole year ahead. "
               "Harbour authorities could now print tide tables that told every pilot when a deep ship could cross "
               "the bar. Brass machines of the same design predicted the tides for the Normandy landings of 1944.",
         strategy="Safer pilotage brings more trade: trade routes of this port earn more, and damaged ships heal "
                  "faster here."),
    dict(key='HZ_CONTAINER_TERMINAL', cls='B', name='Container Terminal', tech=CON, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_DRYDOCK', flav=[('FLAVOR_GOLD', 6), ('FLAVOR_PRODUCTION', 3)], water=True,
         orbuild=['BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT', 'BUILDING_OCEAN_ADMINISTRATION'],
         bonus='BONUS_STEEL_WARES', yields=(0, 2, 0), commerce=(4, 0, 0, 0),
         ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 10), ('iForeignTradeRouteModifier', 15)],
         props=[('PROPERTY_WATER_POLLUTION', 3)], conquest=75,
         pedia="A container terminal is a port built for boxes rather than for goods. Ships tie up at a long, "
               "straight quay under gantry cranes; the first crane built for the purpose went up at Alameda, "
               "California, in 1959. Instead of a hook, each crane lowers a spreader that locks onto the four corner "
               "castings of a container with twistlocks, lifts it out of the ship's cell guides and sets it down on "
               "a truck chassis or in the stacks of the yard behind the quay, where boxes wait in rows for trains "
               "and lorries. The Sea-Land terminal on the Elizabeth Channel in New Jersey became the model for "
               "almost every terminal built after it. Where a ship's hold had once needed a gang of twenty "
               "longshoremen, a few crane drivers now do the work.",
         strategy="A port city's gateway for the box: an extra trade route, richer domestic and foreign trade, gold "
                  "and production, at the cost of some water pollution."),
    dict(key='HZ_INLAND_DRY_PORT', cls='B', name='Inland Dry Port', tech=CON, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_GOLD', 4), ('FLAVOR_PRODUCTION', 4)],
         bonus='BONUS_STEEL_WARES', yields=(0, 0, 0), ymod=(0, 5, 0), commerce=(2, 0, 0, 0),
         ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 10)], conquest=75,
         pedia="A dry port is an inland terminal tied to a seaport by rail or road. Containers come off the ships and "
               "travel inland without being opened; customs clearance, sorting and storage happen at the dry port, "
               "which relieves the crowded quays at the coast. A high-capacity rail link moves boxes at a lower cost "
               "for each one than sending them separately by road, so factories far from the sea can ship as if they "
               "stood on the quay. Such terminals now serve industrial regions and landlocked countries alike, the "
               "far end of the feeder network that every container port depends on.",
         strategy="Brings the container trade to cities away from the coast: an extra trade route, richer routes, a "
                  "little gold and more production."),
    # ------------------------------------------------------------------ World Wonders
    dict(key='HZ_BERENIKE', cls='WW', name='Berenike', tech=MS, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 10)], water=True, minarea=10, incity=['BUILDING_HZ_SPICE_EMPORIUM'],
         obsolete=FRS, commerce=(3, 0, 3, 0), ints=[('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 25)],
         gp=('UNIT_MERCHANT', 2), gbec=[('BUILDING_HZ_SPICE_EMPORIUM', (1, 0, 0, 0))],
         props=[('PROPERTY_TOURISM', 3)],
         pedia="Berenike was founded on the Red Sea coast of Egypt by Ptolemy II Philadelphus in 275 BC and named "
               "after his mother. From the first century BC to the second century AD it was one of the ports where "
               "the trade of India, Arabia and Egypt met: goods crossed the desert by camel to the Nile and went on "
               "to Alexandria and Rome. Excavations led from 1994 by Steven Sidebotham of the University of Delaware, "
               "and later with Polish archaeologists, found Indian sailcloth and pottery, coconuts, beads, teak from "
               "broken-up ships reused in buildings, a graffito in Tamil-Brahmi script and, in a temple courtyard, "
               "7.55 kilograms of black peppercorns in a jar of Nile clay - the largest single find of pepper from "
               "the classical world. The port was abandoned after the sixth century.",
         strategy="A wonder of the spice road: an extra trade route, much richer foreign trade, merchants, and more "
                  "gold from every Spice Emporium. Fades when the Cape route opens.",
         icon="The ruined stone walls of an ancient Red Sea port town on a bright sand spit, with a small temple and "
              "a lagoon harbour.",
         splash="Berenike in its heyday, first century AD: a sand-coloured Egyptian port town of coral-stone houses "
                "and a small temple beside a shallow turquoise bay, a big square-sailed merchant ship riding at anchor "
                "off shore, porters carrying sacks of pepper to a camel caravan, the bare red mountains of the desert "
                "behind. Strong sunlight, blues and ochres."),
    dict(key='HZ_RIBEIRA_DAS_NAUS', cls='WW', name='Ribeira das Naus', tech=FRS, adv='ADVISOR_MILITARY',
         sound='AS2D_BUILD_DRYDOCK', flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_MILITARY', 3)], water=True, minarea=10,
         orbuild=YARDS, incity=['BUILDING_HZ_ROPEWALK'], obsolete='TECH_SCREW_PROPELLER',
         commerce=(0, 0, 3, 0), domprod=25, domxp=2, gp=('UNIT_GREAT_ENGINEER', 2),
         unitprod=[('UNIT_CARRACK_MERCHANT', 50), ('UNIT_GALLEON', 50)],
         pedia="When King Manuel I of Portugal began his new palace on the bank of the Tagus at Lisbon in 1498, the "
               "royal shipyards were laid out beside it: the Ribeira das Naus, the riverside of the great ships. Many "
               "of the naus and caravels of the Portuguese voyages were built and fitted out there, under the "
               "windows of the king and next to the Casa da India that ran the trade they brought home. They were "
               "the largest shipyards of the Portuguese empire and the model for its yards at Goa and Cochin. The "
               "earthquake of 1 November 1755 destroyed the palace; the yards were rebuilt on the same site as the "
               "Royal Navy Arsenal, which worked until a new arsenal opened across the river at Alfeite in 1938.",
         strategy="The royal shipyard of the ocean voyages: ships are built much faster here and start with "
                  "experience, and Carrack Merchants and Galleons cost far less. Needs a shipyard and a Ropewalk.",
         icon="A wooden carrack on the slipway of a riverside shipyard, scaffolding round its high stern.",
         splash="Lisbon, about 1550: on the bank of the broad Tagus a royal shipyard of slipways and timber sheds, two "
                "great carracks with high castles under construction on the stocks, carpenters and caulkers at work, "
                "a finished ship with white sails marked with red crosses afloat in the river, and the long Manueline "
                "palace with its tower beside the yard. Warm evening light."),
    dict(key='HZ_OCEANOGRAPHIC_MUSEUM_MONACO', cls='WW', name='Oceanographic Museum of Monaco', tech=OCE,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_MUSEUM', flav=[('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 4)],
         water=True, incity=['BUILDING_HZ_FISHERIES_LABORATORY'], commerce=(0, 8, 4, 0),
         specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 2),
         gbec=[('BUILDING_HZ_FISHERIES_LABORATORY', (0, 2, 0, 0))],
         props=[('PROPERTY_EDUCATION', 6), ('PROPERTY_TOURISM', 5)],
         pedia="Prince Albert I of Monaco spent much of his life at sea, sounding the depths and trawling for "
               "deep-sea animals from his own research yachts. He built a museum and laboratory for the science on "
               "the Rock of Monaco and opened it in 1910. Its stone face rises 85 metres straight out of the cliff "
               "above the sea; the building took eleven years and 100,000 tons of stone from La Turbie, and the "
               "names of twenty research ships are carved into its frieze. Work begun aboard one of the prince's "
               "yachts led Charles Richet to the discovery of anaphylaxis, for which he received the Nobel Prize in "
               "1913. Jacques-Yves Cousteau directed the museum from 1957 to 1988, and the aquarium in its basement "
               "shows some 4,000 species of fish.",
         strategy="A centre of marine science and a great sight: research, scientists, culture, tourists, and more "
                  "research from every Fisheries Laboratory you own.",
         icon="The white stone sea-facing palace of the Monaco museum standing on top of a sheer cliff.",
         splash="The Oceanographic Museum of Monaco seen from the sea: a monumental white stone building in grand "
                "early twentieth century style rising straight out of a sheer rock cliff, with a dark green dome, "
                "tall arched windows and carved frieze, a small steam research yacht at anchor below on deep blue "
                "Mediterranean water. Clear morning light."),
    dict(key='HZ_PORT_OF_ROTTERDAM', cls='WW', name='Port of Rotterdam', tech=CON, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_DRYDOCK', flav=[('FLAVOR_GOLD', 10), ('FLAVOR_PRODUCTION', 4)], water=True, minarea=10,
         incity=['BUILDING_HZ_CONTAINER_TERMINAL'], commerce=(10, 0, 0, 0),
         ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25)], gp=('UNIT_MERCHANT', 2),
         gbec=[('BUILDING_HZ_CONTAINER_TERMINAL', (3, 0, 0, 0)), ('BUILDING_HZ_INLAND_DRY_PORT', (2, 0, 0, 0))],
         props=[('PROPERTY_WATER_POLLUTION', 5)],
         pedia="Rotterdam lies where the Rhine and the Meuse reach the North Sea, the natural gateway to the industry "
               "of western Germany and the Low Countries. From 1962 until 2004 it was the busiest port in the world "
               "by the weight of its cargo. As ships grew, the port moved downstream towards the sea: the Maasvlakte, "
               "a new district built on land won from the sea, was completed in the 1970s, and a second one, "
               "Maasvlakte 2, was approved in 2006. Today the port stretches some 40 kilometres and covers 105 "
               "square kilometres. Its container terminals pioneered automation: driverless vehicles and robot "
               "cranes move the boxes across quays so empty of people that one of them was nicknamed the ghost "
               "terminal.",
         strategy="The hub of the container age: more trade routes and richer trade here, merchants, and more gold "
                  "from every Container Terminal and Inland Dry Port you own.",
         icon="Rows of container gantry cranes above a stack of coloured steel boxes on a flat quay.",
         splash="The container port of Rotterdam on reclaimed land at the mouth of the river: a giant container ship "
                "stacked high with red, blue and grey boxes alongside a straight quay, a row of tall blue gantry "
                "cranes, driverless carriers and endless stacks of containers, wind turbines and refinery towers on "
                "the flat horizon under a wide grey-blue North Sea sky."),
    # ------------------------------------------------------------------ National Wonder (capstone)
    dict(key='HZ_TRINITY_HOUSE', cls='NW', name='Trinity House', tech=FRS, adv='ADVISOR_ECONOMY',
         sound='AS2D_BUILD_LIGHTHOUSE', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 4)], water=True,
         amount=[('BUILDING_HZ_SAIL_LOFT', 3), ('BUILDING_HZ_ROPEWALK', 2)], commerce=(3, 0, 3, 0), domxp=2,
         ints=[('iCoastalTradeRoutes', 1)], gp=('UNIT_MERCHANT', 1),
         gbec=[('BUILDING_HZ_SAIL_LOFT', (1, 0, 0, 0)), ('BUILDING_HZ_ROPEWALK', (1, 0, 0, 0)),
               ('BUILDING_HZ_CANOE_HOUSE', (1, 0, 0, 0)), ('BUILDING_LIGHTHOUSE', (1, 0, 1, 0))],
         pedia="In March 1513 the mariners of Deptford on the Thames petitioned the king to regulate the pilots who "
               "guided ships up the river, and on 20 May 1514 Henry VIII granted their guild a royal charter in the "
               "name of the Holy Trinity. Trinity House grew into the keeper of England's coasts: an Act of 1566 "
               "let it set up seamarks, it lit its first lighthouse at Lowestoft in 1609, it took over the world's "
               "first lightship, moored privately at the Nore in 1732, and an Act of 1836 put all the lighthouses of England and "
               "Wales in its charge. Its Elder Brethren, experienced master mariners, advise the courts on matters of "
               "seamanship, and it still licenses deep-sea pilots from its house on Tower Hill, built in 1796.",
         strategy="The capstone of the Keel: needs Sail Lofts and Ropewalks across the empire, then raises the gold of "
                  "every Sail Loft, Ropewalk and Canoe House and the gold and culture of every Lighthouse you own.",
         icon="A white lighthouse tower with a guild shield of crossed anchors at its foot.",
         splash="Trinity House on Tower Hill, London, about 1800: an elegant pale stone Georgian building with tall "
                "windows and a carved pediment showing a coat of arms with ships, a group of master mariners in "
                "dark coats on the steps, and in a painted vision beyond it a white lighthouse on a rocky headland "
                "throwing its beam over a grey sea at dusk."),
]

# ------------------------------------------------------------------ art briefs for technologies and ordinary buildings
TECH_ART = {
    OC: 'A slim wooden canoe hull seen from the bow with a pale outrigger float lashed beside it and a triangular '
        'crab claw sail of plaited matting. Colours: warm brown wood, straw yellow sail, turquoise sea.',
    MS: 'A curving white wind arrow sweeping across a dark blue sea from the left towards a small green coast, with '
        'one square-sailed merchant ship riding on it. Colours: deep blue, white, green.',
    LS: 'One large triangular lateen sail hung from a long slanting yard on a short mast, filled with wind. Colours: '
        'cream sail, dark brown yard and mast, blue background.',
    FRS: 'A three-masted ship seen side-on under full square sails, bold black silhouette against a pale sky. '
         'Colours: dark brown hull, white sails, pale gold sky.',
    OCE: 'A brass sounding weight hanging on a line that runs down into a dark blue column of sea, past a curling '
         'current arrow. Colours: brass yellow, deep navy, white.',
    CON: 'One bright orange steel shipping container with ribbed sides and corner castings, seen at an angle, '
         'hanging from a crane spreader. Colours: orange, steel grey, white.',
}
B_ART = {
    'HZ_CANOE_HOUSE': 'A long open-sided shed of wooden posts with a steep thatched roof on a beach, the bow of an '
                      'outrigger canoe poking out under it. Colours: straw thatch, brown wood, white sand.',
    'HZ_SPICE_EMPORIUM': 'A low warehouse on a quay with open sacks of black peppercorns and red and yellow spices '
                         'in front of it and a small sailing ship moored beyond. Colours: ochre, black, red, blue.',
    'HZ_SAIL_LOFT': 'The interior of a long wooden attic with a great pale sail spread flat on the floor and a '
                    'sailmaker kneeling to sew it, light from a row of windows. Colours: cream canvas, honey wood.',
    'HZ_ROPEWALK': 'A very long, low brick shed seen in steep perspective, with a thick coil of tarred hemp rope '
                   'in the foreground. Colours: red brick, dark brown rope, grey sky.',
    'HZ_FISHERIES_LABORATORY': 'A brick harbour-front laboratory with a big glass window, a large silver cod laid '
                               'on a measuring board in front of it. Colours: red brick, silver fish, blue water.',
    'HZ_TIDE_GAUGE_STATION': 'A small white stone hut on a harbour wall with a tall graduated tide pole beside it '
                             'standing in green-blue water. Colours: white, black graduations, sea green.',
    'HZ_CONTAINER_TERMINAL': 'A tall blue ship-to-shore gantry crane lifting a red container over a stack of '
                             'coloured boxes on a quay. Colours: blue crane, red, yellow and grey containers.',
    'HZ_INLAND_DRY_PORT': 'A freight train of flat wagons loaded with coloured containers standing beside a '
                          'yellow straddle crane in an inland yard, fields behind. Colours: yellow, red, blue, green.',
}

REHOMES = [
    ('UNIT_OUTRIGGER', 'unit', 'TECH_SAILING', OC,
     'The Outrigger IS the subject of Outrigger Canoes (its pedia: an early canoe that could go far and fast). '
     'rehome_check.py: column 22 -> 14, EARLIER by 8, nothing stranded; still needs the Canoe Builder and Seafaring '
     'for ocean plots. VERDICT: SAFE-EARLIER'),
    ('UNIT_HZ_DHOW', 'unit', 'TECH_CARTOGRAPHY', LS,
     'The dhow is the lateen-rigged ship of the Arabian Sea (round-2 unit, its pedia says so). rehome_check.py: '
     'column 47 -> 42, EARLIER by 5, nothing stranded. VERDICT: SAFE-EARLIER'),
    ('UNIT_CARRACK_MERCHANT', 'unit', 'TECH_ASTROLABE', FRS,
     'The carrack is the first full-rigged ship. rehome_check.py: column 51 -> 51, the SAME column, nothing '
     'stranded. VERDICT: SAFE-SAME'),
    ('BUILDING_HZ_CHALLENGER_EXPEDITION', 'building', 'TECH_MARINE_BIOLOGY', OCE,
     'The Challenger expedition 1872-76 is the founding voyage of oceanography (the guide gives it to TQ). '
     'rehome_check.py: column 62 -> 63, LATER by 1, nothing stranded (it keeps needing the Marine Biology Lab). '
     'VERDICT: SAFE-LATER (nothing stranded)'),
]

GP = [
    ('UNIT_GREAT_ADMIRAL', 'Hippalus', 'Greek pilot, probably 1st century BC; the Periplus credits him with the '
                                       'direct monsoon crossing to India'),
    ('UNIT_GREAT_ADMIRAL', 'Tupaia', 'Raiatean navigator and priest (about 1725-1770) who sailed with Cook and drew '
                                     'a chart of the islands around Tahiti'),
    ('UNIT_GREAT_ADMIRAL', 'Mau Piailug', 'Micronesian master navigator from Satawal (1932-2010) who sailed the '
                                          'voyaging canoe Hokule\'a to Tahiti without instruments in 1976'),
    ('UNIT_GREAT_ADMIRAL', 'Bartolomeu Dias', 'Portuguese navigator (about 1450-1500) who rounded the Cape of Good '
                                              'Hope in 1488'),
    ('UNIT_GREAT_ENGINEER', 'Phineas Pett', 'English master shipwright (1570-1647) who built the Sovereign of the '
                                            'Seas'),
    ('UNIT_GREAT_ENGINEER', 'Fredrik Henrik af Chapman', 'Swedish naval architect (1721-1808), author of '
                                                         'Architectura Navalis Mercatoria (1768)'),
    ('UNIT_GREAT_ENGINEER', 'Keith Tantlinger', 'American engineer (1919-2011) who designed the container corner '
                                                'fitting and twistlock'),
    ('UNIT_SCIENTIST', 'Matthew Fontaine Maury', 'American naval officer and oceanographer (1806-1873), author of '
                                                 'The Physical Geography of the Sea'),
    ('UNIT_SCIENTIST', 'Charles Wyville Thomson', 'Scottish naturalist (1830-1882), scientific leader of the '
                                                  'Challenger expedition'),
    ('UNIT_SCIENTIST', 'Albert I of Monaco', 'Prince of Monaco (1848-1922), oceanographer, founder of the '
                                             'Oceanographic Museum'),
]

HINTS = [
    "Containerization makes every foreign trade route a little richer, and the Port of Rotterdam pays extra gold for "
    "every Container Terminal and Inland Dry Port you own.",
    "Trinity House, the capstone of the Keel, needs Sail Lofts and Ropewalks across your empire and then raises the "
    "gold of each of them, and the gold and culture of every Lighthouse.",
]


# ============================================================================================ writers
def cost(b):
    return TABLE[COSTCOL[b['tech']]] * MULT[b['cls']]


def tl(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def building_xml(b):
    t = 'BUILDING_' + b['key']
    ww, nw = b['cls'] == 'WW', b['cls'] == 'NW'
    L = ['\t\t<BuildingInfo>', tl(3, 'Type', t)]
    if ww:
        L.append(tl(3, 'iMaxGlobalInstances', 1))
    if nw:
        L.append(tl(3, 'iMaxPlayerInstances', 1))
    L += ['\t\t\t<MapCategoryTypes>', tl(4, 'MapCategoryType', 'MAPCATEGORY_EARTH'), '\t\t\t</MapCategoryTypes>',
          tl(3, 'Description', 'TXT_KEY_' + t), tl(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tl(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tl(3, 'Advisor', b['adv']),
          tl(3, 'ArtDefineTag', 'ART_DEF_' + t)]
    if ww or nw:
        L.append(tl(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']))
    L.append(tl(3, 'fVisibilityPriority', 1))
    L.append(tl(3, 'PrereqTech', b['tech']))
    if b.get('water'):
        L.append(tl(3, 'bWater', 1))
    if b.get('minarea'):
        L.append(tl(3, 'iMinAreaSize', b['minarea']))
    if b.get('bonus'):
        L.append(tl(3, 'Bonus', b['bonus']))
    if b.get('orbonus'):
        L.append('\t\t\t<PrereqBonuses>')
        L += [tl(4, 'Bonus', x) for x in b['orbonus']]
        L.append('\t\t\t</PrereqBonuses>')
    if b.get('incity'):
        L.append('\t\t\t<PrereqInCityBuildings>')
        L += [tl(4, 'BuildingType', x) for x in b['incity']]
        L.append('\t\t\t</PrereqInCityBuildings>')
    if b.get('orbuild'):
        L.append('\t\t\t<PrereqOrBuildings>')
        L += [tl(4, 'BuildingType', x) for x in b['orbuild']]
        L.append('\t\t\t</PrereqOrBuildings>')
    if b.get('amount'):
        L.append('\t\t\t<PrereqAmountBuildings>')
        for x, n in b['amount']:
            L += ['\t\t\t\t<PrereqBuilding>', tl(5, 'BuildingType', x), tl(5, 'iNumBuildingNeeded', n),
                  '\t\t\t\t</PrereqBuilding>']
        L.append('\t\t\t</PrereqAmountBuildings>')
    if b.get('obsolete'):
        L.append(tl(3, 'ObsoleteTech', b['obsolete']))
    L.append(tl(3, 'iCost', cost(b)))
    cm = {'WW': (0, 0, 1, 2), 'NW': (1, 0, 0, 1), 'B': (1, 1, 1, 2)}[b['cls']]
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), cm):
        L.append(tl(3, nm, v))
    if nw:
        L.append(tl(3, 'bNeverCapture', 1))

    def vec(tag, child, vals):
        while vals and vals[-1] == 0:
            vals = vals[:-1]
        if not vals:
            return []
        return ['\t\t\t<%s>' % tag] + [tl(4, child, v) for v in vals] + ['\t\t\t</%s>' % tag]
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', list(b['yields']))
    if b.get('ymod'):
        L += vec('YieldModifiers', 'iYield', list(b['ymod']))
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', list(b['commerce']))
    for nm, v in b.get('ints', []):
        L.append(tl(3, nm, v))
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tl(5, 'SpecialistType', s), tl(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('gp'):
        L.append(tl(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tl(3, 'iGreatPeopleRateChange', b['gp'][1]))
    if b.get('domxp'):
        L += ['\t\t\t<DomainFreeExperiences>', '\t\t\t\t<DomainFreeExperience>', tl(5, 'DomainType', 'DOMAIN_SEA'),
              tl(5, 'iExperience', b['domxp']), '\t\t\t\t</DomainFreeExperience>', '\t\t\t</DomainFreeExperiences>']
    if b.get('domprod'):
        L += ['\t\t\t<DomainProductionModifiers>', '\t\t\t\t<DomainProductionModifier>',
              tl(5, 'DomainType', 'DOMAIN_SEA'), tl(5, 'iProductionModifier', b['domprod']),
              '\t\t\t\t</DomainProductionModifier>', '\t\t\t</DomainProductionModifiers>']
    if b.get('unitprod'):
        L.append('\t\t\t<UnitProductionModifiers>')
        for u, n in b['unitprod']:
            L += ['\t\t\t\t<UnitProductionModifier>', tl(5, 'UnitType', u), tl(5, 'iProductionModifier', n),
                  '\t\t\t\t</UnitProductionModifier>']
        L.append('\t\t\t</UnitProductionModifiers>')
    if b.get('heal'):
        L += ['\t\t\t<HealUnitCombatTypes>', '\t\t\t\t<HealUnitCombatType>',
              tl(5, 'UnitCombatType', 'UNITCOMBAT_HEALS_AS_NAVAL'), tl(5, 'iHeal', b['heal']),
              '\t\t\t\t</HealUnitCombatType>', '\t\t\t</HealUnitCombatTypes>']
    if b.get('freebonus'):
        L.append('\t\t\t<ExtraFreeBonuses>')
        for x, n in b['freebonus']:
            L += ['\t\t\t\t<ExtraFreeBonus>', tl(5, 'FreeBonus', x), tl(5, 'iNumFreeBonuses', n),
                  '\t\t\t\t</ExtraFreeBonus>']
        L.append('\t\t\t</ExtraFreeBonuses>')
    if b.get('byield'):
        L.append('\t\t\t<BonusYieldChanges>')
        for x, ys in b['byield']:
            L += ['\t\t\t\t<BonusYieldChange>', tl(5, 'BonusType', x), '\t\t\t\t\t<YieldChanges>']
            ys = list(ys)
            while ys and ys[-1] == 0:
                ys.pop()
            L += [tl(6, 'iYield', y) for y in ys]
            L += ['\t\t\t\t\t</YieldChanges>', '\t\t\t\t</BonusYieldChange>']
        L.append('\t\t\t</BonusYieldChanges>')
    if b.get('bhappy'):
        L.append('\t\t\t<BonusHappinessChanges>')
        for x, n in b['bhappy']:
            L += ['\t\t\t\t<BonusHappinessChange>', tl(5, 'BonusType', x), tl(5, 'iHappinessChange', n),
                  '\t\t\t\t</BonusHappinessChange>']
        L.append('\t\t\t</BonusHappinessChanges>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            cs = list(cs)
            while cs and cs[-1] == 0:
                cs.pop()
            L += ['\t\t\t\t<BuildingExtraCommerce>', tl(5, 'BuildingType', x), '\t\t\t\t\t<CommerceChanges>']
            L += [tl(6, 'iCommerce', c) for c in cs]
            L += ['\t\t\t\t\t</CommerceChanges>', '\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    L.append(tl(3, 'iAsset', {'WW': 10, 'NW': 6, 'B': 2}[b['cls']]))
    L.append(tl(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tl(5, 'FlavorType', f), tl(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    L.append(tl(3, 'iConquestProb', b.get('conquest', 100)))
    L.append(tl(3, 'iHurryCostModifier', 100))
    if ww:
        L.append(tl(3, 'bNukeImmune', 1))
    if b.get('sprops'):
        L.append('\t\t\t<Properties>')
        for p, n in b['sprops']:
            L += ['\t\t\t\t<Property>', tl(5, 'PropertyType', p), tl(5, 'iPropertyValue', n), '\t\t\t\t</Property>']
        L.append('\t\t\t</Properties>')
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tl(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tl(5, 'PropertyType', p), tl(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def text_entry(tag, s):
    return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % s, '\t</TEXT>']


def write(rel, lines):
    p = os.path.join(OUT, rel)
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    # techs_TQ.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    rows += ['\t'.join((t['type'], t['advisor'], t['flavors'], t['effects'], t['quote_source'])) for t in TECHS]
    write('techs_TQ.tsv', rows)
    # buildings
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch TQ (round 7 "Tapestry", thread the Keel: ships and the sea): 8 buildings, '
          '4 World Wonders, 1 National Wonder. Written by _work/gen_tq.py - edit there. -->',
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join('Modules', 'Horizons', 'Horizons_TQ_CIV4BuildingInfos.xml'), bx)
    # text
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        for tag, s in ((k, t['name']), (k + '_PEDIA', t['pedia']), (k + '_QUOTE', t['quote']),
                       (k + '_STRATEGY', t['strategy'])):
            tx += text_entry(tag, s)
    for b in B:
        k = 'TXT_KEY_BUILDING_' + b['key']
        for tag, s in ((k, b['name']), (k + '_PEDIA', b['pedia']), (k + '_STRATEGY', b['strategy'])):
            tx += text_entry(tag, s)
    tx.append('</Civ4GameText>')
    write(os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TQ_CIV4GameText.xml'), tx)
    # art
    art = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        art.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon', t['name'] + ' (technology)',
                              TECH_ART[t['type']] + ' One bold object that reads at 48 pixels; no text.')))
    for b in B:
        aid = b['key'].lower()
        if b['cls'] == 'B':
            art.append('\t'.join((aid, 'icon', b['name'], B_ART[b['key']] + ' One bold subject, readable at 64 '
                                  'pixels; no text.')))
        else:
            kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
            art.append('\t'.join((aid, 'icon', b['name'] + ' (' + kind + ')', b['icon'] + ' Crop of the splash '
                                  'painting, one bold silhouette readable at 64 pixels; no text.')))
            art.append('\t'.join((aid, 'splash', b['name'] + ' (' + kind + ')', b['splash'] + ' 720x480; no text.')))
    write('art_TQ.tsv', art)
    # re-homes, great people, hints
    write('rehome_TQ.tsv', ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOMES])
    write('gp_names_TQ.tsv', ['unit\tname\tnote'] + ['\t'.join(r) for r in GP])
    with open(os.path.join(OUT, 'hints_TQ.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(HINTS, f, indent=2)
        f.write('\n')
    # report
    for t in TECHS:
        print('%-28s pedia %3d words  quote %3d chars  strat %2d words' % (
            t['type'], len(t['pedia'].split()), len(t['quote']), len(t['strategy'].split())))
    for b in B:
        print('%-36s %-2s %-26s cost %5d  pedia %3d words  strat %2d words' % (
            b['key'], b['cls'], b['tech'], cost(b), len(b['pedia'].split()), len(b['strategy'].split())))


if __name__ == '__main__':
    main()
