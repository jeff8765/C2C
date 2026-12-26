# -*- coding: utf-8 -*-
"""Batch WI - the TEXTS of the one table (display names, pedias, route help, art briefs).
Every fact is sourced in notes_WI.md "Sources". ASCII only, no percent sign, no < > &, no long dashes."""

NAMES = {
    "FISH_WEIR": "Fish Weir",
    "SALT_PANS": "Salt Pans",
    "TIDE_MILL": "Tide Mill",
    "MUSSEL_BOUCHOTS": "Mussel Bouchots",
    "SHELLFISH_PARKS": "Shellfish Parks",
    "NORI_FARM": "Nori Farm",
    "KELP_FARM": "Open-Ocean Kelp Farm",
    "REINDEER_CAMP": "Reindeer Herding Camp",
    "SEAL_CAMP": "Seal Hunting Camp",
    "POLAR_STATION": "Polar Research Station",
    "SOLAR_FUEL_ARRAY": "Solar Fuel Array",
    "REGOLITH_BRICKWORKS": "Regolith Brickworks",
    "AEROSTAT_HABITAT": "Aerostat Habitat",
    "REPLICATOR_MINE": "Replicator Mine",
    "ICE_BOREHOLE": "Ice-Shell Borehole",
    "DUNE_QUARRY": "Organic Dune Quarry",
    # routes
    "HOP_NETWORK": "Ballistic Hop Network",
    "TETHER_RELAY": "Tether Relay Chain",
    "DEPOT_LANE": "Propellant Depot Lane",
}

PEDIA = {
    "FISH_WEIR": (
        "A fish weir is a fence of stakes, wattle or piled stones set across a stream, a lake shore or the tidal "
        "flats, so that fish moving with the current or left behind by the falling tide are led into a pen or a "
        "basket. It is one of the oldest fishing works there is: fish traps in Ireland have been dated to some 8,000 "
        "years ago, and the stakes of weirs built between about 5,200 and 3,700 years ago lie under Back Bay in "
        "Boston. By 1707 about 160 stone tidal weirs, some of them 360 metres long, lined the Shimabara Peninsula in "
        "Japan. Weirs worked so well that they choked the rivers: Magna Carta (1215) ordered every fish-weir removed "
        "from the Thames, the Medway and the whole of England except the sea coast."),
    "SALT_PANS": (
        "Salt pans make salt from nothing but sea water, sun and wind. At high tide the sea is let into a chain of "
        "shallow clay basins and led slowly from one to the next; as the water evaporates the brine grows stronger, "
        "until salt crystallises in the last pans and is raked out by hand, the finest flakes skimmed off the surface "
        "as fleur de sel. The marshes of Guerande in Brittany were already worked before the ninth century. "
        "Evaporation is quickest under a hot sun and a dry wind, and the largest salt pans of today lie on warm "
        "coasts: those of Guerrero Negro in Mexico yield several million tonnes a year. Salt pans can only be made "
        "on tropical coasts."),
    "TIDE_MILL": (
        "A tide mill stores the sea. A dam closes off a creek or an arm of an estuary; the rising tide fills the "
        "mill pond through gates that shut by themselves when the water turns, and once the tide has fallen the "
        "stored water is let out through the wheel. The monastery of Nendrum on Strangford Lough in Ireland had a "
        "tide mill about 787, on the site of an older one from about 619; tide mills at Basra were described in 960, "
        "the Domesday Book of 1086 records the first in England, and Woodbridge in Suffolk has had one since 1170. "
        "They ground grain on the tidal coasts for a thousand years: in 1938 ten of the 23 surviving English tide "
        "mills still worked under their own power."),
    "MUSSEL_BOUCHOTS": (
        "Bouchots are rows of wooden poles, oak or pine four to seven metres long, driven into the tidal mud so that "
        "two or three metres stand clear of it; ropes seeded with young mussels are wound round them, and the "
        "mussels grow larger and better on the poles than on the sea bed. French tradition credits an Irish castaway, "
        "Patrick Walton, shipwrecked in 1235 and settled at Esnandes near La Rochelle, who saw mussels thriving on "
        "the poles that held his nets for catching birds. Whatever the truth of the legend, mussels have been grown this way on the French Atlantic "
        "coast since the 13th century. Once Marine Biology is known, bouchots that a city works grow into Shellfish "
        "Parks."),
    "SHELLFISH_PARKS": (
        "Shellfish parks are farms on the foreshore: beds, tables and stakes where oysters and mussels are raised "
        "from young spat to market size. Oysters were already kept in managed beds in Italy in the 1st century BC. "
        "In 1858 the French embryologist Victor Coste reported that the natural oyster beds of France were failing; "
        "he had studied Lake Fusaro near Naples, where oysters grew on stakes and bundles of brushwood, and on his "
        "advice the state set about restocking the coast. The fishermen of Arcachon were the first to make catching "
        "spat in collectors pay, and oyster parks spread along the coasts of Europe. A single oyster can filter some "
        "24 to 96 litres of sea water a day."),
    "NORI_FARM": (
        "Nori, the red seaweed dried into the thin sheets that wrap sushi, has been cultivated in Japan since the "
        "17th century; the sheets were first made in Asakusa in Edo around 1750, and a print by Hiroshige of 1857 "
        "shows the nori farms of Shinagawa on Edo Bay. For three centuries the harvests were unpredictable, until in "
        "1949 the British phycologist Kathleen Drew-Baker showed that a tiny stage living in "
        "seashells, called Conchocelis, belongs to the life of the laver. Japanese biologists built on her work to "
        "seed nets by hand, and she is honoured as the Mother of the Sea at Uto every 14 April. Nori farms lie in "
        "the deeper coastal waters of cool seas. Once Gaia Ecology is known, a nori farm that a city works grows "
        "into an Open-Ocean Kelp Farm."),
    "KELP_FARM": (
        "In the 1970s Howard Wilcox, a physicist working for the United States Navy, argued that kelp grown on the "
        "open sea could feed people and be turned into fuel gas. A first test farm was moored about twelve metres "
        "below the surface off San Clemente Island in California in 1974, and a report of 1977 sketched farm units "
        "of 1,000 acres growing the giant kelp Macrocystis pyrifera. A farm in the open ocean needs no land, no "
        "fresh water and no fertiliser carried from the shore; the weed draws its nutrients out of the sea as it "
        "grows. An open-ocean kelp farm can be laid out on the deep and open sea as well as on cool coasts."),
    "REINDEER_CAMP": (
        "About the year 890 the Norwegian seafarer Ohthere of Halogaland told King Alfred of Wessex that he owned "
        "600 tame reindeer, six of them decoys for luring wild ones, and that the Sami paid him tribute in marten, "
        "reindeer and bear skins, feathers, and ship's ropes of whale and seal hide; Alfred's scholars set the "
        "account down in the Old English Orosius. The herding peoples of the far north, the Sami, Nenets, Evenki, "
        "Chukchi and others, have followed their herds between winter forest and summer tundra ever since, living "
        "in tents and taking meat, hides and draught power from the animals. A herding camp makes a living from "
        "tundra where no crop will grow."),
    "SEAL_CAMP": (
        "Through the Arctic winter, when the sea is frozen, ringed seals keep breathing holes open in the ice. An "
        "Inuit hunter found a hole with the help of his dog, set a single hair over it to show when a seal rose, "
        "and waited downwind, motionless, for minutes or for hours, his harpoon ready. People of the Canadian "
        "Arctic have hunted seals for at least 4,000 years, and the seal gave nearly everything: meat and fat, skins "
        "for clothing and boots, oil for the stone lamps that lit and warmed the snow house, and hide for tents, "
        "containers and dog harnesses. A seal hunting camp makes the frozen edge of the world worth working."),
    "POLAR_STATION": (
        "In 1875 the Austro-Hungarian naval officer Karl Weyprecht proposed that the nations study the polar "
        "regions together, observing at many fixed stations at the same time. Georg "
        "Neumayer organised the result, the first International Polar Year of 1882-1883: eleven nations manned "
        "twelve stations in the Arctic and two in the sub-Antarctic. The second Polar Year, 1932-1933, drew 44 "
        "countries, and the International Geophysical Year of 1957-1958 followed. A polar research station is a "
        "small settlement of huts, masts and instruments on the ice, supplied from outside, that sends home "
        "measurements of weather, ice and sky rather than goods."),
    "SOLAR_FUEL_ARRAY": (
        "Plants have always stored sunlight as fuel. In 1912 the chemist Giacomo Ciamician asked, in a lecture "
        "published as The Photochemistry of the Future, whether industry could learn to do the same. In 1972 Akira "
        "Fujishima and Kenichi Honda reported in Nature that light falling on a titanium dioxide electrode in water "
        "split the water into hydrogen and oxygen, and in 2011 a team led by Daniel Nocera described a wireless "
        "artificial leaf of silicon and cheap catalysts that split water in sunlight. A solar fuel array is that "
        "idea at the scale of a desert: square kilometres of cells turning sunlight, water and carbon dioxide from "
        "the air into hydrogen and liquid fuels, and cleaning the air around them as they work."),
    "REGOLITH_BRICKWORKS": (
        "Every tonne lifted out of a planet's gravity is costly, so settlers on Mars will build with what lies "
        "underfoot. In 2016 Lin Wan, Roman Wendner and Gianluca Cusatis made a Martian concrete of simulated Martian "
        "soil bound with molten sulfur, with no water at all, stronger than 50 megapascals. In 2017 a team at the "
        "University of California, San Diego, led by Yu Qiao, pressed a Mars soil simulant into bricks without any "
        "binder or baking, the fine iron oxide in the dust holding them together, and reported them stronger than "
        "steel-reinforced concrete. A regolith brickworks quarries the flat deserts and dune fields of Mars into "
        "building stone for the colonies."),
    "AEROSTAT_HABITAT": (
        "The surface of Venus is hotter than an oven under some ninety times the air pressure of Earth, but about "
        "fifty kilometres up the pressure is close to one atmosphere and the temperature between 0 and 50 degrees "
        "Celsius. In 2003 Geoffrey Landis of NASA's Glenn Research Center pointed out that in the carbon dioxide air "
        "of Venus a balloon filled with ordinary breathable air floats, so that a habitat there can be its own "
        "lifting envelope; NASA's High Altitude Venus Operational Concept of 2015 sketched airships for a first "
        "crew. An aerostat habitat is a floating town of such envelopes, drifting round the planet with the winds "
        "among clouds of sulfuric acid."),
    "REPLICATOR_MINE": (
        "In the summer of 1980 a NASA study group at the University of Santa Clara worked out a factory for the "
        "Moon that would be automated, reprogrammable and able to build copies of itself from local rock; its "
        "report, Advanced Automation for Space Missions, appeared in 1982. In 2013 Stuart Armstrong and Anders "
        "Sandberg of the University of Oxford reckoned that self-copying machines landed on Mercury, starting from a "
        "small seed, could take the planet apart within decades to build a swarm of collectors around the Sun. A "
        "replicator mine is the beginning of that plan: a growing colony of machines strip-mining Mercury in the "
        "full glare of the Sun."),
    "ICE_BOREHOLE": (
        "Under their crusts of ice, several moons of the outer planets hide oceans of liquid water: the magnetometer "
        "of the Galileo probe found the signs of Europa's in the late 1990s, and in 2005 Cassini saw jets of water "
        "ice spraying from cracks near the south pole of Enceladus. To reach such an ocean a probe must melt its way "
        "down through kilometres of ice. The brothers Karl and Bernhard Philberth sent melt probes down into the "
        "Greenland ice in the 1960s, and in 2014 and 2015 the laser-powered VALKYRIE cryobot was tested on the "
        "Matanuska Glacier in Alaska. An ice-shell borehole keeps such a shaft open, bringing water up and taking "
        "instruments down."),
    "DUNE_QUARRY": (
        "Titan, the largest moon of Saturn, is the only moon with a thick atmosphere, and in it sunlight turns "
        "methane into a haze of complex organic compounds that settles to the ground. In 2006 the radar of Cassini "
        "found seas of long parallel dunes near Titan's equator, some fields 1,500 kilometres long, and their dark "
        "sand is thought to be made largely of such organic matter. On Earth compounds like these are the raw "
        "material of the chemical industry; on Titan they lie loose on the surface. An organic dune quarry scoops "
        "this sand for the refineries and plastics works of the outer system."),
}

# Route builds: the action button's help (CvDLLWidgetData shows a build's Help under its name); RouteInfo has no pedia
ROUTE_HELP = {
    "HOP_NETWORK": (
        "On a world with little or no air the quickest way from one settlement to the next is a short rocket hop. In "
        "1969 NASA ordered studies of a one-man Lunar Flying Vehicle from Bell and from North American Rockwell for "
        "the later Apollo landings, then chose the Lunar Roving Vehicle instead. A hop network is a chain of pads and "
        "propellant tanks across the Moon, Mars or Venus."),
    "TETHER_RELAY": (
        "A long cable spinning in orbit can catch a craft at one end and fling it off the other, trading momentum "
        "instead of burning fuel. Hans Moravec described such a skyhook in 1977, and Robert Forward and Robert Hoyt "
        "later worked out for NASA a system of two tethers orbiting Earth and a third orbiting the Moon, spinning "
        "so that its tip would touch the lunar surface. A relay chain passes cargo from tether to tether across "
        "cislunar space."),
    "DEPOT_LANE": (
        "Wernher von Braun's articles of the early 1950s already had spaceships refuelled in orbit, and in 2009 the "
        "committee chaired by Norman Augustine that reviewed American human spaceflight examined propellant depots "
        "as a way to send larger missions beyond Earth orbit. A depot lane is a string of such filling stations "
        "along the trajectories between the worlds, so that no ship has to carry the fuel for a whole voyage."),
}

# art_WI.tsv: one icon per improvement and route (the art define, its build and the route share it), and a model
# request where no live model can honestly stand in (the art define then uses the live stand-in named in wi_numbers)
ICON = {
    "FISH_WEIR": "A V-shaped fence of dark wooden stakes and woven wattle standing in shallow green water at low tide, "
                 "a round basket trap at its point with silver fish leaping inside; a muddy shore behind. Colours: "
                 "brown stakes, grey-green water, silver fish.",
    "SALT_PANS": "A chequerboard of shallow rectangular pools edged with clay banks beside a blue sea, the water in "
                 "the far pools pale pink and in the near ones white with crystallised salt; a worker with a long "
                 "wooden rake and a conical heap of white salt in front. Colours: white, pale pink, sea blue, brown.",
    "TIDE_MILL": "A stone mill house on a dam across a tidal creek, a big wooden water wheel turning at its side and "
                 "water pouring through a sluice gate into the falling tide; the full mill pond lies behind the dam. "
                 "Colours: grey stone, dark wood, blue-grey water, white foam.",
    "MUSSEL_BOUCHOTS": "Long straight rows of wooden poles standing in wet sand at low tide, each pole thickly "
                       "clad from the sand up to a man's height in clusters of blue-black mussels; a flat-bottomed "
                       "boat on the sand between the rows. Colours: blue-black, pale sand, grey wood.",
    "SHELLFISH_PARKS": "Low iron tables in rows on the foreshore holding black mesh bags full of oysters, the tide "
                       "just lapping at their legs, with a few opened oysters showing pearly insides in the front; a "
                       "small tractor and crates on the shore. Colours: dark grey, mother-of-pearl, green water.",
    "NORI_FARM": "Wide nets stretched flat just under the surface of a calm bay, held by bamboo poles, with dark "
                 "red-brown seaweed fringing the meshes; a small boat lifting a corner of net. Colours: dark red, "
                 "brown, blue-green water, pale bamboo.",
    "KELP_FARM": "Seen from below the surface: long tall fronds of golden-brown giant kelp rising from parallel "
                 "ropes held under the open sea by orange floats, sunlight streaming down through the blue water. "
                 "Colours: golden brown, deep blue, orange.",
    "REINDEER_CAMP": "Two conical tents of poles and dark canvas on snowy tundra, a herd of brown and white reindeer "
                     "with branching antlers around them, one harnessed to a low wooden sledge; a low winter sun. "
                     "Colours: white snow, brown reindeer, dark tents, orange sun.",
    "SEAL_CAMP": "A hunter in pale fur clothing standing motionless over a small hole in flat sea ice, harpoon raised, "
                 "a dog lying beside him; a snow house and a dog sledge in the background under a dark blue polar "
                 "sky. Colours: white, pale fur, dark blue.",
    "POLAR_STATION": "A cluster of red huts on stilts on a white ice sheet, a tall radio mast, a white dome and a small "
                     "weather balloon rising; a green aurora curtain across the night sky. Colours: red, white, "
                     "green aurora, black sky.",
    "SOLAR_FUEL_ARRAY": "Endless rows of dark blue glass panels on a desert plain, thin pipes along their edges "
                        "carrying bubbles of gas to a white tank farm; a leaf shape faintly etched on the nearest "
                        "panel. Colours: deep blue glass, sand yellow, white tanks.",
    "REGOLITH_BRICKWORKS": "A boxy robotic press on caterpillar tracks on rusty red Martian ground, a stack of "
                           "rust-red bricks beside it and a half-built vaulted wall of the same bricks; a pale pink "
                           "sky. Colours: rust red, grey metal, pink sky.",
    "AEROSTAT_HABITAT": "A cluster of huge pale gold spherical balloons linked by gangways, with a glass-walled "
                        "gondola town hanging beneath, floating above a sea of yellow-white sulfuric clouds. "
                        "Colours: pale gold, yellow cloud, orange sky.",
    "REPLICATOR_MINE": "On a grey cratered plain lit by a huge white Sun, a swarm of identical small six-legged "
                       "mining machines cutting a stepped open pit, one of them assembling a copy of itself beside a "
                       "dish-shaped solar collector. Colours: grey rock, white glare, black shadows, gold foil.",
    "ICE_BOREHOLE": "A slender drilling tower on a cracked white-blue plain of ice, a glowing shaft going down "
                    "beneath it into dark blue water far below (shown in cut-away), the banded giant planet low on "
                    "the horizon. Colours: white, ice blue, deep blue, ochre bands.",
    "DUNE_QUARRY": "A large tracked scoop working long parallel dark brown dunes under a thick orange haze, a hopper "
                   "pouring the brown sand into a waiting cargo crawler. Colours: dark brown, orange haze, grey metal.",
    "HOP_NETWORK": "A small four-legged rocket craft lifting off a round landing pad on grey lunar ground, a "
                   "dotted ballistic arc showing its path to a second pad far off with a dome beside it. Colours: "
                   "white craft, grey ground, black sky, yellow arc.",
    "TETHER_RELAY": "A very long thin cable turning slowly like a propeller above the blue curve of the Earth, a "
                    "small cargo capsule being released from its tip toward a second distant tether near the grey "
                    "Moon. Colours: silver cable, blue Earth, black space.",
    "DEPOT_LANE": "A row of large white spherical tanks with docking arms strung along a faint curved line through "
                  "black space, a ship docked at the nearest one and another approaching, a small Sun in the "
                  "distance. Colours: white, black, pale blue line, yellow Sun.",
}

MODEL = {   # only where no live model is honest; size in plots (1 plot = 180 units across)
    "SALT_PANS": "Salt pans on a water plot, about 0.8 plot across: a grid of six to nine shallow rectangular basins "
                 "with low brown clay banks, the water in them shading from sea blue to pale pink to white crust, one "
                 "or two cone-shaped heaps of white salt on the banks. Must read as flat basins, not as a building; "
                 "no plot-sized ground plate (the sea shows between the basins).",
    "MUSSEL_BOUCHOTS": "Mussel poles on a water plot, about 0.7 plot across: four to six straight rows of thin "
                       "wooden poles sticking up out of the water, each wrapped from the waterline halfway up in "
                       "dark blue-black mussel clusters; one small flat boat. Recognisable by the long parallel rows "
                       "of poles. No ground plate.",
    "SHELLFISH_PARKS": "Oyster and mussel park on a water plot, about 0.8 plot across: rows of low iron trestle "
                       "tables just above the water carrying dark mesh bags, a few lines of floating buoys with "
                       "ropes, and a small work boat. Recognisable by the trestle rows with bags. No ground plate.",
    "AEROSTAT_HABITAT": "A floating town, about 0.6 plot across, hovering well above the ground: three to five large "
                        "pale gold spheres or rounded envelopes joined by thin gangways, a glass-walled gondola "
                        "hanging under the largest, small solar panels on top. Recognisable as balloons carrying a "
                        "town. Must not touch the ground; no ground plate.",
}
