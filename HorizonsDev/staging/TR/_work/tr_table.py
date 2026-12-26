# -*- coding: utf-8 -*-
"""Batch TR (round 7 "Tapestry"): THE table - every name, number and text of the 17 new map resources and the
buildings that use them.  gen_tr.py writes all XML / TSV files from it; verify_tr.py checks them against it.
ASCII only.  No other file holds a number or a text of this batch.
"""

# ---------------------------------------------------------------------------------------------------------------
# improvement chains (ENGINE_FACTS_R7_BONUS 4.3): each stage gets a merge entry; per-resource yields per stage
# ---------------------------------------------------------------------------------------------------------------
CHAINS = {
    'plant': ['IMPROVEMENT_PLANT_GATHERING_CAMP', 'IMPROVEMENT_PLANT_PICKING_CAMP', 'IMPROVEMENT_PLANTATION',
              'IMPROVEMENT_VERTICAL_FARM'],
    'mine': ['IMPROVEMENT_STONE_TOOLS_WORKSHOP', 'IMPROVEMENT_MINE', 'IMPROVEMENT_SHAFT_MINE', 'IMPROVEMENT_MODERN_MINE',
             'IMPROVEMENT_CORE_MINE'],
    'quarry': ['IMPROVEMENT_EARLY_QUARRY', 'IMPROVEMENT_QUARRY', 'IMPROVEMENT_CORE_MINE'],
    'salt': ['IMPROVEMENT_SALT_GATHERER', 'IMPROVEMENT_QUARRY', 'IMPROVEMENT_CORE_MINE'],
    'sea': ['IMPROVEMENT_FISHING_BOATS'],
}

COAST_ALL = ['TERRAIN_COAST', 'TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL']

# ---------------------------------------------------------------------------------------------------------------
# resources.  yields = plot yield food/production/commerce; chain_y = the improvement yields per chain stage
# placement: terrains (TerrainBooleans), features + featterrains, relief flags, extra tags; iTilesPer tuned with
# _work\sim (run_sim.py) - see notes_TR.md for the simulated copies.
# ---------------------------------------------------------------------------------------------------------------
R = []


def res(**k):
    R.append(k)


res(key='GINSENG', name='Ginseng', glyph=233, kind='plant', chain='plant',
    reveal='TECH_GATHERING', trade='TECH_NATUROPATHY', yields=(0, 0, 3), health=1, happy=0,
    terrains=[], features=['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_TAIGA', 'TERRAIN_PLAINS'],
    hills=1, flat=1, minlat=5, tiles=34, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (1, 0, 3), (1, 0, 8)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Ginseng[COLOR_REVERT] (Panax ginseng) is a small, slow herb of the shady mountain forests of Manchuria, Korea and the Russian Far East. Its forked root, which can look like a little human figure, needs five years or more to mature, and Chinese medicine has prized it as a restorative for some two thousand years: the classic herbal attributed to Shennong already lists it. Wild roots became so scarce that they were worth their weight in silver, and Korea grew rich on cultivated roots. In 1716 the Jesuit Joseph-Francois Lafitau found the American species near Montreal, and when the Empress of China sailed from New York to Canton in 1784, ginseng was her chief cargo.",
    glyph_brief='a forked ginseng root with three small green leaves above it',
    icon_brief='A pale, forked ginseng root shaped faintly like a little man, with its stem of five-fingered green leaves and a cluster of red berries, lying on dark forest moss.',
    model_brief='A compact clump about 90 units across and 30 high of low ginseng plants: whorls of five-fingered bright green leaves on thin stems, each topped by a small cluster of red berries, growing in leaf litter under two or three short fern fronds. Colours: deep green, red berries, brown leaf mould. Ground: dark forest floor (the plot may carry forest).')

res(key='SANDALWOOD', name='Sandalwood', glyph=234, kind='plant', chain='plant',
    reveal='TECH_GATHERING', trade='TECH_HZ_MONSOON_SAILING', yields=(0, 1, 2), health=0, happy=1,
    terrains=[], features=['FEATURE_SAVANNA'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS', 'TERRAIN_SCRUB', 'TERRAIN_ROCKY'],
    hills=1, flat=1, tiles=26, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 1, 3), (0, 1, 8)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Sandalwood[COLOR_REVERT] (Santalum album) is a small tree of the dry forests of southern India and of Timor and the neighbouring islands. It is a half-parasite that taps the roots of other plants, and only its heartwood and roots carry the scent, which lasts for decades in a carved box. Hindus, Buddhists and Jains burn it as incense and smear its paste on images and foreheads; Chinese junks fetched it from Timor for centuries. Tipu Sultan of Mysore declared it a royal tree in 1792, and the state kept that monopoly into modern times. Between about 1790 and 1830 traders stripped Hawaii of its own sandalwood species to sell in Canton.",
    glyph_brief='a short log of pale golden heartwood with a wisp of incense smoke rising from it',
    icon_brief='A split log of sandalwood showing its golden heartwood, a carved sandalwood figure and a thin curl of grey incense smoke, on a dark red cloth.',
    model_brief='A clump about 110 units across and 55 high: two slender sandalwood trees with small dull green leaves and dark bark, a few cut billets of pale golden heartwood stacked beside them. Colours: olive green, grey-brown bark, golden wood. Ground: dry grass and red earth (the plot may carry savanna).')

res(key='CINCHONA', name='Cinchona', glyph=235, kind='plant', chain='plant',
    reveal='TECH_HZ_PHYSIC_GARDENS', trade='TECH_HZ_PHYSIC_GARDENS', yields=(0, 0, 3), health=0, happy=0,
    terrains=[], features=['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT', 'FEATURE_JUNGLE'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS', 'TERRAIN_LUSH', 'TERRAIN_MUDDY'],
    hills=1, flat=0, tiles=18, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 0, 4), (0, 0, 9)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Cinchona[COLOR_REVERT] trees grow in the cloud forests on the eastern slopes of the Andes, from Colombia to Bolivia. Their bitter bark cures the intermittent fevers we call malaria. Jesuits in Peru learned its use from the people of the Andes and sent it to Europe in the 1630s and 1640s, where it was sold as Jesuit's bark or Peruvian bark. Linnaeus named the genus in 1742 after a Countess of Chinchon who, the story went, had been cured by it. In 1820 the Paris chemists Pelletier and Caventou isolated its active alkaloid, quinine. Wild trees were stripped so fast that the British and the Dutch smuggled seeds and plants out of the Andes in the 1850s and 1860s and planted them in India and Java.",
    glyph_brief='a curled strip of reddish-brown bark beside a single glossy leaf',
    icon_brief='Curled quills of reddish-brown cinchona bark tied in a bundle, with a sprig of glossy oval leaves and pink tubular flowers, beside a small glass phial of white quinine powder.',
    model_brief='A clump about 100 units across and 60 high: two young cinchona trees with large glossy oval leaves with red veins and small clusters of pink flowers, one trunk partly stripped of its reddish bark, a few curled bark strips drying on a low rack. Colours: dark glossy green, pink, rust-brown. Ground: damp mountain soil (the plot is a forested hill).')

res(key='CAMPHOR', name='Camphor', glyph=236, kind='plant', chain='plant',
    reveal='TECH_GATHERING', trade='TECH_HZ_DISTILLATION', yields=(0, 1, 2), health=0, happy=0,
    terrains=['TERRAIN_LUSH'], features=['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT', 'FEATURE_BAMBOO'],
    featterrains=['TERRAIN_LUSH', 'TERRAIN_MUDDY', 'TERRAIN_MARSH'],
    hills=1, flat=1, tiles=22, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 1, 3), (0, 1, 8)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Camphor[COLOR_REVERT] is a white, waxy crystal with a sharp, cooling smell, distilled from the wood and leaves of the camphor laurel (Cinnamomum camphora), a huge evergreen of southern China, Taiwan and Japan; some temple trees there are more than a thousand years old. A different camphor came from the Dryobalanops trees of Borneo and Sumatra and was traded across the Indian Ocean. Camphor went into medicines, incense and embalming, and camphorwood chests kept moths from silk and wool. In the nineteenth century Taiwan's forests became the world's main source, and under Japanese rule its camphor was made a state monopoly in 1899, until chemists learned to make the crystal from turpentine.",
    glyph_brief='a white camphor crystal block in front of a green laurel leaf',
    icon_brief='A translucent white block of camphor crystal with a few loose crystals, lying on glossy green camphor laurel leaves with small black berries.',
    model_brief='A clump about 110 units across and 60 high: one broad camphor laurel with a dense rounded crown of glossy light green leaves and a thick grey furrowed trunk, a pile of pale wood chips at its foot. Colours: fresh green, grey bark, cream chips. Ground: moist dark soil (the plot may carry forest or bamboo).')

res(key='CORK_OAK', name='Cork Oak', glyph=237, kind='plant', chain='plant',
    reveal='TECH_GATHERING', trade='TECH_FERMENTATION', yields=(0, 1, 2), health=0, happy=0,
    terrains=[], features=['FEATURE_FOREST', 'FEATURE_SAVANNA', 'FEATURE_FOREST_YOUNG'],
    featterrains=['TERRAIN_PLAINS', 'TERRAIN_SCRUB', 'TERRAIN_ROCKY'],
    hills=1, flat=1, tiles=13, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 1, 3), (0, 1, 8)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Cork Oak[COLOR_REVERT] (Quercus suber) is an evergreen oak of the western Mediterranean - Portugal, Spain, southern France, Sardinia, Corsica and the Maghreb. Its thick, spongy outer bark can be stripped by hand without harming the tree, and it grows back: a tree is first stripped at about twenty-five years of age and then every nine years for two centuries. Cork floats, keeps out water and air and springs back when pressed, so it served as net floats, sandal soles and stoppers for amphorae in Antiquity and for glass bottles since the seventeenth century. In 1665 Robert Hooke looked at a thin slice of cork under his microscope and named its little boxes cells. Portugal still harvests about half of the world's cork from its open oak pastures, the montado.",
    glyph_brief='a cork stopper beside a curved slab of stripped bark',
    icon_brief='A curved slab of freshly stripped cork bark, rough grey outside and honey-coloured inside, with three cut cork stoppers in front of it and an oak sprig with an acorn.',
    model_brief='A clump about 110 units across and 55 high: one gnarled cork oak with a wide crown of small dark leaves; the lower trunk freshly stripped and glowing rust-red, the upper trunk still in thick grey ribbed bark; three curved bark slabs stacked against it. Colours: dark olive, rust-red, grey. Ground: dry yellow grass (the plot may carry open woodland).')

res(key='YERBA_MATE', name='Yerba Mate', glyph=238, kind='plant', chain='plant',
    reveal='TECH_GATHERING', trade='TECH_SPICE_TRADE', yields=(1, 0, 2), health=0, happy=0,
    terrains=[], features=['FEATURE_FOREST', 'FEATURE_FOREST_YOUNG', 'FEATURE_JUNGLE'],
    featterrains=['TERRAIN_LUSH', 'TERRAIN_MUDDY', 'TERRAIN_MARSH'],
    hills=1, flat=1, tiles=11, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 2), (1, 0, 3), (1, 0, 8)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Yerba Mate[COLOR_REVERT] (Ilex paraguariensis) is a holly of the subtropical forests of Paraguay, northeastern Argentina and southern Brazil. The Guarani people dried and drank its leaves long before Europeans came. The Jesuit missions among them learned to raise it from seed and planted it in large groves in the seventeenth century, so that the colonists called it Jesuit tea; after the order was expelled in 1767 the secret was lost and the leaf was again gathered from wild trees until plantations returned around 1900. The leaves are scorched over a fire, dried and ground, and the infusion, rich in caffeine, is sipped through a metal straw from a gourd that is passed around a circle of friends.",
    glyph_brief='a round mate gourd with a silver straw',
    icon_brief='A round dark calabash gourd heaped with green yerba, a silver bombilla straw standing in it, beside a sprig of glossy holly-like leaves.',
    model_brief='A clump about 90 units across and 45 high: three bushy yerba mate shrubs with glossy dark green oval leaves kept low by pruning, one leafy branch drying on a small wooden rack. Colours: dark green, brown wood, red soil. Ground: red earth (the plot may carry forest or jungle).')

res(key='BETEL', name='Betel', glyph=239, kind='plant', chain='plant',
    reveal='TECH_GATHERING', trade='TECH_NATUROPATHY', yields=(0, 0, 3), health=-1, happy=1,
    terrains=[], features=['FEATURE_JUNGLE', 'FEATURE_SWAMP', 'FEATURE_BAMBOO'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_LUSH', 'TERRAIN_MUDDY', 'TERRAIN_MARSH'],
    hills=1, flat=1, tiles=26, uniq=3,
    chain_y=[(0, 0, 1), (0, 0, 2), (0, 0, 4), (0, 0, 9)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Betel[COLOR_REVERT] is a chew made of two plants: a slice of the nut of the areca palm, wrapped with a smear of slaked lime in a heart-shaped leaf of the betel vine, a pepper relative. It stains the mouth red, sharpens the senses and is one of the oldest habits of tropical Asia - teeth stained by it have been found in burials in the Philippines thousands of years old. From India to Vietnam and across the Pacific islands a host offers betel to a guest, and it has its place at weddings and in temple offerings; hundreds of millions of people still chew it. The habit has its price: the cancer agency of the World Health Organization classes the areca nut as a cause of cancer.",
    glyph_brief='a heart-shaped green leaf wrapped around a red-brown nut',
    icon_brief='A folded heart-shaped green betel leaf wrapped around slices of red-brown areca nut, beside a whole orange areca nut and a small brass lime box.',
    model_brief='A clump about 100 units across and 60 high: one slender areca palm with a ring trunk and a small crown of feathery fronds holding a bunch of orange nuts, a betel vine with heart-shaped leaves climbing a short bamboo pole beside it. Colours: bright green, orange, pale trunk. Ground: humid dark soil (the plot carries jungle).')

res(key='LAPIS_LAZULI', name='Lapis Lazuli', glyph=240, kind='mineral', chain='mine',
    reveal='TECH_MINING', trade='TECH_HZ_CARAVAN_TRADE', yields=(0, 0, 3), health=0, happy=1,
    terrains=['TERRAIN_ROCKY', 'TERRAIN_JAGGED', 'TERRAIN_BARREN', 'TERRAIN_BADLAND', 'TERRAIN_SCRUB', 'TERRAIN_DESERT'],
    features=[], featterrains=[],
    hills=1, flat=0, tiles=17, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 4), (0, 0, 5), (0, 0, 6), (0, 0, 7)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Lapis Lazuli[COLOR_REVERT] is a deep blue rock of the mineral lazurite, flecked with white calcite and golden pyrite. For most of history nearly all of it came from one valley, the Kokcha in Badakhshan in northeastern Afghanistan, where the mines of Sar-i Sang have been worked for more than six thousand years. Carried by caravan, it reached the royal tombs of Ur, the cities of the Indus and the workshops of Egypt, where it was set into the gold mask of Tutankhamun. Ground and purified, it became ultramarine, the most costly blue a painter could buy. It is not the same stone as lazulite, a pale blue phosphate mineral with a similar name.",
    glyph_brief='a polished blue stone with gold flecks',
    icon_brief='A rough chunk and a polished oval cabochon of deep blue lapis lazuli with gold pyrite flecks and white veins, on a sandy brown stone.',
    model_brief='A clump about 90 units across and 35 high: a weathered grey rock outcrop split open to show a seam of deep royal-blue stone with gold flecks, a few blue chunks lying at its foot and a small pick leaning on it. Colours: ultramarine blue, gold glints, pale grey rock. Ground: bare stony hillside.')

res(key='OPALS', name='Opals', glyph=241, kind='mineral', chain='mine',
    reveal='TECH_MINING', trade='TECH_MINING', yields=(0, 0, 3), health=0, happy=1,
    terrains=['TERRAIN_DESERT', 'TERRAIN_SCRUB', 'TERRAIN_BADLAND', 'TERRAIN_DUNES', 'TERRAIN_BARREN'],
    features=[], featterrains=[],
    hills=1, flat=1, tiles=80, uniq=4,
    chain_y=[(0, 0, 1), (0, 0, 4), (0, 0, 5), (0, 0, 6), (0, 0, 7)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Opals[COLOR_REVERT] are made of silica and water. In precious opal, tiny spheres of silica lie in regular rows that split light into flashes of every colour, a play of colour no other gem shows. The Romans valued opal above almost any stone: Pliny tells of the senator Nonius, who went into exile rather than give his opal to Mark Antony. Europe's opal came for centuries from mines near Cervenica in present-day Slovakia. From the 1870s miners found far richer fields in the dry outback of Australia - in Queensland, at White Cliffs in the 1890s, at Lightning Ridge from about 1903 and from 1915 at Coober Pedy - and Australia has supplied most of the world's precious opal ever since.",
    glyph_brief='an oval stone flashing green, blue and red',
    icon_brief='A polished oval opal flashing green, blue, orange and red, beside a rough piece of sandstone with a seam of opal, on red desert sand.',
    model_brief='A clump about 90 units across and 25 high: a low mound of pale spoil around a small square shaft opening with a short wooden windlass over it, a few pieces of rock showing rainbow flashes lying on the mound. Colours: cream and orange-red earth, weathered wood, sparks of green and blue. Ground: red-brown desert.')

res(key='NITRE', name='Nitre', glyph=242, kind='mineral', chain='salt',
    reveal='TECH_ALCHEMY', trade='TECH_GUNPOWDER', yields=(0, 2, 1), health=0, happy=0,
    terrains=['TERRAIN_SALT_FLATS', 'TERRAIN_DESERT'], features=['FEATURE_CAVES'],
    featterrains=['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS', 'TERRAIN_SCRUB', 'TERRAIN_ROCKY', 'TERRAIN_BARREN', 'TERRAIN_BADLAND'],
    hills=1, flat=1, tiles=53, uniq=4,
    chain_y=[(0, 1, 0), (0, 2, 1), (0, 3, 2)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Nitre[COLOR_REVERT], or saltpeter, is potassium nitrate, a white salt that forms where organic matter rots in a warm, dry place: as a crust on the floors of caves, in old stables and cellars, and in the soils of hot plains such as Bihar in India. It makes up about three quarters of gunpowder, whose formula Chinese alchemists found by the ninth century, so every gunpowder state hunted for it: European saltpetermen dug up dovecotes and barns, the East India Company shipped it from Bengal, and American miners leached it from Mammoth Cave during the War of 1812. The Atacama desert of Chile holds the sodium nitrate called Chile saltpeter, which was fought over in the War of the Pacific of 1879 to 1884.",
    glyph_brief='a heap of white crystals beside a small black powder keg',
    icon_brief='A heap of white needle-like saltpeter crystals in a wooden scoop, with a small black powder keg and a lump of yellow sulphur beside it.',
    model_brief='A clump about 90 units across and 20 high: a low flat crust of white crystalline salt with jagged needle crystals, two shallow leaching tubs of grey wood and a small heap of scraped white earth. Colours: white, grey-brown, pale ochre. Ground: dry pale earth (the plot may be a salt flat or a cave mouth).')

res(key='GUANO', name='Guano', glyph=243, kind='mineral', chain='salt',
    reveal='TECH_AGRICULTURE', trade='TECH_HZ_MINERAL_FERTILIZERS', yields=(1, 1, 1), health=0, happy=0,
    terrains=['TERRAIN_DESERT', 'TERRAIN_BARREN', 'TERRAIN_ROCKY', 'TERRAIN_SCRUB', 'TERRAIN_DUNES', 'TERRAIN_SALT_FLATS'],
    features=[], featterrains=[],
    hills=1, flat=1, coastal=1, tiles=21, uniq=4,
    chain_y=[(1, 0, 0), (2, 0, 1), (2, 1, 2)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Guano[COLOR_REVERT] is the droppings of seabirds, piled up over thousands of years on rainless islands and coasts where nothing washes it away; the deposits of the islands off Peru were tens of metres thick. Rich in nitrogen and phosphate, it is a superb fertilizer. The Inca rationed it among the farming villages and, the chronicler Garcilaso de la Vega wrote, punished with death anyone who killed the birds. Alexander von Humboldt brought samples to Europe in 1804, and from the 1840s ships carried millions of tons to the exhausted fields of Europe and North America. The guano age made Peru's government rich for three decades, at a terrible cost to the indentured Chinese labourers who dug it.",
    glyph_brief='a white-capped rock with a seabird standing on it',
    icon_brief='A rocky island crusted white and pale yellow with guano, seabirds wheeling above it and a sack of guano with a scoop in front, against a blue sea.',
    model_brief='A clump about 100 units across and 40 high: a stepped rock knoll thickly crusted with chalky white and pale yellow guano, with a cut face where diggers have worked, a few white seabirds (simple static shapes) sitting on the top ledge. Colours: chalk white, pale yellow, dark brown rock. Ground: dry coastal rock.')

res(key='MALACHITE', name='Malachite', glyph=244, kind='mineral', chain='mine',
    reveal='TECH_MINING', trade='TECH_HZ_GLAZING', yields=(0, 1, 2), health=0, happy=0,
    terrains=['TERRAIN_DESERT', 'TERRAIN_SCRUB', 'TERRAIN_PLAINS', 'TERRAIN_GRASSLAND', 'TERRAIN_TAIGA', 'TERRAIN_ROCKY'],
    features=[], featterrains=[],
    hills=1, flat=0, tiles=61, uniq=4,
    chain_y=[(0, 1, 0), (0, 2, 2), (0, 2, 3), (0, 2, 4), (0, 3, 4)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Malachite[COLOR_REVERT] is a copper carbonate that forms where water seeps through copper ore near the surface, building up rounded masses with bands of light and dark green. It was among the first copper ores ever smelted, and the Egyptians, who mined it in Sinai, ground it into a green eye paint and a painter's pigment. In the nineteenth century the mines of the Urals yielded blocks weighing tonnes. Russian craftsmen sawed them into thin slices and fitted them together like a puzzle on columns, vases and tables, the technique called Russian mosaic; the Malachite Room of the Winter Palace in Saint Petersburg, finished in 1839, is its showpiece. Today most malachite comes from the copper belt of Congo and Zambia.",
    glyph_brief='a polished green stone with concentric dark bands',
    icon_brief='A polished slab of malachite showing concentric rings of light and dark green, beside a rough rounded green lump and a small copper ingot.',
    model_brief='A clump about 90 units across and 30 high: a weathered brown rock outcrop with patches and rounded bulges of vivid banded green on its broken face, a few green lumps at its foot and a small heap of grey spoil. Colours: emerald green bands, brown rock, grey. Ground: dry hillside.')

res(key='ALABASTER', name='Alabaster', glyph=245, kind='mineral', chain='quarry',
    reveal='TECH_HARD_HAMMER_PERCUSSION', trade='TECH_SCULPTURE', yields=(0, 2, 1), health=0, happy=0,
    terrains=['TERRAIN_PLAINS', 'TERRAIN_SCRUB', 'TERRAIN_DESERT', 'TERRAIN_ROCKY'], features=[], featterrains=[],
    hills=1, flat=1, tiles=90, uniq=4,
    chain_y=[(0, 0, 1), (0, 1, 3), (0, 2, 5)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Alabaster[COLOR_REVERT] is a name given to two soft, fine-grained white stones that glow when light shines through them. The alabaster of the ancient Near East was mostly calcite: the Egyptians quarried it at Hatnub for vases, jars and the canopic jars that held the organs of the dead. True alabaster is a fine form of gypsum, soft enough to carve with a knife. The Assyrian kings lined their palaces at Nineveh and Nimrud with reliefs carved in it, the Etruscans of Volterra made funeral urns of it, and from the fourteenth to the sixteenth centuries the alabaster men of Nottingham sent carved altarpieces all over Europe. Cut thin, it served as window panes in early churches.",
    glyph_brief='a translucent white vase with a soft glow',
    icon_brief='A translucent creamy-white alabaster vase glowing softly from a lamp behind it, beside a rough white block with a chisel.',
    model_brief='A clump about 90 units across and 30 high: a small open quarry face of creamy white, slightly translucent stone with neat cut steps, two squared white blocks and a wooden sledge in front. Colours: cream white, honey, grey shadow. Ground: dry pale earth.')

res(key='MICA', name='Mica', glyph=246, kind='mineral', chain='mine',
    reveal='TECH_MINING', trade='TECH_MINING', yields=(0, 2, 1), health=0, happy=0,
    terrains=['TERRAIN_TUNDRA', 'TERRAIN_TAIGA', 'TERRAIN_JAGGED', 'TERRAIN_PERMAFROST', 'TERRAIN_ROCKY'], features=[],
    featterrains=[], hills=1, flat=1, tiles=122, uniq=4,
    chain_y=[(0, 1, 0), (0, 2, 2), (0, 2, 3), (0, 2, 4), (0, 3, 4)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Mica[COLOR_REVERT] is a family of minerals that split into thin, clear, flexible sheets; the big crystals, called books, grow in the coarse granite veins called pegmatites. The Hopewell people of Ohio cut mica into hands, claws and profiles two thousand years ago, and Russians glazed their windows and lanterns with it - the common white mica is still called muscovite after Muscovy glass. Because it does not burn and does not conduct electricity, mica became indispensable to the electrical age, in condensers, radio valves, irons and toasters. In the first half of the twentieth century the mica belt of Bihar in India supplied most of the world's sheet mica, split by hand with knives into leaves thinner than paper.",
    glyph_brief='a stack of thin silvery sheets fanned out',
    icon_brief='A thick book of silvery-bronze mica with thin transparent sheets peeling off it, one held up against the light, beside a dark rock with glittering flakes.',
    model_brief='A clump about 90 units across and 30 high: a pale granite outcrop with a broad vein of glittering silvery and bronze crystal plates stacked like books, a few loose glinting sheets on the ground. Colours: silver, bronze, pinkish grey granite. Ground: cold stony ground.')

res(key='OYSTERS', name='Oysters', glyph=247, kind='sea', chain='sea',
    reveal='TECH_TRAP_FISHING', trade='TECH_FISHING', yields=(2, 0, 1), health=1, happy=0,
    terrains=COAST_ALL + ['TERRAIN_LAKE_SHORE'], features=[], featterrains=[],
    minarea=10, maxlat=9, tiles=240, uniq=3,
    chain_y=[(2, 0, 1)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Oysters[COLOR_REVERT] are bivalves that grow in dense reefs in shallow, brackish estuaries and bays, each one filtering great quantities of water for the plankton it eats. People have gathered them since the Stone Age: the shell mounds left on the coasts of Denmark, Brazil, Japan and North America are many metres high. Around 100 BC the Roman Sergius Orata raised oysters in beds in the Lucrine Lake near Baiae and grew rich selling them. Nineteenth-century New York, Chesapeake Bay and the Arcachon basin in France ate oysters by the hundred million, until overfishing and pollution destroyed most of the wild reefs and farming took their place.",
    glyph_brief='an open oyster shell with a pale grey-white body',
    icon_brief='A rough grey oyster shell opened to show its glistening pale flesh and pearly lining, beside a few closed shells on wet seaweed.',
    model_brief='A sea clump about 80 units across, z from -6 to +10: a low reef of rough grey oyster shells breaking the water surface, with three or four marker stakes of weathered wood standing out of the water around it and a blended ring of pale foam at z 1. Colours: grey and white shells, brown stakes, foam. Origin at the water surface.')

res(key='RED_CORAL', name='Red Coral', glyph=248, kind='sea', chain='sea',
    reveal='TECH_TRAP_FISHING', trade='TECH_TRADE', yields=(0, 0, 3), health=0, happy=1,
    terrains=COAST_ALL, features=[], featterrains=[],
    minarea=10, minlat=3, maxlat=7, tiles=122, uniq=3,
    chain_y=[(0, 0, 3)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Red Coral[COLOR_REVERT] (Corallium rubrum) is not the reef-building coral of tropical seas but a precious coral: the hard, blood-red skeleton of small colonies that branch like little leafless trees in dim caves and under rocky overhangs of the western Mediterranean, from a few tens to some hundreds of metres down. Fishermen dragged it up with a heavy wooden cross hung with nets. Pliny wrote that the people of India prized coral as much as Romans prized pearls, and red coral beads became the regalia of the kings of Benin in West Africa. Polished and carved, it was worn as an amulet against the evil eye. Since the early nineteenth century Torre del Greco near Naples has been the capital of coral carving.",
    glyph_brief='a small branching red coral sprig',
    icon_brief='A branching sprig of polished blood-red coral beside a short string of round red coral beads, on deep blue water.',
    model_brief='A sea clump about 80 units across, z from -8 to +8: a small coral-fishing boat at anchor with a wooden cross dredge hanging over its side, and just under the surface a few branching red coral sprigs visible through clear water, with a blended wave decal at z 1. Colours: red, weathered blue boat, white foam. Origin at the water surface.')

res(key='STURGEON', name='Sturgeon', glyph=249, kind='sea', chain='sea',
    reveal='TECH_TRAP_FISHING', trade='TECH_FISHING', yields=(2, 0, 1), health=1, happy=0,
    terrains=COAST_ALL + ['TERRAIN_LAKE_SHORE', 'TERRAIN_LAKE'], features=[], featterrains=[],
    minarea=4, minlat=6, maxlat=11, tiles=143, uniq=3,
    chain_y=[(2, 0, 1)],
    pedia="[COLOR_HIGHLIGHT_TEXT]Sturgeon[COLOR_REVERT] are among the oldest fish alive, a lineage that already swam in the seas of the dinosaurs, with a shark-like tail, a long snout and rows of bony plates instead of scales. Most live in the sea or in great lakes and swim up rivers to spawn; the beluga of the Caspian and the Black Sea can grow longer than six metres and weigh more than a tonne. Their eggs, salted, are caviar, and their swim bladders gave isinglass, used to clear beer and wine. The fisheries of the Volga delta at Astrakhan fed the tables of tsars and shahs for centuries. Dams and overfishing have made sturgeon the most threatened family of animals on Earth, and the caviar trade has been controlled under the CITES convention since 1998.",
    glyph_brief='a long fish with a pointed snout and bony back plates',
    icon_brief='A great grey sturgeon with its long pointed snout, whisker barbels and a row of white bony plates along its back, above a small dish of black caviar.',
    model_brief='A sea clump about 90 units across, z from -8 to +10: a long grey sturgeon arching half out of the water, its bony back plates and shark-like tail showing, with a ring of ripples and a blended foam decal at z 1. Colours: slate grey, white belly, foam. Origin at the water surface. (A static fish shape, no animation.)')

# ---------------------------------------------------------------------------------------------------------------
# buildings.  kind ord / ww.  tech, cost from the house table at the tech's cost column (gen computes and checks).
# 'raw' = RawVicinityBonus (the resource inside the city's radius - works without the improvement hookup).
# 'fx' = effect tags in a small DSL turned into XML by gen_tr.py:
#   yields:(f,p,c) commerce:(g,r,c,e) cmod:(g,r,c,e) ymod:(f,p,c) health:n happy:n disease:n airpol:n waterpol:n
#   bonus_happy:[(BONUS,n)] free:[(BONUS,n)] milprod:n gp:(UNIT,n) routes:n
# ---------------------------------------------------------------------------------------------------------------
B = []


def bld(**k):
    B.append(k)


bld(key='RED_GINSENG_STEAMERY', name='Red Ginseng Steamery', res='GINSENG', kind='ord', tech='TECH_ANCIENT_MEDICINE',
    advisor='ADVISOR_GROWTH', flavors=[('FLAVOR_GROWTH', 4), ('FLAVOR_GOLD', 3)],
    fx=dict(health=1, commerce=(2, 0, 0, 0)),
    one_line='+1 health, +2 gold',
    pedia="Fresh ginseng roots rot within weeks, so Korean growers learned to steam them and then dry them slowly in the sun and over low fires. The process turns the pale root a translucent reddish brown - red ginseng - and lets it keep for years. Red ginseng became the most valuable export of the Joseon kingdom to China; the merchants of Kaesong, the old Goryeo capital, dominated the trade, and the government taxed the trade and limited how much could leave the country. The roots were graded by age, size and shape, and the best, packed in fine boxes, travelled with the tribute missions to Beijing.",
    strategy="Build it in a city with ginseng nearby for a healthier city and a steady export income.",
    icon_brief='A low Korean tile-roofed shed with steam rising from a large iron cauldron in its open front, rows of reddish ginseng roots drying on bamboo trays outside.')

bld(key='SANDALWOOD_CARVERS', name='Sandalwood Carvers', res='SANDALWOOD', kind='ord', tech='TECH_SCULPTURE',
    advisor='ADVISOR_CULTURE', flavors=[('FLAVOR_CULTURE', 5)],
    fx=dict(commerce=(1, 0, 2, 0)),
    one_line='+2 culture, +1 gold',
    pedia="The close grain of sandalwood heartwood takes the finest detail a knife can give, and the carving keeps its scent for a lifetime. In Karnataka in southern India hereditary families of carvers made boxes, caskets, panels and images of the gods from it, covering every surface with leaves, animals and scenes from the epics. Sandalwood was also cut into fans, combs and beads, and the shavings and sawdust were never wasted: they went to incense makers and to the presses that made the oil. Carved sandalwood boxes were among the gifts that Indian princes sent to foreign courts.",
    strategy="A modest source of culture for a city that has sandalwood trees in its radius.",
    icon_brief='A carver sitting cross-legged in an open workshop, finishing an intricately carved golden-brown sandalwood box, with a small carved elephant and a heap of pale shavings beside him.')

bld(key='ATTAR_DISTILLERY', name='Attar Distillery', res='SANDALWOOD', kind='ord', tech='TECH_HZ_DISTILLATION',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 4), ('FLAVOR_CULTURE', 2)],
    fx=dict(free=[('BONUS_PERFUME', 1)], happy=1, waterpol=1),
    one_line='provides Perfume; +1 happiness',
    pedia="Attar is a natural perfume made the old Indian way, above all in the town of Kannauj on the Ganges. Petals of roses, jasmine or other flowers are heated with water in a sealed copper still over a wood fire; the fragrant vapour runs through a bamboo pipe into a copper receiver that sits in cool water and holds sandalwood oil. The oil absorbs the scent, and the process is repeated for days until it is saturated. Kannauj makers even capture the smell of the first rain on dry earth by distilling baked clay. Sandalwood oil is the base of nearly every traditional attar.",
    strategy="Turns local sandalwood into Perfume for the whole trade network, which many shops and luxury buildings use; it also cheers its own city.",
    icon_brief='A row of round copper stills set in a clay furnace with wood fires, long bamboo pipes leading to copper receivers standing in a water trough, baskets of red rose petals in front.')

bld(key='QUININE_WORKS', name='Quinine Works', res='CINCHONA', kind='ord', tech='TECH_CHEMISTRY',
    advisor='ADVISOR_GROWTH', flavors=[('FLAVOR_GROWTH', 5), ('FLAVOR_SCIENCE', 2)],
    fx=dict(health=1, disease=-15),
    one_line='-15 disease per turn, +1 health',
    pedia="In 1820 the Paris pharmacists Pierre-Joseph Pelletier and Joseph Bienaime Caventou extracted the alkaloid quinine from cinchona bark, and within a few years works in France, Britain, Germany and the United States were grinding bark, leaching it with acids and solvents and crystallising quinine sulfate. A measured dose replaced the doubtful powders of bark. Taken daily, quinine let soldiers, traders and missionaries survive in malarial lands, and it played its part in the colonial scramble for the tropics; tonic water began as a way to take it. Quinine remained the main drug against malaria until synthetic drugs replaced it in the twentieth century.",
    strategy="Build it where cinchona grows to push disease down hard; worth having in any large or crowded city that qualifies.",
    icon_brief='A nineteenth-century brick works with a tall chimney, inside copper vats and glass jars of white crystals, sacks of reddish bark stacked at the door.')

bld(key='CINCHONA_PLANTATION', name='Cinchona Plantation', res='CINCHONA', kind='ord', tech='TECH_HZ_SCIENTIFIC_EXPEDITIONS',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 4), ('FLAVOR_GROWTH', 2)],
    fx=dict(yields=(1, 0, 0), commerce=(3, 0, 0, 0)),
    one_line='+1 food, +3 gold',
    pedia="By the 1850s the wild cinchona trees of the Andes were being cut faster than they grew, and the Andean republics forbade the export of seeds. In 1860 Clements Markham led a British expedition that brought plants out of Peru for new plantations in the Nilgiri hills of southern India; in 1865 the trader Charles Ledger sold the Dutch government seeds collected by his Bolivian servant Manuel Incra Mamani, whose trees proved the richest in quinine ever found. The Dutch plantations on Java, grafted and selected with care, soon produced most of the world's bark.",
    strategy="A plantation that turns cinchona into a dependable income once scientific expeditions have taught how to grow it.",
    icon_brief='Terraced rows of young cinchona trees on a misty green hillside, workers stripping reddish bark into baskets, a planter\'s bungalow in the background.')

bld(key='CAMPHOR_STILL', name='Camphor Still', res='CAMPHOR', kind='ord', tech='TECH_HZ_DISTILLATION',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 5)],
    fx=dict(commerce=(3, 0, 0, 0), disease=-5),
    one_line='+3 gold, -5 disease per turn',
    pedia="Camphor was won in the forest itself. Workers felled a camphor laurel, cut the wood into chips and packed them into a wooden tub set over a pot of boiling water; the steam carried the camphor up into a cooled chamber or an earthenware pot, where it settled as white crystals. In the mountains of Taiwan and of southern Japan thousands of such stills smoked in the nineteenth century, and the camphor workers pushed ever deeper into the forests, often into bloody conflict with the island's indigenous peoples. The crude crystals were refined by sublimation before sale.",
    strategy="Build it in a city with camphor laurels in its radius for gold and a little protection against disease.",
    icon_brief='A rough timber shed in a forest clearing, a wooden tub over a smoking clay furnace, white crystals scraped from the cooling pot into a basket, a felled camphor log beside it.')

bld(key='CELLULOID_WORKS', name='Celluloid Works', res='CAMPHOR', kind='ord', tech='TECH_ORGANIC_CHEMISTRY',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 4), ('FLAVOR_CULTURE', 3)],
    fx=dict(yields=(0, 2, 0), commerce=(0, 0, 2, 0), airpol=2),
    one_line='+2 production, +2 culture',
    pedia="Celluloid, the first widely used plastic, is nitrocellulose softened with camphor. Alexander Parkes showed a similar material in London in 1862, and in 1870 the American brothers John Wesley and Isaiah Hyatt patented celluloid and soon made it by the ton. It imitated ivory, tortoiseshell and coral in billiard balls, combs, collars and piano keys, and from 1889 it was cast as the flexible roll film that made cinema possible. Its weakness was fire: celluloid burns fiercely, and nitrate film fires destroyed cinemas and archives until safer plastics replaced it.",
    strategy="An early plastics works: production for the city and culture from the film it makes possible, at the price of some air pollution.",
    icon_brief='A brick factory hall with rollers pressing creamy translucent sheets, a rack of combs, billiard balls and a reel of film on a bench.')

bld(key='CORK_WORKSHOP', name='Cork Workshop', res='CORK_OAK', kind='ord', tech='TECH_GLASS_BLOWING',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 3), ('FLAVOR_GROWTH', 2)],
    fx=dict(commerce=(1, 0, 0, 0), bonus_happy=[('BONUS_ALCOHOL', 1)]),
    one_line='+1 gold; +1 happiness with Alcohol',
    pedia="Stripped bark is stacked to season in the open, boiled to make it supple and flat, and then graded by thickness. The best boards are cut into stoppers. For centuries this was hand work: a cutter shaped each stopper with a broad, very sharp knife. Sealed glass bottles, which spread from the seventeenth century, made the cork stopper indispensable, because a wine that could be stored on its side could age for years; by the eighteenth century cork workshops in Catalonia and Portugal were sending stoppers all over Europe. Scraps went into floats, insulation and floor tiles.",
    strategy="Stoppers keep wine and spirits sound: with Alcohol in the network the city is happier, and the trade pays a little gold.",
    icon_brief='A sunlit workshop with stacks of boiled cork boards, a craftsman cutting stoppers at a bench with a broad knife, baskets of finished stoppers and a row of green glass bottles.')

bld(key='YERBA_MILL', name='Yerba Mill', res='YERBA_MATE', kind='ord', tech='TECH_COLONIALISM',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 3), ('FLAVOR_GROWTH', 2)],
    fx=dict(happy=1, ymod=(0, 5, 0)),
    one_line='+1 happiness, +5 percent production',
    pedia="Yerba mate is prepared in three steps. The cut branches are passed quickly through a fire, which stops the leaves from blackening; they are then dried for a day or more on a wooden frame over a slow fire, the barbacua; finally the dry leaf is beaten and ground. In the Jesuit missions of the seventeenth and eighteenth centuries this work was done in the villages of the Guarani, and the mate went by river to Santa Fe and Buenos Aires and overland as far as Peru and Chile. In the twentieth century mills in Misiones and southern Brazil mechanised the process, and mate became the everyday drink of the whole region.",
    strategy="Workers who drink mate work longer: a small production bonus and a happier city where yerba grows nearby.",
    icon_brief='An open-sided timber drying house with green branches spread on a raised wooden lattice over a slow fire, sacks of ground yerba and a mate gourd on a bench in front.')

bld(key='BETEL_VINE_HOUSE', name='Betel Vine House', res='BETEL', kind='ord', tech='TECH_SPICE_TRADE',
    advisor='ADVISOR_CULTURE', flavors=[('FLAVOR_GOLD', 3), ('FLAVOR_CULTURE', 3)],
    fx=dict(commerce=(2, 0, 1, 0)),
    one_line='+2 gold, +1 culture',
    pedia="The betel vine wants shade, warmth and damp air, so in Bengal, Assam and much of tropical Asia it is grown in long enclosures roofed and walled with bamboo, reeds and thatch, where the vines climb rows of poles in a green half-light. Growers pick the leaves every few weeks and send them fresh to market, wrapped in wet cloth. Areca nuts from the palms nearby are husked, boiled or sun-dried and sliced. Shops that fold betel leaf, nut, lime and spices into a quid are a fixture of every street from Karachi to Manila.",
    strategy="A little gold and culture for a city that grows betel; the chew itself already cheers every city that has it.",
    icon_brief='A long dim enclosure of bamboo and thatch, rows of heart-leaved betel vines climbing tall poles in green light, a grower carrying a basket of fresh leaves out of the door.')

bld(key='ULTRAMARINE_GRINDER', name='Ultramarine Grinder', res='LAPIS_LAZULI', kind='ord', tech='TECH_OIL_PAINTING',
    advisor='ADVISOR_CULTURE', flavors=[('FLAVOR_CULTURE', 6)],
    fx=dict(cmod=(0, 0, 2, 0), commerce=(0, 0, 3, 0)),
    one_line='+3 culture, +2 percent culture',
    pedia="Ground lapis lazuli gives only a greyish blue; the grey calcite and other minerals have to be taken out. The method that painters used was written down around 1400 by the Florentine Cennino Cennini in his Book of the Art: the powder is kneaded into a dough of pine resin, gum mastic and wax, left for days, and then kneaded under a mild lye, which draws out the pure blue particles and leaves the rest in the dough. The first extraction gave the deepest, most costly blue, which patrons reserved for the robe of the Virgin. Natural ultramarine cost more than gold until a synthetic version was made in 1826.",
    strategy="A city near lapis lazuli makes the painter's most precious blue: a solid boost to its culture.",
    icon_brief='A Renaissance workshop table: a stone slab and muller with deep blue powder, a ball of resin dough kneaded in a bowl of liquid turning blue, small shells filled with brilliant ultramarine.')

bld(key='SAR_I_SANG_LAPIS_MINES', name='Lapis Mines of Sar-i Sang', res='LAPIS_LAZULI', kind='ww', tech='TECH_HZ_CARAVAN_TRADE',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 8), ('FLAVOR_CULTURE', 3)],
    fx=dict(free=[('BONUS_HZ_LAPIS_LAZULI', 2)], routes=1, commerce=(3, 0, 0, 0), tourism=2),
    one_line='2 extra Lapis Lazuli to trade, +1 trade route, +3 gold',
    pedia="High in the Kokcha valley of Badakhshan, in northeastern Afghanistan, the lapis lazuli mines of Sar-i Sang have been worked for more than six thousand years, making them among the oldest mines still in use. Miners split the rock by lighting fires against the face and throwing cold water on it, then carried the blue stone down by donkey. From here lapis went by caravan across Iran to Mesopotamia, down to the cities of the Indus and on to Egypt; the royal graves of Ur, around 2500 BC, are full of it. Marco Polo described the mountain of azure stone in Badakhshan, and the mines have supplied the world's finest lapis ever since.",
    strategy="Founding the great lapis trade gives you extra lapis to sell or give away and an extra trade route in this city; it needs lapis lazuli in the city's radius.",
    icon_brief='A narrow mine entrance high on a bare grey mountainside above a green river valley, miners leading a line of donkeys loaded with blue stones down a zigzag path.',
    splash_brief='The Kokcha valley in Badakhshan: steep bare grey mountains, a glacial green river far below, small mine mouths blackened by fire-setting high on the cliff, a donkey caravan carrying deep blue stones down a zigzag path toward a distant mudbrick caravanserai in warm late light.')

bld(key='OPAL_CUTTERS', name='Opal Cutters', res='OPALS', kind='ord', tech='TECH_CURRENCY',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 6)],
    fx=dict(cmod=(2, 0, 0, 0), commerce=(3, 0, 0, 0)),
    one_line='+2 percent gold, +3 gold',
    pedia="An opal has to be cut to follow its colour. The cutter saws the rough stone, grinds away the dull potch and the sandstone around it, and shapes a domed cabochon on wet wheels so that the play of colour shows best from above; opal is never faceted. Water inside the stone means it must be kept cool, because heat and rapid drying make it craze. Where the precious layer is too thin to stand alone, cutters glue it to a backing of black stone - the doublets and triplets of the Australian fields. In Pliny's Rome a fine opal could be worth a fortune.",
    strategy="Polished opals fetch a high price: a city near an opal field earns more gold.",
    icon_brief='A cutter at a small grinding wheel holding up a glowing domed opal, a tray of finished stones flashing red, green and blue beside rough pieces in a bowl of water.')

bld(key='NITRARY', name='Nitrary', res='NITRE', kind='ord', tech='TECH_GUNPOWDER',
    advisor='ADVISOR_MILITARY', flavors=[('FLAVOR_MILITARY', 5), ('FLAVOR_PRODUCTION', 2)],
    fx=dict(milprod=10, waterpol=1), obsolete='TECH_HZ_NITROGEN_FIXATION',
    one_line='+10 percent military production; obsolete with Nitrogen Fixation',
    pedia="Natural saltpeter was never enough for the armies of the gunpowder age, so states farmed it. In a nitrary, long beds or heaps of earth mixed with dung, ashes, straw and plaster rubble were kept under a roof, turned and watered with urine for a year or two; bacteria turned the nitrogen into nitrates. The ripe earth was leached with water, the liquor boiled with wood ash and the crystals refined. From 1775 the chemist Antoine Lavoisier directed the French gunpowder administration and greatly raised the output of its saltpeter works. Nitraries vanished once Chilean nitrate and then the Haber-Bosch process made nitrogen cheap.",
    strategy="A city with saltpeter nearby makes its own powder: military units are built faster there, until nitrogen fixation makes the old beds pointless.",
    icon_brief='A long low shed with an open side showing heaped beds of dark earth, workers turning them with shovels, wooden leaching tubs and a boiling pan with white crystals in front.')

bld(key='GUANO_DEPOT', name='Guano Depot', res='GUANO', kind='ord', tech='TECH_HZ_MINERAL_FERTILIZERS',
    advisor='ADVISOR_GROWTH', flavors=[('FLAVOR_GROWTH', 6)],
    fx=dict(free=[('BONUS_FERTILIZERS', 1)], yields=(1, 0, 0), waterpol=1),
    one_line='provides Fertilizers; +1 food',
    pedia="A guano depot was a loading place and a warehouse: diggers cut the hardened deposit with picks, wheeled it to the cliff edge and sent it down canvas chutes into the holds of waiting ships, and at the ports of Europe and North America it was stored, sieved and sold by the sack to farmers. Agricultural chemists such as Justus von Liebig explained why it worked so well - it returned nitrogen and phosphorus to the soil - and British farmers bought hundreds of thousands of tons a year in the middle of the nineteenth century. Mixed with other materials it became the first commercial fertilizer.",
    strategy="Turns a guano deposit into Fertilizers for the whole trade network, which farms and food buildings use; the city also gets a little food.",
    icon_brief='A wooden warehouse on a dock with sacks stamped with a seabird mark, a canvas chute pouring pale powder from a cliff into a ship, a farmer\'s cart being loaded.')

bld(key='CHINCHA_GUANO_WORKS', name='Chincha Islands Guano Works', res='GUANO', kind='ww', tech='TECH_HZ_MINERAL_FERTILIZERS',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 7), ('FLAVOR_GROWTH', 5)],
    fx=dict(free=[('BONUS_FERTILIZERS', 2)], cmod=(25, 0, 0, 0)),
    one_line='2 Fertilizers to trade, +25 percent gold',
    pedia="The three small granite Chincha Islands lie off the port of Pisco in Peru. Under them lay guano deposits tens of metres deep, built up by cormorants, boobies and pelicans over millennia. From the 1840s the Peruvian state leased the digging to merchant houses, and for some thirty years guano was the main income of the government. Hundreds of ships at a time waited offshore to load. The work was done by convicts, conscripts and indentured labourers from China, under conditions so cruel that many took their own lives. In 1864 Spain seized the islands, an act that started the Chincha Islands War; by the 1870s the deposits were exhausted.",
    strategy="The great guano works make a fortune for the city that controls them and supply fertilizer to sell or give away; it needs guano in the city's radius.",
    icon_brief='A steep rocky island crusted pale yellow, diggers on terraced cuttings, canvas chutes running down to a crowd of sailing ships anchored offshore.',
    splash_brief='The Chincha Islands off Peru in the 1850s: a steep rock island cut into pale yellow terraces of guano, lines of labourers with picks and barrows, long canvas chutes dropping cargo into the holds of dozens of tall sailing ships crowded in a hazy blue bay, seabirds wheeling overhead.')

bld(key='MALACHITE_LAPIDARY_WORKS', name='Malachite Lapidary Works', res='MALACHITE', kind='ord', tech='TECH_ROMANTICISM',
    advisor='ADVISOR_CULTURE', flavors=[('FLAVOR_CULTURE', 5), ('FLAVOR_GOLD', 2)],
    fx=dict(commerce=(2, 0, 3, 0)),
    one_line='+3 culture, +2 gold',
    pedia="In the nineteenth century the imperial lapidary works of Russia, at Peterhof and Yekaterinburg, turned Ural malachite into vases, tabletops, columns and whole rooms. Because large solid pieces were rare and the stone is soft and brittle, the craftsmen sawed it into slices a few millimetres thick and glued them onto a core of stone or metal, matching the green bands so carefully that the joints vanish; this is the Russian mosaic. After the fire of 1837 the architect Alexander Bryullov lined a reception hall of the Winter Palace with malachite columns and pilasters, and the great malachite urns of the Demidov family were shown at the London exhibition of 1851.",
    strategy="A showpiece workshop that gives culture and some gold to a city near malachite.",
    icon_brief='A tall green malachite urn with gilt handles on a workbench, craftsmen fitting thin banded green slices onto another vase, a slab of raw banded stone leaning on the wall.')

bld(key='ALABASTER_WORKSHOP', name='Alabaster Workshop', res='ALABASTER', kind='ord', tech='TECH_SCULPTURE',
    advisor='ADVISOR_CULTURE', flavors=[('FLAVOR_CULTURE', 5)],
    fx=dict(commerce=(0, 0, 1, 0), gp=('UNIT_ARTIST', 1)),
    one_line='+1 culture, +1 Great Artist point',
    pedia="Soft, even and translucent, alabaster is a carver's stone: it can be worked with a knife, a rasp and a file, and polished until light shines through it. The Etruscans of Volterra carved its local alabaster into funeral urns with reliefs of myths and family scenes, and the town's workshops still turn out vases and lamps. In England the alabaster of Derbyshire and Nottinghamshire fed a medieval industry of panels and altarpieces, painted and gilded, sold across Europe from Iceland to Spain; most of those left in English churches were smashed in the Reformation, and the finest survivors are abroad.",
    strategy="A carving workshop that adds a little culture and helps the city produce Great Artists.",
    icon_brief='A sculptor\'s bench under a window with a half-finished translucent white relief panel, a glowing alabaster lamp and a row of small carved figures.')

bld(key='MICA_SPLITTING_WORKS', name='Mica Splitting Works', res='MICA', kind='ord', tech='TECH_ELECTRICITY',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 5), ('FLAVOR_GOLD', 2)],
    fx=dict(ymod=(0, 5, 0), commerce=(2, 0, 0, 0)),
    one_line='+5 percent production, +2 gold',
    pedia="Sheet mica for the electrical industry was prepared by hand. Rough books from the mines were cleaned, trimmed with sickles to remove cracked edges, and then split along their cleavage with thin knives into leaves of an exact thickness, which were graded by size and by stains under a lamp. In the mica belt of Bihar in India, around Koderma and Giridih, tens of thousands of workers, many of them women and children, did this work in the first half of the twentieth century. The thin leaves went into condensers, insulating washers, the frames of radio valves and the heating elements of irons and toasters.",
    strategy="Insulating mica for the electrical age: a small production bonus and some gold for a city near a mica vein.",
    icon_brief='A long shed with rows of workers seated on the floor splitting silvery mica books with thin knives, piles of transparent leaves sorted on trays, a hanging electric lamp.')

bld(key='OYSTER_BEDS', name='Oyster Beds', res='OYSTERS', kind='ord', tech='TECH_SEAFARING',
    advisor='ADVISOR_GROWTH', flavors=[('FLAVOR_GROWTH', 5), ('FLAVOR_GOLD', 2)],
    fx=dict(yields=(2, 0, 0), commerce=(1, 0, 0, 0)),
    one_line='+2 food, +1 gold',
    pedia="Pliny the Elder credits the Roman businessman Sergius Orata, around 100 BC, with the first oyster beds: he fenced off parts of the Lucrine Lake near Baiae, laid out young oysters and sold them to the rich of Rome at a handsome profit. The Romans also fetched oysters from Britain and Gaul. Oyster culture spread again in the nineteenth century, when the French biologist Victor Coste studied the old Italian methods and the state laid out beds in the Arcachon basin; growers placed tiles, stakes and ropes in the water for young oysters to settle on and raised them in fenced parks until they were large enough to sell.",
    strategy="A coastal city with oysters nearby gets more food and a little gold from tended beds.",
    icon_brief='A shallow sunlit lagoon divided by rows of wooden stakes and woven fences, boats tending racks of oysters, baskets of grey shells on a jetty.')

bld(key='CORAL_CARVERS', name='Coral Carvers', res='RED_CORAL', kind='ord', tech='TECH_HZ_MONSOON_SAILING',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 5), ('FLAVOR_CULTURE', 2)],
    fx=dict(commerce=(3, 0, 1, 0)),
    one_line='+3 gold, +1 culture',
    pedia="Raw coral branches are cleaned of their living crust, cut with saws, shaped on files and wheels and polished until they shine; the round beads, cameos and small figures sold far better than raw coral. Coral was a staple of the Indian Ocean trade from Roman times, carried to the ports of India in return for pepper and textiles, and later to West Africa. Torre del Greco on the Bay of Naples became the centre of the craft after a coral factory was set up there in 1805, and its workshops still carve most of the world's red coral.",
    strategy="Carved coral sells well along the sea routes: gold and a little culture for a coastal city with red coral nearby.",
    icon_brief='A carver\'s bench by a window over a blue bay, red coral branches, a half-carved coral cameo held in a clamp, and strings of polished red beads.')

bld(key='CAVIAR_HOUSE', name='Caviar House', res='STURGEON', kind='ord', tech='TECH_FOOD_PRESERVATION',
    advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 5), ('FLAVOR_GROWTH', 2)],
    fx=dict(happy=1, commerce=(3, 0, 0, 0)),
    one_line='+1 happiness, +3 gold',
    pedia="Caviar has to be made within hours of the catch. In the processing houses of the Volga delta and the Caspian coast the roe was taken from the fish, rubbed through a fine sieve to free the eggs from their membranes, washed, and mixed with a measured amount of salt, then packed into tins or small wooden kegs and kept cold. Lightly salted caviar spoiled quickly, so the trade grew with railways, ice houses and refrigeration in the nineteenth century, when Russian and Persian caviar reached the restaurants of Paris and New York. The Russian and later the Soviet and Iranian states controlled the trade.",
    strategy="Salted roe is a luxury export: gold and a happier city where sturgeon swim nearby.",
    icon_brief='A cold tiled processing room with workers rubbing dark roe through sieves, rows of small round tins and a wooden keg, a great grey sturgeon on the table.')
