# -*- coding: utf-8 -*-
"""weave_src.py - the decisions of the round 7 tech weave (authoring source).

`python techweave.py build` turns this into <r7>\\TECH_PLAN_R7.tsv and weave\\columns.tsv.

COLUMNS  inserted grid columns: (old column after which it is inserted, note)
NEW      one entry per new tech, made with N(type, slot, row, or, and, to, dev):
           slot  old-column style position: '21' = existing column 21, '25+' = the column inserted
                 after old column 25
           row   iGridY (odd, 1..19)
           or    display name of the OR prerequisite (the arrow)
           and   display names of the AND prerequisites (icons)
           to    existing techs that shall require it: (name, form[, replaced])
                   'a'  subdivision: `replaced` (default: the OR prerequisite) is replaced by the
                        new tech in the dependent's OR list
                   'b'  `replaced` is replaced by the new tech in the dependent's AND list
                   'c'  the new tech is added to the dependent's AND list
                 (new techs that require it are found automatically)
           dev   reason, when the entry differs from the coordinator's draft (else None)
"""

COLUMNS = [
    (25, 'ANCIENT: between Trade / Metal Casting / Textile Loom and Piracy / Sericulture'),
    (36, 'CLASSICAL: three subdivisions - Spice Trade > Drug Trade, Calligraphy > Aesthetics, Meritocracy > Philosophy'),
    (45, 'MEDIEVAL: three subdivisions - Alchemy > Invention, Stained Glass > Education, Guilds > Paper'),
    (53, 'RENAISSANCE: subdivisions Divine Right > Critical Thought and Colonialism > Corporation'),
    (55, 'RENAISSANCE: subdivisions Social Contract > Enlightenment, Scientific Method > Calculus / Microbiology'),
    (68, 'INDUSTRIAL: subdivisions Telephone > Radio, Civil Engineering > Management, Hydroelectricity > Gyrocompass, Imperialism > Foreign Policy'),
    (76, 'ATOMIC: three subdivisions - Logistics > Globalization / Manufacturing, Television > Mass Media, Early Computing > Computer Science'),
    (81, 'ATOMIC: subdivisions Modern Seismology > Volcanology and Personal Computers > Computer Networks'),
    (87, 'INFORMATION: three subdivisions - Fiber Optics > Communication Networks, Fuel Cells > Renewable Energy, Superconductors > Magnetic Levitation'),
    (90, 'INFORMATION: subdivisions Online Community > Digitization and Flash Memory > Wearable Computers'),
    (92, 'INFORMATION: three subdivisions - Machine Learning > Autonomous Vehicles, Media Psychology > Direct Merchandising, Wearable Computers > Virtual Society'),
    (106, 'NANOTECH: three subdivisions - Accelerated Germination > Environmental Economics, Droids > Androids, Smart Drugs > Regenerative Medicine'),
]

# Coordinator's decision of 2026-11-14 (answer 2): an AND icon of a new tech that another prerequisite of the
# same tech already implies is left out (the live tree's style: an icon always means an EXTRA requirement).
# The entries below keep the full historical lists; build prunes them and lists the pruned ones in
# weave\\pruned_ands.tsv.
PRUNE_IMPLIED_ANDS = True

NEW = []


def N(type_, slot, row, or_, and_=(), to=(), dev=None):
    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev})


# ------------------------------------------------------------------------------------------------
# PREHISTORIC
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_OUTRIGGER_CANOES', '14', 3, 'Boat Building', [], [('Sailing', 'c')])
N('TECH_HZ_SIGNALING', '11', 7, 'Fire Making', ['Prehistoric Music'], [('Warfare', 'c')])

# ------------------------------------------------------------------------------------------------
# ANCIENT
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_SPINNING', '21', 7, 'Agriculture', ['Weaving'], [('Textile Loom', 'c')])
N('TECH_HZ_BRICKMAKING', '21', 5, 'Agriculture', [], [('Masonry', 'c')],
  dev='arrow from Agriculture, not Pottery: mudbrick (Jericho, pre-pottery Neolithic) needs straw, not a kiln; '
      'Pottery has no clean free cell to its right (a brick cell there would sit under the arrows of its fan)')
N('TECH_HZ_DAIRYING', '22', 5, 'Taxonomy', ['Pottery', 'Animal Husbandry'], [('Cuisine', 'c')],
  dev='arrow from Taxonomy with Pottery as AND - exactly the pattern of its neighbours Fungiculture and Apiculture '
      '(OR Taxonomy, AND Pottery); a second new arrow out of Pottery would tangle with the existing fan')
N('TECH_HZ_CHARCOAL_BURNING', '23', 9, 'Mining', ['Fire Making', 'Woodworking'], [('Copper Working', 'a')],
  dev='SUBDIVIDES the existing arrow Mining -> Copper Working in the free cell it passes through (ore, then the '
      'fuel to smelt it, then copper); Pottery stays required through Mining')
N('TECH_HZ_WAYFINDING', '23', 3, 'Sailing', [], [('Seafaring', 'c')],
  dev='arrow from Sailing; Stargazing dropped as a prerequisite: every cell right of Stargazing within reach is '
      'taken, and Seafaring already needs Stargazing through Sundial')
N('TECH_HZ_OIL_PRESSING', '24', 7, 'Orchards', [], [('Oil Lamps', 'c'), ('Soap Making', 'c')])
N('TECH_HZ_LIME_MORTAR', '25', 13, 'Masonry', ['Charcoal Burning'], [('Sculpture', 'a')],
  dev='also SUBDIVIDES the existing arrow Masonry -> Sculpture in the free cell it passes through (the oldest '
      'large statues, Ain Ghazal, are lime plaster)')
N('TECH_HZ_TOKENS_AND_SEALS', '25+', 3, 'Trade', ['Standardization', 'Pottery'], [('Writing', 'b', 'Trade')],
  dev='arrow from Trade (seals and bullae secured traded goods), Standardization becomes an AND; in Writing it '
      'REPLACES the AND Trade (form b) instead of being added')
N('TECH_HZ_CARAVAN_TRADE', '25+', 5, 'Trade', ['Camelid Domestication', 'Salt Processing'],
  [('Piracy', 'a'), ('Spice Trade', 'b', 'Salt Processing')],
  dev='SUBDIVIDES Trade -> Piracy (long-distance trade is what raiders prey on); takes Salt Processing as AND '
      '(the salt caravans) so that it can REPLACE Salt Processing in Spice Trade (form b) and keep its icons at 2')
N('TECH_HZ_GLAZING', '25+', 9, 'Metal Casting', ['Pottery'], [('Glass Blowing', 'c')])
N('TECH_HZ_DYEING', '25+', 11, 'Textile Loom', ['Fermentation', 'Natural Pigments'],
  [('Sericulture', 'a'), ('Leisure', 'b', 'Textile Loom')],
  dev='SUBDIVIDES Textile Loom -> Sericulture (dyed cloth before silk) with Fermentation as AND; Spinning is '
      'implied by Textile Loom; in Leisure it REPLACES the AND Textile Loom (form b)')
N('TECH_HZ_ABACUS', '26', 3, 'Tokens and Seals', ['Arithmetic'], [('Mathematics', 'c')],
  dev='arrow from the new Tokens and Seals (counters on a board are tokens put to work) instead of Trade, which '
      'Tokens and Seals already requires')
N('TECH_HZ_SURGERY', '27', 1, 'Soap Making', ['Metal Casting'], [('Ancient Medicine', 'b', 'Soap Making')],
  dev='arrow from Soap Making (itself a child of Folk Medicine): Veterinary Medicine has no free cell to its right; '
      'AND Metal Casting for the bronze instruments; in Ancient Medicine it REPLACES the AND Soap Making (form b), '
      'Veterinary Medicine stays')
N('TECH_HZ_TERRACE_FARMING', '27', 3, 'Irrigation', ['Masonry'], [('Crop Rotation', 'c')])
N('TECH_HZ_THE_ARCH', '27', 9, 'Sculpture', [], [('Road Building', 'c')],
  dev='arrow from Sculpture (cut voussoirs), which after the weave requires Lime Mortar and Masonry; Bronze Working '
      'dropped: its column has no free cell on the way and true arches are older than bronze tools')
N('TECH_HZ_SCRIBAL_SCHOOLS', '30', 11, 'Monotheism', ['Priesthood'], [('Monarchy', 'a')],
  dev='SUBDIVIDES Monotheism -> Monarchy in the free cell that arrow passes through (temple and palace scribes; '
      'Monotheism is the child of Writing); Writing itself has no free cell to its right')
N('TECH_HZ_TREATIES', '31', 13, 'Scribal Schools', ['Negotiation'], [('Diplomacy', 'c')],
  dev='arrow from the new Scribal Schools (scribes drew up the tablets of Ebla and Kadesh) instead of Writing, '
      'which has no free cell to its right')
N('TECH_HZ_WATER_CLOCKS', '31', 19, 'Astrology', ['Plumbing', 'Sundial'], [('Ancient Machinery', 'c')],
  dev='arrow from Astrology (the Babylonian and Egyptian night clock of the star watchers), Plumbing becomes an AND: '
      'no free cell lies right of Plumbing')

# ------------------------------------------------------------------------------------------------
# CLASSICAL
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_QANATS', '36', 11, 'City Planning', ['Irrigation', 'Hydraulic Mining'], [('Canal Systems', 'a')])
N('TECH_HZ_GEOGRAPHY', '36', 7, 'Calendar', ['Geometry', 'Exploration'], [('Geocentrism', 'c')])
N('TECH_HZ_MONSOON_SAILING', '36+', 5, 'Spice Trade', ['Seafaring'], [('Drug Trade', 'a')],
  dev="placed AFTER Spice Trade, subdividing Spice Trade -> Drug Trade: Calendar and Spice Trade sit in adjacent "
      "columns and a column inserted between them would lie under Calendar's fan of arrows; the lure of the spice "
      "trade is what sent pilots across the open ocean; the new Lateen Sail (dhows) requires it too")
N('TECH_HZ_THE_CODEX', '36+', 7, 'Calligraphy', ['Literature', 'Tanning'], [('Aesthetics', 'a')],
  dev='also SUBDIVIDES Calligraphy -> Aesthetics (the illuminated book as a work of art)')
N('TECH_HZ_ACADEMIES', '36+', 17, 'Meritocracy', ['Athletics', 'Literature'], [('Philosophy', 'a')],
  dev='SUBDIVIDES Meritocracy -> Philosophy (the Jixia academy, schools for office) with Athletics as AND: '
      'the three columns right of Athletics are full')
N('TECH_HZ_NATURAL_HISTORY', '38', 17, 'Philosophy', ['Taxonomy'], [('Weather Lore', 'a'), ('Floristry', 'c')])
N('TECH_HZ_CITIZENSHIP', '38', 19, 'Philosophy', ['Democracy', 'Code of Laws'], [('Civil Service', 'c')],
  dev="arrow from Philosophy (Aristotle's Politics defines the citizen), Democracy becomes an AND: the cell "
      "right of Democracy is taken and its arrow to Meritocracy leaves no room")

# ------------------------------------------------------------------------------------------------
# MEDIEVAL
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_POSITIONAL_NOTATION', '42', 5, 'Medieval Lifestyle', ['Mathematics'], [('Algebra', 'c'), ('Banking', 'c')])
N('TECH_HZ_LATEEN_SAIL', '42', 15, 'Medieval Lifestyle', ['Ship Building', 'Monsoon Sailing'], [('Commercial Whaling', 'c')],
  dev='AND +Monsoon Sailing (the dhows of the monsoon trade carried the lateen west)')
N('TECH_HZ_HORSE_COLLAR', '43', 15, 'Smithing', ['Plough', 'Horse Breeding'], [('Crop Rotation', 'c'), ('Agricultural Tools', 'c')])
N('TECH_HZ_BLAST_FURNACE', '43', 19, 'Smithing', ['Waterwheels'], [('Metallurgy', 'c')])
N('TECH_HZ_PILGRIMAGE', '44', 5, 'Papacy', ['Scriptures', 'Paved Roads'], [('Chivalry', 'c')],
  dev='arrow from Papacy (the child of Theology): the three cells right of Theology are taken; the new Hospitals '
      'grows out of it (pilgrim hospices, the Knights Hospitaller)')
N('TECH_HZ_COMMON_LAW', '44', 13, 'Executions', ['Feudalism', 'Code of Laws'], [('Charters', 'c'), ('Parliaments', 'b', 'Executions')],
  dev="arrow from Executions (the king's justice), Feudalism becomes an AND: no free cell right of Feudalism; "
      "in Parliaments it REPLACES the AND Executions (form b)")
N('TECH_HZ_HOSPITALS', '45', 5, 'Pilgrimage', ['Ancient Medicine'], [('Plague Medicine', 'b', 'Theology')],
  dev='arrow from the new Pilgrimage (hospice -> hospital) instead of Theology, which Pilgrimage requires through Papacy')
N('TECH_HZ_DISTILLATION', '45+', 7, 'Alchemy', [], [('Invention', 'a')],
  dev="also SUBDIVIDES Alchemy -> Invention (the alchemists' apparatus), which frees the cell for Hospitals")
N('TECH_HZ_MONASTICISM', '45+', 9, 'Stained Glass', ['Theology', 'Meditation'], [],
  dev='SUBDIVIDES, together with Woodblock Printing, the arrow Stained Glass -> Education (church building, then '
      'monastery and cathedral schools); Theology becomes an AND; Education requires it through Woodblock Printing')
N('TECH_HZ_SPINNING_WHEEL', '45+', 13, 'Guilds', ['Textile Loom'], [('Paper', 'a')],
  dev="SUBDIVIDES Guilds -> Paper (the cloth guilds, cheap thread, rags, paper - the note's own chain); Smithing "
      "dropped, it has only two free cells to its right and three draft techs wanted them")
N('TECH_HZ_POLYPHONY', '46', 7, 'Monasticism', ['Musical Notation'], [('Acoustics', 'c')],
  dev='arrow from the new Monasticism (organum grew in the monasteries and cathedral schools), which requires Theology')
N('TECH_HZ_WOODBLOCK_PRINTING', '47', 9, 'Monasticism', ['Paper'], [('Education', 'a', 'Stained Glass')],
  dev='arrow from the new Monasticism (the Buddhist monasteries printed the first sutras), Paper becomes an AND; '
      'SUBDIVIDES Stained Glass -> Education')
N('TECH_HZ_BILLS_OF_EXCHANGE', '47', 17, 'Paper', ['Usury'], [('Banking', 'b', 'Usury')],
  dev='arrow from Paper (a bill is a paper instrument), Usury becomes an AND: the only cell right of Usury can be '
      'reached only by crossing the arrow Agricultural Tools -> Martial Arts')
N('TECH_HZ_SUGAR_REFINING', '49', 13, 'Education', ['Agricultural Tools'], [('Colonialism', 'c')])

# ------------------------------------------------------------------------------------------------
# RENAISSANCE
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING', '51', 11, 'Renaissance Lifestyle', ['Banking', 'Positional Notation'], [('Corporation', 'c')],
  dev="arrow from the era gateway: Printing Press has no free cell to its right, and the Italian ledgers "
      "(Genoa 1340) are older than the press that later spread Pacioli's book")
N('TECH_HZ_CARAVEL', '51', 13, 'Renaissance Lifestyle', ['Lateen Sail', 'Rudder', 'Compass'], [('Colonialism', 'c')])
N('TECH_HZ_MAP_PROJECTION', '52', 13, 'Astrolabe', ['Cartography'], [('Navigation', 'b', 'Cartography')])
N('TECH_HZ_OPERA', '52', 19, 'Oil Painting', ['Drama', 'Polyphony'], [('Romanticism', 'c')],
  dev="arrow from Oil Painting (the painted stage; it is also the parent of Free Artistry): Free Artistry has no "
      "free cell to its right; ADDED to Romanticism's AND list (form c) beside Free Artistry")
N('TECH_HZ_REFORMATION', '53+', 9, 'Divine Right', ['Printing Press', 'Papacy'], [('Critical Thought', 'a')],
  dev='SUBDIVIDES Divine Right -> Critical Thought (cuius regio, eius religio) instead of being added to its AND '
      'list; Printing Press, which has no free cell to its right, becomes an AND')
N('TECH_HZ_COFFEEHOUSES', '53+', 15, 'Colonialism', [], [('Corporation', 'a'), ('Enlightenment', 'c')],
  dev="also SUBDIVIDES Colonialism -> Corporation (Lloyd's and Jonathan's: the note's own point)")
N('TECH_HZ_BOTANICAL_GARDENS', '53+', 17, 'Colonialism', [], [('Botany', 'c')])
N('TECH_HZ_PENDULUM_CLOCK', '55', 7, 'Heliocentrism', ['Clockworks'], [('Physics', 'c')])
N('TECH_HZ_CANAL_LOCKS', '55', 17, 'Mercantilism', ['Canal Systems', 'Engineering'], [('Geology', 'c')])
N('TECH_HZ_LAW_OF_NATIONS', '55+', 9, 'Social Contract', ['Jurisprudence', 'Diplomacy'], [('Enlightenment', 'a')],
  dev="SUBDIVIDES Social Contract -> Enlightenment (Grotius' natural law is the root of both), Jurisprudence, "
      "which has no free cell to its right, becomes an AND")
N('TECH_HZ_LOGARITHMS', '55+', 13, 'Scientific Method', ['Astrolabe', 'Algebra'], [('Calculus', 'a')],
  dev="SUBDIVIDES Scientific Method -> Calculus (the hyperbola's area and Mercator's series lead straight into "
      "the calculus); Astrolabe becomes an AND - its right-hand cell goes to Map Projection")
N('TECH_HZ_SCIENTIFIC_SOCIETIES', '55+', 15, 'Scientific Method', [], [('Microbiology', 'a'), ('Physics', 'c')],
  dev="also SUBDIVIDES Scientific Method -> Microbiology (Leeuwenhoek's letters to the Royal Society)")
N('TECH_HZ_CENTRAL_BANKING', '55+', 17, 'Stock Brokering', [], [('Economics', 'b', 'Stock Brokering')])
N('TECH_HZ_PROBABILITY', '55+', 7, 'Scientific Method', [], [('Statistics', 'c')])
N('TECH_HZ_ENCYCLOPEDISM', '57', 7, 'Enlightenment', [], [('Representative Democracy', 'c')])
N('TECH_HZ_ATMOSPHERIC_ENGINE', '58', 13, 'Physics', ['Coal Mining'], [('Hot Air Balloon', 'a')],
  dev='also SUBDIVIDES Physics -> Hot Air Balloon in the free cell that arrow passes through (the weight and '
      'spring of the air: Guericke, Boyle, Papin)')
N('TECH_HZ_MARINE_CHRONOMETER', '58', 19, 'Physics', ['Pendulum Clock', 'Navigation'], [])
N('TECH_HZ_SELECTIVE_BREEDING', '59', 1, 'Zoology', [], [('Agricultural Engineering', 'c')])
N('TECH_HZ_COKE_SMELTING', '59', 11, 'Atmospheric Engine', ['Geology', 'Coal Mining', 'Blast Furnace'], [('Steam Power', 'c')],
  dev='arrow from the new Atmospheric Engine (Coalbrookdale cast the Newcomen cylinders), Geology becomes an AND: '
      'the cell right of Geology is taken')
N('TECH_HZ_SCIENTIFIC_EXPEDITIONS', '59', 17, 'Sextant', ['Botany'], [('Marine Biology', 'b', 'Botany')])
N('TECH_HZ_GEODESY', '59', 19, 'Marine Chronometer', ['Surveying'], [('Military Science', 'c')],
  dev='arrow from the new Marine Chronometer (which the draft lists as an AND) instead of Physics, which the '
      'Chronometer requires: Physics has no further free cell to its right')
N('TECH_HZ_SEMAPHORE_LINES', '60', 7, 'Nationalism', ['Optics'], [('Telegraph', 'c')])

# ------------------------------------------------------------------------------------------------
# INDUSTRIAL
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_RESEARCH_UNIVERSITIES', '62', 7, 'Industrial Lifestyle', ['Encyclopedism'], [('Organic Chemistry', 'c')])
N('TECH_HZ_VACCINATION', '62', 11, 'Industrial Lifestyle', ['Zoology'], [('Modern Sanitation', 'c')])
N('TECH_HZ_OCEANOGRAPHY', '63', 3, 'Marine Biology', [], [('Wildlife Conservation', 'a'), ('Meteorology', 'c')],
  dev='also SUBDIVIDES Marine Biology -> Wildlife Conservation in the free cell that arrow passes through (fishery '
      'science, the fur-seal and whaling questions): it is the only cell right of Marine Biology')
N('TECH_HZ_VOLTAIC_PILE', '63', 7, 'Research Universities', ['Chemistry', 'Biology'], [],
  dev='arrow from the new Research Universities instead of the era gateway: the first column of the era has only '
      'two free cells and three draft techs hang from the gateway')
N('TECH_HZ_JACQUARD_LOOM', '63', 9, 'Steam Power', [], [('Machine Tools', 'a'), ('Gas Lighting', 'a')],
  dev='also SUBDIVIDES both long arrows of Steam Power, to Machine Tools (the textile-machine makers became the '
      'tool builders) and to Gas Lighting (the mills were the first customers of gas light): the cell lies under '
      'both arrows, and taking both frees the cell above it for Voltaic Pile')
N('TECH_HZ_ADVERTISING', '64', 1, 'Journalism', ['Photography'], [('Telegraph', 'a')],
  dev='also SUBDIVIDES Journalism -> Telegraph in the free cell that arrow passes through (the advertising-funded '
      'penny press paid for the news wires)')
N('TECH_HZ_PEDAGOGY', '64', 5, 'Emancipation', ['Romanticism'], [('Compulsory Education', 'c')],
  dev='arrow from Emancipation (the reform movements) with Romanticism as AND (Rousseau, Pestalozzi, Froebel): '
      'Psychology and Compulsory Education sit in adjacent columns, and Pestalozzi is a century older than academic '
      'psychology; ADDED to Compulsory Education (form c) beside Psychology')
N('TECH_HZ_GERM_THEORY', '64', 11, 'Food Preservation', ['Microbiology'], [('Modern Sanitation', 'c')])
N('TECH_HZ_ELECTROMAGNETISM', '64', 13, 'Thermodynamics', ['Voltaic Pile'], [('Telegraph', 'c'), ('Electricity', 'c')])
N('TECH_HZ_SYNTHETIC_DYES', '65', 7, 'Gas Lighting', ['Organic Chemistry'], [('Antibiotics', 'b', 'Organic Chemistry')],
  dev='arrow from Gas Lighting (aniline came from the coal tar of the gasworks), Organic Chemistry becomes an AND: '
      'four draft techs hang from Organic Chemistry, which has three cells to its right')
N('TECH_HZ_MINERAL_FERTILIZERS', '65', 9, 'Gas Lighting', ['Organic Chemistry'], [('Agricultural Engineering', 'c'), ('Nitroglycerin', 'c')],
  dev='arrow from Gas Lighting (sulphate of ammonia from gasworks liquor was the first mass nitrogen fertilizer), '
      'Organic Chemistry becomes an AND - see Synthetic Dyes')
N('TECH_HZ_ALUMINUM_SMELTING', '65', 13, 'Electromagnetism', [], [('Flight', 'c'), ('Advanced Metallurgy', 'c')],
  dev='arrow from the new Electromagnetism (the dynamo made electrolysis an industry); Electricity dropped: the '
      'two columns right of Electricity are full')
N('TECH_HZ_VULCANIZATION', '65', 15, 'Organic Chemistry', [], [('Bicycles', 'c')],
  dev='Motorized Transportation left alone: it already requires Bicycles, which now requires Vulcanization, and '
      'a fourth icon in its cell is avoided')
N('TECH_HZ_ANESTHESIA', '65', 17, 'Organic Chemistry', [], [('Medicine', 'c')])
N('TECH_HZ_TYPEWRITER', '66', 9, 'Assembly Line', [], [('Management', 'c')])
N('TECH_HZ_ELEVATORS', '66', 13, 'Assembly Line', [], [('Civil Engineering', 'c')],
  dev='arrow from Assembly Line (the factory hoist; Otis fitted his first safety hoist in a factory): the column '
      'right of Steel is full; Civil Engineering still comes after Steel through Electricity')
N('TECH_HZ_XRAYS', '68+', 7, 'Incandescent Lighting', [], [('Quantum Physics', 'c'), ('Modern Health Care', 'c')])
N('TECH_HZ_SOUND_RECORDING', '68+', 9, 'Telephone', ['Acoustics'], [('Radio', 'a'), ('Motion Pictures', 'c')],
  dev='SUBDIVIDES Telephone -> Radio (the phonograph came out of telephone work, 1877) instead of being added to '
      'Radio; Telegraph, which Telephone requires, has no free cell to its right')
N('TECH_HZ_STANDARD_TIME', '68+', 11, 'Civil Engineering', ['Telegraph', 'Railroad'], [('Management', 'a')],
  dev='SUBDIVIDES Civil Engineering -> Management (Sandford Fleming was a railway engineer; time discipline is '
      'the root of scientific management), Telegraph becomes an AND: it has no free cell to its right')
N('TECH_HZ_ALTERNATING_CURRENT', '68+', 13, 'Hydroelectricity', [], [('Gyrocompass', 'a'), ('Mass Transit', 'c')],
  dev='also SUBDIVIDES Hydroelectricity -> Gyrocompass (its rotor is a three-phase motor): the only cell right of '
      'Hydroelectricity')
N('TECH_HZ_HUMANITARIAN_LAW', '68+', 17, 'Imperialism', ['Journalism', 'Battlefield Medicine', 'Law of Nations'], [('Foreign Policy', 'a')],
  dev='SUBDIVIDES Imperialism -> Foreign Policy (Geneva 1864, The Hague 1899 and 1907) instead of being added to '
      'Foreign Policy; Journalism, whose right-hand cell goes to Advertising, becomes an AND')
N('TECH_HZ_MECHANICAL_COMPUTATION', '70', 13, 'Gyrocompass', ['Statistics', 'Jacquard Loom', 'Machine Tools'],
  [('Encryption Machines', 'b', 'Gyrocompass')],
  dev='arrow from Gyrocompass (fine electromechanics: tabulators and fire-control computers), Statistics becomes '
      'an AND: it has no free cell to its right; in Encryption Machines it REPLACES the AND Gyrocompass (form b)')

# ------------------------------------------------------------------------------------------------
# ATOMIC
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_JAZZ', '72', 9, 'Atomic Lifestyle', ['Sound Recording', 'Radio'], [])
N('TECH_HZ_COLD_CHAIN', '72', 11, 'Atomic Lifestyle', ['Refrigeration', 'Motorized Transportation'], [('Franchises', 'c')],
  dev='arrow from the era gateway: both cells right of Industrialism lie under its arrows (one goes to Nitrogen '
      'Fixation); Industrialism, in the same column, cannot be an AND')
N('TECH_HZ_NITROGEN_FIXATION', '73', 13, 'Industrialism', ['Thermodynamics', 'Mineral Fertilizers'], [('Plastics', 'a')],
  dev="also SUBDIVIDES Industrialism -> Plastics in the free cell that arrow passes through (Bosch's high-pressure "
      "plant is the root of the polymer industry)")
N('TECH_HZ_BIG_SCIENCE', '75', 1, 'Quantum Physics', [], [('Nuclear Power', 'c')],
  dev="arrow from Quantum Physics (Lawrence's cyclotron laboratory of 1931 is where Big Science began): Fission "
      "has no free cell to its right, and the only free cell of its own column is this one")
N('TECH_HZ_CONTAINERIZATION', '76+', 5, 'Logistics', [], [('Globalization', 'a'), ('Manufacturing', 'a')],
  dev='also SUBDIVIDES Logistics -> Manufacturing (offshore production follows the box): the new cell lies under '
      'both arrows of Logistics')
N('TECH_HZ_ROCK_AND_ROLL', '76+', 15, 'Television', ['Jazz', 'Electronics'], [('Mass Media', 'a')],
  dev='also SUBDIVIDES Television -> Mass Media (Elvis on the Ed Sullivan Show; Top 40 and Bandstand)')
N('TECH_HZ_INFORMATION_THEORY', '76+', 19, 'Early Computing', ['Decryption Machines'], [('Computer Science', 'a')],
  dev='SUBDIVIDES Early Computing -> Computer Science (ENIAC 1945, Shannon 1948), Decryption Machines becomes '
      'an AND: it has no free cell to its right')
N('TECH_HZ_HUMAN_RIGHTS', '78', 5, 'Globalization', ['Humanitarian Law'], [('Minority Rights', 'c')])
N('TECH_HZ_GREEN_REVOLUTION', '78', 7, 'Globalization', ['Agrichemicals', 'Nitrogen Fixation'], [('Ecology', 'c')],
  dev='arrow from Globalization (CIMMYT and IRRI were international programmes), Agrichemicals becomes an AND: '
      'it has no free cell to its right')
N('TECH_HZ_SYNTHETIC_FIBERS', '79', 5, 'Conglomerates', ['Plastics'], [('Composites', 'c')],
  dev='arrow from Conglomerates (nylon came out of the research department of a chemical conglomerate), Plastics '
      'becomes an AND: the column right of Plastics is full')
N('TECH_HZ_ATOMIC_CLOCKS', '79', 17, 'Microwaves', ['Quantum Physics'], [('Laser', 'b', 'Microwaves')])
N('TECH_HZ_ORGAN_TRANSPLANTATION', '80', 7, 'Modern Health Care', [], [('Molecular Biology', 'a')],
  dev='also SUBDIVIDES Modern Health Care -> Molecular Biology in the free cell that arrow passes through '
      '(tissue typing and immunological tolerance): it is the only cell right of Modern Health Care')
N('TECH_HZ_RADIOMETRIC_DATING', '81', 13, 'Deep Sea Exploration', ['Fission'], [],
  dev='arrow from Deep Sea Exploration (potassium-argon dates of the magnetic reversals proved sea-floor '
      'spreading), Fission becomes an AND: it has no free cell to its right')
N('TECH_HZ_EARTHQUAKE_ENGINEERING', '81+', 13, 'Modern Seismology', [], [('New Urbanism', 'c')])
N('TECH_HZ_PLATE_TECTONICS', '81+', 15, 'Modern Seismology', ['Sonar', 'Radiometric Dating'], [('Volcanology', 'a')],
  dev='SUBDIVIDES the NEXT arrow, Modern Seismology -> Volcanology, instead of Deep Sea Exploration -> Modern '
      'Seismology: the world seismograph network gave the proof, and a column inserted one step earlier could not '
      'hold Radiometric Dating to the left of it')
N('TECH_HZ_PACKET_SWITCHING', '81+', 17, 'Personal Computers', ['Computer Science', 'Information Theory'], [('Computer Networks', 'a')],
  dev='SUBDIVIDES Personal Computers -> Computer Networks; Computer Science becomes an AND: its right-hand cell '
      'lies under its arrow to Semiconductors')
N('TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY', '83', 15, 'Computer Networks', ['Abstract Mathematics'], [('Cyberwarfare', 'c')])
N('TECH_HZ_ELECTRONIC_MUSIC', '84', 15, 'Microprocessor', ['Rock and Roll'], [('Urban Culture', 'c')])

# ------------------------------------------------------------------------------------------------
# INFORMATION
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_SATELLITE_NAVIGATION', '87', 9, 'Information Lifestyle', ['Satellites', 'Atomic Clocks'],
  [('Unmanned Air Vehicles', 'c')])
N('TECH_HZ_WORLD_WIDE_WEB', '87+', 11, 'Fiber Optics', ['Computer Networks'],
  [('Communication Networks', 'a')],
  dev='also SUBDIVIDES Fiber Optics -> Communication Networks: Fiber Optics has no free cell to its right')
N('TECH_HZ_LITHIUM_ION_BATTERIES', '87+', 13, 'Fuel Cells', [],
  [('Renewable Energy', 'a'), ('Wearable Computers', 'b', 'Fuel Cells')],
  dev='also SUBDIVIDES Fuel Cells -> Renewable Energy (storage is what makes wind and sun usable): Fuel Cells has '
      'no free cell to its right')
N('TECH_HZ_RARE_EARTH_PROCESSING', '87+', 15, 'Superconductors', [], [('Magnetic Levitation', 'a')],
  dev='also SUBDIVIDES Superconductors -> Magnetic Levitation (yttrium superconductors, neodymium magnets); '
      'Wearable Computers left alone: it hangs from Flash Memory, which now requires this, and three other new '
      'techs already change its cell')
N('TECH_HZ_CONSERVATION_BIOLOGY', '87+', 19, 'Aquaculture', ['Gene Manipulation', 'Ecology'], [('Ecological Engineering', 'c')],
  dev='arrow from Aquaculture (collapsing fisheries were the first alarm), Gene Manipulation becomes an AND: both '
      'cells right of Gene Manipulation are taken')
N('TECH_HZ_MEDICAL_IMAGING', '89', 19, 'Magnetic Levitation', ['X-Rays'], [('Molecular Medicine', 'c')],
  dev='arrow from Magnetic Levitation, the child of Superconductors (the magnet of the scanner): the cell right '
      'of Superconductors goes to Rare Earth Processing')
N('TECH_HZ_DISTRIBUTED_LEDGERS', '90+', 7, 'Derivatives', ['Public-Key Cryptography'], [('Megacorporations', 'c')])
N('TECH_HZ_OPEN_KNOWLEDGE', '90+', 13, 'Online Community', ['Knowledge Management', 'World Wide Web'],
  [('Digitization', 'a'), ('Genomic Encyclopedia', 'c'), ('Machine Learning', 'c')],
  dev='SUBDIVIDES Online Community -> Digitization (the free encyclopedia and open source are online communities; '
      'they drove the scanning of the libraries); Knowledge Management, with no free cell to its right, becomes an AND')
N('TECH_HZ_SMART_FABRICS', '90+', 15, 'Flash Memory', ['Biomaterials', 'Synthetic Fibers'], [('Wearable Computers', 'a')],
  dev='SUBDIVIDES Flash Memory -> Wearable Computers instead of being added to Wearable Computers (a fifth icon); '
      'Biomaterials, with no free cell to its right, becomes an AND')
N('TECH_HZ_SPACE_LAW', '94', 1, 'Commercial Spaceflight', ['Law of Nations'], [('Asteroid Mining', 'c')])
N('TECH_HZ_CELLULAR_AGRICULTURE', '92+', 1, 'Genomic Encyclopedia', ['Genetic Biochemistry'], [('Augmented Consumables', 'c')],
  dev='arrow from Genomic Encyclopedia (sequenced cell lines and designed microbes), Genetic Biochemistry becomes '
      'an AND: both cells right of it are taken')
N('TECH_HZ_SMART_GRID', '92+', 7, 'Machine Learning', ['Renewable Energy', 'Lithium-Ion Batteries'], [('Microgenerators', 'c')],
  dev='arrow from Machine Learning (balancing a grid is a forecasting problem), Renewable Energy becomes '
      'an AND: it has no free cell to its right')
N('TECH_HZ_PRECISION_AGRICULTURE', '92+', 11, 'Machine Learning', ['Unmanned Air Vehicles', 'Satellite Navigation'],
  [('Autonomous Vehicles', 'a'), ('Biomechanical Harvesting', 'c')],
  dev='SUBDIVIDES Machine Learning -> Autonomous Vehicles (self-steering tractors were the first autonomous '
      'vehicles in everyday use); Unmanned Air Vehicles, with no free cell to its right, becomes an AND')
N('TECH_HZ_STREAMING_MEDIA', '92+', 13, 'Media Psychology', ['Cloud Computing', 'Electronic Music'], [('Direct Merchandising', 'a')],
  dev='placed AFTER Media Psychology, subdividing Media Psychology -> Direct Merchandising (the recommendation '
      'engine, then selling straight to the viewer): the columns right of Cloud Computing are full; Cloud '
      'Computing becomes an AND')
N('TECH_HZ_DIGITAL_RIGHTS', '92+', 17, 'Wearable Computers', ['Online Community', 'Human Rights'], [('Virtual Society', 'a')],
  dev='SUBDIVIDES Wearable Computers -> Virtual Society (the always-on device is where privacy became a right) '
      'instead of being added to Virtual Society; Online Community, with no free cell to its right, becomes an AND')

# ------------------------------------------------------------------------------------------------
# NANOTECH
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_IN_SITU_RESOURCES', '101', 1, 'Advanced Environmental Systems', ['Lunar Bases', 'Asteroid Mining'], [('Lunar Manufacturing', 'c')])
N('TECH_HZ_CONNECTOMICS', '101', 7, 'Thought Scanning', ['Medical Imaging'], [('Exocortex Networks', 'c')])
N('TECH_HZ_HELIUM3_MINING', '104', 5, 'Planetary Extraction', ['Lunar Colonization', 'Fusion'], [('Lunar Trade', 'c')],
  dev='arrow from Planetary Extraction (off-world mining), Lunar Colonization becomes an AND: its three right-hand '
      'cells are taken')
N('TECH_HZ_ORBITAL_SOLAR_POWER', '104', 11, 'Plastic Electronics', ['Nanogenerators', 'Solar Power'], [('Wireless Electricity', 'c')],
  dev='arrow from Plastic Electronics (featherweight thin-film cells), Nanogenerators becomes an AND: its three '
      'right-hand cells are taken')
N('TECH_HZ_INTERPLANETARY_INTERNET', '105', 1, 'Planetary Manufacturing', ['Mesh Networks', 'Planetary Colonization'], [('Planetary Economics', 'c')],
  dev='arrow from Planetary Manufacturing (industry on several worlds needs the link), Mesh Networks becomes an '
      'AND: it has no free cell to its right')
N('TECH_HZ_SPIN_GRAVITY', '105', 3, 'Planetary Manufacturing', ['Planetary Colonization'], [('Deep Space Colonies', 'b', 'Planetary Manufacturing')])
N('TECH_HZ_DE_EXTINCTION', '105', 15, 'Biomimetics', ['Mainstream Cloning'], [('Novo Paleontology', 'c')],
  dev='arrow from Biomimetics, Mainstream Cloning becomes an AND: the only cell near Mainstream Cloning lies '
      'under the arrow Gene Jurisprudence -> Rapid Recuperation')
N('TECH_HZ_CARBON_CAPTURE', '106+', 5, 'Accelerated Germination', ['Advanced Environmental Systems'], [('Environmental Economics', 'a')],
  dev='SUBDIVIDES Accelerated Germination -> Environmental Economics (fast biomass, then the carbon market) '
      'instead of being added to it; Advanced Environmental Systems, whose free cell goes to In-Situ Resource '
      'Utilization, becomes an AND')
N('TECH_HZ_SYNTHETIC_PERSONHOOD', '106+', 11, 'Droids', ['Synthetic Sentience', 'Digital Rights'], [('Androids', 'a')],
  dev='SUBDIVIDES Droids -> Androids instead of being added to Androids; Synthetic Sentience, with no free cell '
      'to its right, becomes an AND')
N('TECH_HZ_SKYHOOKS', '106+', 15, 'Superstrong Alloys', ['Mass Driver', 'Graphene Alloys'], [('Orbital Flight', 'c')],
  dev='arrow from Superstrong Alloys (the tether), Mass Driver becomes an AND: it has no free cell to its right')
N('TECH_HZ_NANOMEDICINE', '106+', 17, 'Smart Drugs', ['Nanorobotics'], [('Regenerative Medicine', 'a')],
  dev='SUBDIVIDES Smart Drugs -> Regenerative Medicine (targeted delivery) instead of being added to it; '
      'Nanorobotics, with no free cell to its right, becomes an AND')

# ------------------------------------------------------------------------------------------------
# TRANSHUMAN
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_PULSAR_NAVIGATION', '111', 5, 'Transhuman Lifestyle', ['Radio Astronomy', 'Atomic Clocks'], [('Kuiper Belt Exploration', 'c')],
  dev='arrow from the era gateway and required by Kuiper Belt Exploration (you cannot fly there without it): '
      'Astrogation Constellation already shows four icons, Deep Space Colonies has no free cell to its right, and '
      'Astrogation Constellation still needs it through Kuiper Belt Exploration')
N('TECH_HZ_OCEAN_WORLDS', '111', 19, 'Transhuman Lifestyle', ['Jovian Exploration'], [('Abyss Colonization', 'c')],
  dev='arrow from the era gateway; Kuiper Belt Exploration dropped: it has no free cell to its right, and '
      'Europa, Enceladus and Titan lie inside the Kuiper belt anyway')
N('TECH_HZ_PROGRAMMABLE_MATTER', '114', 11, 'Smart Dust', [], [('Nanomorphics', 'c')])
N('TECH_HZ_COMET_HARVESTING', '117', 1, 'Frictionless Flight', ['Kuiper Belt Exploration'], [('Asteroid Extraction', 'a')],
  dev='SUBDIVIDES Frictionless Flight -> Asteroid Extraction in the free cell that long arrow passes through '
      '(volatiles first, then metal); Kuiper Belt Exploration, with no free cell to its right, becomes an AND')
N('TECH_HZ_CLOSED_ECOSYSTEMS', '117', 15, 'Gaia Ecology', [], [('Extraterrestrial Agriculture', 'c')])
N('TECH_HZ_BEAMED_PROPULSION', '118', 3, 'Photonic Satellites', [], [('Solar Ordnance', 'c')])
N('TECH_HZ_SELF_REPLICATING_MACHINES', '121', 7, 'Nano-Disassembly', ['Nanomorphics', 'Artificial Life'],
  [('Nanotroids', 'a'), ('Planetary Megastructures', 'c')],
  dev='SUBDIVIDES Nano-Disassembly -> Nanotroids in the free cell that arrow passes through (take matter apart, '
      'then build copies); Nanomorphics, whose right-hand cell is its own child Nanoshielding, becomes an AND')

# ------------------------------------------------------------------------------------------------
# STELLAR
# ------------------------------------------------------------------------------------------------
N('TECH_HZ_ORBITAL_RINGS', '124', 3, 'Galactic Lifestyle', ['Orbital Megastructures'], [('Launch Arcology', 'c')])
N('TECH_HZ_STATITES', '125', 3, 'Orbital Rings', ['Beamed Propulsion'], [('Star Lifting', 'c')],
  dev='arrow from the new Orbital Rings (structures held up by something other than an orbit) with Beamed '
      'Propulsion as AND (a statite is a sail that stands still); Molecular Assembly dropped: the three cells '
      'right of it lie under the long arrows of Weaponized Disintegration')
N('TECH_HZ_PLANETARY_SUNSHADES', '126', 13, 'Planetary Terraforming', [], [('Lunar Terraforming', 'c')])
N('TECH_HZ_GENERATION_SHIPS', '127', 9, 'Fusion Spacecraft', ['Closed Ecosystems'], [('Planet Scouting', 'c')])
N('TECH_HZ_GRAVITATIONAL_LENSING', '129', 15, 'Cosmic Perspective', [], [('Planet Scouting', 'c')])


# ------------------------------------------------------------------------------------------------
# Draft dependents that get NO icon because the weave already makes the new tech necessary for them
# through another of their prerequisites (an added AND icon would be redundant; the live tree has
# practically no redundant icons).  The text is appended to the deviation note of the tech.
# ------------------------------------------------------------------------------------------------
IMPLIED = {
    'TECH_HZ_LIME_MORTAR': 'Concrete and Plumbing get no icon: both already need it through Sculpture',
    'TECH_HZ_SCRIBAL_SCHOOLS': 'Literature gets no icon: the Classical gateway already needs it through Monarchy',
    'TECH_HZ_THE_ARCH': 'Construction gets no icon: it hangs from Road Building, which requires The Arch',
    'TECH_HZ_THE_CODEX': 'Theology gets no icon: the Medieval gateway already needs The Codex through Aesthetics',
    'TECH_HZ_GEOGRAPHY': 'Cartography gets no icon: the Medieval gateway already needs Geography through Geocentrism',
    'TECH_HZ_WOODBLOCK_PRINTING': 'Printing Press gets no icon: the Renaissance gateway already needs it through Education',
    'TECH_HZ_DISTILLATION': 'Chemistry and Elixirs and Tonics get no icon: the Renaissance gateway already needs it through Invention',
    'TECH_HZ_LAW_OF_NATIONS': 'Nationalism gets no icon: it already needs it through Enlightenment',
    'TECH_HZ_ATMOSPHERIC_ENGINE': 'Steam Power gets the icon of Coke Smelting, which requires this, and no second one',
    'TECH_HZ_CANAL_LOCKS': 'Railroad gets no icon: Steam Power already needs Canal Locks through Geology and Coke Smelting',
    'TECH_HZ_COKE_SMELTING': 'Steel gets no icon: it already needs Coke Smelting through Steam Power',
    'TECH_HZ_GERM_THEORY': 'Medicine gets no icon: it hangs from Modern Sanitation, which takes it (its fourth icon)',
    'TECH_HZ_JACQUARD_LOOM': 'Labor Unions gets no icon: it already needs the loom through Machine Tools, Assembly Line and Marxism',
    'TECH_HZ_MARINE_CHRONOMETER': 'Imperialism gets no icon: it already needs the Chronometer through Geodesy and Military Science',
    'TECH_HZ_ADVERTISING': 'Propaganda and Consumerism get no icon: the Atomic gateway already needs Advertising through Telegraph',
    'TECH_HZ_ALTERNATING_CURRENT': 'Industrialism gets no icon: the Atomic gateway already needs it through Mass Transit',
    'TECH_HZ_NITROGEN_FIXATION': 'Agrichemicals gets no icon: it hangs from Plastics',
    'TECH_HZ_ROCK_AND_ROLL': 'Counterculture gets no icon: it already needs it through Mass Media, Pop Art and Postmodernism',
    'TECH_HZ_RADIOMETRIC_DATING': 'Astrogeology gets no icon: it already needs it through Plate Tectonics and Volcanology',
    'TECH_HZ_WORLD_WIDE_WEB': 'Online Community and Cloud Computing get no icon: both descend from Communication Networks',
    'TECH_HZ_RARE_EARTH_PROCESSING': 'Flash Memory gets no icon: it hangs from Magnetic Levitation',
    'TECH_HZ_SATELLITE_NAVIGATION': 'Autonomous Vehicles gets no icon: it hangs from the new Precision Agriculture, which requires this',
    'TECH_HZ_LITHIUM_ION_BATTERIES': 'Autonomous Vehicles gets no icon: it already needs the battery through Wearable Computers and Virtual Society',
    'TECH_HZ_EARTHQUAKE_ENGINEERING': 'Megacities gets no icon: the Information gateway already needs it through New Urbanism',
    'TECH_HZ_ORGAN_TRANSPLANTATION': 'Replacement Organs gets no icon: it already needs it through Molecular Biology and Genetics',
    'TECH_HZ_MEDICAL_IMAGING': 'Brain-Machine Interface gets no icon: it already needs it through Molecular Medicine and Personalized Health',
    'TECH_HZ_PLANETARY_SUNSHADES': 'Jovian Terraforming gets no icon: it already needs the Sunshades through Lunar Terraforming',
    'TECH_HZ_STATITES': 'Astroengineering gets no icon: it already requires Star Lifting, which takes it',
}
