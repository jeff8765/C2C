# -*- coding: utf-8 -*-
"""weave_src_r8.py - the decisions of ROUND 8 ("Crescendo") in the extended tech weave (authoring source).

Round 7's decisions stay in weave_src.py, byte-identical to content\\r7\\weave\\weave_src.py (frozen; build checks its
sha256).  `python techweave.py build` reads BOTH and writes ONE plan, content\\r8\\TECH_PLAN_R8.tsv (column `round`).

COLUMNS  round-8 inserted grid columns: (OLD column after which it is inserted, note).  In a gap where round 7 already
         inserted a column, the round-8 column stands RIGHT of round 7's: after old 25 round 7 has '25+', so round 8's
         first one there is '25+2' (round 7's columns keep their slot names and their cost).
NEW      one entry per round-8 tech, made with N(type, slot, row, or, and, to, dev) exactly as in weave_src.py:
           slot  old-column style: '21' = existing column 21, '25+' / '25+2' = inserted after old column 25
           row   iGridY (odd, 1..19)
           or    display name of the OR prerequisite (the arrow); a core, round-7 or round-8 tech
           and   display names of the AND prerequisites (icons); core, round-7 or round-8 techs
           to    CORE techs that shall require it: (name, form[, replaced]) with forms 'a' / 'b' / 'c' as round 7.
                 NOT a round-7 tech: round-7 rows are frozen (prerequisites and required_by), and NOT form a / b with a
                 round-7 tech as `replaced` (that would take a round-7 tech out of a core tech's list).
                 Round-8 techs that require it are found automatically (form n on the round-8 side only).
           dev   reason, when the entry differs from the coordinator's draft (else None)
"""

COLUMNS = [
    (40, 'CLASSICAL: room at the end of the era (the edge into Medieval is crossed by one arrow)'),
    (60, 'RENAISSANCE: room at the end of the era (the edge into Industrial is crossed by one arrow)'),
    (70, 'INDUSTRIAL: fourth column at the end of the era'),
    (85, 'ATOMIC: third column at the end of the era'),
    (98, 'INFORMATION: room at the end of the era (the edge into Nanotech is crossed by three arrows)'),
    (98, 'INFORMATION: second column at the end of the era'),
    (109, 'NANOTECH: second column at the end of the era'),
    (31, 'ANCIENT: room at the end of the era (the edge into Classical is crossed by one arrow)'),
    (49, 'MEDIEVAL: room at the end of the era (the edge into Renaissance is crossed by one arrow)'),
    (70, 'INDUSTRIAL: room at the end of the era (the edge into Atomic is crossed by one arrow); Industrial had 4 usable cells'),
    (70, 'INDUSTRIAL: second column at the end of the era'),
    (70, 'INDUSTRIAL: third column at the end of the era'),
    (85, 'ATOMIC: room at the end of the era (the edge into Information is crossed by one arrow)'),
    (85, 'ATOMIC: second column at the end of the era'),
    (109, 'NANOTECH: room at the end of the era (the edge into Transhuman is crossed by two arrows)'),
]

PRUNE_IMPLIED_ANDS = True

NEW = []


def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None):
    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era})


# --------------------------------------------------------------------------------------------------------------
# PREHISTORIC
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_HONEY_HUNTING', '4', 19, 'Controlled Fire', [], [('Adhesives', 'c')],
  dev='Apiculture gets no icon: it already needs it through Taxonomy')
N('TECH_HZ_FIGURINES', '9', 19, 'Bone Working', [], [('Animism', 'c')])
N('TECH_HZ_SLEDGES', '12', 7, 'Woodworking', [], [('Megalith Construction', 'c')])
N('TECH_HZ_RITUAL_MASKS', '14', 7, 'Animism', [], [('Ceremony', 'c')],
  dev='Drama gets no icon: it already needs it through Aesthetics; Shamanism is a religion leaf that nothing requires (optional for Kardashev Ascension): the arrow comes from Animism, the spirit world shamans and masked dancers serve')
N('TECH_HZ_THE_DREAMING', '14', 13, 'Animism', [], [], leaf=True)

# --------------------------------------------------------------------------------------------------------------
# ANCIENT
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_DRAUGHT_ANIMALS', '21', 1, 'Agriculture', ['Animal Husbandry'], [('Plough', 'c'), ('Piracy', 'c')],
  dev='Caravan Trade is a round-7 technology (frozen): required instead by Piracy, which Caravan Trade feeds; Spice Trade gets no icon: it already needs it through Calendar')
N('TECH_HZ_FIRE_SETTING', '25', 19, 'Lead Working', ['Mining', 'Charcoal Burning'], [('Bronze Working', 'c')],
  dev='arrow from Lead Working, which builds on Mining (Mining stays required through it; it lies 3 columns to the left, an arrow may span 3)')
N('TECH_HZ_FRESCO_PAINTING', '26', 9, 'Dyeing', ['Lime Mortar'], [('Ornamentation', 'c')],
  dev='arrow from Dyeing (mineral and plant pigments); Lime Mortar becomes an AND: no free cell lies within reach of it; Perspective gets no icon: it already needs it through Paper; Ornamentation becomes its source instead of its dependent: no free cell lies between Lime Mortar and Ornamentation')
N('TECH_HZ_BALL_GAMES', '29', 19, 'Resurrection', ['Leisure'], [('Team Sports', 'c')],
  dev="arrow from Resurrection (the Maya ball game is the Hero Twins' contest with the lords of death in the Popol Vuh, ending in their rebirth); Leisure becomes an AND: no free cell lies within reach of it")
N('TECH_HZ_BON', '31', 17, 'Astrology', [], [], leaf=True)
N('TECH_HZ_EPIC_POETRY', '31+', 3, 'Monarchy', ['Writing'], [('Literature', 'c')],
  dev='arrow from Monarchy (the Sumerian Bilgamesh poems are court poetry about a king of Uruk; Shulgi of Ur, 21st century BC, called Gilgamesh his brother); Writing becomes an AND: no free cell lies within reach of it [repair 2026-11-15]')
N('TECH_HZ_PERFUMERY', '31+', 5, 'Monarchy', ['Oil Pressing'], [('Invention', 'c')],
  dev='arrow from Monarchy (Tapputi was a perfumer of the Assyrian royal palace: scented oils were made for kings and temples); Oil Pressing becomes an AND: no free cell lies within reach of it; Distillation is a round-7 technology (frozen): required instead by Invention, which Distillation feeds [repair 2026-11-15]')
N('TECH_HZ_FORTIFICATION', '31+', 9, 'Monarchy', ['Masonry'], [('Road Building', 'c')],
  dev="arrow from Monarchy (the walled royal city: Uruk's wall is credited to its king); Masonry becomes an AND: no free cell lies within reach of it; The Arch is a round-7 technology (frozen): required instead by Road Building, which The Arch feeds")
N('TECH_HZ_MENAGERIES', '31+', 13, 'Monarchy', ['Falconry'], [('Diplomacy', 'c'), ('Weather Lore', 'c')],
  dev='Natural History is a round-7 technology (frozen): required instead by Weather Lore, which Natural History feeds; Floristry gets no icon: it already needs it through Aesthetics; the royal animal park (Egyptian and Assyrian kings, the Chinese emperors) follows the crown: the arrow comes from Monarchy, Falconry stays an AND - the columns right of Falconry have no free cell')
N('TECH_HZ_CENSUS', '31+', 15, 'Monarchy', ['Writing'], [('Military Training', 'c')],
  dev="arrow from Monarchy (the count was the king's: Egypt dated reign years by the royal count of the herds, Palermo Stone); Writing becomes an AND: no free cell lies within reach of it; not required by Monarchy: it stands in column 32, left of or beside the free cells [repair 2026-11-15]")
N('TECH_HZ_ASCETICISM', '31+', 17, 'Reincarnation', ['Karma'], [('Meditation', 'c')],
  dev='arrow from Reincarnation (the cycle of rebirth the ascetic seeks to leave); Karma becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_PUBLIC_BATHS', '28', 1, 'Leisure', [], [('Sanitation', 'c')],
  dev='not required by Classical Lifestyle: an era gateway keeps its prerequisites; arrow from Leisure (bathing as public leisure: the bath was where the city spent its free hours); Plumbing dropped as a prerequisite: it stands in column 30 behind a full column 32, so no cell right of it can take an arrow from a true predecessor (the old source, Water Clocks, had no real link) [repair 2026-11-15]')

# --------------------------------------------------------------------------------------------------------------
# CLASSICAL
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_WIND_ROSE', '36', 1, 'Calendar', ['Geometry', 'Cloud Patterns'], [('Drug Trade', 'c'), ('Weather Lore', 'c')],
  dev='arrow from Calendar (the seasonal winds); Geometry becomes an AND: no free cell lies within reach of it; Monsoon Sailing is a round-7 technology (frozen): required instead by Drug Trade, which Monsoon Sailing feeds')
N('TECH_HZ_MEMORY_ARTS', '40+', 5, 'Poetry', ['Literature', 'Oratory'], [('Education', 'c')],
  dev='arrow from Poetry (the method of loci is credited to the poet Simonides of Ceos, c. 500 BC); Literature and Oratory become ANDs: no free cell lies within reach of them; Academies is a round-7 technology (frozen): required instead by Education (draft), which the memory arts served from the schools of rhetoric to the medieval masters [repair 2026-11-15]')
N('TECH_HZ_PROVINCIAL_ADMINISTRATION', '38', 3, 'Siege Warfare', ['Monarchy'], [('Paved Roads', 'c')],
  dev='arrow from Siege Warfare (Tiglath-Pileser III made the cities his siege trains took into provinces under appointed governors, 745-727 BC); Monarchy becomes an AND: no free cell lies within reach of it; not required by Mail: it stands in column 35, left of or beside the free cells; not required by Road Building: it stands in column 36, left of or beside the free cells; required by Paved Roads instead (the Royal Road and the Roman viae served the governors) [repair 2026-11-15]')
N('TECH_HZ_HISTORIOGRAPHY', '36+', 3, 'Geography', ['Literature'], [('Political Philosophy', 'c')],
  dev='arrow from Geography (history began as Ionian inquiry into lands and peoples: Herodotus used and corrected the Journey round the Earth of Hecataeus of Miletus, c. 500 BC); Literature becomes an AND: no free cell lies within reach of it; Archeology gets no icon: it already needs it through Geology [repair 2026-11-15]')
N('TECH_HZ_PARADISE_GARDENS', '38', 1, 'Qanats', ['Gardening'], [('Floristry', 'c')],
  dev='not required by Aesthetics: it stands in column 41, left of or beside the free cells')
N('TECH_HZ_SPYCRAFT', '38', 5, 'Siege Warfare', ['Monarchy'], [('Civil Service', 'c')],
  dev="arrow from Siege Warfare (military intelligence before the siege); Monarchy becomes an AND: no free cell lies within reach of it; not required by Law Enforcement: it stands in column 37, left of or beside the free cells; not required by Diplomacy: it stands in column 37, left of or beside the free cells; required by Civil Service instead (the Arthashastra's agents watched the king's officials)")
N('TECH_HZ_MANICHAEISM', '39', 1, 'Aesthetics', ['The Codex', 'Dualism'], [],
  dev='arrow from Aesthetics (Mani was remembered as a painter, and his picture-book was a scripture of the faith); The Codex becomes an AND: no free cell lies within reach of it [repair 2026-11-15]', leaf=True)
N('TECH_HZ_FAMINE_RELIEF', '40', 15, 'Canal Systems', ['Currency'], [('Guilds', 'c')],
  dev='arrow from Canal Systems (grain moved by canal); Currency becomes an AND: no free cell lies within reach of it; not required by Insurance: it stands in column 41, left of or beside the free cells; required by Guilds instead (mutual aid)')
N('TECH_HZ_PUPPETRY', '40+', 3, 'Musical Notation', ['Drama'], [('Animation', 'c')],
  dev='arrow from Musical Notation, which builds on Drama (Drama stays required through it; it lies 2 columns to the left, an arrow may span 3)')
N('TECH_HZ_WINDOW_GLASS', '40', 7, 'Mosaic Working', ['Glass Blowing'], [('Stained Glass', 'c')],
  dev="arrow from Mosaic Working (coloured glass set into the walls of a building: the mosaicist's glass tesserae, then the glazier's panes of the Roman baths and houses); Glass Blowing becomes an AND: no free cell lies within reach of it [repair 2026-11-15]")
N('TECH_HZ_MITHRAISM', '40+', 17, 'Geocentrism', [], [], leaf=True)
N('TECH_HZ_CATOPTRICS', '40+', 19, 'Geocentrism', ['Geometry', 'Glass Blowing'], [('Optics', 'c')],
  dev='arrow from Geocentrism (Ptolemy wrote the Optics as well as the Almagest); Geometry becomes an AND: no free cell lies within reach of it')

# --------------------------------------------------------------------------------------------------------------
# MEDIEVAL
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_MINE_DRAINAGE', '44', 9, 'Surveying', ['Waterwheels'], [('Coal Mining', 'c')],
  dev='arrow from Surveying, which builds on Waterwheels (Waterwheels stays required through it; it lies 5 columns to the left, an arrow may span 3); Hot Air Balloon gets no icon: it already needs it through Atmospheric Engine')
N('TECH_HZ_MERCHANT_INNS', '45+', 1, 'Guilds', [], [('Banking', 'c')],
  dev='Bills of Exchange is a round-7 technology (frozen): required instead by Banking, which Bills of Exchange feeds')
N('TECH_HZ_MYSTERY_PLAYS', '45+', 5, 'Guilds', [], [('Free Artistry', 'c')])
N('TECH_HZ_SCHOLASTICISM', '46', 1, 'Monasticism', ['Theology'], [('Education', 'c')],
  dev='arrow from Monasticism, which builds on Theology (Theology stays required through it; it lies 5 columns to the left, an arrow may span 3)')
N('TECH_HZ_RAIN_GAUGES', '46', 15, 'Agricultural Tools', ['Civil Service'], [('Weather Forecasting', 'c')],
  dev='arrow from Agricultural Tools (the farm year); Civil Service becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_LANDSCAPE_PAINTING', '48', 1, 'Perspective', ['Paper'], [('Romanticism', 'c'), ('Wildlife Conservation', 'c')],
  dev='arrow from Perspective (depth in a painted landscape); Paper becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_KITES', '42', 3, 'Medieval Lifestyle', ['Sericulture'], [('Weather Forecasting', 'c')],
  dev='arrow from the era gateway Medieval Lifestyle (the first dated kite flew at the siege of Taicheng, 549); Sericulture stays an AND (kites of silk and bamboo); Paper dropped as a prerequisite: the first kites were silk, and no cell right of Paper can take an arrow from a true predecessor (the old source, Woodblock Printing, came after the first kites) [repair 2026-11-15]')
N('TECH_HZ_MINERAL_ACIDS', '49', 19, 'Banking', ['Alchemy', 'Distillation'], [('Metallurgy', 'c')],
  dev='arrow from Banking (aqua fortis parted gold from silver in the assay offices and mints of the banking cities); Alchemy becomes an AND: no free cell lies within reach of it; Chemistry gets no icon: it already needs it through Metallurgy [repair 2026-11-15]')
N('TECH_HZ_CHANCERY', '49', 15, 'Education', ['Civil Service'], [('Political Philosophy', 'c')],
  dev='arrow from Education (the chancery was staffed by the schooled clerks, clerici, of the realm); Civil Service becomes an AND: no free cell lies within reach of it; not required by Charters: it stands in column 52, left of or beside the free cells; not required by Warrants and Decrees: it stands in column 53, left of or beside the free cells; required by Political Philosophy, which builds on Charters: Charters stands in column 52, left of or beside the free cells [repair 2026-11-15]')
N('TECH_HZ_TRANSLATION_MOVEMENT', '49', 17, 'Education', ['Paper'], [('Astrolabe', 'c')],
  dev='arrow from Education (the universities taught the translated books); Paper becomes an AND: no free cell lies within reach of it; not required by Algebra: it stands in column 54, left of or beside the free cells; required by Astrolabe, which builds on Algebra: Algebra stands in column 54, left of or beside the free cells')
N('TECH_HZ_CASTLE_BUILDING', '49+', 3, 'Chancery', ['Vassalage'], [('Gunpowder', 'c')],
  dev="arrow from Chancery (kings ruled the private castles by written act: Charles the Bald's Edict of Pitres (864) ordered unlicensed castles razed, and English licences to crenellate were chancery letters); Vassalage becomes an AND: no free cell lies within reach of it; not required by Feudalism: it stands in column 47, left of or beside the free cells; required by Gunpowder instead (siege cannon were built to break the castle); Vassalage and Feudalism stand in adjacent columns: there is no cell between them for a subdivision [repair 2026-11-15]")
N('TECH_HZ_QUARANTINE', '49+', 7, 'Compass', ['Plague Medicine'], [('Mercantilism', 'c')],
  dev='arrow from Compass (quarantine kept open the ports of the sea-trading republics, Ragusa and Venice, whose ships sailed by the compass); Plague Medicine becomes an AND: no free cell lies within reach of it [repair 2026-11-15]')
N('TECH_HZ_PLAYING_CARDS', '49+', 11, 'Algebra', ['Woodblock Printing'], [('Statistics', 'c')],
  dev='arrow from Algebra (the arithmetic of chance); Woodblock Printing becomes an AND: no free cell lies within reach of it; Probability is a round-7 technology (frozen): required instead by Statistics, which Probability feeds')
N('TECH_HZ_CRYPTANALYSIS', '49+', 13, 'Algebra', ['Cryptography'], [],
  dev='not required by Political Philosophy: it stands in column 58, left of or beside the free cells')

# --------------------------------------------------------------------------------------------------------------
# RENAISSANCE
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_STAGECRAFT', '51', 1, 'Renaissance Lifestyle', ['Perspective'], [('Romanticism', 'c')],
  dev='arrow from the era gateway Renaissance Lifestyle; Opera is a round-7 technology (frozen): required instead by Romanticism, which Opera feeds')
N('TECH_HZ_TURNPIKE_ROADS', '51', 3, 'Renaissance Lifestyle', ['Paved Roads', 'Parliaments'], [('Civil Engineering', 'c')],
  dev='arrow from the era gateway Renaissance Lifestyle')
N('TECH_HZ_ACHROMATIC_LENSES', '51', 19, 'Renaissance Lifestyle', ['Optics'], [('Military Science', 'c')],
  dev='Lead Glass dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory; arrow from the era gateway Renaissance Lifestyle; Geodesy is a round-7 technology (frozen): required instead by Military Science, which Geodesy feeds')
N('TECH_HZ_BASTION_FORTIFICATION', '52', 1, 'Gunpowder', [], [('Colonialism', 'c')])
N('TECH_HZ_GRAND_TOUR', '53', 5, 'Free Artistry', [], [('Archeology', 'c')],
  dev='not required by Romanticism: it stands in column 71, left of or beside the free cells')
N('TECH_HZ_RESIDENT_EMBASSIES', '53+', 7, 'Jurisprudence', ['Political Philosophy', 'Cryptanalysis'], [('Enlightenment', 'c')],
  dev="arrow from Jurisprudence (the canon lawyers wrote the law of legation: Bernard du Rosier's treatise on ambassadors, 1436); Political Philosophy becomes an AND: no free cell lies within reach of it; Law of Nations is a round-7 technology (frozen): required instead by Enlightenment, which Law of Nations feeds; Cryptanalysis becomes an AND: the cipher secretaries of Milan and Venice read the dispatches of the resident ambassadors [repair 2026-11-15]")
N('TECH_HZ_SILVER_AMALGAMATION', '53+', 19, 'Colonialism', ['Metallurgy'], [('Mercantilism', 'c')],
  dev='arrow from Colonialism, Metallurgy becomes an AND: it lies 2 columns to the left (an arrow may span 3)')
N('TECH_HZ_TOLERATION', '54', 1, 'Reformation', [], [('Liberalism', 'c')])
N('TECH_HZ_THE_NOVEL', '54', 7, 'Reformation', ['Printing Press'], [('Emancipation', 'c')],
  dev='arrow from Reformation, which builds on Printing Press (Printing Press stays required through it; it lies 4 columns to the left, an arrow may span 3); not required by Romanticism: it stands in column 71, left of or beside the free cells')
N('TECH_HZ_LANDSCAPE_GARDENS', '54', 17, 'Coffeehouses', ['Free Artistry', 'Perspective'], [('Wildlife Conservation', 'c')],
  dev='arrow from Coffeehouses (the society of taste); Free Artistry becomes an AND: no free cell lies within reach of it; not required by Romanticism: it stands in column 71, left of or beside the free cells; required by Wildlife Conservation instead (the park and the protected landscape)')
N('TECH_HZ_GLASSHOUSES', '54', 19, 'Physic Gardens', [], [('Hydroponics', 'c')],
  dev='Lead Glass dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory; required by Hydroponics instead (growing without soil under glass); not required by Botany: Botany already shows the icon of Physic Gardens (round 7), which Glasshouses itself needs - a second icon would be redundant')
N('TECH_HZ_SILVICULTURE', '55', 19, 'Mercantilism', [], [('Wildlife Conservation', 'c')])
N('TECH_HZ_HORSE_RACING', '55+', 1, 'Cavalry Tactics', [], [('Statistics', 'c')],
  dev='required by Statistics instead (Galton studied heredity from pedigrees)')
N('TECH_HZ_HEAVY_CHEMICALS', '57', 15, 'Chemistry', [], [('Agricultural Engineering', 'c'), ('Nitroglycerin', 'c')],
  dev='Mineral Fertilizers is a round-7 technology (frozen): required instead by Agricultural Engineering, which Mineral Fertilizers feeds; Mineral Fertilizers is a round-7 technology (frozen): required instead by Nitroglycerin, which Mineral Fertilizers feeds; ERA moved from Industrial to Renaissance: the Industrial era has no free cell its arrows can reach, and the industry it names began in the 18th century (Roebuck 1746, Leblanc 1791, Tennant 1799)', era='RENAISSANCE')
N('TECH_HZ_LITHOGRAPHY', '57', 17, 'Chemistry', [], [('Photography', 'c')])
N('TECH_HZ_WATER_CLOSETS', '59', 5, 'Atmospheric Engine', [], [('Modern Health Care', 'c')],
  dev='not required by Modern Sanitation: it stands in column 75, left of or beside the free cells; required by Modern Health Care instead (public health)')
N('TECH_HZ_PNEUMATIC_CHEMISTRY', '59', 15, 'Atmospheric Engine', ['Chemistry', 'Physics'], [('Gas Lighting', 'c')],
  dev='arrow from Atmospheric Engine (the air pump and the study of air); Chemistry becomes an AND: no free cell lies within reach of it; not required by Hot Air Balloon: it stands in column 67, left of or beside the free cells; Medicine gets no icon: it already needs it through Modern Sanitation')
N('TECH_HZ_FOLKLORE_STUDIES', '60', 5, 'Nationalism', ['Encyclopedism'], [('Realism', 'c')],
  dev="arrow from Nationalism (Herder's people and its songs); Encyclopedism becomes an AND: no free cell lies within reach of it; not required by Nationalism: it stands in column 67, left of or beside the free cells; not required by Romanticism: it stands in column 71, left of or beside the free cells; required by Realism instead (the novel of peasant life drew on the collectors)")
N('TECH_HZ_ZOOLOGICAL_GARDENS', '60+', 1, 'Selective Breeding', ['Zoology'], [('Marine Biology', 'c')],
  dev='arrow from Selective Breeding, which builds on Zoology (Zoology stays required through it; it lies 3 columns to the left, an arrow may span 3); not required by Wildlife Conservation: it stands in column 73, left of or beside the free cells')
N('TECH_HZ_PSYCHIATRY', '60+', 7, 'Representative Democracy', ['Enlightenment', 'Infirmaries'], [('Criminology', 'c')],
  dev='arrow from Representative Democracy (Pinel unchained the patients of the Bicetre in 1793, in the Revolution); Enlightenment becomes an AND: no free cell lies within reach of it; Psychology gets no icon: it already needs it through Criminology')
N('TECH_HZ_PUBLIC_MUSEUMS', '60+', 17, 'Scientific Expeditions', ['Scientific Societies'], [('Psychology', 'c')],
  dev='arrow from Scientific Expeditions (the collections the expeditions brought home); Scientific Societies becomes an AND: no free cell lies within reach of it; not required by Archeology: it stands in column 66, left of or beside the free cells; not required by Paleontology: it stands in column 67, left of or beside the free cells; required by Psychology, which builds on Archeology: Archeology stands in column 66, left of or beside the free cells')

# --------------------------------------------------------------------------------------------------------------
# INDUSTRIAL
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_SPECTROSCOPY', '65', 3, 'Gas Lighting', ['Chemistry'], [('Quantum Physics', 'c'), ('Cosmology', 'c')],
  dev="arrow from Gas Lighting (draft: Bunsen's gas burner gave the clean flame of flame spectroscopy); Chemistry becomes an AND: no free cell lies within reach of it")
N('TECH_HZ_PERIODIC_LAW', '70+1', 17, 'International Organizations', ['Research Universities', 'Chemistry', 'Spectroscopy'], [('Fission', 'c')],
  dev="arrow from International Organizations (chemistry's first international congress, Karlsruhe 1860, settled the atomic weights Mendeleev ordered in 1869); Research Universities becomes an AND: no free cell lies within reach of it; Spectroscopy becomes an AND (the elements Bunsen and Kirchhoff found by their spectra, 1860-61, were among those Mendeleev placed); not required by Quantum Physics: it already shows the icon of X-Rays (round 7) [repair 2026-11-15]")
N('TECH_HZ_SECRET_SERVICES', '70', 15, 'Foreign Policy', [], [('Guerrilla Warfare', 'c')])
N('TECH_HZ_INTERNATIONAL_ORGANIZATIONS', '70', 17, 'Foreign Policy', ['Telegraph'], [('Globalization', 'c')],
  dev='arrow from Foreign Policy (conference diplomacy); Telegraph becomes an AND: no free cell lies within reach of it; not required by Foreign Policy: it stands in column 79, left of or beside the free cells; required by Globalization instead (the bodies that set world standards)')
N('TECH_HZ_PUBLIC_PARKS', '70+1', 1, 'Mass Transit', ['Romanticism'], [('New Urbanism', 'c')],
  dev="arrow from Mass Transit (the city park reached by streetcar); Romanticism becomes an AND: no free cell lies within reach of it; not required by Lawn Sports: it stands in column 76, left of or beside the free cells; not required by Civil Engineering: it stands in column 77, left of or beside the free cells; required by New Urbanism instead (Olmsted's parks and parkways are the model of planned green cities)")
N('TECH_HZ_AERODYNAMICS', '60', 13, 'Hot Air Balloon', ['Physics'], [('Flight', 'c')],
  dev="ERA moved from Industrial to Renaissance: George Cayley separated lift, drag and thrust in 1799, and no Industrial cell can take an arrow from a true predecessor (the old source, Motorsports, came 90 years later); arrow from Hot Air Balloon (the Montgolfier brothers' flights of 1783 began the age of flight that Cayley set on a science); Balloon dropped as a prerequisite: it stands in the Industrial era, right of the cell [repair 2026-11-15]", era='RENAISSANCE')
N('TECH_HZ_OIL_DRILLING', '70+1', 5, 'Motorsports', ['Steam Power', 'Geology'], [],
  dev='arrow from Motorsports (the motor car) - LOOSE: kept, no true predecessor reaches a free cell (Industrial column 80 is full); Steam Power becomes an AND: no free cell lies within reach of it; not required by Refining: it stands in column 74, left of or beside the free cells; Plastics now needs it through Petrochemicals (oil as feedstock) [repair 2026-11-15]')
N('TECH_HZ_NEUROLOGY', '57', 3, 'Scientific Method', ['Anatomy'], [('Psychology', 'c')],
  dev='ERA moved from Industrial to Renaissance: Thomas Willis named neurology in his Cerebri Anatome (1664) and Galvani found animal electricity (1791), and no Industrial cell can take an arrow from a true predecessor; arrow from Scientific Method (Willis worked in the experimental Oxford circle, Wren drew his plates); Voltaic Pile dropped as a prerequisite: Volta built the pile (1800) to answer Galvani, so it came after; required by Psychology (draft); Neural Networks gets no icon: it already needs it through Psychology [repair 2026-11-15]', era='RENAISSANCE')
N('TECH_HZ_PACKAGE_TOURS', '70+1', 11, 'Mass Transit', ['Railroad'], [('Tourism', 'c')],
  dev='arrow from Mass Transit (mass travel by rail); Railroad becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_STREETCARS', '70+1', 13, 'Mass Transit', ['Electricity', 'Railroad'], [('New Urbanism', 'c')],
  dev='arrow from Mass Transit (electric traction of urban transit); Electricity becomes an AND: no free cell lies within reach of it; not required by Mass Transit: it stands in column 80, left of or beside the free cells; required by New Urbanism instead (the streetcar suburb and transit-oriented planning)')
N('TECH_HZ_SCIENCE_FICTION', '70+1', 15, 'Mechanical Computation', ['Electricity', 'Journalism'], [('Rocketry', 'c')],
  dev='arrow from Mechanical Computation (the machine age); Electricity becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_CLIMATOLOGY', '60+', 19, 'Scientific Expeditions', [], [('Climate Models', 'c')],
  dev="ERA moved from Industrial to Renaissance: Hadley explained the trade winds (1735) and Humboldt drew his isotherms (1817) from the measurements of his American expedition (1799-1804); no Industrial cell can take an arrow from a true predecessor (the old source, Mechanical Computation, had no real link); arrow from Scientific Expeditions (Humboldt's voyage); Thermodynamics and Statistics dropped as prerequisites: both stand in the Industrial era, right of the cell [repair 2026-11-15]", era='RENAISSANCE')
N('TECH_HZ_PSYCHOANALYSIS', '70+1', 19, 'Expressionism', ['Psychology'], [('Propaganda', 'c')],
  dev='arrow from Expressionism (Vienna and Berlin around 1910: the unconscious in art and in therapy); Psychology becomes an AND: no free cell lies within reach of it; Surrealism gets no icon: it already needs it through Dada')
N('TECH_HZ_BUILDING_CODES', '70+2', 1, 'Public Parks', ['Firefighting'], [('Fire Suppression', 'c')],
  dev='arrow from Public Parks (the urban reform that rebuilt Chicago after 1871); Firefighting becomes an AND: no free cell lies within reach of it; not required by Civil Engineering: it stands in column 77, left of or beside the free cells; required by Fire Suppression instead (sprinklers and fire codes)')
N('TECH_HZ_SPORTS_FEDERATIONS', '70+2', 3, 'Public Parks', ['Lawn Sports'], [('Modern Sports', 'c')],
  dev='arrow from Public Parks (the playing fields of the city parks); Lawn Sports becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_OPEN_PIT_MINING', '70+3', 5, 'Oil Drilling', ['Civil Engineering', 'Steel'], [('Advanced Metallurgy', 'c')],
  dev='arrow from Oil Drilling (the extractive industries of the motor age: steam shovels and drills); Civil Engineering becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_SEASIDE_RESORTS', '70+3', 11, 'Package Tours', ['Railroad'], [('Extreme Sports', 'c')],
  dev="arrow from Package Tours (Cook's excursion trains to the sea); Railroad becomes an AND: no free cell lies within reach of it; not required by Water Sports: it stands in column 76, left of or beside the free cells; required by Extreme Sports instead (surfing grew up on the resort beaches)")
N('TECH_HZ_SPIRITISM', '70+2', 17, 'Psychoanalysis', ['Pedagogy', 'Journalism'], [],
  dev="arrow from Psychoanalysis (Jung's dissertation (1902) studied a spiritist medium); Pedagogy becomes an AND: no free cell lies within reach of it", leaf=True)
N('TECH_HZ_COMPARATIVE_RELIGION', '70+2', 19, 'Psychoanalysis', ['Research Universities'], [('Counterculture', 'c')],
  dev="arrow from Psychoanalysis (Freud's Totem and Taboo and Jung: the psychology of religion grew beside it); Research Universities becomes an AND: no free cell lies within reach of it; not required by Psychology: it stands in column 79, left of or beside the free cells; required by Counterculture instead (the turn to Asian religions in the 1960s)")
N('TECH_HZ_HOME_APPLIANCES', '70+3', 7, 'Radio', ['Alternating Current', 'Electricity'], [('Consumerism', 'c')],
  dev='arrow from Radio (the electric home); Alternating Current becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_VARIETY_THEATRE', '70+1', 7, 'Mass Transit', ['Gas Lighting'], [('Mass Media', 'c')],
  dev='arrow from Mass Transit (the music halls and vaudeville houses filled with audiences that omnibus, tram and underground brought into town); Gas Lighting becomes an AND: no free cell lies within reach of it; not required by Motion Pictures: it stands in column 79, left of or beside the free cells; not required by Radio: it stands in column 80, left of or beside the free cells; required by Mass Media instead (variety performers became the stars of film, radio and television comedy) [repair 2026-11-15]')
N('TECH_HZ_MODERN_POLICING', '60+', 11, 'Representative Democracy', [], [('Criminology', 'c')],
  dev='ERA moved from Industrial to Renaissance: the Paris lieutenancy of police (1667), the Thames River Police (1798) and Glasgow (1800) came before the Industrial era, and no Industrial cell can take an arrow from a true predecessor; arrow from Representative Democracy (the Metropolitan Police of 1829 was created by Act of Parliament as a civilian force answerable to the law); Industrial Lifestyle dropped as a prerequisite (an era gateway of the later era); required by Criminology (draft); Forensics gets no icon: it already needs it through Criminology [repair 2026-11-15]', era='RENAISSANCE')
N('TECH_HZ_AIR_CONDITIONING', '70+4', 7, 'Home Appliances', ['Refrigeration'], [('Tourism', 'c')],
  dev='arrow from Home Appliances (the electric household machine); Refrigeration becomes an AND: no free cell lies within reach of it; Megacities gets no icon: it already needs it through Industrial Ecology')
N('TECH_HZ_COMICS', '70+4', 13, 'Variety Theatre', ['Journalism'], [('Pop Art', 'c')],
  dev="arrow from Variety Theatre (the comic strip and the music hall were the popular entertainments of the 1890s); Journalism becomes an AND: no free cell lies within reach of it; not required by Animation: it stands in column 80, left of or beside the free cells; required by Pop Art instead (Lichtenstein's comic-strip paintings)")
N('TECH_HZ_COSMISM', '70+4', 19, 'Comparative Religion', ['Romanticism'], [('Rocketry', 'c')],
  dev='arrow from Comparative Religion (a religious philosophy of the cosmos); Romanticism becomes an AND: no free cell lies within reach of it')

# --------------------------------------------------------------------------------------------------------------
# ATOMIC
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_SIGNALS_INTELLIGENCE', '72', 5, 'Atomic Lifestyle', ['Radio'], [('Decryption Machines', 'c')],
  dev='arrow from Atomic Lifestyle (the era gateway); Radio becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_SEA_RESCUE', '72', 17, 'Atomic Lifestyle', ['Radio'], [('Coast Guard', 'c')],
  dev='arrow from Atomic Lifestyle (the era gateway); Radio becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_TRAFFIC_CONTROL', '84', 1, 'New Urbanism', ['Motorized Transportation', 'Electricity'], [],
  dev='arrow from New Urbanism (urban traffic planning); Motorized Transportation becomes an AND: no free cell lies within reach of it; required by High-Speed Rail (round 8, automatic train control); not by Automated Traffic, which already needs it through the Nanotech gateway, nor by Highway Systems, which stands left of the free cells')
N('TECH_HZ_CIVIL_DEFENSE', '84', 5, 'New Urbanism', ['Aviation'], [],
  dev='arrow from New Urbanism (dispersal planning); Aviation becomes an AND: no free cell lies within reach of it; not required by Highway Systems: it stands in column 90, left of or beside the free cells; required by Integrated Air Defense (round 8)')
N('TECH_HZ_HIGH_SPEED_RAIL', '85', 1, 'Traffic Control', ['Electronics', 'Railroad'], [('Magnetic Levitation', 'c')],
  dev='arrow from Traffic Control (automatic train control and signalling); Electronics becomes an AND: no free cell lies within reach of it; Megacities gets no icon: it already needs it through Industrial Ecology')
N('TECH_HZ_INTEGRATED_AIR_DEFENSE', '85', 5, 'Civil Defense', ['Aviation'], [('Stealth', 'c')],
  dev='arrow from Civil Defense (defending cities from the air); Aviation becomes an AND: no free cell lies within reach of it; not required by Radar: it stands in column 92, left of or beside the free cells; required by Stealth instead (built to defeat air defences)')
N('TECH_HZ_BIOETHICS', '85', 7, 'Genetics', [], [('Gene Manipulation', 'c')])
N('TECH_HZ_ELECTRONIC_GAMES', '85', 19, 'Guided Weapons', ['Television'], [('Virtual Reality', 'c')],
  dev='arrow from Guided Weapons (Tennis for Two, 1958, ran on an analog computer of the kind built to compute the flight of missiles and shells); Television becomes an AND: no free cell lies within reach of it; not required by Personal Computers: it stands in column 96, left of or beside the free cells; required by Virtual Reality instead (games paid for the headsets) [repair 2026-11-15]')
N('TECH_HZ_SUBURBIA', '70+1', 3, 'Mass Transit', ['Motorized Transportation'], [('Franchises', 'c'), ('New Urbanism', 'c')],
  dev='ERA moved from Atomic to Industrial: Riverside, Illinois (1869) and the streetcar suburbs came long before the Atomic era, and no Atomic cell can take an arrow from a true predecessor (the old source, Urban Culture, came later); arrow from Mass Transit (draft: the streetcar and the commuter railway made the suburb); required by Franchises and New Urbanism (draft) [repair 2026-11-15]', era='INDUSTRIAL')
N('TECH_HZ_AIRLINES', '85+1', 3, 'Urban Culture', ['Flight', 'Mail'], [],
  dev='arrow from Urban Culture (the jet age city); Flight becomes an AND: no free cell lies within reach of it; not required by Advanced Aviation: it stands in column 93, left of or beside the free cells; not required by Tourism: it stands in column 94, left of or beside the free cells; required by Air Traffic Control (round 8), which orders airline traffic')
N('TECH_HZ_THEME_PARKS', '83', 1, 'Astronautics', ['Animation'], [('Online Community', 'c')],
  dev="arrow from Astronautics (Disneyland opened in 1955 with Tomorrowland's Rocket to the Moon, and Disney's television film Man in Space (1955) was made with Wernher von Braun); Animation becomes an AND: no free cell lies within reach of it; not required by Tourism: it stands in column 94, left of or beside the free cells; required by Online Community, which builds on Tourism: Tourism stands in column 94, left of or beside the free cells [repair 2026-11-15]")
N('TECH_HZ_PETROCHEMICALS', '70+2', 13, 'Oil Drilling', ['Refining', 'Organic Chemistry'], [('Plastics', 'c')],
  dev="ERA moved from Atomic to Industrial: Burton's thermal cracking (1913) stands with the last Industrial technologies (Radio, Cubism, Motorsports), and no Atomic cell can take an arrow from a true predecessor (the old source, Composites, came later); arrow from Oil Drilling (crude oil is the feedstock of every petrochemical); Refining becomes an AND; required by Plastics (draft: polyethylene, nylon and synthetic rubber were made from oil) [repair 2026-11-15]", era='INDUSTRIAL')
N('TECH_HZ_ELECTRON_MICROSCOPY', '85+1', 11, 'Composites', ['Electronics', 'Quantum Physics'], [('Nanotechnology', 'c')],
  dev='arrow from Composites (materials science); Electronics becomes an AND: no free cell lies within reach of it; not required by Molecular Biology: it stands in column 96, left of or beside the free cells')
N('TECH_HZ_ETHOLOGY', '85+1', 13, 'Astrobiology', ['Atomic Lifestyle', 'Psychology', 'Zoology'], [('Ecological Engineering', 'c')],
  dev='arrow from Astrobiology (the study of life); Atomic Lifestyle becomes an AND: no free cell lies within reach of it; Conservation Biology is a round-7 technology (frozen): required instead by Ecological Engineering, which Conservation Biology feeds')
N('TECH_HZ_ATMOSPHERIC_CHEMISTRY', '85+1', 15, 'Astrogeology', ['Physical Chemistry'], [('Ecological Engineering', 'c')],
  dev='arrow from Astrogeology (the air of other planets: Venus and Mars); Physical Chemistry becomes an AND: no free cell lies within reach of it; not required by Ecology: it stands in column 95, left of or beside the free cells; not required by Climate Models: it stands in column 99, left of or beside the free cells; required by Ecological Engineering instead (repairing the atmosphere)')
N('TECH_HZ_ARTIFICIAL_INTELLIGENCE', '85+1', 17, 'Robotics', ['Computer Science'], [('Knowledge Management', 'c')],
  dev="arrow from Robotics (Shakey (1966-72) was artificial intelligence's first test bed); Computer Science becomes an AND: no free cell lies within reach of it; not required by Robotics: it stands in column 101, left of or beside the free cells")
N('TECH_HZ_IMMERSIVE_CINEMA', '85+1', 19, 'Urban Culture', ['Television'], [('Virtual Reality', 'c')],
  dev='arrow from Urban Culture (the picture palace); Television becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_WORLD_HERITAGE', '85+2', 1, 'Airlines', ['Tourism', 'Human Rights'], [('Digitization', 'c')],
  dev='arrow from Airlines (mass air travel to the monuments); Tourism becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_AIR_TRAFFIC_CONTROL', '85+2', 3, 'Airlines', ['Radar'], [('Unmanned Air Vehicles', 'c')],
  dev='arrow from Airlines (the dense airline traffic it orders); Radar becomes an AND: no free cell lies within reach of it; Automated Traffic gets no icon: it already needs it through Nanotech Lifestyle')
N('TECH_HZ_UPPER_AIR_SOUNDINGS', '85+2', 15, 'Atmospheric Chemistry', ['Flight', 'Radio'], [('Chaos Theory', 'c')],
  dev="arrow from Atmospheric Chemistry (balloon soundings of ozone); Flight becomes an AND: no free cell lies within reach of it; not required by Advanced Aviation: it stands in column 93, left of or beside the free cells; not required by Long-Range Forecasting: it stands in column 98, left of or beside the free cells; required by Chaos Theory instead (Lorenz's weather model)")
N('TECH_HZ_PHOTOLITHOGRAPHY', '85+3', 7, 'Composites', ['Semiconductors', 'Photography'], [('Nanoelectronics', 'c')],
  dev='arrow from Composites (materials science); Semiconductors becomes an AND: no free cell lies within reach of it; not required by Microprocessor: it stands in column 99, left of or beside the free cells')
N('TECH_HZ_GENE_BANKS', '85+3', 13, 'Ethology', ['Green Revolution'], [('Novo Paleontology', 'c')],
  dev='arrow from Ethology (the conservation sciences of the 1960s); Green Revolution becomes an AND: no free cell lies within reach of it; De-Extinction is a round-7 technology (frozen): required instead by Novo Paleontology, which De-Extinction feeds')
N('TECH_HZ_COGNITIVE_SCIENCE', '85+3', 17, 'Artificial Intelligence', ['Information Theory', 'Psychology'], [('Neural Networks', 'c'), ('Media Psychology', 'c')],
  dev='arrow from Artificial Intelligence (both founded in 1956); Information Theory becomes an AND: no free cell lies within reach of it')

# --------------------------------------------------------------------------------------------------------------
# INFORMATION
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_REWILDING', '88', 19, 'Conservation Biology', [], [('Industrial Ecology', 'c')],
  dev='not required by Ecological Engineering: it stands in column 110, left of or beside the free cells; required by Industrial Ecology, which builds on Ecological Engineering: Ecological Engineering stands in column 110, left of or beside the free cells')
N('TECH_HZ_E_GOVERNMENT', '89', 7, 'Communication Networks', [], [('Digitization', 'c')])
N('TECH_HZ_GAME_PLAYING_MACHINES', '90', 19, 'Knowledge Management', [], [('Neural Networks', 'c')])
N('TECH_HZ_MISSILE_DEFENSE', '90+', 19, 'War Simulations', ['Guided Weapons'], [('Railgun', 'c')],
  dev='arrow from War Simulations, Guided Weapons becomes an AND: it lies 11 columns to the left (an arrow may span 3); not required by Weaponized Lasers: it already needs it through Asteroid Mining')
N('TECH_HZ_SPACE_DOMAIN_AWARENESS', '91', 19, 'Missile Defense', ['Satellite Navigation'], [('Commercial Spaceflight', 'c')],
  dev='arrow from Missile Defense (the US Space Surveillance Network grew out of missile warning); Satellite Navigation becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_HOME_AUTOMATION', '93', 1, 'Streaming Media', ['Communication Networks', 'Personal Computers'], [('Ubiquitous Computing', 'c')],
  dev='arrow from Streaming Media (the networked home media centre); Communication Networks becomes an AND: no free cell lies within reach of it; Personal Robots gets no icon: it already needs it through Universal Translator')
N('TECH_HZ_GENERATIVE_ART', '93', 7, 'Streaming Media', ['Machine Learning'], [('Augmented Reality', 'c')],
  dev='arrow from Streaming Media (digital media); Machine Learning becomes an AND: no free cell lies within reach of it; required by Augmented Reality, which builds on Virtual Society: Virtual Society stands in column 115, left of or beside the free cells')
N('TECH_HZ_GAIANISM', '95', 1, 'Industrial Ecology', ['Conservation Biology', 'Ecology'], [],
  dev='arrow from Industrial Ecology, which builds on Conservation Biology (Conservation Biology stays required through it; it lies 10 columns to the left, an arrow may span 3)', leaf=True)
N('TECH_HZ_ADAPTIVE_OPTICS', '95', 9, 'Metamaterials', ['Laser', 'Early Computing'], [],
  dev='arrow from Metamaterials (optics); Laser becomes an AND: no free cell lies within reach of it; not required by Exoplanet Discovery: it stands in column 108, left of or beside the free cells')
N('TECH_HZ_OCEAN_FLOOR_MINING', '98', 7, 'Marine Architecture', ['Unmanned Naval Vehicles', 'Deep Sea Exploration'], [('Abyss Colonization', 'c')],
  dev='arrow from Marine Architecture (seabed structures); Unmanned Naval Vehicles becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_ASTEROID_DEFLECTION', '98+1', 3, 'Jovian Exploration', ['Asteroid Belt Probes'], [('Planetary Defenses', 'c')],
  dev='arrow from Jovian Exploration (deep-space navigation); Asteroid Belt Probes becomes an AND: no free cell lies within reach of it; not required by Asteroid Mining: it stands in column 118, left of or beside the free cells; required by Planetary Defenses instead (DART was a planetary defence test)')
N('TECH_HZ_SPACE_WEATHER_FORECASTING', '98+1', 5, 'Jovian Exploration', ['Lunar Bases'], [('Electromagnetic Field Shielding', 'c')],
  dev='arrow from Jovian Exploration (planetary radiation belts); Lunar Bases becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_REUSABLE_LAUNCHERS', '98+1', 7, 'Graphene Alloys', ['Commercial Spaceflight'], [('Lunar Colonization', 'c')],
  dev='arrow from Graphene Alloys (light, strong airframes); Commercial Spaceflight becomes an AND: no free cell lies within reach of it; not required by Asteroid Mining: it stands in column 118, left of or beside the free cells')
N('TECH_HZ_ELECTRIC_VEHICLES', '98+2', 11, 'Graphene Alloys', ['Lithium-Ion Batteries'], [('Automated Traffic', 'c')],
  dev='arrow from Graphene Alloys (light, strong vehicle structures and battery electrodes); Lithium-Ion Batteries becomes an AND: no free cell lies within reach of it; not required by Autonomous Vehicles: it stands in column 116, left of or beside the free cells; required by Automated Traffic instead (self-driving electric fleets)')
N('TECH_HZ_LANGUAGE_MODELS', '98+2', 15, 'Brain-Machine Interface', ['Machine Learning', 'Digitization'], [('Universal Translator', 'c')],
  dev='arrow from Brain-Machine Interface (speech neuroprostheses decode brain signals with language models); Machine Learning becomes an AND: no free cell lies within reach of it; not required by Synthetic Sentience: it stands in column 127, left of or beside the free cells')
N('TECH_HZ_EXISTENTIAL_RISK_STUDIES', '98+2', 17, 'Brain-Machine Interface', ['Computational Sociology'], [('Synthetic Sentience', 'c')],
  dev='arrow from Brain-Machine Interface (machine minds); Computational Sociology becomes an AND: no free cell lies within reach of it')

# --------------------------------------------------------------------------------------------------------------
# NANOTECH
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_CIVILIZATIONAL_REFUGES', '106', 15, 'Vertical Farming', ['Lunar Colonization'], [('Deep Space Colonies', 'c')],
  dev='arrow from Vertical Farming (closed food supply); Lunar Colonization becomes an AND: no free cell lies within reach of it; not required by Planetary Colonization: it stands in column 126, left of or beside the free cells; required by Deep Space Colonies instead (the backup argument for settling space); Lunar Colonization and Planetary Colonization stand in adjacent columns: no cell between them for the subdivision')
N('TECH_HZ_MACHINE_ETHICS', '106+', 1, 'Droids', ['Synthetic Sentience', 'Affective Algorithms'], [('Androids', 'c')],
  dev='arrow from Droids (machines that act among people); Synthetic Sentience becomes an AND: no free cell lies within reach of it; Synthetic Personhood is a round-7 technology (frozen): required instead by Androids, which Synthetic Personhood feeds; Technological Singularity gets no icon: it already needs it through Mind Uploading')
N('TECH_HZ_ROBOT_LEAGUES', '106+', 7, 'Droids', ['Automated Robotics'], [('Androids', 'c')],
  dev='arrow from Droids (walking robots); Automated Robotics becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_MEMORY_PROSTHESES', '106+', 19, 'Exocortex Networks', ['Thought Scanning', 'Brain-Machine Interface'], [('Mind Uploading', 'c')],
  dev='arrow from Exocortex Networks, which builds on Thought Scanning (Thought Scanning stays required through it; it lies 7 columns to the left, an arrow may span 3); not required by Exocortex Networks: it stands in column 130, left of or beside the free cells')
N('TECH_HZ_SOLAR_GEOENGINEERING', '107', 7, 'Carbon Capture', ['Climate Models'], [('Weather Control', 'c')],
  dev='Lunar Terraforming gets no icon: it already needs it through Closed Economies')
N('TECH_HZ_MOLECULAR_MACHINES', '107', 15, 'Nanomedicine', ['Nanotechnology', 'Genetic Biochemistry'], [('Nanomorphics', 'c')],
  dev='arrow from Nanomedicine (molecular devices in the body); Nanotechnology becomes an AND: no free cell lies within reach of it; not required by Nanoelectronics: it stands in column 128, left of or beside the free cells; not required by Nanorobotics: it stands in column 129, left of or beside the free cells; required by Nanomorphics instead (shape-changing matter)')
N('TECH_HZ_EXO_EARTH_IMAGING', '109', 3, 'Orbital Flight', ['Exoplanet Discovery', 'Adaptive Optics'], [('Planet Scouting', 'c')],
  dev='arrow from Orbital Flight, Exoplanet Discovery becomes an AND: it lies 26 columns to the left (an arrow may span 3); Generation Ships is a round-7 technology (frozen): required instead by Planet Scouting, which Generation Ships feeds; Adaptive Optics becomes an AND: it is what lets a telescope image a planet')
N('TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', '109+1', 3, 'Cybersocial Integration', ['Advanced Computers', 'Public-Key Cryptography'], [('Binary Legislation', 'c')],
  dev='arrow from Cybersocial Integration (the secure digital society); Advanced Computers becomes an AND: no free cell lies within reach of it; not required by Quantum Computing: it stands in column 132, left of or beside the free cells; required by Binary Legislation instead (law executed by machines needs secure keys)')
N('TECH_HZ_IN_SPACE_ASSEMBLY', '109+1', 5, 'Personal Robots', ['Automated Robotics', 'Orbital Flight'], [('Orbital Megastructures', 'c')],
  dev='arrow from Personal Robots (robot arms); Automated Robotics becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_COMMONS_GOVERNANCE', '109+1', 17, 'Hypothetical Biochemistry', ['Environmental Economics'], [('Artificial Photosynthesis', 'c')],
  dev='arrow from Hypothetical Biochemistry, which builds on Environmental Economics (Environmental Economics stays required through it; it lies 3 columns to the left, an arrow may span 3); not required by Lunar Trade: it stands in column 134, left of or beside the free cells; required by Artificial Photosynthesis, which builds on Lunar Trade: Lunar Trade stands in column 134, left of or beside the free cells')
N('TECH_HZ_PRESSURIZED_ROVERS', '109+2', 7, 'Lunar Trade', ['Lunar Bases'], [('Deep Space Colonies', 'c')],
  dev='arrow from Lunar Trade (rovers carry the goods of the Moon); Lunar Bases becomes an AND: no free cell lies within reach of it; not required by Lunar Colonization: it stands in column 125, left of or beside the free cells; not required by Planetary Colonization: it stands in column 126, left of or beside the free cells; required by Deep Space Colonies instead (crews living away from one base)')
N('TECH_HZ_DEEP_TIME_ARCHIVES', '109+2', 11, 'Designer Microbiology', ['DNA Computing'], [('Cosmic Perspective', 'c')],
  dev='arrow from Designer Microbiology (data written in DNA); DNA Computing becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_GROWN_ARCHITECTURE', '109+2', 13, 'Designer Microbiology', ['Biomimetics', 'Bacterium Engineering'], [('Evolved Construction', 'c')],
  dev='arrow from Designer Microbiology (engineered microbes that grow material); Biomimetics becomes an AND: no free cell lies within reach of it; Organic Cities gets no icon: it already needs it through Evolved Construction')

# --------------------------------------------------------------------------------------------------------------
# TRANSHUMAN
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_CYCLER_ORBITS', '112', 15, 'Planetary Trade', ['Orbital Flight'], [('Weightless Flight', 'c')],
  dev='arrow from Planetary Trade, which builds on Orbital Flight (Orbital Flight stays required through it; it lies 6 columns to the left, an arrow may span 3); not required by Planetary Trade: it stands in column 138, left of or beside the free cells; required by Weightless Flight, which builds on Planetary Trade: Planetary Trade stands in column 138, left of or beside the free cells')
N('TECH_HZ_ARTIFICIAL_MAGNETOSPHERES', '114', 13, 'Synergetics', ['Hypermagnetics', 'Electromagnetic Field Shielding'], [('Planetary Terraforming', 'c')],
  dev='arrow from Synergetics, which builds on Hypermagnetics (Hypermagnetics stays required through it; it lies 2 columns to the left, an arrow may span 3); Lunar Terraforming gets no icon: it already needs it through Closed Economies')
N('TECH_HZ_DEEP_TIME_SEMIOTICS', '115', 19, 'Whole Brain Emulation', ['Binary Semiotics', 'Universal Translator'], [('Data Archival', 'c')],
  dev='arrow from Whole Brain Emulation, which builds on Binary Semiotics (Binary Semiotics stays required through it; it lies 2 columns to the left, an arrow may span 3)')
N('TECH_HZ_DIRECTED_ENERGY_DEFLECTION', '118', 11, 'Photonic Satellites', [], [('Planetary Defenses', 'c')])
N('TECH_HZ_ECOPOIESIS', '118', 15, 'Closed Ecosystems', ['Gaia Ecology'], [('Astroecology', 'c')],
  dev='Planetary Terraforming gets no icon: it already needs it through Astroecology')
N('TECH_HZ_HABITAT_BIOSECURITY', '118', 17, 'Closed Ecosystems', ['Cyberimmunology'], [('Colony Arcology', 'c')])
N('TECH_HZ_VALUE_ALIGNMENT', '118', 19, 'Human Transmutation', ['Technological Singularity', 'Machine Ethics'], [('Sentient Earth', 'c')],
  dev='arrow from Human Transmutation, which builds on Technological Singularity (Technological Singularity stays required through it; it lies 3 columns to the left, an arrow may span 3)')
N('TECH_HZ_ORBITAL_DEBRIS_REMEDIATION', '119', 3, 'Beamed Propulsion', ['Orbital Megastructures', 'Smart Dust'], [('Launch Arcology', 'c')],
  dev='arrow from Beamed Propulsion, which builds on Orbital Megastructures (Orbital Megastructures stays required through it; it lies 4 columns to the left, an arrow may span 3); Launch Loops is a round-7 technology (frozen): required instead by Launch Arcology, which Launch Loops feeds')
N('TECH_HZ_ASSISTED_MIGRATION', '119', 11, 'Thermal Negation', ['Gaia Ecology'], [('Astroecology', 'c')],
  dev='arrow from Thermal Negation, which builds on Gaia Ecology (Gaia Ecology stays required through it; it lies 3 columns to the left, an arrow may span 3); Planetary Terraforming gets no icon: it already needs it through Astroecology')
N('TECH_HZ_INTERSTELLAR_PRECURSORS', '120', 1, 'Asteroid Extraction', ['Kuiper Belt Exploration', 'Astrogation Constellation'], [('Adaptive Architecture', 'c')],
  dev='arrow from Asteroid Extraction, which builds on Kuiper Belt Exploration (Kuiper Belt Exploration stays required through it; it lies 8 columns to the left, an arrow may span 3); required by Adaptive Architecture, which builds on Planet Scouting: Planet Scouting stands in column 157, left of or beside the free cells')
N('TECH_HZ_GOSSAMER_STRUCTURES', '120', 11, 'Planetary Defenses', ['Photonic Satellites', 'Beamed Propulsion'], [('Star Lifting', 'c')],
  dev='arrow from Planetary Defenses, which builds on Photonic Satellites (Photonic Satellites stays required through it; it lies 3 columns to the left, an arrow may span 3); required by Star Lifting instead (sails, mirrors and statites are gossamer structures); not required by Atomic Scale Engineering: Launch Loops (round 7) needs it, and Statites (round 7) would then carry a redundant Beamed Propulsion icon; Statites is round 7 (frozen)')
N('TECH_HZ_PLANETARY_CLIMATE_ENGINEERING', '120', 13, 'Weather Control', [], [('Paraterraforming', 'c')],
  dev='Planetary Terraforming gets no icon: it already needs it through Paraterraforming')
N('TECH_HZ_MERCURY_DISASSEMBLY', '122', 9, 'Self-Replicating Machines', ['Asteroid Extraction'], [('Planet Cracking', 'c')])

# --------------------------------------------------------------------------------------------------------------
# STELLAR
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_WEIGHTED_REPRESENTATION', '124', 13, 'Galactic Lifestyle', ['Social Calculus', 'Planetary Trade'], [('Precision Social Engineering', 'c')],
  dev='not required by Colony Governance: it is optional for Kardashev Ascension; arrow from the era gateway Galactic Lifestyle; required by Precision Social Engineering instead (voting rules for a population of many worlds); Colony Governance is optional for Kardashev Ascension (a dependent there would not weave it in, a prerequisite there would make it mandatory)')
N('TECH_HZ_VOLATILE_IMPORT', '124', 19, 'Galactic Lifestyle', ['Comet Harvesting', 'Nuclear Pulse Propulsion'], [('Planetary Terraforming', 'c')],
  dev='arrow from the era gateway Galactic Lifestyle; Lunar Terraforming gets no icon: it already needs it through Closed Economies')
N('TECH_HZ_WORLDSHIP_SOCIETIES', '125', 1, 'Antimatter Production', ['Closed Ecosystems', 'Social Calculus'], [('Planet Engineering', 'c')],
  dev='arrow from Antimatter Production, which builds on Closed Ecosystems (Closed Ecosystems stays required through it; it lies 8 columns to the left, an arrow may span 3); required by Planet Engineering, which builds on Planet Scouting: Planet Scouting stands in column 157, left of or beside the free cells')
N('TECH_HZ_INTERPLANETARY_POWER_BEAMING', '125', 9, 'Galactic Lifestyle', ['Beamed Propulsion'], [('Star Lifting', 'c')],
  dev='Statites dropped as an AND: Star Lifting already shows the icon of Statites (round 7, frozen); a prerequisite of Star Lifting that needs Statites would make that icon redundant')
N('TECH_HZ_VERIFICATION_REGIMES', '125', 11, 'Antimatter Production', ['Planetary Defenses', 'Smart Dust'], [('Orbital Engineering', 'c')],
  dev='arrow from Antimatter Production, which builds on Planetary Defenses (Planetary Defenses stays required through it; it lies 6 columns to the left, an arrow may span 3); Perpetual Peace (round 8) takes it as an AND (declared on its side)')
N('TECH_HZ_EARTH_RESTORATION', '125', 15, 'Astroecology', ['Gaia Ecology', 'Planetary Megastructures'], [('Cosmic Perspective', 'c')],
  dev='arrow from Astroecology, which builds on Gaia Ecology (Gaia Ecology stays required through it; it lies 9 columns to the left, an arrow may span 3)')
N('TECH_HZ_REPLICATOR_SAFEGUARDS', '125', 17, 'Geosculpting', ['Self-Replicating Machines', 'Nanotroids'], [('Molecular Assembly', 'c')],
  dev='arrow from Geosculpting, which builds on Self-Replicating Machines (Self-Replicating Machines stays required through it; it lies 4 columns to the left, an arrow may span 3)')
N('TECH_HZ_LIVING_HERITAGE', '125', 19, 'Geosculpting', ['Galactic Lifestyle', 'Universal Translator'], [('Cultural Evolution', 'c')],
  dev='arrow from Geosculpting, which builds on Galactic Lifestyle (Galactic Lifestyle stays required through it; it lies 2 columns to the left, an arrow may span 3)')
N('TECH_HZ_INTERSTELLAR_LASER_LINKS', '126', 1, 'Statites', ['Photonic Satellites', 'Interplanetary Internet'], [('Planet Engineering', 'c')],
  dev='arrow from Statites, which builds on Photonic Satellites (Photonic Satellites stays required through it; it lies 9 columns to the left, an arrow may span 3); not required by Planet Scouting: it stands in column 157, left of or beside the free cells; required by Planet Engineering, which builds on Planet Scouting: Planet Scouting stands in column 157, left of or beside the free cells')
N('TECH_HZ_SWARM_ORCHESTRATION', '126', 5, 'Launch Arcology', ['Statites', 'Astrogation Constellation'], [('Astroengineering', 'c')],
  dev='arrow from Launch Arcology (the lift capacity that builds the swarm); Statites becomes an AND: no free cell lies within reach of it')
N('TECH_HZ_ASTROETHICS', '126', 11, 'Planetary Terraforming', ['Astroecology'], [('Cultural Evolution', 'c')],
  dev='arrow from Planetary Terraforming, which builds on Astroecology (Astroecology stays required through it; it lies 2 columns to the left, an arrow may span 3); not required by Planetary Terraforming: it stands in column 152, left of or beside the free cells')
N('TECH_HZ_GUIDED_SUCCESSION', '126', 17, 'Planetary Terraforming', ['Astroecology'], [('Adaptive Radiation', 'c')])
N('TECH_HZ_INTERPLANETARY_FEDERALISM', '127', 15, 'Closed Economies', ['Fusion Spacecraft'], [('Cosmic Perspective', 'c')],
  dev='arrow from Closed Economies (the self-sufficient economies of the worlds it federates); Fusion Spacecraft becomes an AND: no free cell lies within reach of it; Fusion Spacecraft and Cultural Evolution stand in adjacent columns: it can only be required by Cosmic Perspective, which Cultural Evolution feeds')
N('TECH_HZ_MILLENNIAL_INSTITUTIONS', '128', 5, 'Cultural Evolution', ['Utopia Destiny'], [('Data Archival', 'c')])
N('TECH_HZ_EMBRYO_COLONIZATION', '128', 7, 'Generation Ships', ['Cryonics'], [('Ecosynthesis', 'c')])
N('TECH_HZ_INTERSTELLAR_DECELERATION', '128', 9, 'Generation Ships', ['Magnetic Sails', 'Beamed Propulsion'], [('Planet Engineering', 'c')],
  dev='arrow from Generation Ships, Magnetic Sails becomes an AND: it lies 27 columns to the left (an arrow may span 3); not required by Planet Scouting: it stands in column 157, left of or beside the free cells; required by Planet Engineering, which builds on Planet Scouting: Planet Scouting stands in column 157, left of or beside the free cells')
N('TECH_HZ_STELLAR_COMMONS', '129', 9, 'Cosmic Perspective', ['Statites'], [('Astroengineering', 'c')],
  dev='Colony Governance dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory; arrow from Cosmic Perspective (the Sun as a shared inheritance); Statites becomes an AND: no free cell lies within reach of it; Colony Governance dropped: it is optional for Kardashev Ascension')
N('TECH_HZ_EXISTENTIAL_SECURITY', '129', 17, 'Cosmic Perspective', ['Planetary Defenses'], [('Kardashev Ascension', 'c')])
N('TECH_HZ_PERPETUAL_PEACE', '129', 19, 'Cosmic Perspective', ['Verification Regimes'], [('Stellar Engine', 'c')],
  dev='Colony Governance dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory')
N('TECH_HZ_ANCESTRAL_RECONSTRUCTION', '130', 17, 'Data Archival', ['Whole Brain Emulation'], [('Posthumanism', 'c')],
  dev='not required by Astroanthropology: it is optional for Kardashev Ascension; required by Posthumanism instead (the reconstructed past joins the post-human present)')
N('TECH_HZ_STELLAR_HUSBANDRY', '134', 7, 'Artificial Planets', ['Star Lifting'], [('Stellar Engine', 'c')],
  dev='arrow from Artificial Planets, which builds on Star Lifting (Star Lifting stays required through it; it lies 2 columns to the left, an arrow may span 3); not required by Kardashev Ascension: it stands in column 164, left of or beside the free cells')
