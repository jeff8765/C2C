# -*- coding: utf-8 -*-
"""weave_src_r11.py - the decisions of ROUND 11 ("Grandeur") in the tech weave (authoring source; the architect's).

Rounds 7 and 8 are installed and FROZEN: `python techweave.py build` carries their 316 rows from
r8_frozen\\TECH_PLAN_R8.tsv (only x_new may change) and adds the entries below; it writes ONE plan,
content\\r11\\TECH_PLAN_R11.tsv (column `round` = 7, 8 or 11).

COLUMNS  round-11 inserted grid columns: (OLD column after which it is inserted, note).  OLD numbering = the columns of
         the UNWOVEN core tree (inputs\\tech_graph.tsv; live = old for columns 1-25).  Rules (check):
           * only at an ERA END: right of an era's LAST old column (rule `column`, conf.R11_COLUMNS_AT_ERA_ENDS);
             the era ends are OLD 31 Ancient, 40 Classical, 49 Medieval, 60 Renaissance, 70 Industrial, 85 Atomic,
             98 Information, 109 Nanotech, 122 Transhuman (survey_r11.txt part B); a column there belongs to the era
             on its LEFT
           * never at or before live column 24 (rule `cutoff`; old 18, the Prehistoric end, is therefore closed)
           * at least 3 techs per column (MIN_PER_NEW_COLUMN)
         In a gap where rounds 7 / 8 already inserted columns, round 11's stand RIGHT of them: after old 31 round 8 has
         '31+', so round 11's first column there is '31+2' (the earlier columns keep their slot names and costs).
NEW      one entry per round-11 tech:
           N(type, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None, thread=None, name=None, note='')
           type  TECH_HZ_<NAME> - new, unique (not a core / round-7 / round-8 Type)
           slot  old-column style: '40' = existing column 40, '31+2' = the 2nd inserted column after old 31 (a
                 round-11 tech MAY sit in a free cell of an earlier round's column: '31+' is round 8's)
           row   iGridY (odd, 1..19), one tech per cell
           or_   display name (or TECH_ Type) of the ONE OR prerequisite (the arrow), strictly LEFT, at most
                 MAX_ARROW_R11 = 8 columns away; a core, round-7, round-8 or round-11 tech (column <= 24 is fine)
           and_  display names of the AND prerequisites (0-3 icons); core, round-7, round-8 or round-11 techs
           to    CORE techs that shall require it: (name, form[, replaced]) - form 'a' = it replaces the dependent's OR
                 prerequisite `replaced` (default: our OR), 'b' = it replaces the AND `replaced`, 'c' = it is added as
                 an AND.  NOT a round-7 / round-8 tech (their rows are frozen), NOT form a / b with a round-7 / round-8
                 tech as `replaced`, and NOT a tech at live column <= 24 (rule `cutoff`: no new prerequisite there).
                 Round-11 techs that require it are found automatically (form n).
           dev   the reason, when the entry differs from TECH_DRAFT_R11.tsv (only if that draft file exists)
           leaf  True = a religion founding tech (nothing may require it; not on the path to the capstone)
           era   the era (PREHISTORIC .. STELLAR) - required unless the draft gives it; must be the column's era
           thread, name, note   the thread code (BATCHES_R11.tsv), display name and one-line note - required when
                 there is no TECH_DRAFT_R11.tsv (then each entry is its own draft row)
         Every non-leaf tech needs a dependent (`to` or a round-11 tech that requires it) and must lie on the mandatory
         path to TECH_KARDASHEV_ASCENSION; its era gateway must be among its necessary prerequisites.
Example (not live):
    COLUMNS = [(31, 'ANCIENT: room at the end of the era')]
    N('TECH_HZ_EXAMPLE', '31+2', 5, 'Trade', ['Writing'], [('Philosophy', 'c')],
      era='ANCIENT', thread='RB', name='Example', note='one line')
"""

COLUMNS = [
    (31, 'ANCIENT: room at the end of the era'),
    (40, 'CLASSICAL: room at the end of the era'),
    (49, 'MEDIEVAL: room at the end of the era'),
    (49, 'MEDIEVAL: second round-11 column at the end of the era'),
    (49, 'MEDIEVAL: third round-11 column at the end of the era'),
    (60, 'RENAISSANCE: room at the end of the era'),
    (60, 'RENAISSANCE: second round-11 column at the end of the era'),
    (60, 'RENAISSANCE: third round-11 column at the end of the era'),
    (70, 'INDUSTRIAL: room at the end of the era'),
    (70, 'INDUSTRIAL: second round-11 column at the end of the era'),
    (70, 'INDUSTRIAL: third round-11 column at the end of the era'),
    (85, 'ATOMIC: room at the end of the era'),
    (85, 'ATOMIC: second round-11 column at the end of the era'),
    (85, 'ATOMIC: third round-11 column at the end of the era'),
    (85, 'ATOMIC: fourth round-11 column at the end of the era'),
    (122, 'TRANSHUMAN: room at the end of the era'),
    (122, 'TRANSHUMAN: second round-11 column at the end of the era'),
]

PRUNE_IMPLIED_ANDS = True

NEW = []


def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None, thread=None, name=None, note=''):
    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


# GENERATED by place_r11.py from TECH_DRAFT_R11.tsv + place_r11_ovr.py - edit those, then re-run


# --------------------------------------------------------------------------------------------------------------
# ANCIENT
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_FISH_SALTING', '31+1', 1, 'TECH_CLOUD_PATTERNS', ['TECH_SALT_PROCESSING', 'TECH_SEAFARING'], [('TECH_SHIP_BUILDING', 'c')],
  dev="arrow from Cloud Patterns (fish were split and dried by sun and wind on the shore, work that waited on the weather the fishers read); ERA moved from Classical to Ancient: salted and dried fish were made in Old Kingdom Egypt (tomb scenes of the 3rd millennium BC) and in the Phoenician salteries of Gadir before the Classical era; required by Ship Building: salt fish was the sailor's store that kept on a voyage (Famine Relief, the draft's dependent, is a frozen round-8 technology)", era='ANCIENT')
N('TECH_HZ_GOLDSMITHING', '31+1', 7, 'TECH_MONARCHY', ['TECH_METAL_CASTING', 'TECH_ORNAMENTATION'], [('TECH_CURRENCY', 'c'), ('TECH_MOSAIC_WORKING', 'c')],
  dev="arrow from Monarchy (gold was the kings' metal: the royal tombs of Ur (c. 2600 BC) and the palace workshops of Egypt kept the goldsmiths)")
N('TECH_HZ_CAMEL_SADDLES', '31+1', 19, 'TECH_MONARCHY', [], [('TECH_SPICE_TRADE', 'c')],
  dev="Merchant Inns is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved from Classical to Ancient: the incense road ran on domesticated camels from about 1000 BC, the first saddles being the South Arabian ones; arrow from Monarchy: the incense kingdoms of Arabia (Saba, Ma'in) organized the camel caravans; Caravan Trade is no AND icon: Spice Trade, which requires this, already shows it", era='ANCIENT')
N('TECH_HZ_NEW_YEAR_FESTIVALS', '31+2', 3, 'TECH_HZ_EPIC_POETRY', ['TECH_CEREMONY', 'TECH_POLYTHEISM'], [('TECH_CALENDAR', 'c')],
  dev="arrow from Epic Poetry (the Babylonian creation epic, Enuma Elish, was recited before the god on the fourth day of the Akitu new-year festival); required by Calendar: the new-year festival opened the year that the calendar counted (Monarchy, the draft's dependent, stands left of every free cell)")
N('TECH_HZ_DAUGHTER_COLONIES', '31+2', 9, 'TECH_HZ_FORTIFICATION', ['TECH_SEAFARING', 'TECH_TRADE'], [('TECH_CITY_PLANNING', 'c')],
  dev='arrow from Fortification (a colony began with a wall: the founder (oikist) laid out a fortified town, as walled towns had been built since Jericho); Geography is a round-7 technology (frozen): it cannot take a new prerequisite')
N('TECH_HZ_PASTORAL_NOMADISM', '31+2', 15, 'TECH_HZ_CENSUS', ['TECH_ANIMAL_RIDING', 'TECH_HZ_DAIRYING'], [('TECH_HORSE_BREEDING', 'c')],
  dev='arrow from Census (the herds were counted as wealth: Egypt dated its years by the royal count of the herds (Palermo Stone), and the steppe herders reckoned wealth the same way); not required by Mounted Archery (column 38): icon would be implied by another round-11 icon')

# --------------------------------------------------------------------------------------------------------------
# CLASSICAL
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_STAR_CATALOGUES', '36+', 1, 'TECH_HZ_GEOGRAPHY', ['TECH_STARGAZING', 'TECH_GEOMETRY'], [('TECH_ASTROLABE', 'c')],
  dev="arrow from Geography (Hipparchus, who catalogued about 850 stars (c. 129 BC), also wrote Against the Geography of Eratosthenes and fixed places on the earth by latitude as he fixed the stars); required by Astrolabe: the star pointers of the astrolabe's rete were set from catalogued star positions (Ptolemy's catalogue, after Hipparchus); Geocentrism already shows round 7's Geography, which this arrow would make an implied icon")
N('TECH_HZ_MIXED_CONSTITUTION', '37', 3, 'TECH_HZ_HISTORIOGRAPHY', ['TECH_DEMOCRACY', 'TECH_ARISTOCRACY'], [('TECH_CONSTITUTION', 'c')],
  dev='arrow from Historiography (Polybius set out the mixed constitution of Rome in book 6 of his Histories (c. 150 BC): the theory came from a historian); not required by Political Philosophy (column 63): it already shows 4 AND icons')
N('TECH_HZ_MIDWIFERY', '39', 17, 'TECH_HZ_NATURAL_HISTORY', ['TECH_FOLK_MEDICINE'], [('TECH_ANATOMY', 'c')],
  dev="arrow from Natural History (Soranus of Ephesus wrote his book for midwives (2nd century) on the study of generation that began with Aristotle's History of Animals); ERA moved from Ancient to Classical: the midwife as a trained practitioner with a written manual is Hippocratic and Roman (Soranus); no Ancient cell has a source of medicine; required by Anatomy: the dissections of Salerno and Padua studied the womb the midwives' manuals described (Ancient Medicine stands left of every free cell)", era='CLASSICAL')
N('TECH_HZ_MAUSOLEA', '40', 1, 'TECH_MOSAIC_WORKING', ['TECH_MASONRY', 'TECH_MONARCHY'], [('TECH_ARCHITECTURE', 'c')],
  dev="arrow from Mosaic Working (the mausoleum was a picture-house of the dead: pebble mosaics are older than Halicarnassus, and the mosaics of Galla Placidia's mausoleum (c. 425) are its most famous)")
N('TECH_HZ_MILITARY_TREATISES', '40', 11, 'TECH_MACHINERY', ['TECH_LITERATURE', 'TECH_MILITARY_TRAINING'], [('TECH_LEADERSHIP', 'c')],
  dev="arrow from Machinery (the siege engineers wrote the first technical manuals of war: Philo of Byzantium on artillery (c. 200 BC), Vitruvius' book 10 on war machines); not required by Siege Warfare (column 41): it stands left of or beside the cell")
N('TECH_HZ_CIVIC_FESTIVALS', '40', 17, 'TECH_WEATHER_LORE', ['TECH_CALENDAR'], [('TECH_TOURNAMENTS', 'c')],
  dev="Hellenism dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory; arrow from Weather Lore (the festivals kept the farmer's year: Hesiod's Works and Days (c. 700 BC) ties the seasons' work and feasts to the signs of the weather); required by Tournaments: the city's festival games lived on in the jousts and races of the medieval civic feasts, the palio of Siena among them; Drama and Musical Notation stand left of or beside the free cells")
N('TECH_HZ_LEXICOGRAPHY', '40+1', 1, 'TECH_POETRY', ['TECH_CALLIGRAPHY', 'TECH_HZ_SCRIBAL_SCHOOLS'], [('TECH_PRINTING_PRESS', 'c')],
  dev="arrow from Poetry (the first Greek word lists explained the rare words of Homer and the poets (Zenodotus, Aristophanes of Byzantium)); required by Printing Press: the Catholicon, a Latin dictionary of 1286, was printed at Mainz in 1460 among the first printed books (Translation Movement, the draft's dependent, is a frozen round-8 technology)")
N('TECH_HZ_COURT_CEREMONIAL', '40+1', 7, 'TECH_POETRY', ['TECH_MONARCHY', 'TECH_ARISTOCRACY'], [('TECH_HERALDRY', 'c')],
  dev='arrow from Poetry (ceremony was a performance of praise: court poets sang for kings from Pindar to the panegyrists of the emperors); not required by Chivalry (column 55): icon would be implied by another round-11 icon')
N('TECH_HZ_ARTIFICIAL_HARBORS', '40+1', 11, 'TECH_HZ_FAMINE_RELIEF', ['TECH_SHIP_BUILDING'], [('TECH_CARTOGRAPHY', 'c')],
  dev="Waterproof Concrete dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory; arrow from Famine Relief (Claudius built the harbour of Portus (42-64) to land the grain fleet of the annona, Rome's public grain supply); required by Cartography: the portolan charts were sailing directions from harbour to harbour (Famine Relief, the draft's dependent, is a frozen round-8 technology; Guilds, which builds on it, is full)")
N('TECH_HZ_AUTOMATA', '40+1', 13, 'TECH_WATERWHEELS', ['TECH_GEARS', 'TECH_PLUMBING'], [('TECH_CLOCKWORKS', 'c')],
  dev="arrow from Waterwheels (Philo of Byzantium, who first described a water wheel (c. 250 BC), drove automata with water, as Heron did after him); required by Clockworks: al-Jazari's castle clock (1206) and the Strasbourg cock (1354) are automata; Machinery stands beside the free cells")
N('TECH_HZ_COLLEGIA', '40+1', 15, 'TECH_HZ_FAMINE_RELIEF', ['TECH_SPECIALIZATION', 'TECH_CURRENCY'], [('TECH_INVENTION', 'c')],
  dev="arrow from Famine Relief (Rome's grain supply was carried and baked by its colleges: the shippers (navicularii) and bakers (pistores) of the annona); required by Invention, which builds on Guilds (Guilds stands left of or beside the cell, or is full); not required by Guilds (column 51): icon would be implied by another round-11 icon")
N('TECH_HZ_GYMNASIA', '40+2', 5, 'TECH_HZ_MEMORY_ARTS', ['TECH_ATHLETICS'], [('TECH_ACOUSTICS', 'c')],
  dev="arrow from Memory Arts (the gymnasium was the school of the young: rhetoric, with its art of memory, was taught there beside athletics); required by Acoustics, which builds on Education (Education stands left of or beside the cell, or is full); not required by Education (column 55): icon would be implied by another round-11 icon; required by Education: the Hellenistic gymnasium was the city's school, and Plato's Academy and Aristotle's Lyceum were gymnasia (Academies is a frozen round-7 technology)")
N('TECH_HZ_MARKET_WARDENS', '40+2', 13, 'TECH_HZ_COLLEGIA', ['TECH_CURRENCY', 'TECH_CODE_OF_LAWS'], [('TECH_CHARTERS', 'c')],
  dev='arrow from Collegia (the market officials, the aediles, licensed and policed the trade colleges of the Roman market); not required by Guilds (column 51): icon would be implied by another round-11 icon; Charters: the medieval market charter granted a town its market together with the officers who kept it, the heirs of the agoranomoi and aediles')
N('TECH_HZ_CATACOMB_BURIAL', '40+2', 15, 'TECH_HZ_COLLEGIA', ['TECH_MONOTHEISM', 'TECH_CONSTRUCTION'], [('TECH_PAPACY', 'c')],
  dev="arrow from Collegia (Rome's Christians held their cemeteries as a burial college (collegium funeraticium), the legal form of the catacombs' owners); required by Papacy: the Crypt of the Popes in the catacomb of Callixtus held the 3rd-century bishops of Rome, and the cult of the martyrs' graves made papal Rome (Christianity is optional, Pilgrimage frozen)")
N('TECH_HZ_ALMSGIVING', '40+2', 17, 'TECH_HZ_COLLEGIA', ['TECH_SCRIPTURES', 'TECH_CURRENCY'], [('TECH_PLAGUE_MEDICINE', 'c')],
  dev="arrow from Collegia (Tertullian (Apology 39, c. 197) compares the Christians' monthly gift to a common chest, spent on the poor and their burial, with the chests of the colleges); required by Plague Medicine instead of the frozen round-7 Infirmaries, which it builds on; Infirmaries is a round-7 technology (frozen): it cannot take a new prerequisite; Monasticism is a round-7 technology (frozen): it cannot take a new prerequisite")

# --------------------------------------------------------------------------------------------------------------
# MEDIEVAL
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_THING_ASSEMBLIES', '42', 19, 'TECH_MEDIEVAL_LIFESTYLE', ['TECH_CODE_OF_LAWS'], [('TECH_PARLIAMENTS', 'c')],
  dev='arrow from Medieval Lifestyle, Code of Laws becomes an AND; Common Law is a round-7 technology (frozen): it cannot take a new prerequisite')
N('TECH_HZ_FIRE_LANCES', '45', 1, 'TECH_ALCHEMY', ['TECH_SIEGE_WARFARE'], [('TECH_GUNPOWDER', 'c')])
N('TECH_HZ_FOUNDLING_HOSPITALS', '48', 11, 'TECH_PERSPECTIVE', ['TECH_HZ_INFIRMARIES', 'TECH_GUILDS'], [('TECH_HUMANISM', 'c')],
  dev='arrow from Perspective (Brunelleschi, who showed linear perspective (c. 1415), designed the Ospedale degli Innocenti (1419) for the silk guild); required by Humanism: the Innocenti was the first building of the humanist Renaissance in Florence (Public Museums and Pedagogy are frozen technologies whose core successors lie beyond reach)')
N('TECH_HZ_PORCELAIN_MAKING', '48', 13, 'TECH_CRUCIBLE_STEEL', ['TECH_HZ_GLAZING', 'TECH_POTTERY'], [('TECH_CHEMISTRY', 'c')],
  dev='arrow from Crucible Steel (true porcelain needs a kiln near 1,300 degrees, the high-temperature furnace craft that also made crucible steel); Alternating Current is a round-7 technology (frozen): it cannot take a new prerequisite')
N('TECH_HZ_CARNIVAL_SEASON', '49+1', 1, 'TECH_TOURNAMENTS', ['TECH_HZ_MYSTERY_PLAYS', 'TECH_GUILDS'], [('TECH_TEAM_SPORTS', 'c')],
  dev="arrow from Tournaments (the carnival had its jousts: Florence's carnival tournaments and Nuremberg's Schembartlauf); required by Team Sports: Florence's calcio was the carnival game, played in the carnival season (the match of the siege, 17 February 1530); Opera is a frozen round-7 technology")
N('TECH_HZ_ARSENAL_PRODUCTION', '49+1', 5, 'TECH_COMPASS', ['TECH_GUILDS', 'TECH_SHIP_BUILDING'], [('TECH_NAVAL_CANNON', 'c'), ('TECH_REPLACEABLE_PARTS', 'c')],
  dev='arrow from Compass (the Arsenal of Venice built the galleys of the compass-sailing Venetian fleets)')
N('TECH_HZ_PIOUS_ENDOWMENTS', '49+1', 15, 'TECH_HZ_CHANCERY', ['TECH_HZ_COMMON_LAW'], [('TECH_JURISPRUDENCE', 'c')],
  dev='Islam dropped as a prerequisite: it is optional for Kardashev Ascension and would become mandatory; arrow from Chancery (an endowment was a sealed deed of gift, written by the clerks of a chancery); required by Jurisprudence: the law of trusts and foundations (the Statute of Charitable Uses, 1601) grew from the law of waqf, chantry and college endowments; Education stands beside the free cells')
N('TECH_HZ_NAKED_EYE_OBSERVATORIES', '49+1', 17, 'TECH_HZ_TRANSLATION_MOVEMENT', ['TECH_GEOCENTRISM', 'TECH_ARCHITECTURE'], [('TECH_ASTRONOMY', 'c')],
  dev="arrow from Translation Movement (al-Mamun's observatories at Baghdad and Damascus (828-833) tested the translated Almagest)")
N('TECH_HZ_CORONATION_RITES', '49+1', 19, 'TECH_HZ_CHANCERY', ['TECH_THEOLOGY', 'TECH_MONARCHY'], [('TECH_DIVINE_RIGHT', 'c')],
  dev="arrow from Chancery (the coronation orders (ordines) were written and kept by the royal clerks, from Pepin's anointing (751) on)")
N('TECH_HZ_HERRING_FISHERY', '49+2', 1, 'TECH_HZ_CARNIVAL_SEASON', ['TECH_RUDDER', 'TECH_SALT_PROCESSING', 'TECH_HZ_FISH_SALTING'], [('TECH_NAVAL_TACTICS', 'c')],
  dev="arrow from Carnival Season (the herring was the fish of Lent, the fast that the carnival ended: Bruegel's Lent holds out herrings to Carnival (1559)); not required by Mercantilism (column 66): it already shows 4 AND icons; Naval Tactics: the herring fleets were the nursery of seamen of the Dutch navy that fought the Anglo-Dutch wars (Mercantilism, the draft's dependent, already shows four AND icons)")
N('TECH_HZ_FREE_COMPANIES', '49+2', 3, 'TECH_HZ_CASTLE_BUILDING', ['TECH_FEUDALISM', 'TECH_USURY'], [('TECH_LEADERSHIP', 'c')],
  dev='arrow from Castle Building (the routiers lived by seizing castles and holding the country round them to ransom); not required by Military Tradition (column 73): icon would be implied by another round-11 icon')
N('TECH_HZ_FRONTIER_SETTLEMENT', '49+2', 5, 'TECH_HZ_CASTLE_BUILDING', ['TECH_FEUDALISM', 'TECH_VASSALAGE'], [('TECH_CORPORATION', 'c')],
  dev="arrow from Castle Building (the frontier was held by castles: Castile took its name from them, and the Teutonic Order's castles carried the settlement east); required by Corporation: the chartered companies planted settlers as the locators had - the Virginia Company (1606); Charters stands left of every free cell")
N('TECH_HZ_ORDERS_OF_KNIGHTHOOD', '49+2', 7, 'TECH_HZ_CASTLE_BUILDING', ['TECH_CHIVALRY', 'TECH_HERALDRY'], [('TECH_NATIONALISM', 'c')],
  dev="arrow from Castle Building (the crusading orders held the great castles - the Hospitallers' Krak des Chevaliers - before the kings founded their own orders of knighthood (Garter, 1348)); not required by Military Tradition (column 73): icon would be implied by another round-11 icon")
N('TECH_HZ_MERCHANT_COURIERS', '49+2', 13, 'TECH_HZ_CRYPTANALYSIS', ['TECH_MAIL', 'TECH_GUILDS'], [('TECH_STOCK_BROKERING', 'c')],
  dev='arrow from Cryptanalysis (merchant and state letters travelled in cipher, read and broken since al-Kindi (9th century); the courier companies carried them); required by Stock Brokering: the exchanges of Antwerp and Amsterdam priced goods on the news the couriers brought (Bills of Exchange is a frozen round-7 technology; Banking stands beside the free cells)')
N('TECH_HZ_CAMERA_OBSCURA', '49+2', 15, 'TECH_HZ_NAKED_EYE_OBSERVATORIES', ['TECH_PERSPECTIVE', 'TECH_OPTICS'], [('TECH_PHOTOGRAPHY', 'c')],
  dev='arrow from Naked-Eye Observatories (the astronomers watched eclipses of the Sun in the pinhole camera: Levi ben Gershon in the 1330s, Gemma Frisius in 1544); ERA moved from Renaissance to Medieval: Ibn al-Haytham described the camera obscura about 1020, and astronomers used it from the 14th century', era='MEDIEVAL')
N('TECH_HZ_INGENIOUS_DEVICES', '49+2', 17, 'TECH_HZ_NAKED_EYE_OBSERVATORIES', ['TECH_MACHINERY', 'TECH_WATERWHEELS'], [('TECH_PATENT_RIGHTS', 'c')],
  dev='arrow from Naked-Eye Observatories (the Banu Musa worked in al-Mamun\'s Baghdad, whose astronomers built the observatory of 828; their Book of Ingenious Devices followed (850)); required by Patent Rights: the Venetian patent statute of 1474 protected "new and ingenious devices"; Clockworks stands left of every free cell')
N('TECH_HZ_ENAMELLING', '49+2', 19, 'TECH_HZ_CORONATION_RITES', ['TECH_GLASS_BLOWING', 'TECH_SMITHING'], [('TECH_FREE_ARTISTRY', 'c')],
  dev="arrow from Coronation Rites (the crowns of coronation were the enamellers' masterpieces: the Holy Crown of Hungary bears Byzantine enamel plaques); required by Free Artistry: the painted enamels of Limoges (Leonard Limosin, 1530s) were court art of the French Renaissance; Heraldry and Stained Glass stand left of every free cell")
N('TECH_HZ_TRADE_FAIRS', '49+3', 1, 'TECH_HZ_HERRING_FISHERY', ['TECH_FEUDALISM', 'TECH_CURRENCY'], [('TECH_STOCK_BROKERING', 'c')],
  dev='arrow from Herring Fishery (the Scania Market, the herring fair of the Hanse at Skanor (12th-15th centuries), was the greatest fair of the north); required by Stock Brokering: the Antwerp exchange (1531) was a fair made permanent; Charters and Banking stand left of or beside the free cells')
N('TECH_HZ_PIKE_SQUARES', '49+3', 3, 'TECH_HZ_FREE_COMPANIES', ['TECH_GUILDS', 'TECH_YEOMANRY'], [('TECH_MATCHLOCK', 'c')],
  dev="arrow from Free Companies (the pike square became the mercenaries' trade: the Swiss companies and the Landsknechte (1487) sold it across Europe); not required by Cavalry Tactics (column 67): icon would be implied by another round-11 icon")
N('TECH_HZ_SALT_COD_TRADE', '49+3', 5, 'TECH_HZ_HERRING_FISHERY', [], [('TECH_FOOD_PRESERVATION', 'c')],
  dev='ERA moved from Renaissance to Medieval: the stockfish trade of Bergen was a Hanseatic staple from the 13th century, and Basque and Bristol fishermen took cod off Newfoundland by about 1500; arrow from Herring Fishery: the Hanse sold the Bergen stockfish beside the Scania herring; Full-Rigged Ships (Renaissance) cannot stand before a Medieval cell; required by Food Preservation: salt cod was the preserved food of the Atlantic world before the can (Colonialism is full; Naval Tactics already takes the Herring Fishery, which this requires)', era='MEDIEVAL')
N('TECH_HZ_PLANNED_TOWNS', '49+3', 7, 'TECH_HZ_FRONTIER_SETTLEMENT', ['TECH_CHARTERS', 'TECH_SURVEYING'], [('TECH_PATENT_RIGHTS', 'c')],
  dev="arrow from Frontier Settlement (the settlement of the frontier founded planned towns: the gridded towns of the German east under Lubeck and Magdeburg law and the bastides of the south); required by Patent Rights, which builds on Corporation (Corporation stands left of or beside the cell, or is full); not required by Corporation (column 66): icon would be implied by another round-11 icon; required by Corporation: the companies laid out their colonial towns on the planned grid - the VOC's Batavia (1619); Colonialism already shows four AND icons")
N('TECH_HZ_BARBERING', '49+3', 11, 'TECH_ANATOMY', ['TECH_GUILDS'], [('TECH_BATTLEFIELD_MEDICINE', 'c')],
  dev='arrow from Anatomy (the barber-surgeons were taught anatomy: their London company (1540) was given four bodies a year to dissect)')
N('TECH_HZ_PUBLIC_POST', '49+3', 13, 'TECH_HZ_MERCHANT_COURIERS', ['TECH_MAIL', 'TECH_CARTOGRAPHY'], [('TECH_JOURNALISM', 'c')],
  dev='arrow from Merchant Couriers (the Taxis post (from 1490) was a courier company turned into a public service); Scientific Societies is a round-7 technology (frozen): it cannot take a new prerequisite; ERA moved from Renaissance to Medieval: the imperial post of the Taxis family began in 1490 and was opened to private letters early in the 16th century', era='MEDIEVAL')
N('TECH_HZ_DIVING_BELL', '49+3', 17, 'TECH_HZ_INGENIOUS_DEVICES', ['TECH_SHIP_BUILDING', 'TECH_ENGINEERING'], [('TECH_CIVIL_ENGINEERING', 'c')],
  dev="arrow from Ingenious Devices (the engineers' books of devices drew the first diving gear - Konrad Kyeser's Bellifortis, 1405); ERA moved from Renaissance to Medieval: divers and diving hoods appear in the engineers' manuscripts of the 15th century (Kyeser, Taccola); Guglielmo de Lorena dived in a bell at Lake Nemi in 1535", era='MEDIEVAL')
N('TECH_HZ_GEM_CUTTING', '49+3', 19, 'TECH_HZ_ENAMELLING', ['TECH_OPTICS', 'TECH_GUILDS'], [('TECH_CHEMISTRY', 'c')],
  dev="arrow from Enamelling (gem cutting grew in the goldsmiths' and enamellers' workshops that set the stones); ERA moved from Renaissance to Medieval: the facet cutting of diamonds spread in the 15th century (Bruges, Paris, Venice); required by Chemistry: Lavoisier burned a diamond (1772) and Tennant showed it to be pure carbon (1797); Marine Chronometer, the draft's dependent, is a frozen round-7 technology that no core technology requires", era='MEDIEVAL')
N('TECH_HZ_PRICE_THEORY', '49+4', 1, 'TECH_HZ_TRADE_FAIRS', ['TECH_BANKING', 'TECH_HZ_SCHOLASTICISM'], [('TECH_ECONOMICS', 'c')],
  dev="arrow from Trade Fairs (the scholastics' just price was the price of the open market and the fair); ERA moved from Renaissance to Medieval: Nicole Oresme's treatise on money (c. 1360) and the scholastic debate on the just price are medieval; Mercantilism already shows four AND icons", era='MEDIEVAL')
N('TECH_HZ_PUTTING_OUT_SYSTEM', '49+4', 3, 'TECH_HZ_TRADE_FAIRS', ['TECH_HZ_SPINNING_WHEEL', 'TECH_BANKING'], [('TECH_LABOR_UNIONS', 'c')],
  dev="arrow from Trade Fairs (the cloth of the Flemish and Florentine putting-out merchants was sold at the Champagne fairs); ERA moved from Renaissance to Medieval: the wool merchants of Florence and Flanders put out spinning and weaving to home workers in the 13th-14th centuries (the Ciompi revolt, 1378); required by Labor Unions: the weavers of the putting-out trades formed the first combinations (Industrial Lifestyle, the draft's dependent, is an era gateway; Jacquard Loom frozen)", era='MEDIEVAL')
N('TECH_HZ_DIASPORAS', '49+4', 5, 'TECH_HZ_TRADE_FAIRS', ['TECH_BANKING'], [('TECH_LIBERALISM', 'c')],
  dev='arrow from Trade Fairs (the Jewish, Lombard and Cahorsin merchants of the fairs were trading diasporas); required by Liberalism instead of the frozen round-8 Toleration, which it builds on; not required by Stock Brokering (column 67): it already takes two round-11 prerequisites; Toleration is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved from Renaissance to Medieval: the trading diasporas - the Radhanites, the Geniza merchants of Cairo, the Armenians - and the Sephardic dispersal of 1492 are medieval', era='MEDIEVAL')
N('TECH_HZ_DENTISTRY', '49+4', 11, 'TECH_HZ_BARBERING', ['TECH_ANATOMY', 'TECH_HZ_SURGERY'], [('TECH_MEDICINE', 'c')],
  dev="arrow from Barbering (teeth were drawn by the barbers and barber-surgeons); ERA moved from Renaissance to Medieval: Guy de Chauliac's Chirurgia magna (1363) describes dental instruments; Fauchard (1728) later made a profession of it; required by Medicine: two dentists, Horace Wells (nitrous oxide, 1844) and William Morton (ether, 1846), brought anaesthesia into surgery (Anesthesia is a frozen round-7 technology)", era='MEDIEVAL')
N('TECH_HZ_OBSTETRICS', '49+4', 13, 'TECH_HZ_BARBERING', ['TECH_ANATOMY', 'TECH_HZ_MIDWIFERY'], [('TECH_ANTIBIOTICS', 'c')],
  dev="arrow from Barbering (the barber-surgeon Ambroise Pare revived the turning of the child in the womb (podalic version, 1549)); ERA moved from Renaissance to Medieval: Eucharius Roesslin's Rosegarden for midwives (1513) was the first printed obstetric book; Midwifery is an AND icon; required by Antibiotics: childbed fever, Semmelweis's disease, was the first great cure of the sulphonamides (Colebrook, 1936); Germ Theory and Anesthesia are frozen round-7 technologies", era='MEDIEVAL')

# --------------------------------------------------------------------------------------------------------------
# RENAISSANCE
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_PARISH_REGISTERS', '53+', 1, 'TECH_JURISPRUDENCE', ['TECH_PRINTING_PRESS'], [('TECH_STATISTICS', 'c')],
  dev="arrow from Jurisprudence (canon law ordered the registers: the Council of Trent's decree of 1563 made them binding in every parish); Reformation is no prerequisite: it stands in the same column as the only free cell; the registers came of Cromwell's injunction (1538) and the Council of Trent (1563), whose canon law is the arrow; Probability, the draft's other dependent, is a frozen round-7 technology")
N('TECH_HZ_MILITARY_DRILL', '55+', 3, 'TECH_CAVALRY_TACTICS', ['TECH_LEADERSHIP', 'TECH_PRINTING_PRESS'], [('TECH_MILITARY_TRADITION', 'c'), ('TECH_GRAND_WAR', 'c')],
  dev="arrow from Cavalry Tactics (drill was taught to horse and foot alike: the reiters' caracole was drilled before Maurice of Nassau drilled his infantry (1590s))")
N('TECH_HZ_AIR_PRESSURE', '55+', 19, 'TECH_SCIENTIFIC_METHOD', [], [('TECH_HOT_AIR_BALLOON', 'c')],
  dev="required by Hot Air Balloon: a balloon rises because air has weight - Lana de Terzi's vacuum airship (1670) and the Montgolfiers (1783) built on Torricelli and Guericke; the draft's dependents are frozen technologies")
N('TECH_HZ_MAGIC_LANTERN', '56', 1, 'TECH_HZ_PROBABILITY', ['TECH_OPTICS', 'TECH_PERSPECTIVE'], [('TECH_MOTION_PICTURES', 'c')],
  dev='arrow from Probability (Christiaan Huygens wrote the first printed book on probability (1657) and designed the magic lantern (1659))')
N('TECH_HZ_POLITICAL_ARITHMETIC', '56', 7, 'TECH_HZ_PROBABILITY', [], [('TECH_MARXISM', 'c')],
  dev="required by Marxism: Marx called William Petty, the founder of political arithmetic, the founder of political economy; Economics and Statistics are fed by Industrial Lifestyle, whose ancestry this would give an implied Probability icon (Statistics shows round 7's Probability)")
N('TECH_HZ_STANDARD_LANGUAGES', '56', 17, 'TECH_HZ_SCIENTIFIC_SOCIETIES', ['TECH_PRINTING_PRESS', 'TECH_HUMANISM'], [('TECH_NATIONALISM', 'c')],
  dev='arrow from Scientific Societies (the Academie francaise (1635), a learned society, was founded to fix the French language and give it a dictionary); Encyclopedism is a round-7 technology (frozen): it cannot take a new prerequisite')
N('TECH_HZ_ARTIFICIAL_COLD', '57', 19, 'TECH_CHEMISTRY', ['TECH_SCIENTIFIC_METHOD'], [('TECH_THERMODYNAMICS', 'c')],
  dev='arrow from Chemistry (the chemist William Cullen made the first artificial cold by evaporating ether (1755)); not required by Refrigeration (column 85): icon would be implied by another round-11 icon')
N('TECH_HZ_VETERINARY_SCHOOLS', '60', 3, 'TECH_HZ_SELECTIVE_BREEDING', ['TECH_ENLIGHTENMENT', 'TECH_ANATOMY'], [('TECH_MEDICINE', 'c')],
  dev="arrow from Selective Breeding (the livestock improvers of the 1760s (Bakewell) and the first veterinary school (Lyon, 1761) served the same farms); required by Medicine: Jenner's cowpox vaccine (1796) and Pasteur's anthrax vaccine (1881) came out of veterinary medicine (Germ Theory, the draft's dependent, is a frozen round-7 technology)")
N('TECH_HZ_PAMPHLETEERING', '60+1', 3, 'TECH_REPRESENTATIVE_DEMOCRACY', ['TECH_PRINTING_PRESS', 'TECH_PARLIAMENTS'], [('TECH_JOURNALISM', 'c')],
  dev="arrow from Representative Democracy (the pamphlet war of representative politics: Paine's Common Sense (1776) and Sieyes' What is the Third Estate? (1789)); not required by Liberalism (column 70): it stands left of or beside the cell")
N('TECH_HZ_POLITICAL_PARTIES', '60+1', 5, 'TECH_REPRESENTATIVE_DEMOCRACY', [], [('TECH_COMMUNISM', 'c'), ('TECH_FASCISM', 'c')])
N('TECH_HZ_GUNNERY', '60+1', 13, 'TECH_GRAND_WAR', ['TECH_CALCULUS', 'TECH_NAVAL_CANNON'], [('TECH_ARTILLERY', 'c')],
  dev="arrow from Grand War (Benjamin Robins' New Principles of Gunnery (1742) came out of the great wars of the century)")
N('TECH_HZ_COURT_SOCIETY', '60+2', 1, 'TECH_HZ_ZOOLOGICAL_GARDENS', ['TECH_DIVINE_RIGHT', 'TECH_FREE_ARTISTRY'], [('TECH_LAWN_SPORTS', 'c')],
  dev="arrow from Zoological Gardens (the menagerie of Versailles (1664) was one of the court's first spectacles); required by Lawn Sports: lawn tennis (1874) was made from real tennis, the jeu de paume of the courts; Mercantilism already shows four AND icons and Public Museums is frozen")
N('TECH_HZ_MASS_PETITIONS', '60+2', 3, 'TECH_HZ_PAMPHLETEERING', ['TECH_SOCIAL_CONTRACT', 'TECH_PRINTING_PRESS'], [('TECH_EMANCIPATION', 'c')],
  dev="arrow from Pamphleteering (the abolitionists' pamphlets (Clarkson, 1786) raised the first mass petitions to Parliament (1788-1792)); not required by Women's Suffrage (column 85): icon would be implied by another round-11 icon; ERA moved from Industrial to Renaissance: the first mass petitions were the abolition petitions of 1788-1792", era='RENAISSANCE')
N('TECH_HZ_SIGN_LANGUAGES', '60+2', 5, 'TECH_HZ_PSYCHIATRY', ['TECH_ENLIGHTENMENT'], [('TECH_COMPULSORY_EDUCATION', 'c')],
  dev="arrow from Psychiatry (the Paris institute for the deaf and Pinel's reformed asylum were twin Enlightenment institutions; Itard worked in both); required by Compulsory Education instead of the frozen round-7 Pedagogy, which it builds on; Pedagogy is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_POOR_RELIEF', '60+2', 7, 'TECH_HZ_PSYCHIATRY', ['TECH_HUMANISM', 'TECH_HZ_REFORMATION'], [('TECH_LABOR_UNIONS', 'c')],
  dev='arrow from Psychiatry (the Hopital general of Paris (1656) confined the poor and the mad together; the reform of relief and of the asylum went together); not required by Economics (column 71): it stands left of or beside the cell')
N('TECH_HZ_ENCLOSED_DOCKS', '60+2', 11, 'TECH_HZ_MODERN_POLICING', ['TECH_HZ_CANAL_LOCKS', 'TECH_MERCANTILISM'], [('TECH_RAILROAD', 'c')],
  dev="arrow from Modern Policing (the Thames River Police (1798) guarded the cargoes that the walled West India Docks (1802) were built to protect); required by Railroad: the Liverpool and Manchester Railway (1830) ran down to the docks through the Wapping tunnel; Modern Policing, the draft's dependent, is frozen")
N('TECH_HZ_CANNON_FOUNDING', '60+2', 13, 'TECH_HZ_GUNNERY', ['TECH_GUNPOWDER', 'TECH_HZ_BLAST_FURNACE'], [('TECH_FOOD_PRESERVATION', 'c')],
  dev="arrow from Gunnery (the gunners' science asked for true bores: the boring machines of Maritz (1713) and Wilkinson (1774) followed Robins' gunnery (1742)); required by Food Preservation, which builds on Steam Power (Steam Power stands left of or beside the cell, or is full); not required by Machine Tools (column 81): icon would be implied by another round-11 icon; not required by Steam Power (column 79): icon would be implied by another round-11 icon; required by Machine Tools and Steam Power: John Wilkinson's cannon-boring mill (1774), the first precision machine tool, bored the cylinders of Watt's engines; Naval Cannon stands left of every cell that Gunpowder, its prerequisite, allows")
N('TECH_HZ_CELESTIAL_MECHANICS', '60+2', 15, 'TECH_HZ_GEODESY', ['TECH_CALCULUS', 'TECH_HELIOCENTRISM'], [('TECH_THEORY_OF_RELATIVITY', 'c')],
  dev="arrow from Geodesy (the Lapland and Peru expeditions (1735-44) measured the flattened Earth that Newton's mechanics predicted; Clairaut and Laplace completed celestial mechanics); required by Theory of Relativity: Newton's and Laplace's celestial mechanics left one anomaly, the perihelion of Mercury, which general relativity explained (1915); Sextant stands left of every free cell and Geodesy is frozen")
N('TECH_HZ_PLEASURE_GARDENS', '60+2', 17, 'TECH_HZ_PUBLIC_MUSEUMS', ['TECH_HZ_LANDSCAPE_GARDENS', 'TECH_HZ_COFFEEHOUSES'], [('TECH_IMPRESSIONISM', 'c')],
  dev="arrow from Public Museums (Vauxhall's supper-box paintings and its statue of Handel (1738) made the pleasure garden a public gallery, after the first public museum (Ashmolean, 1683)); required by Impressionism: the Impressionists painted the pleasure resorts - Monet and Renoir at La Grenouillere (1869), Renoir's Bal du moulin de la Galette (1876); Public Parks and Theme Parks are frozen")
N('TECH_HZ_DECIPHERMENT', '60+2', 19, 'TECH_HZ_PUBLIC_MUSEUMS', ['TECH_ARCHEOLOGY', 'TECH_HZ_LITHOGRAPHY'], [('TECH_IMPERIALISM', 'c')],
  dev='arrow from Public Museums (the Rosetta Stone, found in 1799, went to the British Museum (1802), whose casts and copies Champollion and Young worked from); ERA moved from Industrial to Renaissance: the Rosetta Stone was found in 1799 and Champollion read it in 1822; required by Imperialism: decipherment went with the empires - the Stone was surrendered to Britain in 1801 and Rawlinson, who read cuneiform (1846), was a political agent of British India (Comparative Religion is frozen)', era='RENAISSANCE')
N('TECH_HZ_RIDING_ACADEMIES', '60+3', 1, 'TECH_HZ_COURT_SOCIETY', ['TECH_CHIVALRY', 'TECH_RENAISSANCE_LIFESTYLE'], [('TECH_MILITARY_SCIENCE', 'c')],
  dev="arrow from Court Society (the court kept the great riding school: the Grande Ecurie of Versailles, where Pluvinel's art of the manege was taught); required by Military Science: the cavalry and riding schools (Saumur, 1771) became the first military academies; Cavalry Tactics stands left of every free cell and Grand Tour is frozen")
N('TECH_HZ_ROYAL_MANUFACTORIES', '60+3', 3, 'TECH_HZ_COURT_SOCIETY', ['TECH_DIVINE_RIGHT', 'TECH_GUILDS'], [('TECH_MARXISM', 'c')],
  dev='arrow from Court Society (Colbert\'s royal manufactories - the Gobelins (1662) - furnished the court of Versailles); required by Marxism: chapter 14 of Capital, "Division of Labour and Manufacture", is the analysis of the manufactory; Mercantilism already shows four AND icons and Assembly Line\'s ancestry would make an icon implied')
N('TECH_HZ_PROGRAMMABLE_AUTOMATA', '60+3', 5, 'TECH_HZ_COURT_SOCIETY', ['TECH_CLOCKWORKS', 'TECH_HZ_PENDULUM_CLOCK'], [('TECH_TELEGRAPH', 'c')],
  dev="arrow from Court Society (automata were the toys of the courts: Vaucanson's and the Jaquet-Droz figures toured the courts of Europe (1730s-1770s)); not required by Assembly Line (column 82): icon would be implied by another round-11 icon; Jacquard Loom is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_PLATE_GLASS', '60+3', 7, 'TECH_HZ_COURT_SOCIETY', [], [('TECH_PHOTOGRAPHY', 'c')],
  dev="arrow from Court Society: the Hall of Mirrors of Versailles (1684) called for the plate glass that Saint-Gobain cast from 1688; Lead Glass, the draft's prerequisite, is optional for Kardashev Ascension and would become mandatory")
N('TECH_HZ_MUTUAL_AID', '60+3', 11, 'TECH_HZ_POOR_RELIEF', ['TECH_HZ_PROBABILITY'], [('TECH_WOMENS_SUFFRAGE', 'c')],
  dev="required by Women's Suffrage, which builds on Labor Unions (Labor Unions stands left of or beside the cell, or is full); not required by Labor Unions (column 84): it already takes two round-11 prerequisites; ERA moved from Industrial to Renaissance: the friendly societies were given legal standing by Rose's Act (1793); arrow from Poor Relief: the Act encouraged self-help to lighten the poor rates; Industrial Lifestyle cannot stand before a Renaissance cell", era='RENAISSANCE')
N('TECH_HZ_WAR_ROCKETS', '60+3', 13, 'TECH_HZ_CANNON_FOUNDING', ['TECH_EXPLOSIVES'], [('TECH_ROCKETRY', 'c')],
  dev="arrow from Cannon Founding (Congreve's rockets were made at the Royal Laboratory of the Woolwich Arsenal (1804), beside the gun foundry); Sea Rescue is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved from Industrial to Renaissance: the iron rockets of Mysore (1780s) and Congreve's copies (1804) belong to the end of the 18th century", era='RENAISSANCE')
N('TECH_HZ_GARDEN_CEMETERIES', '60+3', 15, 'TECH_HZ_PLEASURE_GARDENS', ['TECH_HZ_LANDSCAPE_GARDENS'], [('TECH_CUBISM', 'c')],
  dev="arrow from Pleasure Gardens (the garden cemetery borrowed the landscaped walks of the pleasure garden: Pere-Lachaise (1804)); required by Cubism, which builds on Realism through Impressionism; not required by Realism (column 84): icon would be implied by another round-11 icon; ERA moved from Industrial to Renaissance: Pere-Lachaise opened in 1804; Romanticism (Industrial) cannot stand before a Renaissance cell; required by Realism: Courbet's A Burial at Ornans (1849-50), the manifesto of Realism, shows the first burial in the new cemetery laid out outside the village; Modern Sanitation is full and Public Parks frozen", era='RENAISSANCE')
N('TECH_HZ_STREET_LIGHTING', '60+3', 17, 'TECH_HZ_PLEASURE_GARDENS', ['TECH_OIL_LAMPS', 'TECH_HZ_WINDOW_GLASS'], [('TECH_REFINING', 'c')],
  dev="arrow from Pleasure Gardens (Vauxhall's illuminations - thousands of lamps lit at once (1730s) - came before London's Lighting Act (1736) put oil lamps along its streets); required by Refining, which builds on Gas Lighting (Gas Lighting stands left of or beside the cell, or is full); not required by Gas Lighting (column 81): icon would be implied by another round-11 icon; Modern Policing is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_FACTORY_SYSTEM', '60+4', 5, 'TECH_HZ_PROGRAMMABLE_AUTOMATA', ['TECH_REPLACEABLE_PARTS', 'TECH_WATERWHEELS'], [('TECH_NITROGLYCERIN', 'c')],
  dev="arrow from Programmable Automata (Vaucanson, maker of automata, built an automatic silk loom (1745) before Arkwright's mills (1771)); required by Nitroglycerin, which builds on Assembly Line (Assembly Line stands left of or beside the cell, or is full); not required by Assembly Line (column 82): icon would be implied by another round-11 icon; not required by Labor Unions (column 84): it already takes two round-11 prerequisites")
N('TECH_HZ_PERCUSSION_IGNITION', '60+4', 13, 'TECH_HZ_WAR_ROCKETS', ['TECH_RIFLING', 'TECH_CHEMISTRY'], [('TECH_FOREIGN_POLICY', 'c')],
  dev="arrow from War Rockets (the Ordnance that took up Congreve's rockets (1804) had Forsyth try his percussion lock at the Tower of London (1806)); required by Foreign Policy, which builds on Semi-Automatic Weapons through Imperialism and Humanitarian Law; not required by Nitroglycerin (column 83): it already shows 4 AND icons; not required by Semi-Automatic Weapons (column 84): icon would be implied by another round-11 icon; ERA moved from Industrial to Renaissance: fulminating silver (Berthollet, 1788) and mercury fulminate (Howard, 1800) came before Forsyth's lock (1807)", era='RENAISSANCE')
N('TECH_HZ_LIGHTHOUSE_OPTICS', '60+4', 17, 'TECH_HZ_STREET_LIGHTING', ['TECH_PHYSICS'], [('TECH_COAST_GUARD', 'c')],
  dev="arrow from Street Lighting (Argand's oil lamp (1780) lit streets and lighthouses alike, set before mirrors and then before Fresnel's lens (1823)); ERA moved from Industrial to Renaissance: Smeaton's and Teulere's reflector lights (1780s) with Argand lamps opened modern lighthouse optics; Fresnel's lens followed in 1823", era='RENAISSANCE')

# --------------------------------------------------------------------------------------------------------------
# INDUSTRIAL
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_WORLD_EXHIBITIONS', '69', 7, 'TECH_HZ_ALTERNATING_CURRENT', ['TECH_RAILROAD', 'TECH_HZ_GLASSHOUSES'], [('TECH_SUBMARINE_WARFARE', 'c')],
  dev="arrow from Alternating Current (the World's Columbian Exposition (1893) was lit by Westinghouse's alternating current); required by Submarine Warfare, which builds on Alternating Current through Gyrocompass; Alternating Current is a round-7 technology (frozen): it cannot take a new prerequisite; Package Tours is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_GARDEN_CITIES', '70+2', 15, 'TECH_HZ_STREETCARS', ['TECH_HZ_PUBLIC_PARKS'], [('TECH_URBAN_CULTURE', 'c')],
  dev='arrow from Electric Tramways, Public Parks becomes an AND; required by Urban Culture, which builds on New Urbanism (New Urbanism stands left of or beside the cell, or is full); not required by New Urbanism (column 110): it already shows 4 AND icons')
N('TECH_HZ_GENERAL_STAFF', '70+3', 1, 'TECH_HZ_BUILDING_CODES', ['TECH_MILITARY_SCIENCE', 'TECH_RAILROAD'], [('TECH_FASCISM', 'c')],
  dev="LAYOUT arrow from Building Codes (a source the era's last columns allow; the true predecessor is the AND icon); required by Fascism, which builds on Trench Warfare (Trench Warfare stands left of or beside the cell, or is full); not required by Logistics (column 101): icon would be implied by another round-11 icon; not required by Trench Warfare (column 97): icon would be implied by another round-11 icon")
N('TECH_HZ_PHYSICAL_CULTURE', '70+3', 3, 'TECH_HZ_SPORTS_FEDERATIONS', ['TECH_NATIONALISM'], [('TECH_COMMUNISM', 'c')],
  dev='arrow from Sports Federations (the gymnastic and sports federations (the Turnerschaft, 1868) spread the cult of the trained body); required by Communism, which builds on Compulsory Education through Atomic Lifestyle and Propaganda; not required by Compulsory Education (column 88): it stands left of or beside the cell; Sports Federations is a round-8 technology (frozen): it cannot take a new prerequisite')
N('TECH_HZ_BOULEVARD_PLANNING', '70+3', 15, 'TECH_HZ_GARDEN_CITIES', ['TECH_RAILROAD', 'TECH_MODERN_SANITATION'], [('TECH_FIRE_SUPPRESSION', 'c')],
  dev="LAYOUT arrow from Garden Cities (a source the era's last columns allow; the true predecessor is the AND icon); required by Fire Suppression instead of the frozen round-8 Building Codes, which it builds on; Public Parks is a round-8 technology (frozen): it cannot take a new prerequisite; Building Codes is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_SYNTHETIC_GEMS', '70+3', 17, 'TECH_HZ_COMPARATIVE_RELIGION', ['TECH_HZ_ALUMINUM_SMELTING'], [('TECH_SEMICONDUCTORS', 'c'), ('TECH_LASER', 'c')],
  dev="LAYOUT arrow from Comparative Religion (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_HELMET_DIVING', '70+4', 1, 'TECH_HZ_OPEN_PIT_MINING', ['TECH_HZ_VULCANIZATION'], [('TECH_ASTRO_ENVIRONMENTAL_SYSTEMS', 'c')],
  dev="LAYOUT arrow from Open-Pit Mining (a source the era's last columns allow; the true predecessor is the AND icon); not required by Civil Engineering (column 85): it stands left of or beside the cell")
N('TECH_HZ_NATIONAL_SYMBOLS', '70+4', 3, 'TECH_HZ_PHYSICAL_CULTURE', ['TECH_NATIONALISM', 'TECH_ROMANTICISM'], [('TECH_GUERRILLA_WARFARE', 'c')],
  dev="LAYOUT arrow from Physical Culture (a source the era's last columns allow; the true predecessor is the AND icon); required by Guerrilla Warfare, which builds on Propaganda through Communism; not required by Propaganda (column 97): icon would be implied by another round-11 icon; Sports Federations is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_FEEDBACK_CONTROL', '70+4', 5, 'TECH_HZ_OPEN_PIT_MINING', ['TECH_STEAM_POWER', 'TECH_CALCULUS'], [('TECH_ROBOTICS', 'c')],
  dev="LAYOUT arrow from Open-Pit Mining (a source the era's last columns allow; the true predecessor is the AND icon); not required by Cybernetics (column 149): icon would be implied by another round-11 icon")
N('TECH_HZ_POSTAL_REFORM', '70+4', 15, 'TECH_HZ_BOULEVARD_PLANNING', ['TECH_RAILROAD'], [('TECH_CONGLOMERATES', 'c')],
  dev="LAYOUT arrow from Boulevard Planning (a source the era's last columns allow; the true predecessor is the AND icon); required by Conglomerates, which builds on International Organizations through Globalization; International Organizations is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_PHILANTHROPY', '70+4', 17, 'TECH_HZ_SEASIDE_RESORTS', ['TECH_STEEL', 'TECH_CORPORATION'], [('TECH_NUCLEAR_POWER', 'c')],
  dev="LAYOUT arrow from Seaside Resorts (a source the era's last columns allow; the true predecessor is the AND icon); required by Nuclear Power instead of the frozen round-7 Big Science, which it builds on; Big Science is a round-7 technology (frozen): it cannot take a new prerequisite; Green Revolution is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_SUBMARINE_CABLES', '70+5', 1, 'TECH_HZ_HELMET_DIVING', ['TECH_TELEGRAPH', 'TECH_HZ_OCEANOGRAPHY'], [('TECH_CONGLOMERATES', 'c')],
  dev="LAYOUT arrow from Helmet Diving (a source the era's last columns allow; the true predecessor is the AND icon); required by Conglomerates, which builds on International Organizations through Globalization; not required by Imperialism (column 85): it stands left of or beside the cell; International Organizations is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_MARGINALISM', '70+5', 3, 'TECH_HZ_FEEDBACK_CONTROL', ['TECH_ECONOMICS', 'TECH_CALCULUS'], [('TECH_FRANCHISES', 'c')],
  dev="LAYOUT arrow from Feedback Control (a source the era's last columns allow; the true predecessor is the AND icon); required by Franchises, which builds on Applied Economics (Applied Economics stands left of or beside the cell, or is full); not required by Applied Economics (column 100): icon would be implied by another round-11 icon")
N('TECH_HZ_GAS_LIQUEFACTION', '70+5', 5, 'TECH_HZ_AIR_CONDITIONING', ['TECH_REFRIGERATION', 'TECH_THERMODYNAMICS'], [('TECH_ROCKETRY', 'c')],
  dev="LAYOUT arrow from Air Conditioning (a source the era's last columns allow; the true predecessor is the AND icon); not required by Superconductors (column 121): icon would be implied by another round-11 icon")
N('TECH_HZ_ASTROPHOTOGRAPHY', '70+5', 7, 'TECH_HZ_AIR_CONDITIONING', ['TECH_PHOTOGRAPHY', 'TECH_ASTRONOMY'], [('TECH_COSMOLOGY', 'c')],
  dev="LAYOUT arrow from Air Conditioning (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_CELL_THEORY', '70+5', 13, 'TECH_HZ_COMICS', ['TECH_MICROBIOLOGY', 'TECH_HZ_ACHROMATIC_LENSES'], [('TECH_MOLECULAR_BIOLOGY', 'c')],
  dev="LAYOUT arrow from Comics (a source the era's last columns allow; the true predecessor is the AND icon); required by Molecular Biology: the study of the cell led into the molecules of the cell; Germ Theory is frozen and Medicine stands left of every free Industrial cell")
N('TECH_HZ_FISHERIES_SCIENCE', '70+5', 15, 'TECH_HZ_COMICS', ['TECH_HZ_OCEANOGRAPHY', 'TECH_STATISTICS'], [('TECH_ECOLOGY', 'c')],
  dev="LAYOUT arrow from Comics (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_PRESSURE_PHYSIOLOGY', '70+5', 17, 'TECH_HZ_COSMISM', ['TECH_MOUNTAINEERING', 'TECH_HZ_PNEUMATIC_CHEMISTRY'], [('TECH_ASTRO_ENVIRONMENTAL_SYSTEMS', 'c')],
  dev="LAYOUT arrow from Cosmism (a source the era's last columns allow; the true predecessor is the AND icon); not required by Aviation (column 99): icon would be implied by another round-11 icon")
N('TECH_HZ_DEPARTMENT_STORES', '70+5', 19, 'TECH_HZ_COSMISM', ['TECH_HZ_ADVERTISING', 'TECH_RAILROAD'], [('TECH_FRANCHISES', 'c')],
  dev="LAYOUT arrow from Cosmism (a source the era's last columns allow; the true predecessor is the AND icon); required by Franchises, which builds on Consumerism through Applied Economics; not required by Consumerism (column 99): icon would be implied by another round-11 icon")
N('TECH_HZ_CONSTRUCTED_LANGUAGES', '70+6', 1, 'TECH_HZ_SUBMARINE_CABLES', ['TECH_LINGUISTICS', 'TECH_TELEGRAPH'], [('TECH_POSTMODERNISM', 'c')],
  dev="LAYOUT arrow from Submarine Cables (a source the era's last columns allow; the true predecessor is the AND icon); required by Postmodernism, which builds on International Organizations through Globalization; International Organizations is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_FIELD_THEORY', '70+6', 3, 'TECH_HZ_MARGINALISM', ['TECH_HZ_ELECTROMAGNETISM', 'TECH_CALCULUS'], [('TECH_FLIGHT', 'c')],
  dev="LAYOUT arrow from Marginalism (a source the era's last columns allow; the true predecessor is the AND icon); required by Flight, which builds on Radio through Atomic Lifestyle; not required by Radio (column 88): it stands left of or beside the cell; not required by Theory of Relativity (column 98): icon would be implied by another round-11 icon")
N('TECH_HZ_RANCHING', '70+6', 5, 'TECH_HZ_SUBMARINE_CABLES', ['TECH_COLONIALISM', 'TECH_CAVALRY_TACTICS'], [('TECH_COAST_GUARD', 'c')],
  dev="LAYOUT arrow from Submarine Cables (a source the era's last columns allow; the true predecessor is the AND icon); required by Coast Guard, which builds on Refrigeration through Atomic Lifestyle and Sea Rescue; not required by Barbed Wire (column 84): it stands left of or beside the cell; not required by Refrigeration (column 85): it stands left of or beside the cell")
N('TECH_HZ_OPTICAL_GLASS', '70+6', 7, 'TECH_HZ_ASTROPHOTOGRAPHY', ['TECH_HZ_ACHROMATIC_LENSES', 'TECH_CHEMISTRY'], [('TECH_QUANTUM_PHYSICS', 'c')],
  dev="LAYOUT arrow from Astrophotography (a source the era's last columns allow; the true predecessor is the AND icon); required by Quantum Physics instead of the frozen round-8 Spectroscopy, which it builds on; not required by Photography (column 79): it stands left of or beside the cell; Spectroscopy is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_MENDELIAN_INHERITANCE', '70+6', 13, 'TECH_HZ_CELL_THEORY', ['TECH_HZ_SELECTIVE_BREEDING', 'TECH_BOTANY'], [('TECH_ECOLOGY', 'c')],
  dev="LAYOUT arrow from Cell Theory (a source the era's last columns allow; the true predecessor is the AND icon); required by Ecology instead of the frozen round-7 Green Revolution, which it builds on; not required by Molecular Biology (column 107): icon would be implied by another round-11 icon; Green Revolution is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_FISH_HATCHERIES', '70+6', 15, 'TECH_HZ_FISHERIES_SCIENCE', ['TECH_BIOLOGY', 'TECH_ZOOLOGY'], [('TECH_AQUACULTURE', 'c')],
  dev="LAYOUT arrow from Fisheries Science (a source the era's last columns allow; the true predecessor is the AND icon); ERA moved from Renaissance to Industrial: Remy and Gehin hatched trout in 1842 and the French state hatchery at Huningue opened in 1852; required by Aquaculture, which grew from the hatcheries; Marine Biology and Wildlife Conservation stand left of every free Industrial cell", era='INDUSTRIAL')
N('TECH_HZ_POLAR_EXPLORATION', '70+6', 17, 'TECH_HZ_PRESSURE_PHYSIOLOGY', ['TECH_HZ_SCIENTIFIC_EXPEDITIONS', 'TECH_FOOD_PRESERVATION'], [('TECH_CLIMATE_MODELS', 'c')],
  dev="LAYOUT arrow from Pressure Physiology (a source the era's last columns allow; the true predecessor is the AND icon); International Organizations is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_MAIL_ORDER', '70+6', 19, 'TECH_HZ_DEPARTMENT_STORES', ['TECH_RAILROAD', 'TECH_HZ_LITHOGRAPHY'], [('TECH_DIRECT_MERCHANDISING', 'c')],
  dev="LAYOUT arrow from Department Stores (a source the era's last columns allow; the true predecessor is the AND icon); not required by Consumerism (column 99): icon would be implied by another round-11 icon")
N('TECH_HZ_SCIENTIFIC_MANAGEMENT', '70+7', 1, 'TECH_HZ_CONSTRUCTED_LANGUAGES', ['TECH_MACHINE_TOOLS', 'TECH_STATISTICS'], [('TECH_AMPHIBIOUS_WARFARE', 'c')],
  dev="LAYOUT arrow from Constructed Languages (a source the era's last columns allow; the true predecessor is the AND icon); required by Amphibious Warfare, which builds on Industrialism through Advanced Metallurgy; not required by Management (column 87): it stands left of or beside the cell; not required by Industrialism (column 97): icon would be implied by another round-11 icon")
N('TECH_HZ_STATISTICAL_MECHANICS', '70+7', 3, 'TECH_HZ_FIELD_THEORY', ['TECH_THERMODYNAMICS', 'TECH_HZ_PROBABILITY'], [('TECH_NUCLEAR_POWER', 'c')],
  dev="LAYOUT arrow from Field Theory (a source the era's last columns allow; the true predecessor is the AND icon); required by Nuclear Power, which builds on Quantum Physics through Big Science; not required by Quantum Physics (column 99): icon would be implied by another round-11 icon; Information Theory is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_ARC_LIGHTING', '70+7', 5, 'TECH_HZ_FIELD_THEORY', ['TECH_HZ_ELECTROMAGNETISM', 'TECH_HZ_VOLTAIC_PILE'], [('TECH_POP_ART', 'c')],
  dev="LAYOUT arrow from Field Theory (a source the era's last columns allow; the true predecessor is the AND icon); required by Pop Art, which builds on Motion Pictures through Animation; not required by Incandescent Lighting (column 85): it stands left of or beside the cell; not required by Motion Pictures (column 87): it stands left of or beside the cell")
N('TECH_HZ_FREE_PORTS', '70+7', 7, 'TECH_HZ_CONSTRUCTED_LANGUAGES', ['TECH_BANKING', 'TECH_HZ_FULL_RIGGED_SHIPS'], [('TECH_MODERN_HEALTH_CARE', 'c')],
  dev="LAYOUT arrow from Constructed Languages (a source the era's last columns allow; the true predecessor is the AND icon); required by Modern Health Care, which builds on Globalization through Conglomerates; not required by Globalization (column 103): icon would be implied by another round-11 icon; ERA moved from Renaissance to Industrial: the free ports of the free-trade century - Singapore (1819), Hong Kong (1841), Hamburg's Freihafen (1888); required by Globalization: the free port became the free-trade and export processing zone (Shannon, 1959); Toleration is frozen and Economics stands left of every free cell", era='INDUSTRIAL')
N('TECH_HZ_DOCUMENTARY_FILM', '70+7', 11, 'TECH_RADIO', ['TECH_MOTION_PICTURES', 'TECH_JOURNALISM'], [('TECH_PROPAGANDA', 'c')],
  dev="arrow from Radio (documentary film grew up beside broadcasting: Grierson's Drifters (1929) and the public-service ideal of the BBC (1922)); not required by Mass Media (column 103): icon would be implied by another round-11 icon")
N('TECH_HZ_NATURAL_SELECTION', '70+7', 13, 'TECH_HZ_MENDELIAN_INHERITANCE', ['TECH_PALEONTOLOGY', 'TECH_HZ_SCIENTIFIC_EXPEDITIONS'], [('TECH_HYDROPONICS', 'c')],
  dev="LAYOUT arrow from Mendelian Inheritance (a source the era's last columns allow; the true predecessor is the AND icon); required by Hydroponics, which builds on Ecology (Ecology stands left of or beside the cell, or is full); not required by Ecology (column 106): icon would be implied by another round-11 icon; Ethology is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_ICE_TRADE', '70+7', 15, 'TECH_HZ_POLAR_EXPLORATION', ['TECH_FOOD_PRESERVATION', 'TECH_RAILROAD'], [('TECH_GASTRONOMY', 'c')],
  dev="LAYOUT arrow from Polar Exploration (a source the era's last columns allow; the true predecessor is the AND icon); required by Gastronomy, which builds on Refrigeration through Air Conditioning and Tourism; not required by Refrigeration (column 85): it stands left of or beside the cell")
N('TECH_HZ_CHILD_PROTECTION', '70+7', 17, 'TECH_HZ_POLAR_EXPLORATION', ['TECH_HZ_PEDAGOGY', 'TECH_EMANCIPATION'], [('TECH_MINORITY_RIGHTS', 'c')],
  dev="LAYOUT arrow from Polar Exploration (a source the era's last columns allow; the true predecessor is the AND icon); required by Minority Rights instead of the frozen round-7 Human Rights, which it builds on; not required by Compulsory Education (column 88): it stands left of or beside the cell; Human Rights is a round-7 technology (frozen): it cannot take a new prerequisite")

# --------------------------------------------------------------------------------------------------------------
# ATOMIC
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_GLASS_FIBER', '82', 13, 'TECH_HZ_EARTHQUAKE_ENGINEERING', ['TECH_PLASTICS', 'TECH_INDUSTRIALISM'], [('TECH_COMPOSITES', 'c')],
  dev="LAYOUT arrow from Earthquake Engineering (a source the era's last columns allow; the true predecessor is the AND icon); not required by Fiber Optics (column 121): icon would be implied by another round-11 icon")
N('TECH_HZ_PARTICLE_PHYSICS', '85+1', 1, 'TECH_HZ_HIGH_SPEED_RAIL', ['TECH_HZ_BIG_SCIENCE', 'TECH_MODERN_PHYSICS'], [('TECH_SUPERSTRING_THEORY', 'c')],
  dev="LAYOUT arrow from High-Speed Rail (a source the era's last columns allow; the true predecessor is the AND icon); not required by Unification Physics (column 153): icon would be implied by another round-11 icon")
N('TECH_HZ_DNA_SEQUENCING', '85+1', 5, 'TECH_HZ_INTEGRATED_AIR_DEFENSE', ['TECH_MOLECULAR_BIOLOGY', 'TECH_PERSONAL_COMPUTERS'], [('TECH_BIOINFORMATICS', 'c')],
  dev="LAYOUT arrow from Integrated Air Defense (a source the era's last columns allow; the true predecessor is the AND icon); not required by Genomic Encyclopedia (column 128): icon would be implied by another round-11 icon")
N('TECH_HZ_TECHNICAL_CERAMICS', '85+1', 7, 'TECH_HZ_BIOETHICS', ['TECH_ADVANCED_METALLURGY', 'TECH_ELECTRONICS'], [('TECH_FUEL_CELLS', 'c')],
  dev="LAYOUT arrow from Bioethics (a source the era's last columns allow; the true predecessor is the AND icon); not required by Nuclear Power (column 105): it stands left of or beside the cell")
N('TECH_HZ_SOLID_STATE_PHYSICS', '85+2', 5, 'TECH_HZ_PARTICLE_PHYSICS', ['TECH_QUANTUM_PHYSICS'], [('TECH_FIBER_OPTICS', 'c')],
  dev="LAYOUT arrow from Particle Physics (a source the era's last columns allow; the true predecessor is the AND icon); required by Fiber Optics, which builds on Semiconductors through Solar Power and Laser; not required by Semiconductors (column 105): it stands left of or beside the cell; not required by Superconductors (column 121): icon would be implied by another round-11 icon")
N('TECH_HZ_LASER_MACHINING', '85+2', 11, 'TECH_HZ_ELECTRON_MICROSCOPY', ['TECH_LASER'], [('TECH_3D_PRINTING', 'c')],
  dev="LAYOUT arrow from Electron Microscopy (a source the era's last columns allow; the true predecessor is the AND icon); not required by Rapid Prototyping (column 130): icon would be implied by another round-11 icon")
N('TECH_HZ_CRYOPRESERVATION', '85+2', 19, 'TECH_HZ_IMMERSIVE_CINEMA', ['TECH_MODERN_HEALTH_CARE', 'TECH_MOLECULAR_BIOLOGY'], [('TECH_CRYONICS', 'c')],
  dev="LAYOUT arrow from Immersive Cinema (a source the era's last columns allow; the true predecessor is the AND icon); Gene Banks is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_UNDERWATER_HABITATS', '85+3', 1, 'TECH_HZ_WORLD_HERITAGE', ['TECH_DEEP_SEA_EXPLORATION', 'TECH_ASTRO_ENVIRONMENTAL_SYSTEMS'], [('TECH_LUNAR_BASES', 'c'), ('TECH_MARINE_ARCHITECTURE', 'c')],
  dev="LAYOUT arrow from World Heritage (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_HELIOPHYSICS', '85+3', 3, 'TECH_HZ_AIR_TRAFFIC_CONTROL', ['TECH_RADIO_ASTRONOMY', 'TECH_SATELLITES'], [('TECH_STAR_LIFTING', 'c')],
  dev="LAYOUT arrow from Air Traffic Control (a source the era's last columns allow; the true predecessor is the AND icon); Space Weather Forecasting is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_SPACE_TELESCOPES', '85+3', 5, 'TECH_HZ_AIR_TRAFFIC_CONTROL', ['TECH_SATELLITES', 'TECH_ASTRONAUTICS'], [('TECH_EXOPLANET_DISCOVERY', 'c')],
  dev="LAYOUT arrow from Air Traffic Control (a source the era's last columns allow; the true predecessor is the AND icon); Exo-Earth Imaging is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_BATHYSCAPHES', '85+3', 11, 'TECH_HZ_UPPER_AIR_SOUNDINGS', ['TECH_SUBMARINE_WARFARE'], [('TECH_PLANETARY_EXPLORATION', 'c')],
  dev="LAYOUT arrow from Upper-Air Soundings (a source the era's last columns allow; the true predecessor is the AND icon); required by Planetary Exploration, which builds on Astrobiology (Astrobiology stands left of or beside the cell, or is full); not required by Deep Sea Exploration (column 106): it stands left of or beside the cell; not required by Astrobiology (column 112): it stands left of or beside the cell")
N('TECH_HZ_OVERVIEW_IMAGERY', '85+3', 19, 'TECH_HZ_UPPER_AIR_SOUNDINGS', ['TECH_ASTRONAUTICS', 'TECH_TELEVISION'], [('TECH_INDUSTRIAL_ECOLOGY', 'c')],
  dev="LAYOUT arrow from Upper-Air Soundings (a source the era's last columns allow; the true predecessor is the AND icon); required by Industrial Ecology, which builds on Ecological Engineering (Ecological Engineering stands left of or beside the cell, or is full); not required by Ecological Engineering (column 125): it already shows 4 AND icons; not required by Cosmic Perspective (column 172): it already shows 4 AND icons")
N('TECH_HZ_GAME_THEORY', '85+4', 1, 'TECH_HZ_UNDERWATER_HABITATS', ['TECH_ABSTRACT_MATHEMATICS', 'TECH_HZ_PROBABILITY'], [('TECH_MICROWAVE_WEAPONRY', 'c')],
  dev="LAYOUT arrow from Underwater Habitats (a source the era's last columns allow; the true predecessor is the AND icon); required by Microwave Weaponry, which builds on War Simulations (War Simulations stands left of or beside the cell, or is full); not required by War Simulations (column 125): icon would be implied by another round-11 icon; Game-Playing Machines is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_FISHERIES_MANAGEMENT', '85+4', 3, 'TECH_HZ_UNDERWATER_HABITATS', ['TECH_ECOLOGY', 'TECH_DEEP_SEA_EXPLORATION'], [('TECH_DISASTER_ROBOTS', 'c')],
  dev="LAYOUT arrow from Underwater Habitats (a source the era's last columns allow; the true predecessor is the AND icon); required by Disaster Robots, which builds on Rewilding through Industrial Ecology and Megacities; Conservation Biology is a round-7 technology (frozen): it cannot take a new prerequisite; Rewilding is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_NUMERICAL_CONTROL', '85+4', 5, 'TECH_HZ_SPACE_TELESCOPES', ['TECH_MACHINE_TOOLS', 'TECH_EARLY_COMPUTING'], [('TECH_3D_PRINTING', 'c')],
  dev="LAYOUT arrow from Space Telescopes (a source the era's last columns allow; the true predecessor is the AND icon); not required by Robotics (column 112): it stands left of or beside the cell")
N('TECH_HZ_COASTAL_ENGINEERING', '85+4', 7, 'TECH_HZ_PHOTOLITHOGRAPHY', ['TECH_CIVIL_ENGINEERING', 'TECH_STATISTICS'], [('TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS', 'c')],
  dev="LAYOUT arrow from Photolithography (a source the era's last columns allow; the true predecessor is the AND icon); required by Advanced Environmental Systems, which builds on Marine Architecture through Nanotech Lifestyle; not required by Marine Architecture (column 134): icon would be implied by another round-11 icon")
N('TECH_HZ_STRATOSPHERIC_BALLOONING', '85+4', 11, 'TECH_HZ_BATHYSCAPHES', ['TECH_BALLOON_WARFARE', 'TECH_HZ_ALUMINUM_SMELTING'], [('TECH_ONLINE_COMMUNITY', 'c')],
  dev="LAYOUT arrow from Bathyscaphes (a source the era's last columns allow; the true predecessor is the AND icon); required by Online Community, which builds on Astronautics through Theme Parks; not required by Astronautics (column 109): it stands left of or beside the cell")
N('TECH_HZ_DIAMOND_SYNTHESIS', '85+4', 13, 'TECH_HZ_GENE_BANKS', ['TECH_ADVANCED_METALLURGY', 'TECH_PHYSICAL_CHEMISTRY'], [('TECH_PROTOTYPED_PATHOGENS', 'c')],
  dev="LAYOUT arrow from Gene Banks (a source the era's last columns allow; the true predecessor is the AND icon); required by Prototyped Pathogens, which builds on Graphene Alloys through Nanotech Lifestyle; not required by Graphene Alloys (column 135): icon would be implied by another round-11 icon")
N('TECH_HZ_GUEST_WORK', '85+4', 17, 'TECH_HZ_COGNITIVE_SCIENCE', ['TECH_INDUSTRIALISM', 'TECH_HZ_INTERNATIONAL_ORGANIZATIONS'], [('TECH_AQUACULTURE', 'c')],
  dev="LAYOUT arrow from Cognitive Science (a source the era's last columns allow; the true predecessor is the AND icon); required by Aquaculture, which builds on Gastronomy through Hydroponics; not required by Gastronomy (column 106): it stands left of or beside the cell; not required by Minority Rights (column 109): it stands left of or beside the cell")
N('TECH_HZ_MACHINE_TRANSLATION', '85+4', 19, 'TECH_HZ_COGNITIVE_SCIENCE', ['TECH_HZ_INFORMATION_THEORY', 'TECH_COMPUTER_SCIENCE'], [('TECH_UNIVERSAL_TRANSLATOR', 'c')],
  dev="LAYOUT arrow from Cognitive Science (a source the era's last columns allow; the true predecessor is the AND icon); Language Models is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_OPERATIONS_RESEARCH', '85+5', 1, 'TECH_HZ_GAME_THEORY', ['TECH_ABSTRACT_MATHEMATICS', 'TECH_STATISTICS'], [('TECH_MILITARY_ROBOTICS', 'c')],
  dev="LAYOUT arrow from Game Theory (a source the era's last columns allow; the true predecessor is the AND icon); required by Military Robotics, which builds on War Simulations (War Simulations stands left of or beside the cell, or is full); not required by Logistics (column 101): it stands left of or beside the cell; not required by War Simulations (column 125): icon would be implied by another round-11 icon")
N('TECH_HZ_MEGA_EVENTS', '85+5', 3, 'TECH_HZ_GAME_THEORY', ['TECH_TELEVISION', 'TECH_HZ_SPORTS_FEDERATIONS'], [('TECH_MOLECULAR_MEDICINE', 'c')],
  dev="LAYOUT arrow from Game Theory (a source the era's last columns allow; the true predecessor is the AND icon); required by Molecular Medicine, which builds on High-Speed Rail through Magnetic Levitation and Medical Imaging; not required by Tourism (column 105): it stands left of or beside the cell; High-Speed Rail is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_PLASTIC_SURGERY', '85+5', 5, 'TECH_HZ_NUMERICAL_CONTROL', ['TECH_HZ_ANESTHESIA', 'TECH_TRENCH_WARFARE'], [('TECH_GENE_MANIPULATION', 'c')],
  dev="LAYOUT arrow from Numerical Control (a source the era's last columns allow; the true predecessor is the AND icon); required by Gene Manipulation, which builds on Organ Transplantation through Molecular Biology and Genetics; Organ Transplantation is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_NEW_TOWNS', '85+5', 7, 'TECH_HZ_COASTAL_ENGINEERING', ['TECH_HIGHWAY_SYSTEMS', 'TECH_CIVIL_ENGINEERING'], [('TECH_DISASTER_ROBOTS', 'c')],
  dev="LAYOUT arrow from Coastal Engineering (a source the era's last columns allow; the true predecessor is the AND icon); required by Disaster Robots, which builds on Megacities (Megacities stands left of or beside the cell, or is full); not required by Megacities (column 132): icon would be implied by another round-11 icon")
N('TECH_HZ_MECHANISM_DESIGN', '85+5', 11, 'TECH_HZ_GAME_THEORY', ['TECH_APPLIED_ECONOMICS', 'TECH_COMPUTER_NETWORKS'], [('TECH_COMPUTATIONAL_SOCIOLOGY', 'c')],
  dev="LAYOUT arrow from Game Theory (a source the era's last columns allow; the true predecessor is the AND icon); required by Computational Sociology, which builds on Direct Merchandising (Direct Merchandising stands left of or beside the cell, or is full); not required by Direct Merchandising (column 130): it already takes two round-11 prerequisites; Commons Governance is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved INFORMATION -> ATOMIC", era='ATOMIC')
N('TECH_HZ_OCCUPATIONAL_SAFETY', '85+5', 17, 'TECH_HZ_GUEST_WORK', ['TECH_LABOR_UNIONS', 'TECH_HZ_INTERNATIONAL_ORGANIZATIONS'], [('TECH_FUEL_CELLS', 'c')],
  dev="LAYOUT arrow from Guest Work (a source the era's last columns allow; the true predecessor is the AND icon); required by Fuel Cells, which builds on Modern Health Care through Information Lifestyle; not required by Nuclear Power (column 105): it stands left of or beside the cell; not required by Modern Health Care (column 105): it stands left of or beside the cell")
N('TECH_HZ_OCEAN_LAUNCH_PLATFORMS', '85+6', 1, 'TECH_HZ_OPERATIONS_RESEARCH', ['TECH_ASTRONAUTICS', 'TECH_SATELLITES'], [('TECH_LUNAR_COLONIZATION', 'c')],
  dev="LAYOUT arrow from Operations Research (a source the era's last columns allow; the true predecessor is the AND icon); required by Lunar Colonization instead of the frozen round-8 Reusable Launchers, which it builds on; Reusable Launchers is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved INFORMATION -> ATOMIC", era='ATOMIC')
N('TECH_HZ_VIDEOTAPE', '85+6', 3, 'TECH_HZ_MEGA_EVENTS', ['TECH_TELEVISION', 'TECH_HZ_SOUND_RECORDING'], [('TECH_DIRECT_MERCHANDISING', 'c')],
  dev="LAYOUT arrow from Mega-Events (a source the era's last columns allow; the true predecessor is the AND icon); required by Direct Merchandising instead of the frozen round-7 Streaming Media, which it builds on; not required by Modern Sports (column 104): it stands left of or beside the cell; Streaming Media is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_CONSUMER_PROTECTION', '85+6', 7, 'TECH_HZ_NEW_TOWNS', ['TECH_CONSUMERISM', 'TECH_MASS_MEDIA'], [('TECH_AUTOMATED_TRAFFIC', 'c')],
  dev="LAYOUT arrow from New Towns (a source the era's last columns allow; the true predecessor is the AND icon); required by Automated Traffic, which builds on Direct Merchandising through Computational Sociology and Affective Algorithms; not required by Direct Merchandising (column 130): icon would be implied by another round-11 icon; Digital Rights is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_GAS_DISCHARGE_LAMPS', '85+6', 15, 'TECH_HZ_UPPER_AIR_SOUNDINGS', ['TECH_INCANDESCENT_LIGHTING', 'TECH_ELECTRONICS'], [('TECH_FIBER_OPTICS', 'c')],
  dev="LAYOUT arrow from Upper-Air Soundings (a source the era's last columns allow; the true predecessor is the AND icon); required by Fiber Optics, which builds on Laser (Laser stands left of or beside the cell, or is full); not required by Laser (column 107): it stands left of or beside the cell")
N('TECH_HZ_SELF_DETERMINATION', '85+6', 17, 'TECH_HZ_OCCUPATIONAL_SAFETY', ['TECH_HZ_INTERNATIONAL_ORGANIZATIONS', 'TECH_NATIONALISM'], [('TECH_GENE_MANIPULATION', 'c')],
  dev="LAYOUT arrow from Occupational Safety (a source the era's last columns allow; the true predecessor is the AND icon); required by Gene Manipulation, which builds on Minority Rights through Urban Culture and Information Lifestyle; not required by Minority Rights (column 109): it stands left of or beside the cell; Human Rights is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_DIGITAL_IMAGING', '85+7', 1, 'TECH_HZ_VIDEOTAPE', ['TECH_SEMICONDUCTORS', 'TECH_PERSONAL_COMPUTERS'], [('TECH_GENOMIC_ENCYCLOPEDIA', 'c')],
  dev="LAYOUT arrow from Videotape (a source the era's last columns allow; the true predecessor is the AND icon); required by Genomic Encyclopedia, which builds on Online Community through Open Knowledge; not required by Digitization (column 127): icon would be implied by another round-11 icon; not required by Online Community (column 125): it already takes two round-11 prerequisites; ERA moved INFORMATION -> ATOMIC", era='ATOMIC')
N('TECH_HZ_WELFARE_STATE', '85+7', 3, 'TECH_HZ_VIDEOTAPE', ['TECH_APPLIED_ECONOMICS'], [('TECH_EXOPLANET_DISCOVERY', 'c')],
  dev="LAYOUT arrow from Videotape (a source the era's last columns allow; the true predecessor is the AND icon); required by Exoplanet Discovery, which builds on Modern Health Care through Information Lifestyle and Planetary Exploration; not required by Modern Health Care (column 105): it stands left of or beside the cell; Human Rights is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_OFFSHORE_ENGINEERING', '85+7', 5, 'TECH_HZ_CONSUMER_PROTECTION', ['TECH_HZ_OIL_DRILLING', 'TECH_PLASTICS'], [('TECH_BIOMETRIC_WARFARE', 'c')],
  dev="LAYOUT arrow from Consumer Protection (a source the era's last columns allow; the true predecessor is the AND icon); required by Biometric Warfare, which builds on Marine Architecture through Nanotech Lifestyle; not required by Marine Architecture (column 134): icon would be implied by another round-11 icon; Ocean-Floor Mining is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_OPINION_POLLING', '85+7', 7, 'TECH_HZ_CONSUMER_PROTECTION', ['TECH_STATISTICS', 'TECH_RADIO'], [('TECH_GENE_ENHANCEMENT', 'c')],
  dev="LAYOUT arrow from Consumer Protection (a source the era's last columns allow; the true predecessor is the AND icon); required by Gene Enhancement, which builds on Computational Sociology through Ubiquitous Computing; not required by Consumerism (column 99): it stands left of or beside the cell; not required by Computational Sociology (column 131): icon would be implied by another round-11 icon")
N('TECH_HZ_SATURATION_DIVING', '85+7', 11, 'TECH_HZ_CONSUMER_PROTECTION', ['TECH_SUBMARINE_WARFARE'], [('TECH_BIOMETRIC_WARFARE', 'c')],
  dev="LAYOUT arrow from Consumer Protection (a source the era's last columns allow; the true predecessor is the AND icon); required by Biometric Warfare, which builds on Marine Architecture through Nanotech Lifestyle; not required by Deep Sea Exploration (column 106): it stands left of or beside the cell; not required by Marine Architecture (column 134): icon would be implied by another round-11 icon")
N('TECH_HZ_SOLID_PROPELLANTS', '85+7', 15, 'TECH_HZ_GAS_DISCHARGE_LAMPS', ['TECH_ROCKETRY', 'TECH_PLASTICS'], [('TECH_VIRTUAL_REALITY', 'c')],
  dev="LAYOUT arrow from Gas-Discharge Lamps (a source the era's last columns allow; the true predecessor is the AND icon); required by Virtual Reality, which builds on Guided Weapons through Electronic Games; not required by Advanced Rocketry (column 106): it stands left of or beside the cell; not required by Guided Weapons (column 111): it stands left of or beside the cell")
N('TECH_HZ_NATIONAL_ACCOUNTS', '85+7', 17, 'TECH_HZ_GAS_DISCHARGE_LAMPS', ['TECH_STATISTICS', 'TECH_MANAGEMENT'], [('TECH_ONLINE_COMMUNITY', 'c')],
  dev="LAYOUT arrow from Gas-Discharge Lamps (a source the era's last columns allow; the true predecessor is the AND icon); required by Online Community, which builds on Globalization through Tourism and Gastronomy; not required by Applied Economics (column 100): it stands left of or beside the cell; not required by Globalization (column 103): it stands left of or beside the cell")
N('TECH_HZ_FAMILY_PLANNING', '85+7', 19, 'TECH_HZ_SELF_DETERMINATION', ['TECH_WOMENS_SUFFRAGE', 'TECH_MEDICINE'], [('TECH_PLANETARY_EXPLORATION', 'c')],
  dev="LAYOUT arrow from Self-Determination (a source the era's last columns allow; the true predecessor is the AND icon); required by Planetary Exploration, which builds on Minority Rights through Urban Culture and Information Lifestyle; not required by Counterculture (column 107): it stands left of or beside the cell; not required by Minority Rights (column 109): it stands left of or beside the cell")

# --------------------------------------------------------------------------------------------------------------
# INFORMATION
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_ELECTRONIC_COMMERCE', '91', 7, 'TECH_HZ_DISTRIBUTED_LEDGERS', ['TECH_COMMUNICATION_NETWORKS', 'TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY'], [('TECH_LUNAR_TOURISM', 'c')],
  dev="LAYOUT arrow from Distributed Ledgers (a source the era's last columns allow; the true predecessor is the AND icon); required by Lunar Tourism, which builds on Megacorporations (Megacorporations stands left of or beside the cell, or is full); not required by Direct Merchandising (column 130): it already takes two round-11 prerequisites; not required by Megacorporations (column 141): icon would be implied by another round-11 icon")
N('TECH_HZ_LIVESTOCK_GENOMICS', '92', 7, 'TECH_BIOINFORMATICS', ['TECH_HZ_SELECTIVE_BREEDING'], [('TECH_NUTRACEUTICAL_ANIMALS', 'c')],
  dev='De-Extinction is a round-7 technology (frozen): it cannot take a new prerequisite')
N('TECH_HZ_MULTI_MESSENGER_ASTRONOMY', '95', 15, 'TECH_METAMATERIALS', ['TECH_IMAGINARY_PHYSICS', 'TECH_LASER'], [('TECH_UNIFICATION_PHYSICS', 'c')],
  dev="LAYOUT arrow from Metamaterials (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_CITIZENS_ASSEMBLIES', '96', 9, 'TECH_AFFECTIVE_ALGORITHMS', ['TECH_MINORITY_RIGHTS', 'TECH_COMPUTATIONAL_SOCIOLOGY'], [('TECH_CYBERSOCIAL_INTEGRATION', 'c')],
  dev="LAYOUT arrow from Affective Algorithms (a source the era's last columns allow; the true predecessor is the AND icon); Commons Governance is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_GENOME_EDITING', '98', 3, 'TECH_REPLACEMENT_ORGANS', ['TECH_GENE_MANIPULATION', 'TECH_BIOINFORMATICS'], [('TECH_GENE_ENHANCEMENT', 'c')],
  dev="LAYOUT arrow from Replacement Organs (a source the era's last columns allow; the true predecessor is the AND icon); De-Extinction is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_NETWORK_CENTRIC_WARFARE', '98', 11, 'TECH_WEAPONIZED_LASERS', ['TECH_COMMUNICATION_NETWORKS', 'TECH_HZ_SATELLITE_NAVIGATION'], [('TECH_AUTOMATED_ROBOTICS', 'c')],
  dev="LAYOUT arrow from Weaponized Lasers (a source the era's last columns allow; the true predecessor is the AND icon); required by Automated Robotics, which builds on Military Robotics through Disaster Robots; not required by Military Robotics (column 134): it stands left of or beside the cell; Missile Defense is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_LASER_COOLING', '98', 13, 'TECH_WEAPONIZED_LASERS', ['TECH_LASER', 'TECH_HZ_ATOMIC_TIMEKEEPING'], [('TECH_QUANTUM_COMPUTING', 'c')],
  dev="LAYOUT arrow from Weaponized Lasers (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_MICROELECTROMECHANICAL_SYSTEMS', '98', 19, 'TECH_COILGUN', ['TECH_SEMICONDUCTORS', 'TECH_HZ_PHOTOLITHOGRAPHY'], [('TECH_NANOROBOTICS', 'c')],
  dev="LAYOUT arrow from Coilgun (a source the era's last columns allow; the true predecessor is the AND icon); not required by Smart Dust (column 155): icon would be implied by another round-11 icon")
N('TECH_HZ_QUANTUM_ENTANGLEMENT', '98+1', 13, 'TECH_HZ_LASER_COOLING', ['TECH_QUANTUM_PHYSICS', 'TECH_HZ_INFORMATION_THEORY'], [('TECH_BATTLEFIELD_SPORTS', 'c')],
  dev="LAYOUT arrow from Laser Cooling (a source the era's last columns allow; the true predecessor is the AND icon); required by Battlefield Sports, which builds on Quantum Computing (Quantum Computing stands left of or beside the cell, or is full); not required by Quantum Teleportation (column 128): it stands left of or beside the cell; not required by Quantum Computing (column 147): icon would be implied by another round-11 icon")
N('TECH_HZ_SOLID_STATE_LIGHTING', '98+1', 19, 'TECH_HZ_MICROELECTROMECHANICAL_SYSTEMS', ['TECH_SEMICONDUCTORS'], [('TECH_VERTICAL_FARMING', 'c')],
  dev="LAYOUT arrow from Microelectromechanical Systems (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_SLUM_UPGRADING', '98+2', 1, 'TECH_HZ_SPACE_WEATHER_FORECASTING', ['TECH_HZ_HUMAN_RIGHTS', 'TECH_URBAN_CULTURE'], [('TECH_AUTOMATED_TRAFFIC', 'c')],
  dev="LAYOUT arrow from Space Weather Forecasting (a source the era's last columns allow; the true predecessor is the AND icon); required by Automated Traffic, which builds on Megacities through Marine Architecture and Nanotech Lifestyle; not required by Megacities (column 132): it stands left of or beside the cell")
N('TECH_HZ_GERONTOLOGY', '98+2', 3, 'TECH_HZ_ASTEROID_DEFLECTION', ['TECH_MOLECULAR_BIOLOGY', 'TECH_MODERN_HEALTH_CARE'], [('TECH_PROTOTYPED_PATHOGENS', 'c')],
  dev="LAYOUT arrow from Asteroid Deflection (a source the era's last columns allow; the true predecessor is the AND icon); required by Prototyped Pathogens, which builds on Personalized Health through Bacterium Engineering; not required by Personalized Health (column 132): it stands left of or beside the cell; not required by Anti-Aging Medicine (column 144): icon would be implied by another round-11 icon")
N('TECH_HZ_VOLUMETRIC_CAPTURE', '98+2', 5, 'TECH_HZ_SPACE_WEATHER_FORECASTING', ['TECH_3D_MODELLING', 'TECH_VIRTUAL_REALITY'], [('TECH_MEDIA_HIVEMIND', 'c')],
  dev="LAYOUT arrow from Space Weather Forecasting (a source the era's last columns allow; the true predecessor is the AND icon); required by Media Hivemind, which builds on Holographics (Holographics stands left of or beside the cell, or is full); not required by Holographics (column 141): icon would be implied by another round-11 icon")
N('TECH_HZ_ANALOG_MISSIONS', '98+2', 7, 'TECH_HZ_REUSABLE_LAUNCHERS', ['TECH_ASTRO_ENVIRONMENTAL_SYSTEMS', 'TECH_PSYCHOLOGY'], [('TECH_PLANETARY_COLONIZATION', 'c')],
  dev="LAYOUT arrow from Reusable Launchers (a source the era's last columns allow; the true predecessor is the AND icon); not required by Deep Space Colonies (column 153): it already shows 4 AND icons")
N('TECH_HZ_THERMAL_PROTECTION', '98+2', 13, 'TECH_HZ_REUSABLE_LAUNCHERS', ['TECH_ASTRONAUTICS', 'TECH_COMPOSITES'], [('TECH_HYPERSONIC_FLIGHT', 'c')],
  dev="LAYOUT arrow from Reusable Launchers (a source the era's last columns allow; the true predecessor is the AND icon); Reusable Launchers is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_SUPPLY_CHAINS', '98+2', 19, 'TECH_HZ_SOLID_STATE_LIGHTING', ['TECH_LOGISTICS', 'TECH_COMPUTER_NETWORKS'], [('TECH_LUNAR_TOURISM', 'c')],
  dev="LAYOUT arrow from Solid-State Lighting (a source the era's last columns allow; the true predecessor is the AND icon); required by Lunar Tourism, which builds on Megacorporations (Megacorporations stands left of or beside the cell, or is full); not required by Megacities (column 132): it stands left of or beside the cell; not required by Megacorporations (column 141): icon would be implied by another round-11 icon")

# --------------------------------------------------------------------------------------------------------------
# NANOTECH
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_MICROGRAVITY_CRYSTAL_GROWTH', '107', 1, 'TECH_HZ_MACHINE_ETHICS', ['TECH_COMMERCIAL_SPACEFLIGHT', 'TECH_SPACE_STATIONS'], [('TECH_SUPERCHARGED_CRYSTALLOGRAPHY', 'c')],
  dev="LAYOUT arrow from Machine Ethics (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_PERSONAL_FABRICATION', '107', 19, 'TECH_HZ_MEMORY_PROSTHESES', ['TECH_RAPID_PROTOTYPING', 'TECH_3D_PRINTING'], [('TECH_PLANETARY_ECONOMICS', 'c')],
  dev="LAYOUT arrow from Memory Prostheses (a source the era's last columns allow; the true predecessor is the AND icon); not required by Lunar Manufacturing (column 141): it stands left of or beside the cell")
N('TECH_HZ_DARK_MATTER_SEARCHES', '108', 5, 'TECH_ENVIRONMENTAL_ECONOMICS', ['TECH_COSMOLOGY', 'TECH_HZ_BIG_SCIENCE'], [('TECH_UNIFICATION_PHYSICS', 'c')],
  dev="LAYOUT arrow from Environmental Economics (a source the era's last columns allow; the true predecessor is the AND icon)")
N('TECH_HZ_ARCOLOGY_THEORY', '108', 19, 'TECH_REGENERATIVE_MEDICINE', ['TECH_MEGACITIES', 'TECH_NANO_ARCHITECTURE'], [('TECH_ORGANIC_CITIES', 'c')],
  dev="LAYOUT arrow from Regenerative Medicine (a source the era's last columns allow; the true predecessor is the AND icon); not required by Colony Arcology (column 168): icon would be implied by another round-11 icon")
N('TECH_HZ_ORBITAL_REFUELING', '109+1', 19, 'TECH_CYBERNETICS', ['TECH_HZ_REUSABLE_LAUNCHERS', 'TECH_HZ_IN_SITU_RESOURCES'], [('TECH_KUIPER_BELT_EXPLORATION', 'c')],
  dev="LAYOUT arrow from Cybernetics (a source the era's last columns allow; the true predecessor is the AND icon); required by Kuiper Belt Exploration, which builds on Deep Space Colonies (Deep Space Colonies stands left of or beside the cell, or is full); not required by Deep Space Colonies (column 153): it already shows 4 AND icons; Cycler Orbits is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_EXPLOSIVE_EXCAVATION', '109+2', 1, 'TECH_HZ_IN_SPACE_ASSEMBLY', ['TECH_ASTEROID_MINING', 'TECH_NANOTECHNOLOGY'], [('TECH_ASTEROID_EXTRACTION', 'c')],
  dev="LAYOUT arrow from In-Space Assembly (a source the era's last columns allow; the true predecessor is the AND icon); not required by Planetary Extraction (column 142): it stands left of or beside the cell")
N('TECH_HZ_ANCIENT_DNA', '109+2', 3, 'TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', ['TECH_GENETICS', 'TECH_HZ_RADIOMETRIC_DATING'], [('TECH_ARTIFICIAL_EVOLUTION', 'c')],
  dev="LAYOUT arrow from Post-Quantum Cryptography (a source the era's last columns allow; the true predecessor is the AND icon); required by Artificial Evolution, which builds on De-Extinction through Novo Paleontology; not required by Genomic Encyclopedia (column 128): it stands left of or beside the cell; De-Extinction is a round-7 technology (frozen): it cannot take a new prerequisite; ERA moved INFORMATION -> NANOTECH", era='NANOTECH')
N('TECH_HZ_MICROGRAVITY_FITNESS', '109+2', 5, 'TECH_HZ_IN_SPACE_ASSEMBLY', ['TECH_SPACE_STATIONS', 'TECH_PERSONALIZED_HEALTH'], [('TECH_FRICTIONLESS_FLIGHT', 'c')],
  dev="LAYOUT arrow from In-Space Assembly (a source the era's last columns allow; the true predecessor is the AND icon); required by Frictionless Flight, which builds on Deep Space Colonies through Kuiper Belt Exploration and Astrogation Constellation; not required by Deep Space Colonies (column 153): it already shows 4 AND icons")
N('TECH_HZ_TELEROBOTICS', '109+2', 15, 'TECH_HZ_COMMONS_GOVERNANCE', ['TECH_DISASTER_ROBOTS', 'TECH_LUNAR_BASES'], [('TECH_ORBITAL_MEGASTRUCTURES', 'c')],
  dev="LAYOUT arrow from Commons Governance (a source the era's last columns allow; the true predecessor is the AND icon); required by Orbital Megastructures instead of the frozen round-8 In-Space Assembly, which it builds on; not required by Lunar Manufacturing (column 141): it stands left of or beside the cell; In-Space Assembly is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_LUNAR_LANDING_FIELDS', '109+2', 17, 'TECH_HZ_COMMONS_GOVERNANCE', ['TECH_LUNAR_BASES', 'TECH_HZ_REUSABLE_LAUNCHERS'], [('TECH_PLANETARY_TRADE', 'c')],
  dev="LAYOUT arrow from Commons Governance (a source the era's last columns allow; the true predecessor is the AND icon); required by Planetary Trade, which builds on Lunar Colonization through Planetary Colonization; not required by Lunar Colonization (column 140): it stands left of or beside the cell; not required by Lunar Tourism (column 142): it stands left of or beside the cell")
N('TECH_HZ_DIGITAL_AFTERLIFE', '109+2', 19, 'TECH_HZ_COMMONS_GOVERNANCE', ['TECH_HZ_LANGUAGE_MODELS', 'TECH_VIRTUAL_SOCIETY'], [('TECH_POSTHUMANISM', 'c')],
  dev="LAYOUT arrow from Commons Governance (a source the era's last columns allow; the true predecessor is the AND icon); required by Posthumanism instead of the frozen round-8 Ancestral Reconstruction, which it builds on; Ancestral Reconstruction is a round-8 technology (frozen): it cannot take a new prerequisite")

# --------------------------------------------------------------------------------------------------------------
# TRANSHUMAN
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_LEGGED_ROBOTS', '115', 13, 'TECH_HZ_ARTIFICIAL_MAGNETOSPHERES', ['TECH_MILITARY_ROBOTICS', 'TECH_MICROMECHANICS'], [('TECH_ATOMIC_SCALE_ENGINEERING', 'c')],
  dev="LAYOUT arrow from Artificial Magnetospheres (a source the era's last columns allow; the true predecessor is the AND icon); required by Atomic Scale Engineering, which builds on Subterranean Exploration through Astroecology and Planetary Terraforming; not required by Androids (column 147): it stands left of or beside the cell; not required by Subterranean Exploration (column 161): icon would be implied by another round-11 icon; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_REGOLITH_GLASS', '119', 17, 'TECH_HZ_HABITAT_BIOSECURITY', ['TECH_HZ_IN_SITU_RESOURCES', 'TECH_LUNAR_BASES'], [('TECH_NUCLEAR_PULSE_PROPULSION', 'c')],
  dev="LAYOUT arrow from Habitat Biosecurity (a source the era's last columns allow; the true predecessor is the AND icon); required by Nuclear Pulse Propulsion, which builds on Orbital Megastructures through Asteroid Extraction; not required by Planetary Manufacturing (column 143): it stands left of or beside the cell; not required by Orbital Megastructures (column 157): it stands left of or beside the cell; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_EXTRATERRESTRIAL_SUBMERSIBLES', '119', 19, 'TECH_HZ_VALUE_ALIGNMENT', ['TECH_HZ_OCEAN_WORLDS'], [('TECH_EXTRATERRESTRIAL_AGRICULTURE', 'c')],
  dev="LAYOUT arrow from Value Alignment (a source the era's last columns allow; the true predecessor is the AND icon); required by Extraterrestrial Agriculture, which builds on Abyss Colonization through Gaia Ecology and Closed Ecosystems; not required by Abyss Colonization (column 157): it stands left of or beside the cell")
N('TECH_HZ_SPACEPOWER_DOCTRINE', '120', 15, 'TECH_SUBTERRANEAN_EXPLORATION', ['TECH_HZ_SPACE_DOMAIN_AWARENESS', 'TECH_HZ_SPACE_LAW'], [('TECH_LUNAR_MEGASTRUCTURES', 'c')],
  dev="LAYOUT arrow from Subterranean Exploration (a source the era's last columns allow; the true predecessor is the AND icon); required by Lunar Megastructures, which builds on Planetary Defenses (Planetary Defenses stands left of or beside the cell, or is full); not required by Planetary Defenses (column 161): it stands left of or beside the cell; Orbital Debris Remediation is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_SELF_REPAIRING_MACHINES', '120', 17, 'TECH_SUBTERRANEAN_EXPLORATION', ['TECH_HZ_IN_SPACE_ASSEMBLY', 'TECH_NANOROBOTICS'], [('TECH_NANOTROIDS', 'c')],
  dev="LAYOUT arrow from Subterranean Exploration (a source the era's last columns allow; the true predecessor is the AND icon); required by Nanotroids instead of the frozen round-7 Self-Replicating Machines, which it builds on; Self-Replicating Machines is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_NATURAL_CAPITAL_ACCOUNTS', '121', 1, 'TECH_HZ_INTERSTELLAR_PRECURSORS', ['TECH_ENVIRONMENTAL_ECONOMICS'], [('TECH_PRECISION_SOCIAL_ENGINEERING', 'c')],
  dev="LAYOUT arrow from Interstellar Precursors (a source the era's last columns allow; the true predecessor is the AND icon); required by Precision Social Engineering, which builds on Closed Economies (Closed Economies stands left of or beside the cell, or is full); not required by Closed Economies (column 170): icon would be implied by another round-11 icon")
N('TECH_HZ_ORBITAL_REFLECTORS', '121', 15, 'TECH_MOLECULAR_SCANNING', ['TECH_PHOTONIC_SATELLITES'], [('TECH_CLOSED_ECONOMIES', 'c')],
  dev="LAYOUT arrow from Molecular Scanning (a source the era's last columns allow; the true predecessor is the AND icon); required by Closed Economies, which builds on Planetary Terraforming (Planetary Terraforming stands left of or beside the cell, or is full); not required by Planetary Terraforming (column 169): it already shows 4 AND icons")
N('TECH_HZ_INTERGENERATIONAL_REPRESENTATION', '122+1', 1, 'TECH_NUCLEAR_PULSE_PROPULSION', ['TECH_HZ_EXISTENTIAL_RISK_STUDIES', 'TECH_SOCIAL_CALCULUS'], [('TECH_PRECISION_SOCIAL_ENGINEERING', 'c')],
  dev="LAYOUT arrow from Nuclear Pulse Propulsion (a source the era's last columns allow; the true predecessor is the AND icon); required by Precision Social Engineering instead of the frozen round-8 Weighted Representation, which it builds on; Weighted Representation is a round-8 technology (frozen): it cannot take a new prerequisite; Millennial Institutions is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_SPACE_SETTLEMENT_DESIGN', '122+1', 5, 'TECH_PLANETARY_MEGASTRUCTURES', ['TECH_HZ_SPIN_GRAVITY'], [('TECH_COLONY_ARCOLOGY', 'c')],
  dev="LAYOUT arrow from Planetary Megastructures (a source the era's last columns allow; the true predecessor is the AND icon); not required by Deep Space Colonies (column 153): it stands left of or beside the cell; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_DIGITAL_STATEHOOD', '122+1', 9, 'TECH_HZ_MERCURY_DISASSEMBLY', ['TECH_HZ_E_GOVERNMENT', 'TECH_HZ_DISTRIBUTED_LEDGERS'], [('TECH_DATA_ARCHIVAL', 'c')],
  dev="LAYOUT arrow from Mercury Disassembly (a source the era's last columns allow; the true predecessor is the AND icon); required by Data Archival, which builds on Deep-Time Archives through Cosmic Perspective; not required by Cybersocial Integration (column 149): it stands left of or beside the cell; Deep-Time Archives is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_LIFE_SUPPORT_RIGHTS', '122+1', 11, 'TECH_EXTRATERRESTRIAL_AGRICULTURE', ['TECH_HZ_CLOSED_ECOSYSTEMS', 'TECH_HZ_SPACE_LAW'], [('TECH_ARTIFICIAL_PLANETS', 'c')],
  dev="LAYOUT arrow from Extraterrestrial Agriculture (a source the era's last columns allow; the true predecessor is the AND icon); required by Artificial Planets, which builds on Worldship Societies through Planet Engineering; not required by Colony Governance (column 171): it is optional for Kardashev Ascension; Worldship Societies is a round-8 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_GENE_DRIVES', '122+1', 13, 'TECH_EXTRATERRESTRIAL_AGRICULTURE', ['TECH_GENE_ENHANCEMENT', 'TECH_HZ_REWILDING'], [('TECH_ASTROECOLOGY', 'c')],
  dev="LAYOUT arrow from Extraterrestrial Agriculture (a source the era's last columns allow; the true predecessor is the AND icon); required by Astroecology instead of the frozen round-8 Assisted Migration, which it builds on; Habitat Biosecurity is a round-8 technology (frozen): it cannot take a new prerequisite; Assisted Migration is a round-8 technology (frozen): it cannot take a new prerequisite; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_STATION_FESTIVALS', '122+1', 15, 'TECH_EXTRATERRESTRIAL_AGRICULTURE', ['TECH_DEEP_SPACE_COLONIES', 'TECH_HZ_COGNITIVE_SCIENCE'], [('TECH_PLANET_SCANNING', 'c')],
  dev="LAYOUT arrow from Extraterrestrial Agriculture (a source the era's last columns allow; the true predecessor is the AND icon); required by Planet Scanning, which builds on Generation Ships through Planet Scouting; Worldship Societies is a round-8 technology (frozen): it cannot take a new prerequisite; Generation Ships is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_HABITAT_AQUACULTURE', '122+2', 1, 'TECH_HZ_SPACE_SETTLEMENT_DESIGN', ['TECH_HZ_SPIN_GRAVITY', 'TECH_AQUACULTURE'], [('TECH_ANTIMATTER_PRODUCTION', 'c')],
  dev="LAYOUT arrow from Space Settlement Design (a source the era's last columns allow; the true predecessor is the AND icon); required by Antimatter Production, which builds on Extraterrestrial Agriculture through Galactic Lifestyle; not required by Extraterrestrial Agriculture (column 164): it stands left of or beside the cell; Closed Ecosystems is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_SPACEBORN_CHILDHOOD', '122+2', 5, 'TECH_HZ_SPACE_SETTLEMENT_DESIGN', ['TECH_HZ_SPIN_GRAVITY'], [('TECH_ECOSYNTHESIS', 'c')],
  dev="LAYOUT arrow from Space Settlement Design (a source the era's last columns allow; the true predecessor is the AND icon); required by Ecosynthesis, which builds on Generation Ships through Embryo Colonization; not required by Deep Space Colonies (column 153): it stands left of or beside the cell; Generation Ships is a round-7 technology (frozen): it cannot take a new prerequisite; ERA moved NANOTECH -> TRANSHUMAN", era='TRANSHUMAN')
N('TECH_HZ_FOUNDER_POPULATIONS', '122+2', 11, 'TECH_HZ_LIFE_SUPPORT_RIGHTS', ['TECH_DEEP_SPACE_COLONIES', 'TECH_HZ_GENE_BANKS'], [('TECH_ASTROENGINEERING', 'c')],
  dev="LAYOUT arrow from Life-Support Rights (a source the era's last columns allow; the true predecessor is the AND icon); required by Astroengineering, which builds on Worldship Societies through Planet Engineering; Worldship Societies is a round-8 technology (frozen): it cannot take a new prerequisite; Generation Ships is a round-7 technology (frozen): it cannot take a new prerequisite")
N('TECH_HZ_EXTREMOPHILE_ENGINEERING', '122+2', 13, 'TECH_HZ_GENE_DRIVES', ['TECH_DESIGNER_MICROBIOLOGY', 'TECH_ASTROBIOLOGY'], [('TECH_ATOMIC_SCALE_ENGINEERING', 'c')],
  dev="LAYOUT arrow from Gene Drives (a source the era's last columns allow; the true predecessor is the AND icon); required by Atomic Scale Engineering, which builds on Ecopoiesis through Astroecology and Planetary Terraforming; Ecopoiesis is a round-8 technology (frozen): it cannot take a new prerequisite")

# --------------------------------------------------------------------------------------------------------------
# STELLAR
# --------------------------------------------------------------------------------------------------------------
N('TECH_HZ_COLONY_DIALECTS', '126', 19, 'TECH_HZ_LIVING_HERITAGE', ['TECH_DEEP_SPACE_COLONIES', 'TECH_HZ_INTERPLANETARY_INTERNET'], [('TECH_PLANET_CRACKING', 'c')],
  dev="LAYOUT arrow from Living Heritage (a source the era's last columns allow; the true predecessor is the AND icon); required by Planet Cracking, which builds on Cultural Evolution through Cosmic Perspective; not required by Cultural Evolution (column 171): icon would be implied by another round-11 icon; not required by Astroanthropology (column 176): it is optional for Kardashev Ascension")
N('TECH_HZ_HYPERTELESCOPES', '131', 17, 'TECH_PLANET_SCOUTING', ['TECH_HZ_EXO_EARTH_IMAGING', 'TECH_HZ_IN_SPACE_ASSEMBLY'], [('TECH_PLANET_SCANNING', 'c')],
  dev="LAYOUT arrow from Planet Scouting (a source the era's last columns allow; the true predecessor is the AND icon); required by Planet Scanning, which builds on Gravitational Lensing through Planet Scouting; Gravitational Lensing is a round-7 technology (frozen): it cannot take a new prerequisite; ERA moved TRANSHUMAN -> STELLAR", era='STELLAR')
