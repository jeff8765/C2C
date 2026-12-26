# -*- coding: utf-8 -*-
"""Batch WM (round 11 "Grandeur"): THE table - every name, number and text of the 14 new map resources and the
14 buildings that use them. gen_wm.py writes every staged file from it; verify_wm.py checks the files against it.
ASCII only. No other file holds a number or a text of this batch.

Rules: PRIMER_R11 4.10 / 4.1, content\\r7\\ENGINE_FACTS_R7_BONUS.md recipe (a), content\\BONUS_NOTES.md, DECISIONS_R11 3
(every technology named here sits at live column 25 or later). Sources of every fact: notes_WM.md, _work\\factcheck_WM.md.
"""

# ---------------------------------------------------------------------------------------------------------------
# improvement chains (ENGINE_FACTS_R7_BONUS 4.3; checked against the live files 2026-11-28 with _work\probe\imp_tables.py):
# every stage gets a merge entry; per-resource yields per stage in chain_y
# ---------------------------------------------------------------------------------------------------------------
CHAINS = {
    'wood': ['IMPROVEMENT_WOOD_GATHERER', 'IMPROVEMENT_LUMBERJACK', 'IMPROVEMENT_LUMBERMILL', 'IMPROVEMENT_TREEFARM',
             'IMPROVEMENT_HYBRID_FOREST'],                                       # BONUS_PRIME_TIMBER's chain
    'tar': ['IMPROVEMENT_TAR_GATHERER', 'IMPROVEMENT_HYDROCARBON_WELL'],         # BONUS_OIL's chain
    'plant': ['IMPROVEMENT_PLANT_GATHERING_CAMP', 'IMPROVEMENT_PLANT_PICKING_CAMP', 'IMPROVEMENT_PLANTATION',
              'IMPROVEMENT_VERTICAL_FARM'],                                      # TR's plants
    'fruit': ['IMPROVEMENT_FRUIT_GATHERING_CAMP', 'IMPROVEMENT_FRUIT_PICKING_CAMP', 'IMPROVEMENT_ORCHARD',
              'IMPROVEMENT_VERTICAL_FARM'],                                      # BONUS_ALMONDS / PISTACHIO
    'farm': ['IMPROVEMENT_SEED_CAMP', 'IMPROVEMENT_FARM', 'IMPROVEMENT_VERTICAL_FARM'],   # BONUS_CORN
    'game': ['IMPROVEMENT_SCAVENGING_CAMP', 'IMPROVEMENT_HUNTING_CAMP', 'IMPROVEMENT_HUNTING_PRESERVE',
             'IMPROVEMENT_WILDLIFE_SANCTUARY'],                                  # BONUS_PARROTS
    'mine': ['IMPROVEMENT_STONE_TOOLS_WORKSHOP', 'IMPROVEMENT_MINE', 'IMPROVEMENT_SHAFT_MINE', 'IMPROVEMENT_MODERN_MINE',
             'IMPROVEMENT_CORE_MINE'],                                           # TR's minerals
    'sea': ['IMPROVEMENT_FISHING_BOATS'],
}
CHAIN_ORDER = ['wood', 'tar', 'plant', 'fruit', 'farm', 'game', 'mine', 'sea']

COAST_ALL = ['TERRAIN_COAST', 'TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL']        # T8: list every variant
SEA_ALL = ['TERRAIN_SEA', 'TERRAIN_SEA_POLAR', 'TERRAIN_SEA_TROPICAL']

FIRST_GLYPH = -68          # reviewer r11-rev-m1: PRIMER 4.10 called row 14 (-75 .. -51) free, but validate_r11
                           # R11-FONT finds live glyphs in both original font textures at -75 .. -69 (row 14 columns
                           # 0-6); the empty cells there are -68 .. -51, so this batch takes -68 .. -55 in table order

# ---------------------------------------------------------------------------------------------------------------
# resources
#   yields  = plot yield food / production / commerce (sum 3, as 108 of the 118 old map resources)
#   chain_y = the improvement's extra yield on the resource, per stage of its chain
#   donor   = the LIVE art define whose model (NIF, KFM, SHADERNIF, fScale, fInterfaceScale) the batch's own define reuses
#   fallback_glyph = a live glyph index to use if the row-14 cells do not show (glyphs_WM.tsv)
#   lat     = Sol scale (equator 0, pole 14; ENGINE_FACTS_R7_BONUS 1.4): land resources use only iMinLatitude (harmless
#             on other scripts, T2); sea resources use latitude as their only climate handle
# ---------------------------------------------------------------------------------------------------------------
R = []


def res(**k):
    R.append(k)


res(key='CEDAR', name='Cedar', kind='timber', chain='wood', thread='RO Harbor',
    reveal='TECH_SEAFARING', trade='TECH_SEAFARING', yields=(0, 2, 1), health=0, happy=0,
    terrains=[], features=['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS', 'TERRAIN_ROCKY'],
    hills=1, flat=1, minlat=4, tiles=25, uniq=4,
    chain_y=[(0, 1, 0), (0, 2, 1), (0, 3, 1), (0, 4, 1), (0, 5, 2)],
    donor='ART_DEF_BONUS_PRIME_TIMBER', donor_why='a stand of tall timber trees, the live prime-timber model',
    fallback_glyph=72,
    pedia="[COLOR_HIGHLIGHT_TEXT]Cedar[COLOR_REVERT] here means the cedar of Lebanon (Cedrus libani), a great spreading conifer of the mountains of Lebanon, western Syria and southern Turkey. Its fragrant, straight-grained timber resists rot and was the prized building wood of the ancient Near East. Egyptian kings fetched it by sea from the Lebanese coast, and the boat buried beside the Great Pyramid of Khufu was built largely of it. In the Epic of Gilgamesh the heroes fell the Cedar Forest guarded by Humbaba, and the Bible tells how Hiram of Tyre floated cedar logs down the coast for the temple of Solomon. Thousands of years of felling left only scattered groves.",
    glyph_brief='a dark green cedar with flat, layered branches like shelves',
    icon_brief='A broad old cedar of Lebanon with flat, tiered dark green branches on a snowy mountain slope, a few cut logs at its foot.')

res(key='BITUMEN', name='Bitumen', kind='seep', chain='tar', thread='RY Street',
    reveal='TECH_HZ_LIME_MORTAR', trade='TECH_HZ_LIME_MORTAR', yields=(0, 2, 1), health=0, happy=0,
    terrains=['TERRAIN_DESERT', 'TERRAIN_SALT_FLATS', 'TERRAIN_MARSH', 'TERRAIN_SCRUB', 'TERRAIN_BADLAND'],
    features=[], featterrains=[], hills=0, flat=1, tiles=40, uniq=4,
    chain_y=[(0, 1, 1), (0, 2, 2)],
    donor='ART_DEF_BONUS_OIL', donor_why='the live oil model is a dark seep pool on the ground - exactly what a bitumen seep looks like',
    fallback_glyph=6,
    pedia="[COLOR_HIGHLIGHT_TEXT]Bitumen[COLOR_REVERT] is natural asphalt: the heaviest part of petroleum, left behind where oil seeps to the surface and its lighter parts evaporate. It gathers in pools and crusts at the wells of Hit beside the Euphrates, on the shores of the Dead Sea, which the Romans called Palus Asphaltites, and in the Pitch Lake of Trinidad. For thousands of years it was the world's glue and sealant. The builders of Mesopotamia used it as mortar between bricks and stones, boatmen coated reed hulls and baskets with it, and the Great Bath of Mohenjo-daro was made watertight with it. Ships were caulked with it from Sumer to the age of sail: Walter Raleigh sealed the seams of his ships at the Pitch Lake in 1595.",
    glyph_brief='a black glossy blob with a single bubble on top',
    icon_brief='A black, glossy pool of bitumen in cracked desert ground, one fat bubble rising, a reed basket coated with pitch beside it.')

res(key='CARDAMOM', name='Cardamom', kind='plant', chain='plant', thread='RB Bazaar',
    reveal='TECH_SPICE_TRADE', trade='TECH_SPICE_TRADE', yields=(0, 0, 3), health=0, happy=1,
    terrains=[], features=['FEATURE_JUNGLE'],
    featterrains=['TERRAIN_LUSH', 'TERRAIN_MUDDY', 'TERRAIN_GRASSLAND'],
    hills=1, flat=1, tiles=18, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 1, 3), (0, 1, 6)],
    donor='ART_DEF_BONUS_SPICES', donor_why='low leafy spice shrubs, the live spices model (cardamom is a shade herb of the same look)',
    fallback_glyph=28,
    pedia="[COLOR_HIGHLIGHT_TEXT]Cardamom[COLOR_REVERT] (Elettaria cardamomum) is a tall herb of the ginger family that grows wild in the shade of the monsoon forests of the Malabar Coast of India; the plant is native to the Indian subcontinent and Indonesia. Its small green pods hold black seeds with a warm, resinous scent, and they are picked by hand as each one ripens. Only saffron and vanilla cost more by weight. Before the First World War a German coffee planter took cardamom to Guatemala, which now grows nearly as much as India and Indonesia, the two largest producers.",
    glyph_brief='three small pale green pods fanned out like a hand',
    icon_brief='A heap of pale green cardamom pods, one split open to show black seeds, beside a leafy stalk with white flowers on a dark forest floor.')

res(key='SHEA', name='Shea', kind='nut tree', chain='fruit', thread='LM Mirror',
    reveal='TECH_ANCIENT_MEDICINE', trade='TECH_ANCIENT_MEDICINE', yields=(1, 0, 2), health=1, happy=0,
    terrains=[], features=['FEATURE_SAVANNA'], featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS'],
    hills=0, flat=1, tiles=20, uniq=4,
    chain_y=[(1, 0, 0), (1, 0, 1), (2, 0, 1), (3, 0, 3)],
    donor='ART_DEF_BONUS_PISTACHIO', donor_why='a single spreading nut tree, the live pistachio model',
    fallback_glyph=61,
    pedia="[COLOR_HIGHLIGHT_TEXT]Shea[COLOR_REVERT] (Vitellaria paradoxa) is a tree of the dry savanna belt that crosses Africa south of the Sahara, from Senegal to Sudan and South Sudan. It grows wild, farmers spare it when they clear their fields, and it bears its first fruit only when it is ten to fifteen years old. The plum-like fruit is eaten, and its kernel yields a solid fat, shea butter, which the region uses as cooking fat, lamp oil, soap and ointment. Shells of shea nuts found at Saouga in Burkina Faso show that the butter was being made there by the fourteenth century, and one subspecies is named after the Scottish explorer Mungo Park. Today shea butter goes into chocolate and cosmetics around the world.",
    glyph_brief='a round brown nut beside a lump of ivory butter',
    icon_brief='A gnarled shea tree on golden savanna grass, a calabash of ivory shea butter and a pile of brown shea nuts in the foreground.')

res(key='ALFALFA', name='Alfalfa', kind='fodder crop', chain='farm', thread='RH Saddle',
    reveal='TECH_HORSE_BREEDING', trade='TECH_HORSE_BREEDING', yields=(2, 1, 0), health=0, happy=0,
    terrains=['TERRAIN_PLAINS', 'TERRAIN_GRASSLAND', 'TERRAIN_SCRUB'], features=[], featterrains=[],
    hills=0, flat=1, minlat=3, tiles=190, uniq=4,
    chain_y=[(1, 0, 0), (1, 1, 0), (2, 2, 1)],
    donor='ART_DEF_BONUS_FLAX', donor_why='a low green field crop that sways when worked, the live flax model',
    fallback_glyph=115,
    pedia="[COLOR_HIGHLIGHT_TEXT]Alfalfa[COLOR_REVERT] (Medicago sativa), called lucerne in much of Europe, is a deep-rooted plant of the pea family and one of the most nourishing hay crops a farmer can grow. Like other legumes it takes nitrogen from the air and leaves the soil richer for the next crop. Pliny the Elder wrote that it reached Greece from Media when the Persians invaded, about 490 BC, and so it was called the Median grass; the name alfalfa came into Spanish from Arabic. Wherever horses mattered, alfalfa followed them: when the armies of Han China fought for the famous horses of Ferghana, its seed came back to China with them.",
    glyph_brief='a sprig of three rounded green leaves with a small purple flower',
    icon_brief='A field of knee-high green alfalfa with small purple flowers, a horse grazing at its edge under a wide sky.')

res(key='COWRIE', name='Cowrie Shells', kind='sea', chain='sea', thread='LE Ledger / RB Bazaar',
    reveal='TECH_CURRENCY', trade='TECH_CURRENCY', yields=(0, 0, 3), health=0, happy=0,
    terrains=COAST_ALL, features=[], featterrains=[], maxlat=3, minarea=10, tiles=110, uniq=3,
    chain_y=[(0, 0, 2)],
    donor='ART_DEF_BONUS_MUREX', donor_why='a scatter of sea shells with a wave decal, the live murex model',
    fallback_glyph=94,
    pedia="[COLOR_HIGHLIGHT_TEXT]Cowrie Shells[COLOR_REVERT] are the glossy shells of small sea snails of warm Indo-Pacific waters, and the money cowrie (Monetaria moneta) served as coin across half the world. They were durable, hard to fake and easy to count, and they paid for goods in China more than three thousand years ago and in West Africa into the twentieth century; the Chinese sign for shell still stands in the written words for buying and for wealth. The Maldive Islands were the main source, and the islands traded their shells for rice. Between 1500 and 1875 at least thirty billion cowries were shipped to the Bight of Benin alone.",
    glyph_brief='a small cream cowrie shell seen from below, its toothed slit down the middle',
    icon_brief='A handful of glossy cream and yellow cowrie shells on wet sand at the edge of a turquoise lagoon, a few strung on a cord.')

res(key='HERRING', name='Herring', kind='sea', chain='sea', thread='RN Net',
    reveal='TECH_RUDDER', trade='TECH_RUDDER', yields=(2, 0, 1), health=1, happy=0,
    terrains=COAST_ALL + SEA_ALL, features=[], featterrains=[], minlat=7, maxlat=11, minarea=10, tiles=110, uniq=3,
    chain_y=[(2, 0, 0)],
    donor='ART_DEF_BONUS_FISH', donor_why='a moving shoal of silver fish, the live fish model (animated)',
    fallback_glyph=15,
    pedia="[COLOR_HIGHLIGHT_TEXT]Herring[COLOR_REVERT] (Clupea harengus) swim in enormous shoals in the cold seas of the North Atlantic, the North Sea and the Baltic, and they are one of the most abundant fish species in the world. Oily, plentiful and easy to keep by salting or smoking, they were traded across medieval Europe. The great herring fair of Scania, on the southern tip of Sweden, was a cornerstone of the wealth of the Hanseatic League. Later the Dutch built herring busses whose crews gutted, salted and barrelled the catch as soon as it was landed on deck, so that they could follow the shoals far out to sea, and the herring trade helped to carry the Dutch into their Golden Age.",
    glyph_brief='a slim silver fish with a blue-green back',
    icon_brief='A silver shoal of herring flashing in grey-green northern water, a wooden herring boat with brown sails above them.')

res(key='TAMARIND', name='Tamarind', kind='fruit tree', chain='fruit', thread='RE Feast',
    reveal='TECH_HZ_LATEEN_SAIL', trade='TECH_HZ_LATEEN_SAIL', yields=(1, 0, 2), health=0, happy=1,
    terrains=[], features=['FEATURE_SAVANNA', 'FEATURE_FLOOD_PLAINS'],
    featterrains=['TERRAIN_SCRUB', 'TERRAIN_ROCKY', 'TERRAIN_DESERT'],
    hills=1, flat=1, tiles=10, uniq=4,
    chain_y=[(1, 0, 0), (1, 0, 1), (2, 0, 1), (3, 0, 3)],
    donor='ART_DEF_BONUS_FIG', donor_why='a broad leafy fruit tree, the live fig model',
    fallback_glyph=123,
    pedia="[COLOR_HIGHLIGHT_TEXT]Tamarind[COLOR_REVERT] (Tamarindus indica) is a long-lived tree of the dry tropics. It is native to tropical Africa, but it has grown in India for so long that Arab traders called its fruit tamr hindi, the date of India, and the name stuck. Its brown pods hold a sticky pulp, sour and sweet at once, that flavours sauces and sweets. In the sixteenth century the Spanish and the Portuguese brought the tree to Mexico and Central America, where its pulp is made into popular sweets. The tree gives deep shade and very hard timber with a dark red heartwood.",
    glyph_brief='a curved brown bean pod, cracked open to show sticky brown pulp',
    icon_brief='A spreading tamarind tree with feathery leaves in a dry landscape, a cluster of curved brown pods hanging in the foreground, one cracked open.')

res(key='LIGNUM_VITAE', name='Lignum Vitae', kind='hardwood', chain='wood', thread='RR Gear',
    reveal='TECH_HZ_PHYSIC_GARDENS', trade='TECH_HZ_PHYSIC_GARDENS', yields=(0, 2, 1), health=0, happy=0,
    terrains=[], features=['FEATURE_JUNGLE'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS', 'TERRAIN_SCRUB'],
    hills=0, flat=1, tiles=14, uniq=4,
    chain_y=[(0, 1, 0), (0, 2, 1), (0, 3, 1), (0, 4, 2), (0, 5, 2)],
    donor='ART_DEF_BONUS_HZ_CORK_OAK', donor_why='a gnarled, low hardwood tree, round 7\'s cork-oak model (installed with batch TR)',
    fallback_glyph=72,
    pedia="[COLOR_HIGHLIGHT_TEXT]Lignum Vitae[COLOR_REVERT], wood of life, is the timber of the guaiacum trees of the Caribbean and the coasts of northern South America (Guaiacum officinale and its relatives). It is among the heaviest woods in trade and sinks in water, and it is so rich in its own resin that it oils itself. In the sixteenth century its resin won a reputation in Europe as a cure for syphilis. Later the wood was turned into pulley sheaves for ships' blocks, mallets, lawn bowls and bearings, and the clockmaker John Harrison used it in his early wooden clocks. Centuries of cutting have made the trees scarce, and their trade is now controlled by international agreement.",
    glyph_brief='a dark green-brown log end with tight growth rings',
    icon_brief='A low twisted guaiacum tree with small blue flowers on a Caribbean shore, a cut log beside it showing dark olive-brown heartwood.')

res(key='TREPANG', name='Trepang', kind='sea', chain='sea', thread='LA Fathom / RN Net',
    reveal='TECH_NAVIGATION', trade='TECH_NAVIGATION', yields=(1, 0, 2), health=1, happy=0,
    terrains=COAST_ALL, features=[], featterrains=[], maxlat=3, minarea=10, tiles=110, uniq=3,
    chain_y=[(1, 0, 1)],
    donor='ART_DEF_BONUS_CLAM', donor_why='small creatures on the floor of a shallow sea, the live clam model',
    fallback_glyph=10,
    pedia="[COLOR_HIGHLIGHT_TEXT]Trepang[COLOR_REVERT], or beche-de-mer, are sea cucumbers: soft, sausage-shaped relatives of the starfish that graze the sandy floors of warm shallow seas. Boiled, dried and smoked, they keep for years, and they were sold to the Chinese market as a costly delicacy. To gather them, fleets of praus from Makassar sailed with the monsoon to the coasts of northern Australia from at least the 1720s. They set up processing camps on the beaches and traded with the Yolngu and other Aboriginal peoples; Matthew Flinders met one of their fleets in 1803. The government of South Australia stopped licensing them in 1906, and the last prau left Arnhem Land the next year.",
    glyph_brief='a plump dark sea cucumber with small knobs along its back',
    icon_brief='Several dark knobbly sea cucumbers on pale sand under clear shallow water, a sailing prau on the horizon.')

res(key='EIDER', name='Eider Ducks', kind='bird colony', chain='game', thread='LF Frost',
    reveal='TECH_MERCANTILISM', trade='TECH_MERCANTILISM', yields=(1, 0, 2), health=0, happy=1,
    terrains=['TERRAIN_TUNDRA', 'TERRAIN_TAIGA', 'TERRAIN_ROCKY', 'TERRAIN_PERMAFROST'], features=[], featterrains=[],
    hills=1, flat=1, coastal=1, minlat=8, tiles=20, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 0, 3), (0, 0, 4)],
    donor='ART_DEF_BONUS_POULTRY', donor_why='a cluster of nesting birds on the ground, the live poultry model',
    fallback_glyph=168,
    pedia="[COLOR_HIGHLIGHT_TEXT]Eider Ducks[COLOR_REVERT] (Somateria mollissima) are heavy sea ducks of the cold northern coasts. The female lines her nest with down plucked from her own breast, a very light and very warm insulation. Where the down is harvested, people protect the nesting colonies and gather the down only after the ducklings have left the nest, so that the birds come to no harm. In Norway's Vega Archipelago the islanders even built small eider houses for the ducks to nest in, and that tradition made the archipelago a World Heritage Site in 2004. The down is still gathered by hand.",
    glyph_brief='a black-and-white male eider duck swimming',
    icon_brief='A black-and-white male eider and a brown female beside a nest of grey down among rocks and grass on a northern shore.')

res(key='SISAL', name='Sisal', kind='fibre', chain='plant', thread='RO Harbor / RG Guild',
    reveal='TECH_AGRICULTURAL_ENGINEERING', trade='TECH_AGRICULTURAL_ENGINEERING', yields=(0, 2, 1), health=0, happy=0,
    terrains=['TERRAIN_SCRUB', 'TERRAIN_ROCKY'], features=[], featterrains=[],
    hills=1, flat=1, tiles=35, uniq=4,
    chain_y=[(0, 1, 0), (0, 1, 1), (0, 2, 2), (0, 2, 5)],
    donor='ART_DEF_BONUS_PRICKLY_PEAR', donor_why='a fleshy, spiky dry-country plant, the live prickly-pear model (the nearest to an agave rosette)',
    fallback_glyph=227,
    pedia="[COLOR_HIGHLIGHT_TEXT]Sisal[COLOR_REVERT] (Agave sisalana) is an agave of the dry scrub of southern Mexico, named after the little port of Sisal in Yucatan, from which its fibre was shipped. Its stiff, sword-shaped leaves hold long, strong fibres that are scraped out and dried in the sun. The fibre made rope and twine. A German botanist, Hindorf, brought plants from Florida to East Africa, and Tanzania is still the second largest producer after Brazil. The plant thrives on poor, dry soil where little else will grow.",
    glyph_brief='a rosette of stiff grey-green sword-shaped leaves',
    icon_brief='Rows of grey-green sisal rosettes with sword-like leaves on dry red earth, creamy hanks of fibre drying on a line in front.')

res(key='CARNAUBA', name='Carnauba Palm', kind='wax palm', chain='plant', thread='LB Beacon',
    reveal='TECH_ORGANIC_CHEMISTRY', trade='TECH_ORGANIC_CHEMISTRY', yields=(0, 1, 2), health=0, happy=0,
    terrains=[], features=['FEATURE_FLOOD_PLAINS'],
    featterrains=['TERRAIN_DESERT', 'TERRAIN_SCRUB', 'TERRAIN_PLAINS', 'TERRAIN_GRASSLAND'],
    hills=0, flat=1, tiles=9, uniq=4,
    chain_y=[(0, 0, 1), (0, 1, 1), (0, 1, 3), (0, 1, 6)],
    donor='ART_DEF_BONUS_COCONUT', donor_why='a tall palm, the live coconut model',
    fallback_glyph=223,
    pedia="[COLOR_HIGHLIGHT_TEXT]Carnauba Palm[COLOR_REVERT] (Copernicia prunifera) is a fan palm of the dry northeast of Brazil, where it grows in the river valleys of Ceara, Piaui and the neighbouring states. To survive the long dry season its leaves coat themselves in wax. Workers cut the leaves, dry them in the sun and beat off the wax as a powder, which is then melted and cleaned. Carnauba wax is among the hardest of natural waxes and melts only at a high temperature; it was made into candles and became the base of polishes for floors, cars and shoes and a glaze for sweets. Brazilians call the carnauba the tree of life, because every part of it has a use.",
    glyph_brief='a fan-shaped palm leaf with a pale yellow drop of wax',
    icon_brief='A grove of tall carnauba fan palms in a dry river valley, cut leaves spread out to dry on the ground, a block of yellow wax in front.')

res(key='MONAZITE', name='Monazite Sands', kind='mineral sand', chain='mine', thread='LB Beacon / LQ Quantum',
    reveal='TECH_HZ_SPECTROSCOPY', trade='TECH_HZ_SPECTROSCOPY', yields=(0, 1, 2), health=0, happy=0,
    terrains=['TERRAIN_DUNES', 'TERRAIN_DESERT', 'TERRAIN_SCRUB', 'TERRAIN_PLAINS', 'TERRAIN_GRASSLAND'],
    features=[], featterrains=[], hills=0, flat=1, coastal=1, tiles=50, uniq=4,
    chain_y=[(0, 0, 1), (0, 1, 2), (0, 1, 3), (0, 2, 3), (0, 2, 4)],
    donor='ART_DEF_BONUS_TITANIUM_ORE', donor_why='dark mineral workings; titanium ore (ilmenite) is dug from the same beach sands as monazite',
    fallback_glyph=184,
    pedia="[COLOR_HIGHLIGHT_TEXT]Monazite Sands[COLOR_REVERT] are dark, heavy sands rich in monazite, a reddish-brown phosphate mineral of the rare-earth elements and thorium. The sea sorts these heavy grains out of ordinary sand and leaves them in bands on certain beaches, as in India, Brazil and Australia. In the 1880s Carl Auer von Welsbach went looking for thorium for his new incandescent gas mantles, and Brazilian monazite became a valued cargo; before the Second World War Indian and Brazilian sands dominated the trade. Until bastnasite displaced it in the 1960s, monazite was the only important source of the rare earths. It is slightly radioactive and calls for care in mining.",
    glyph_brief='a small heap of dark golden sand grains with a white spark',
    icon_brief='A tropical beach streaked with black and golden bands of heavy mineral sand, coconut palms behind, a pan of dark sand in the foreground.')

# ---------------------------------------------------------------------------------------------------------------
# buildings - ONE ordinary building per resource (PRIMER 4.1): RawVicinityBonus (continuous gate: switched off when
# the resource leaves the city radius); tech = 'tech' if the round-11 plan or the game knows it, else 'fallback'
# (both at live column 25 or later). fx: yields (f,p,c), commerce (g,r,c,e), cmod (percent g,r,c,e), ymod (percent
# f,p,c), health, happy, domain_sea (percent), mounted (percent unit production), free (bonus, n), water (coastal)
# ---------------------------------------------------------------------------------------------------------------
B = []


def bld(**k):
    B.append(k)


bld(key='CEDAR_SHIPWRIGHTS', name='Cedar Shipwrights', res='CEDAR', tech='TECH_HZ_ARTIFICIAL_HARBORS',
    fallback='TECH_SHIP_BUILDING', advisor='ADVISOR_MILITARY', water=1,
    fx=dict(yields=(0, 1, 0), domain_sea=15),
    flavors=[('FLAVOR_MILITARY', 3), ('FLAVOR_PRODUCTION', 2)],
    one_line='+1 production, +15 percent production of ships; coastal',
    pedia="[COLOR_HIGHLIGHT_TEXT]Cedar Shipwrights[COLOR_REVERT] build hulls and masts of cedar, the timber of the first great fleets of the eastern Mediterranean. Cedar is straight-grained, light for its strength, fragrant and slow to rot, and the mountains behind Byblos, Sidon and Tyre once held whole forests of it. The royal annals of Egypt on the Palermo Stone record, in the reign of Sneferu about 2600 BC, forty ships bringing timber and new boats built of cedar, and the ship buried beside the Great Pyramid of Khufu was made mainly of it. The prophet Ezekiel pictured Tyre itself as a splendid ship with planks of fir and a mast of cedar from Lebanon. Where cedar grows near a harbour, a city launches more and better ships.",
    strategy='Build it in a coastal city with cedar in reach to launch ships faster.',
    icon_brief='A half-built wooden galley on a slipway at the water\'s edge, its pale cedar ribs exposed, shipwrights with adzes and a stack of cedar logs beside it.')

bld(key='BITUMEN_WORKS', name='Bitumen Works', res='BITUMEN', tech='TECH_HZ_LIME_MORTAR', fallback='TECH_HZ_LIME_MORTAR',
    advisor='ADVISOR_ECONOMY',
    fx=dict(yields=(0, 2, 0), commerce=(1, 0, 0, 0)),
    flavors=[('FLAVOR_PRODUCTION', 3), ('FLAVOR_GOLD', 1)],
    one_line='+2 production, +1 gold',
    pedia="[COLOR_HIGHLIGHT_TEXT]Bitumen Works[COLOR_REVERT] gather natural asphalt from seeps and pools and heat it with sand, chopped straw or ground stone into mortar, mastic and caulking. In Mesopotamia the stuff was everywhere at hand. Herodotus describes the walls of Babylon laid with hot bitumen, and the bitumen wells of Hit upstream on the Euphrates supplied the builders of the city; the Book of Genesis remembers that the builders of Babel had brick for stone and slime for mortar. Bitumen waterproofed drains, baths, granaries and reed boats, held statues on their bases and fixed shell and stone into decorated panels. Merchants carried it along the rivers in lumps, and a city with a seep near its walls never lacked a seal for its roofs and hulls.",
    strategy='A sturdy early workshop: build it wherever bitumen lies near the city for steady production.',
    icon_brief='Workers stirring a steaming cauldron of black bitumen beside a mud-brick wall, baked bricks and reed baskets stacked nearby.')

bld(key='GARBLING_HOUSE', name='Garbling House', res='CARDAMOM', tech='TECH_HZ_MARKET_WARDENS', fallback='TECH_SPICE_TRADE',
    advisor='ADVISOR_ECONOMY',
    fx=dict(commerce=(2, 0, 0, 0), happy=1),
    flavors=[('FLAVOR_GOLD', 3), ('FLAVOR_GROWTH', 1)],
    one_line='+2 gold, +1 happiness',
    pedia="[COLOR_HIGHLIGHT_TEXT]Garbling House[COLOR_REVERT] is where spices are garbled: sifted, sorted and cleaned of stalks, dust and stones before they are sold. The word reached the European spice trade through Medieval Latin from the Arabic gharbala, to sift, and only much later took its modern sense of mixing things up. Cardamom needs such care. The green pods are dried slowly, graded by size and colour, and the best are kept apart from the split and the bleached. In London the Grocers' Company, the guild of the spice merchants, kept watch over the purity of the spices sold in the city. Honest grading made a market's name, and a good name brought the merchants back year after year.",
    strategy='Build it where cardamom grows to turn a costly spice into gold and contentment.',
    icon_brief='Merchants sifting green cardamom pods through wide round sieves into baskets graded by size, sacks of spice stacked in a vaulted storeroom.')

bld(key='SHEA_BUTTER_PRESS', name='Shea Butter Press', res='SHEA', tech='TECH_HZ_GYMNASIA', fallback='TECH_ANCIENT_MEDICINE',
    advisor='ADVISOR_GROWTH',
    fx=dict(commerce=(2, 0, 0, 0), health=1),
    flavors=[('FLAVOR_GROWTH', 3), ('FLAVOR_GOLD', 1)],
    one_line='+1 health, +2 gold',
    pedia="[COLOR_HIGHLIGHT_TEXT]Shea Butter Press[COLOR_REVERT] is the shared workplace where shea kernels become butter. Traditionally the kernels are dried, roasted and pressed, and the fat that comes away is cleaned and left to set into an ivory butter. A press shared by a village turns the nuts that its families gather into a product that keeps and travels, and the butter is sold in the markets of the savanna towns. Shea butter fries food, lights lamps, makes soap and softens skin in the dry season, and it has become one of the region's valued exports to the makers of chocolate and cosmetics.",
    strategy='Build it where shea trees grow to keep the city healthy and its markets busy.',
    icon_brief='Women kneading a thick brown shea paste in wide clay basins under a thatched shelter, bowls of ivory butter and calabashes of nuts around them.')

bld(key='ALFALFA_HAY_BARNS', name='Alfalfa Hay Barns', res='ALFALFA', tech='TECH_HORSE_BREEDING', fallback='TECH_HORSE_BREEDING',
    advisor='ADVISOR_MILITARY',
    fx=dict(yields=(0, 1, 0), mounted=10),
    flavors=[('FLAVOR_MILITARY', 3), ('FLAVOR_PRODUCTION', 1)],
    one_line='+1 production, +10 percent production of mounted units',
    pedia="[COLOR_HIGHLIGHT_TEXT]Alfalfa Hay Barns[COLOR_REVERT] store the hay of the alfalfa fields for the horses of the city. Alfalfa can be cut several times in a summer and makes one of the richest of all fodders, so a stable that feeds on it raises stronger horses and keeps them fit through the winter. That is why the plant travelled with cavalry. In the second century BC the armies of Han China crossed the deserts to win the famous horses of Ferghana, and alfalfa seed came home with the horses to feed them. Its deep roots and the nodules on them also enrich the soil, so a field of alfalfa is a store for the next harvest as well as for the stable.",
    strategy='Build it where alfalfa grows to raise mounted troops more quickly.',
    icon_brief='A long timber barn with its doors open on stacked green-gold hay, horses at a manger outside and a field of purple-flowered alfalfa behind.')

bld(key='COWRIE_EXCHANGE', name='Cowrie Exchange', res='COWRIE', tech='TECH_CURRENCY', fallback='TECH_CURRENCY',
    advisor='ADVISOR_ECONOMY',
    fx=dict(commerce=(2, 0, 0, 0), cmod=(5, 0, 0, 0)),
    flavors=[('FLAVOR_GOLD', 4)],
    one_line='+2 gold, +5 percent gold',
    pedia="[COLOR_HIGHLIGHT_TEXT]Cowrie Exchange[COLOR_REVERT] counts, strings and changes cowrie shells, the small change of the old Indian Ocean world. Cowries could not be forged, did not wear out and were too small to be worth stealing one at a time, so they made good money for markets where coins were scarce or too large for everyday buying. Counters pierced and strung them on cords in fixed numbers, and great payments were made by the basket or the bag. Merchants who brought shells from the islands, changers who turned them into gold or cloth and the scribes who kept their accounts all met in such a house. A coast with cowrie beds near a market town fills both purses and ledgers.",
    strategy='Build it near cowrie beds to strengthen the city\'s treasury.',
    icon_brief='Money changers counting heaps of cowrie shells into strings on a mat under an awning, baskets of shells and a set of scales beside them.')

bld(key='HERRING_SMOKEHOUSE', name='Herring Smokehouse', res='HERRING', tech='TECH_HZ_HERRING_FISHERY', fallback='TECH_RUDDER',
    advisor='ADVISOR_GROWTH', water=1,
    fx=dict(commerce=(2, 0, 0, 0), health=1),
    flavors=[('FLAVOR_GROWTH', 2), ('FLAVOR_GOLD', 2)],
    one_line='+1 health, +2 gold; coastal',
    pedia="[COLOR_HIGHLIGHT_TEXT]Herring Smokehouse[COLOR_REVERT] cures herring in the smoke of smouldering wood chips. Great Yarmouth on the east coast of England grew rich on herring, and in 1599 Thomas Nashe wrote of a fisherman of that district who discovered by chance how smoke cures a herring and lets it keep. In the nineteenth century a lighter cure gave the kipper, split, salted and smoked, which tradition credits to John Woodger of Seahouses in Northumberland. A smoked herring is a cheap, rich food that keeps, and a smokehouse near the shoals turns one season's glut into a year of trade.",
    strategy='Build it in a coastal city with herring in reach to keep the city fed and paid.',
    icon_brief='Rows of golden-brown smoked herrings hanging on wooden rods in a dark tall brick smokehouse, smoke drifting up from smouldering chips on the floor.')

bld(key='TAMARIND_CONFECTIONERS', name='Tamarind Confectioners', res='TAMARIND', tech='TECH_HZ_CARNIVAL_SEASON',
    fallback='TECH_HZ_SUGAR_REFINING', advisor='ADVISOR_CULTURE',
    fx=dict(commerce=(2, 0, 1, 0), happy=1),
    flavors=[('FLAVOR_GROWTH', 2), ('FLAVOR_GOLD', 2), ('FLAVOR_CULTURE', 1)],
    one_line='+1 happiness, +2 gold, +1 culture',
    pedia="[COLOR_HIGHLIGHT_TEXT]Tamarind Confectioners[COLOR_REVERT] turn the sticky pulp of tamarind pods into sweets, syrups and preserves. Cooked with sugar, the sour pulp becomes a paste that is rolled into balls, pressed into bars or dusted with salt and chilli, as the sweet makers of Mexico still do. The Spanish and the Portuguese brought the tree to Mexico in the sixteenth century, and its candies became a favourite there. A street of confectioners is a city's pleasure on a feast day, and the sweets keep long enough to be sold far away, so that every caravan and every ship carries a little of the city's taste with it.",
    strategy='Build it where tamarind grows to sweeten the city\'s feast days.',
    icon_brief='A market stall heaped with brown tamarind sweets dusted red with chilli, glass jars of dark syrup and an open sack of tamarind pods.')

bld(key='LIGNUM_VITAE_TURNERY', name='Lignum Vitae Turnery', res='LIGNUM_VITAE', tech='TECH_HZ_PENDULUM_CLOCK',
    fallback='TECH_HZ_PENDULUM_CLOCK', advisor='ADVISOR_ECONOMY',
    fx=dict(yields=(0, 1, 0), ymod=(0, 5, 0)),
    flavors=[('FLAVOR_PRODUCTION', 4)],
    one_line='+1 production, +5 percent production',
    pedia="[COLOR_HIGHLIGHT_TEXT]Lignum Vitae Turnery[COLOR_REVERT] turns the heaviest wood in the trade into the parts that wear: pulley sheaves, bearings, bushings, mallet heads and rollers. The wood is so dense and so rich in its own resin that a bearing made of it runs for years without oil. In the early eighteenth century the English carpenter John Harrison built clocks almost entirely of wood, with lignum vitae wherever parts rubbed, and they kept time without being oiled. When the Portsmouth Block Mills began to make pulley blocks for the Royal Navy by machine early in the nineteenth century, the sheaves were turned from lignum vitae. Every lathe that works this wood gives the city's machines a longer life.",
    strategy='Build it where lignum vitae grows to make every workshop of the city more productive.',
    icon_brief='A turner at a treadle lathe shaping a dark olive-brown wooden pulley wheel, finished sheaves and mallets on a bench in a sunlit workshop.')

bld(key='TREPANG_CURING_HOUSE', name='Trepang Curing House', res='TREPANG', tech='TECH_NAVIGATION', fallback='TECH_NAVIGATION',
    advisor='ADVISOR_ECONOMY', water=1,
    fx=dict(yields=(0, 1, 0), commerce=(3, 0, 0, 0)),
    flavors=[('FLAVOR_GOLD', 3), ('FLAVOR_PRODUCTION', 1)],
    one_line='+1 production, +3 gold; coastal',
    pedia="[COLOR_HIGHLIGHT_TEXT]Trepang Curing House[COLOR_REVERT] prepares sea cucumbers for distant markets. The catch, gathered by wading and diving in the shallows, is boiled in great iron pans, dried, and smoked over slow fires until it is hard and dark, then sorted by size and quality. The Makassan crews who came to northern Australia with the monsoon built such processing camps on the beaches every season, and their smoked trepang went on to the Chinese market. A curing house turns a soft animal that spoils in hours into a cargo that keeps for years, and the trade that grew around it linked peoples who had never met before.",
    strategy='Build it in a coastal city with trepang in reach for a steady export trade.',
    icon_brief='Dark dried sea cucumbers spread on bamboo racks over a smoking fire on a tropical beach, iron boiling pans and a moored prau behind.')

bld(key='EIDERDOWN_QUILTERS', name='Eiderdown Quilters', res='EIDER', tech='TECH_MERCANTILISM', fallback='TECH_MERCANTILISM',
    advisor='ADVISOR_GROWTH',
    fx=dict(commerce=(2, 0, 0, 0), happy=1),
    flavors=[('FLAVOR_GROWTH', 2), ('FLAVOR_GOLD', 2)],
    one_line='+1 happiness, +2 gold',
    pedia="[COLOR_HIGHLIGHT_TEXT]Eiderdown Quilters[COLOR_REVERT] clean the down gathered from eider nests and sew it into quilts and coverlets. The raw down is full of grass, seaweed and twigs, and it must be cleaned by patient work until only the soft, light clusters remain. Eiderdown has long been one of the costliest of bedding materials, and the down gatherers guard their colonies (in Norway's Vega Archipelago the islanders even built small eider houses for the ducks to nest in) with care so that the ducks return each spring. A quilt of it is warm in a cold room and light on a sleeper, and it lasts for generations.",
    strategy='Build it where eider ducks nest to bring comfort and trade to the city.',
    icon_brief='Women shaking grey eiderdown through a wooden rack in a timber house, a finished white quilt folded on a bench and a window onto a cold sea.')

bld(key='SISAL_DECORTICATING_MILL', name='Sisal Decorticating Mill', res='SISAL', tech='TECH_AGRICULTURAL_ENGINEERING',
    fallback='TECH_AGRICULTURAL_ENGINEERING', advisor='ADVISOR_ECONOMY',
    fx=dict(yields=(0, 2, 0), commerce=(1, 0, 0, 0), free=[('BONUS_ROPE', 1)]),
    flavors=[('FLAVOR_PRODUCTION', 3), ('FLAVOR_GOLD', 1)],
    one_line='+2 production, +1 gold, provides Rope',
    pedia="[COLOR_HIGHLIGHT_TEXT]Sisal Decorticating Mill[COLOR_REVERT] strips the fibre from sisal leaves. The leaves are cut by hand and passed through machines that scrape away the green flesh, leaving long creamy fibres that are washed, dried in the sun and brushed before baling. Such mills worked the plantations of Mexico, East Africa and Brazil, and their fibre went into rope and twine for farms and ships. The plant came from southern Mexico and took its name from the little port of Sisal in Yucatan; today Brazil grows the most. A mill near the fields gives the city cordage of its own and steady work for its people.",
    strategy='Build it where sisal grows to supply the city with rope and production.',
    icon_brief='Long lines of creamy sisal fibre drying in the sun beside a corrugated-iron mill shed with a smoking chimney, carts of green leaves arriving.')

bld(key='CARNAUBA_WAX_WORKS', name='Carnauba Wax Works', res='CARNAUBA', tech='TECH_ORGANIC_CHEMISTRY',
    fallback='TECH_ORGANIC_CHEMISTRY', advisor='ADVISOR_ECONOMY',
    fx=dict(commerce=(3, 0, 0, 0), free=[('BONUS_WAX', 1)]),
    flavors=[('FLAVOR_GOLD', 3), ('FLAVOR_PRODUCTION', 1)],
    one_line='+3 gold, provides Wax',
    pedia="[COLOR_HIGHLIGHT_TEXT]Carnauba Wax Works[COLOR_REVERT] turn the powder beaten from carnauba leaves into blocks of hard yellow wax. The powder is melted, strained, cooled and refined into one of the hardest of the natural waxes. Much of it once went into candles; later the world bought it for polishes for floors, cars and shoes and for glossy coatings, and it still glazes sweets. The leaves are cut and dried in the sun before the wax is beaten off them, and the wax works give the people of the dry northeast of Brazil paid work close to home.",
    strategy='Build it where carnauba palms grow to sell wax to the world.',
    icon_brief='Blocks of pale yellow carnauba wax cooling in wooden moulds in a simple works, sacks of grey wax powder and a pile of dried palm leaves outside.')

bld(key='GAS_MANTLE_WORKS', name='Gas Mantle Works', res='MONAZITE', tech='TECH_INCANDESCENT_LIGHTING',
    fallback='TECH_INCANDESCENT_LIGHTING', advisor='ADVISOR_SCIENCE',
    fx=dict(commerce=(1, 2, 0, 0), happy=1, free=[('BONUS_RARE_EARTH_MINERALS', 1)]),
    flavors=[('FLAVOR_SCIENCE', 3), ('FLAVOR_GROWTH', 1)],
    one_line='+1 happiness, +1 gold, +2 research, provides Rare Earth Minerals',
    pedia="[COLOR_HIGHLIGHT_TEXT]Gas Mantle Works[COLOR_REVERT] make incandescent mantles: little knitted stockings soaked in a solution of thorium and cerium salts and burned to a fragile skeleton of oxide that glows brilliant white over a gas flame. In 1891 the Austrian chemist Carl Auer von Welsbach perfected the mixture of 99 parts thorium oxide to one part cerium oxide, and the mantle went on sale the next year; it kept gas lamps important for street lighting into the twentieth century. The thorium came from monazite sand shipped from Brazil and, later, India, and purified in chemical works. Such a works gives a city brighter streets and the beginnings of a rare-earth industry.",
    strategy='Build it where monazite sands lie to light the city and found a rare-earth industry.',
    icon_brief='A glowing white gas mantle in a brass street lamp at dusk, in front of a brick works with jars of pale powder and dark sand on a bench.')
