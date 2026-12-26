# -*- coding: utf-8 -*-
"""place_r11_ovr.py - the round-11 architect's HAND DECISIONS for place_r11.py (which regenerates weave_src_r11.py).

NEW_COLS  round-11 inserted columns: (OLD column after which, note) - era ends only (31 40 49 60 70 85 98 109 122)
SPARES    `spare` draft rows that are placed (to fill a new column or give a thread back a technology)
DROP      `must` rows that are not placed (each with its reason in the report)
OVR       per Type: eras [list] (allowed eras, first = preferred), ors [(name, why)] (hand-vetted arrow sources: the
          source came before the technology in history and the sentence connects them), or / and (replace the
          draft's prerequisites), drop_pre, and_extra, to (replace the draft's dependents), drop_to, extra_to,
          cells [(slot, row)], col (slot), prio (placing order, default 50), dev (reason text for the dependents)
Geometry (learned 2026-11-28): an arrow runs along the source's row for the first half of its span and along the
target's row for the second half, with a vertical run between; inside an era nearly every column is full, so a
round-11 column at an era end is fed from the column directly left of it (or along a free row).
"""

NEW_COLS = [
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
    # INFORMATION and NANOTECH ends: none - any column there makes the frozen gateway arrows into Nanotech / Transhuman
    # Lifestyle pass through round-8 cells (explore_colcount.py)
    (122, 'TRANSHUMAN: room at the end of the era'),
    (122, 'TRANSHUMAN: second round-11 column at the end of the era'),
]

AUTO_ERAS = False         # era moves only where OVR says so (each one judged by hand)
AUTO_SIBLING = False
AUTO_BRIDGE = False       # every arrow is the draft's own (from / also) or a hand-vetted source (ors)
FALLBACK_SPAN = 16
BRIDGE_DEPTHS = ((1, 110),)
FALLBACK_DEPTHS = (1,)
SPARES = set()
DROP = set()
OVR = {}


def O(t, **kw):
    OVR['TECH_HZ_' + t] = kw


# ---- ANCIENT (cells 33:1,7,19 and the new column 34; sources: column 32 into 33, round 8's column 33 into 34) ------
O('PASTORAL_NOMADISM', ors=[('TECH_HZ_CENSUS', 'the herds were counted as wealth: Egypt dated its years by the royal '
                             'count of the herds (Palermo Stone), and the steppe herders reckoned wealth the same way')])
O('DAUGHTER_COLONIES', ors=[('TECH_HZ_FORTIFICATION', 'a colony began with a wall: the founder (oikist) laid out a '
                             'fortified town, as walled towns had been built since Jericho')])
O('GOLDSMITHING', ors=[('Monarchy', 'gold was the kings\' metal: the royal tombs of Ur (c. 2600 BC) and the palace '
                        'workshops of Egypt kept the goldsmiths')])
O('NEW_YEAR_FESTIVALS', ors=[('TECH_HZ_EPIC_POETRY', 'the Babylonian creation epic, Enuma Elish, was recited before '
                              'the god on the fourth day of the Akitu new-year festival')],
  to=['Calendar (TECH_CALENDAR)'],
  dev='required by Calendar: the new-year festival opened the year that the calendar counted (Monarchy, the draft\'s '
      'dependent, stands left of every free cell)')
O('FISH_SALTING', eras=['ANCIENT'], ors=[('Cloud Patterns', 'fish were split and dried by sun and wind on the shore, '
                                          'work that waited on the weather the fishers read')],
  to=['Ship Building (TECH_SHIP_BUILDING)'],
  dev='ERA moved from Classical to Ancient: salted and dried fish were made in Old Kingdom Egypt (tomb scenes of the '
      '3rd millennium BC) and in the Phoenician salteries of Gadir before the Classical era; required by Ship Building: '
      'salt fish was the sailor\'s store that kept on a voyage (Famine Relief, the draft\'s dependent, is a frozen '
      'round-8 technology)')
O('CAMEL_SADDLES', eras=['ANCIENT'], ors=[('TECH_HZ_PERFUMERY', 'the frankincense and myrrh of the temple perfumers '
                                           'came up from South Arabia on the camel caravans')],
  dev='ERA moved from Classical to Ancient: the incense road ran on domesticated camels from about 1000 BC, the first '
      'saddles being the South Arabian ones; there the draft\'s dependent Spice Trade can require it')

# ---- CLASSICAL (one new column, 46; interior cells 40:1 41:3 43:17 44:1,11,17 45:1,7,11,13,15) --------------------
O('STAR_CATALOGUES', cells=[(40, 1)],
  ors=[('TECH_HZ_GEOGRAPHY', 'Hipparchus, who catalogued about 850 stars (c. 129 BC), also wrote Against the Geography of '
                             'Eratosthenes and fixed places on the earth by latitude as he fixed the stars')])
O('MIXED_CONSTITUTION', ors=[('TECH_HZ_HISTORIOGRAPHY', 'Polybius set out the mixed constitution of Rome in book 6 of '
                              'his Histories (c. 150 BC): the theory came from a historian')])
O('CIVIC_FESTIVALS', ors=[('Aesthetics', 'the festival was the city\'s showcase of beauty: the Panathenaic procession is '
                           'the frieze of the Parthenon')],
  to=['Musical Notation (TECH_MUSICAL_NOTATION)'],
  dev='required by Musical Notation: the Delphic Hymns, the longest notated music of antiquity, were written for the '
      'Athenian festival procession to Delphi (138 and 128 BC); Drama stands beside the free cells')
O('MILITARY_TREATISES', ors=[('Machinery', 'the siege engineers wrote the first technical manuals of war: Philo of '
                              'Byzantium on artillery (c. 200 BC), Vitruvius\' book 10 on war machines')])
O('MAUSOLEA', ors=[('Mosaic Working', 'the mausoleum was a picture-house of the dead: pebble mosaics are older than '
                    'Halicarnassus, and the mosaics of Galla Placidia\'s mausoleum (c. 425) are its most famous')])
O('ARTIFICIAL_HARBORS', ors=[('Canal Systems', 'harbour and canal were one engineering: Trajan\'s harbour at Portus was '
                              'joined to the Tiber by canals (c. 112)')],
  to=['Cartography (TECH_CARTOGRAPHY)'],
  dev='required by Cartography: the portolan charts were sailing directions from harbour to harbour (Famine Relief, '
      'the draft\'s dependent, is a frozen round-8 technology; Guilds, which builds on it, is full)')
O('COLLEGIA', ors=[('TECH_HZ_FAMINE_RELIEF', 'Rome\'s grain supply was carried and baked by its colleges: the '
                    'shippers (navicularii) and bakers (pistores) of the annona')])
O('MARKET_WARDENS', ors=[('TECH_HZ_FAMINE_RELIEF', 'Athens chose grain wardens (sitophylakes) beside its market '
                          'wardens (agoranomoi) to keep bread within the people\'s reach')],
  extra_to=['Charters (TECH_CHARTERS)'],
  dev='Charters: the medieval market charter granted a town its market together with the officers who kept it, the '
      'heirs of the agoranomoi and aediles')
O('ALMSGIVING', ors=[('TECH_HZ_FAMINE_RELIEF', 'the bishops took over the city\'s care of the hungry: Christian alms '
                      'grew beside the public grain dole')])
O('CATACOMB_BURIAL', ors=[('Paved Roads', 'Roman law put the dead outside the walls, along the roads: the catacombs '
                           'line the Via Appia')],
  to=['Papacy (TECH_PAPACY)'],
  dev='required by Papacy: the Crypt of the Popes in the catacomb of Callixtus held the 3rd-century bishops of Rome, '
      'and the cult of the martyrs\' graves made papal Rome (Christianity is optional, Pilgrimage frozen)')
O('LEXICOGRAPHY', ors=[('Poetry', 'the first Greek word lists explained the rare words of Homer and the poets '
                        '(Zenodotus, Aristophanes of Byzantium)')],
  to=['Printing Press (TECH_PRINTING_PRESS)'],
  dev='required by Printing Press: the Catholicon, a Latin dictionary of 1286, was printed at Mainz in 1460 among the '
      'first printed books (Translation Movement, the draft\'s dependent, is a frozen round-8 technology)')
O('AUTOMATA', ors=[('Waterwheels', 'Philo of Byzantium, who first described a water wheel (c. 250 BC), drove automata '
                    'with water, as Heron did after him')],
  to=['Clockworks (TECH_CLOCKWORKS)'],
  dev='required by Clockworks: al-Jazari\'s castle clock (1206) and the Strasbourg cock (1354) are automata; Machinery '
      'stands beside the free cells')
O('GYMNASIA', ors=[('Sanitation', 'the gymnasium had the first Greek public baths: the washing rooms of the palaestra')],
  to=['Education (TECH_EDUCATION)'],
  dev='required by Education: the Hellenistic gymnasium was the city\'s school, and Plato\'s Academy and Aristotle\'s '
      'Lyceum were gymnasia (Academies is a frozen round-7 technology)')
O('COURT_CEREMONIAL', ors=[('Poetry', 'ceremony was a performance of praise: court poets sang for kings from Pindar to '
                            'the panegyrists of the emperors')])
O('MIDWIFERY', eras=['CLASSICAL'],
  ors=[('TECH_HZ_NATURAL_HISTORY', 'Soranus of Ephesus wrote his book for midwives (2nd century) on the study of '
                                   'generation that began with Aristotle\'s History of Animals')],
  to=['Anatomy (TECH_ANATOMY)'],
  dev='ERA moved from Ancient to Classical: the midwife as a trained practitioner with a written manual is Hippocratic '
      'and Roman (Soranus); no Ancient cell has a source of medicine; required by Anatomy: the dissections of Salerno '
      'and Padua studied the womb the midwives\' manuals described (Ancient Medicine stands left of every free cell)')

# ---- MEDIEVAL (cells 49:19 52:1 56:11,13 58:1,5,15,17,19 + new columns 59, 60) -------------------------------------
O('THING_ASSEMBLIES', cells=[(49, 19)])
O('FIRE_LANCES', cells=[(52, 1)])
O('FOUNDLING_HOSPITALS', ors=[('Perspective', 'Brunelleschi, who showed linear perspective (c. 1415), designed the '
                               'Ospedale degli Innocenti (1419) for the silk guild')],
  to=['Humanism (TECH_HUMANISM)'],
  dev='required by Humanism: the Innocenti was the first building of the humanist Renaissance in Florence (Public '
      'Museums and Pedagogy are frozen technologies whose core successors lie beyond reach)')
O('PORCELAIN_MAKING', ors=[('Crucible Steel', 'true porcelain needs a kiln near 1,300 degrees, the high-temperature '
                            'furnace craft that also made crucible steel')])
O('ORDERS_OF_KNIGHTHOOD', ors=[('Tournaments', 'the Order of the Garter (1348) was founded at a feast of the Windsor '
                                'tournaments, as the knights\' orders grew from the companies of the lists')])
O('ENAMELLING', ors=[('Tournaments', 'tournament heraldry was shown in enamel: the enamel of Geoffrey Plantagenet\'s '
                      'tomb (c. 1151) bears the earliest painted arms')],
  to=['Free Artistry (TECH_FREE_ARTISTRY)'],
  dev='required by Free Artistry: the painted enamels of Limoges (Leonard Limosin, 1530s) were court art of the French '
      'Renaissance; Heraldry and Stained Glass stand left of every free cell')
O('CARNIVAL_SEASON', ors=[('TECH_HZ_SUGAR_REFINING', 'the first confetti were the sugared almonds (comfits) thrown in '
                           'the Italian carnival processions')])
O('CORONATION_RITES', ors=[('TECH_HZ_CHANCERY', 'the coronation orders (ordines) were written and kept by the royal '
                            'clerks, from Pepin\'s anointing (751) on')],
  drop_to=['Parliaments (TECH_PARLIAMENTS)'])
O('NAKED_EYE_OBSERVATORIES', ors=[('TECH_HZ_TRANSLATION_MOVEMENT', 'al-Mamun\'s observatories at Baghdad and Damascus '
                                   '(828-833) tested the translated Almagest')])
O('FREE_COMPANIES', ors=[('TECH_HZ_CASTLE_BUILDING', 'the routiers lived by seizing castles and holding the country '
                          'round them to ransom')])
O('FRONTIER_SETTLEMENT', ors=[('TECH_HZ_CASTLE_BUILDING', 'the frontier was held by castles: Castile took its name from '
                               'them, and the Teutonic Order\'s castles carried the settlement east')],
  to=['Corporation (TECH_CORPORATION)'],
  dev='required by Corporation: the chartered companies planted settlers as the locators had - the Virginia Company '
      '(1606); Charters stands left of every free cell')
O('PLANNED_TOWNS', ors=[('TECH_HZ_CASTLE_BUILDING', 'castle and planned town were built together: Edward I\'s Conwy and '
                         'Caernarfon (1280s) and the fortified bastides')],
  to=['Corporation (TECH_CORPORATION)'],
  dev='required by Corporation: the companies laid out their colonial towns on the planned grid - the VOC\'s Batavia '
      '(1619); Colonialism already shows four AND icons')
O('TRADE_FAIRS', ors=[('TECH_HZ_CHANCERY', 'the chancery of the counts of Champagne issued the safe-conducts that '
                       'brought the merchants to the fairs')],
  to=['Stock Brokering (TECH_STOCK_BROKERING)'],
  dev='required by Stock Brokering: the Antwerp exchange (1531) was a fair made permanent; Charters and Banking stand '
      'left of or beside the free cells')
O('PIOUS_ENDOWMENTS', ors=[('TECH_HZ_CHANCERY', 'an endowment was a sealed deed of gift, written by the clerks of a '
                            'chancery')],
  to=['Jurisprudence (TECH_JURISPRUDENCE)'],
  dev='required by Jurisprudence: the law of trusts and foundations (the Statute of Charitable Uses, 1601) grew from '
      'the law of waqf, chantry and college endowments; Education stands beside the free cells')
O('MERCHANT_COURIERS', ors=[('TECH_HZ_CHANCERY', 'the royal chanceries kept the first regular messengers; the merchant '
                             'courier companies of Florence (the scarsella, 1357) copied them')],
  to=['Stock Brokering (TECH_STOCK_BROKERING)'],
  dev='required by Stock Brokering: the exchanges of Antwerp and Amsterdam priced goods on the news the couriers '
      'brought (Bills of Exchange is a frozen round-7 technology; Banking stands beside the free cells)')
O('INGENIOUS_DEVICES', ors=[('TECH_HZ_TRANSLATION_MOVEMENT', 'the Banu Musa built their Book of Ingenious Devices (850) '
                             'in Baghdad\'s House of Wisdom on the translated Hero and Philo')],
  to=['Patent Rights (TECH_PATENT_RIGHTS)'],
  dev='required by Patent Rights: the Venetian patent statute of 1474 protected "new and ingenious devices"; '
      'Clockworks stands left of every free cell')
O('ARSENAL_PRODUCTION', ors=[('Compass', 'the Arsenal of Venice built the galleys of the compass-sailing Venetian fleets')])
O('HERRING_FISHERY', ors=[('Compass', 'the herring busses fished far out in the North Sea, steering by compass'),
                          ], and_extra=['TECH_HZ_FISH_SALTING'],
  extra_to=['Naval Tactics (TECH_NAVAL_TACTICS)'],
  dev='Naval Tactics: the herring fleets were the nursery of seamen of the Dutch navy that fought the Anglo-Dutch '
      'wars (Mercantilism, the draft\'s dependent, already shows four AND icons)')
O('PIKE_SQUARES', ors=[('TECH_HZ_FREE_COMPANIES', 'the pike square became the mercenaries\' trade: the Swiss companies '
                        'and the Landsknechte (1487) sold it across Europe')])
O('BARBERING', ors=[('Anatomy', 'the barber-surgeons were taught anatomy: their London company (1540) was given four '
                     'bodies a year to dissect')])


def P(t, **kw):
    """amend an entry (cell plans, priorities, revised sources)"""
    OVR.setdefault('TECH_HZ_' + t, {}).update(kw)


# ---- cell plans (live columns under NEW_COLS above), revised 2026-11-28 after the first runs ------------------------
# CLASSICAL: 40:1 Star, 41:3 Mixed, 43:17 Festivals, 44:1 Mausolea, 44:11 Treatises, 44:17 Harbors, 45:1,7,11,13,15
# (Lexicography, Court, Midwifery, Automata, Collegia), new column 46 fed by Collegia and Memory Arts
P('STAR_CATALOGUES', prio=10)
P('MIXED_CONSTITUTION', prio=10, cells=[(41, 3)])
P('CIVIC_FESTIVALS', prio=10, cells=[(43, 17)])
P('MAUSOLEA', prio=10, cells=[(44, 1)])
P('MILITARY_TREATISES', prio=10, cells=[(44, 11)])
P('ARTIFICIAL_HARBORS', prio=10, cells=[(44, 17)])
P('MIDWIFERY', prio=10, cells=[(45, 11)])
P('AUTOMATA', prio=10, cells=[(45, 13)])
P('COLLEGIA', prio=10, cells=[(45, 15)])
P('LEXICOGRAPHY', prio=20, col='40+')
P('COURT_CEREMONIAL', prio=20, col='40+')
P('GYMNASIA', prio=30, col='40+2',
  ors=[('TECH_HZ_MEMORY_ARTS', 'the gymnasium was the school of the young: rhetoric, with its art of memory, was taught '
                               'there beside athletics')])
P('CATACOMB_BURIAL', prio=30, col='40+2',
  ors=[('TECH_HZ_COLLEGIA', 'Rome\'s Christians held their cemeteries as a burial college (collegium funeraticium), '
                            'the legal form of the catacombs\' owners')])
P('ALMSGIVING', prio=30, col='40+2',
  ors=[('TECH_HZ_COLLEGIA', 'Tertullian (Apology 39, c. 197) compares the Christians\' monthly gift to a common chest, '
                            'spent on the poor and their burial, with the chests of the colleges')])
P('MARKET_WARDENS', prio=30, col='40+2',
  ors=[('TECH_HZ_COLLEGIA', 'the market officials, the aediles, licensed and policed the trade colleges of the Roman '
                            'market')])
# MEDIEVAL: 49:19 Thing, 52:1 Fire Lances (Alchemy), 55:11 Foundling, 55:13 Porcelain, round 8's column 57 (1, 5, 15, 17,
# 19), new columns 58 (fed by Castle Building, Cryptanalysis and the round-11 techs of 57) and 59
P('THING_ASSEMBLIES', prio=10, cells=[(48, 19), (49, 19)])
P('FIRE_LANCES', prio=10, cells=[(51, 1), (52, 1)])
P('FOUNDLING_HOSPITALS', prio=10, cells=[(55, 11)])
P('PORCELAIN_MAKING', prio=10, cells=[(55, 13)])
P('CARNIVAL_SEASON', prio=10, cells=[(57, 1)],
  ors=[('Tournaments', 'the carnival had its jousts: Florence\'s carnival tournaments and Nuremberg\'s Schembartlauf'),
       ('TECH_HZ_SUGAR_REFINING', 'the first confetti were the sugared almonds (comfits) thrown in the Italian carnival '
                                  'processions')])
P('ARSENAL_PRODUCTION', prio=10, cells=[(57, 5)])
P('PIOUS_ENDOWMENTS', prio=10, cells=[(57, 15)])
P('NAKED_EYE_OBSERVATORIES', prio=10, cells=[(57, 17)])
P('CORONATION_RITES', prio=10, cells=[(57, 19)])
P('ORDERS_OF_KNIGHTHOOD', prio=20, col='49+2',
  ors=[('TECH_HZ_CASTLE_BUILDING', 'the crusading orders held the great castles - the Hospitallers\' Krak des '
                                   'Chevaliers - before the kings founded their own orders of knighthood (Garter, 1348)')])
P('FREE_COMPANIES', prio=20, col='49+2')
P('FRONTIER_SETTLEMENT', prio=20, col='49+2')
P('PLANNED_TOWNS', prio=20, col='49+2')
P('MERCHANT_COURIERS', prio=20, cells=[(58, 13)],
  ors=[('TECH_HZ_CRYPTANALYSIS', 'merchant and state letters travelled in cipher, read and broken since al-Kindi '
                                 '(9th century); the courier companies carried them')])
P('ENAMELLING', prio=20, cells=[(58, 19)],
  ors=[('TECH_HZ_CORONATION_RITES', 'the crowns of coronation were the enamellers\' masterpieces: the Holy Crown of '
                                     'Hungary bears Byzantine enamel plaques')])
P('HERRING_FISHERY', prio=20, cells=[(58, 1)],
  ors=[('TECH_HZ_CARNIVAL_SEASON', 'the herring was the fish of Lent, the fast that the carnival ended: Bruegel\'s Lent '
                                   'holds out herrings to Carnival (1559)')])
P('INGENIOUS_DEVICES', prio=20, cells=[(58, 17)],
  ors=[('TECH_HZ_NAKED_EYE_OBSERVATORIES', 'the Banu Musa worked in al-Mamun\'s Baghdad, whose astronomers built the '
                                           'observatory of 828; their Book of Ingenious Devices followed (850)')])
P('TRADE_FAIRS', prio=30, col='49+3',
  ors=[('TECH_HZ_HERRING_FISHERY', 'the Scania Market, the herring fair of the Hanse at Skanor (12th-15th centuries), '
                                   'was the greatest fair of the north')])
P('PIKE_SQUARES', prio=30, col='49+3')
P('BARBERING', prio=30, col='49+3')
# revision 2: 43:17 must stay empty for the arrows behind it - Midwifery takes it, Festivals go to 44:17 (Floristry),
# Harbors hang from Famine Relief (the grain fleet), Carnival is required by Team Sports
P('MIDWIFERY', prio=10, cells=[(43, 17)])
P('CIVIC_FESTIVALS', prio=10, cells=[(44, 17)],
  ors=[('Floristry', 'the festival crowned its victors and decked its altars and processions with wreaths and garlands')],
  to=['Tournaments (TECH_TOURNAMENTS)'],
  dev='required by Tournaments: the city\'s festival games lived on in the jousts and races of the medieval civic '
      'feasts, the palio of Siena among them; Drama and Musical Notation stand left of or beside the free cells')
P('ARTIFICIAL_HARBORS', prio=10, cells=[(45, 11)],
  ors=[('TECH_HZ_FAMINE_RELIEF', 'Claudius built the harbour of Portus (42-64) to land the grain fleet of the annona, '
                                 'Rome\'s public grain supply')])
P('CARNIVAL_SEASON', to=['Team Sports (TECH_TEAM_SPORTS)'],
  dev='required by Team Sports: Florence\'s calcio was the carnival game, played in the carnival season (the match of '
      'the siege, 17 February 1530); Opera is a frozen round-7 technology')
P('HERRING_FISHERY', prio=15)
P('CIVIC_FESTIVALS', ors=[('Weather Lore', 'the festivals kept the farmer\'s year: Hesiod\'s Works and Days (c. 700 BC) '
                                           'ties the seasons\' work and feasts to the signs of the weather')])
# revision 3 (implied-icon guard): Spice Trade carries round 7's Caravan Trade icon, Geocentrism round 7's Geography
P('CAMEL_SADDLES', drop_pre=['Caravan Trade (TECH_HZ_CARAVAN_TRADE)'],
  dev='Caravan Trade is no AND icon: Spice Trade, which it requires, already shows it as round 7 placed it')
P('STAR_CATALOGUES', to=['Astrolabe (TECH_ASTROLABE)'],
  dev='required by Astrolabe: the star pointers of the astrolabe\'s rete were set from catalogued star positions '
      '(Ptolemy\'s catalogue, after Hipparchus); Geocentrism already shows round 7\'s Geography, which this arrow '
      'would make an implied icon')
# revision 4: Camel Saddles' arrow (its only prerequisite is now the source itself)
P('CAMEL_SADDLES', **{'or': 'TECH_HZ_PERFUMERY', 'and': [], 'drop_pre': [],
                      'dev': 'ERA moved from Classical to Ancient: the incense road ran on domesticated camels from about '
                             '1000 BC, the first saddles being the South Arabian ones; arrow from Perfumery: the '
                             'frankincense and myrrh of the temple perfumers came up from South Arabia on the camel '
                             'caravans; Caravan Trade is no AND icon: Spice Trade, which requires this, already shows it'})

# ---- MEDIEVAL, continued: 15th-century rows of the draft's Renaissance move here (ERA -1), fed by the round-11 chain
P('PLANNED_TOWNS', prio=30, col='49+3',
  ors=[('TECH_HZ_FRONTIER_SETTLEMENT', 'the settlement of the frontier founded planned towns: the gridded towns of the '
                                       'German east under Lubeck and Magdeburg law and the bastides of the south')])
MED = 'ERA moved from Renaissance to Medieval: '
O('CANNON_FOUNDING', eras=['MEDIEVAL'], prio=20, cells=[(58, 5)],
  ors=[('TECH_HZ_ARSENAL_PRODUCTION', 'the Arsenal of Venice cast bronze guns for its galleys from the 15th century')],
  dev=MED + 'bronze guns were cast by the bell-founders from the 1370s; Mons Meg (1449) and the Dardanelles gun (1464) '
      'are 15th-century pieces')
O('CAMERA_OBSCURA', eras=['MEDIEVAL'], prio=20, cells=[(58, 15)],
  ors=[('TECH_HZ_NAKED_EYE_OBSERVATORIES', 'the astronomers watched eclipses of the Sun in the pinhole camera: Levi ben '
                                           'Gershon in the 1330s, Gemma Frisius in 1544')],
  dev=MED + 'Ibn al-Haytham described the camera obscura about 1020, and astronomers used it from the 14th century')
O('GEM_CUTTING', eras=['MEDIEVAL'], prio=30, cells=[(59, 19)],
  ors=[('TECH_HZ_ENAMELLING', 'gem cutting grew in the goldsmiths\' and enamellers\' workshops that set the stones')],
  to=['Divine Right (TECH_DIVINE_RIGHT)'],
  dev=MED + 'the facet cutting of diamonds spread in the 15th century (Bruges, Paris, Venice); required by Divine Right: '
      'the regalia of the absolute monarchs - the Sancy and Regent diamonds of the French crown - were cut stones '
      '(Marine Chronometer, the draft\'s dependent, is a frozen round-7 technology that no core technology requires)')
O('SALT_COD_TRADE', eras=['MEDIEVAL'], prio=30, col='49+3',
  ors=[('TECH_HZ_HERRING_FISHERY', 'the Hanse sold the Bergen stockfish beside the Scania herring')],
  dev=MED + 'the stockfish trade of Bergen was a Hanseatic staple from the 13th century, and Basque and Bristol '
      'fishermen were taking cod off Newfoundland by about 1500')
O('PUBLIC_POST', eras=['MEDIEVAL'], prio=30, col='49+3',
  ors=[('TECH_HZ_MERCHANT_COURIERS', 'the Taxis post (from 1490) was a courier company turned into a public service')],
  dev=MED + 'the imperial post of the Taxis family began in 1490 and was opened to private letters early in the 16th '
      'century')
O('DIVING_BELL', eras=['MEDIEVAL'], prio=30, col='49+3',
  ors=[('TECH_HZ_INGENIOUS_DEVICES', 'the engineers\' books of devices drew the first diving gear - Konrad Kyeser\'s '
                                     'Bellifortis, 1405')],
  dev=MED + 'divers and diving hoods appear in the engineers\' manuscripts of the 15th century (Kyeser, Taccola); '
      'Guglielmo de Lorena dived in a bell at Lake Nemi in 1535')
O('DENTISTRY', eras=['MEDIEVAL'], prio=40, col='49+4',
  ors=[('TECH_HZ_BARBERING', 'teeth were drawn by the barbers and barber-surgeons')],
  dev=MED + 'Guy de Chauliac\'s Chirurgia magna (1363) describes dental instruments and the dentator; Fauchard (1728) '
      'later made a profession of it')
O('OBSTETRICS', eras=['MEDIEVAL'], prio=40, col='49+4', and_extra=['TECH_HZ_MIDWIFERY'],
  ors=[('TECH_HZ_BARBERING', 'the barber-surgeon Ambroise Pare revived the turning of the child in the womb (podalic '
                             'version, 1549)')],
  dev=MED + 'Eucharius Roesslin\'s Rosegarden for midwives (1513) was the first printed obstetric book; Midwifery is an '
      'AND icon (the midwives\' craft)')
O('PUTTING_OUT_SYSTEM', eras=['MEDIEVAL'], prio=40, col='49+4',
  ors=[('TECH_HZ_TRADE_FAIRS', 'the cloth of the Flemish and Florentine putting-out merchants was sold at the Champagne '
                               'fairs')],
  to=['Labor Unions (TECH_LABOR_UNIONS)'],
  dev=MED + 'the wool merchants of Florence and Flanders put out spinning and weaving to home workers in the 13th-14th '
      'centuries (the Ciompi revolt, 1378); required by Labor Unions: the weavers of the putting-out trades formed '
      'the first combinations (Industrial Lifestyle, the draft\'s dependent, is an era gateway; Jacquard Loom frozen)')
O('PRICE_THEORY', eras=['MEDIEVAL'], prio=40, col='49+4',
  ors=[('TECH_HZ_TRADE_FAIRS', 'the scholastics\' just price was the price of the open market and the fair')],
  drop_to=['Mercantilism (TECH_MERCANTILISM)'],
  dev=MED + 'Nicole Oresme\'s treatise on money (c. 1360) and the scholastic debate on the just price are medieval; '
      'Mercantilism already shows four AND icons')
O('DIASPORAS', eras=['MEDIEVAL'], prio=40, col='49+4',
  ors=[('TECH_HZ_TRADE_FAIRS', 'the Jewish, Lombard and Cahorsin merchants of the fairs were trading diasporas')],
  dev=MED + 'the trading diasporas - the Radhanites, the Geniza merchants of Cairo, the Armenians - and the Sephardic '
      'dispersal of 1492 are medieval')

# ---- RENAISSANCE: interior cells 53+:1 55+:3,19 56:1,7,17,19 57:19 60:3 60+1:3,5,13,15, new columns 60+2..60+4 ----
P('PARISH_REGISTERS', prio=10, cells=[('53+', 1)],
  ors=[('Jurisprudence', 'canon law ordered the registers: the Council of Trent\'s decree of 1563 made them binding in '
                         'every parish')])
P('MILITARY_DRILL', prio=10, cells=[('55+', 3)],
  ors=[('Cavalry Tactics', 'drill was taught to horse and foot alike: the reiters\' caracole was drilled before Maurice '
                           'of Nassau drilled his infantry (1590s)')])
P('AIR_PRESSURE', prio=10, cells=[('55+', 19)], to=['Hot Air Balloon (TECH_HOT_AIR_BALLOON)'],
  dev='required by Hot Air Balloon: a balloon rises because air has weight - Lana de Terzi\'s vacuum airship (1670) and '
      'the Montgolfiers (1783) built on Torricelli and Guericke; the draft\'s dependents are frozen technologies')
P('MAGIC_LANTERN', prio=10, cells=[('56', 1)],
  ors=[('TECH_HZ_PROBABILITY', 'Christiaan Huygens wrote the first printed book on probability (1657) and designed the '
                               'magic lantern (1659)')])
P('POLITICAL_ARITHMETIC', prio=10, cells=[('56', 7)])
P('STANDARD_LANGUAGES', prio=10, cells=[('56', 19)],
  ors=[('TECH_HZ_SCIENTIFIC_SOCIETIES', 'the Academie francaise (1635), a learned society, was founded to fix the French '
                                        'language and give it a dictionary')])
P('ARTIFICIAL_COLD', prio=10, cells=[('57', 19)],
  ors=[('Chemistry', 'the chemist William Cullen made the first artificial cold by evaporating ether (1755)')])
P('VETERINARY_SCHOOLS', prio=10, cells=[('60', 3)], extra_to=['Medicine (TECH_MEDICINE)'],
  ors=[('TECH_HZ_SELECTIVE_BREEDING', 'the livestock improvers of the 1760s (Bakewell) and the first veterinary school '
                                      '(Lyon, 1761) served the same farms')],
  dev='Medicine: Jenner\'s cowpox vaccine (1796) and Pasteur\'s anthrax vaccine (1881) came out of veterinary medicine')
P('POLITICAL_PARTIES', prio=10, col='60+1')
P('PAMPHLETEERING', prio=10, col='60+1',
  ors=[('Representative Democracy', 'the pamphlet war of representative politics: Paine\'s Common Sense (1776) and '
                                    'Sieyes\' What is the Third Estate? (1789)')])
P('RIDING_ACADEMIES', prio=10, col='60+1', to=['Military Science (TECH_MILITARY_SCIENCE)'],
  ors=[('Military Tradition', 'horsemanship was the core of the cavalry tradition that the riding academies taught')],
  dev='required by Military Science: the cavalry and riding schools (Saumur, 1771) became the first military academies; '
      'Cavalry Tactics stands left of every free cell and Grand Tour is frozen')
P('GUNNERY', prio=10, col='60+1', drop_to=['Rifling (TECH_RIFLING)'],
  ors=[('Grand War', 'Benjamin Robins\' New Principles of Gunnery (1742) came out of the great wars of the century')])
P('CELESTIAL_MECHANICS', prio=20, to=['Statistics (TECH_STATISTICS)'],
  ors=[('TECH_HZ_GEODESY', 'the Lapland and Peru expeditions (1735-44) measured the flattened Earth that Newton\'s '
                           'mechanics predicted; Clairaut and Laplace completed celestial mechanics')],
  dev='required by Statistics: the method of least squares was made to compute orbits (Legendre 1805, Gauss 1809); '
      'Sextant stands left of every free cell and Geodesy is frozen')
P('STREET_LIGHTING', prio=20,
  ors=[('TECH_HZ_MODERN_POLICING', 'Paris got its lanterns from its first lieutenant of police, La Reynie, in 1667')])
P('ENCLOSED_DOCKS', prio=20, to=['Civil Engineering (TECH_CIVIL_ENGINEERING)'],
  ors=[('TECH_HZ_MODERN_POLICING', 'the Thames River Police (1798) guarded the cargoes that the walled West India Docks '
                                   '(1802) were built to protect')],
  dev='required by Civil Engineering: Telford\'s St Katharine Docks (1828) and Hartley\'s Albert Dock (1846) were works '
      'of the civil engineers; Modern Policing, the draft\'s dependent, is frozen')
P('PROGRAMMABLE_AUTOMATA', prio=20,
  ors=[('TECH_HZ_PUBLIC_MUSEUMS', 'automata were shown in the public museums: James Cox\'s museum of automata (1772) '
                                  'followed the Ashmolean (1683)')])
P('COURT_SOCIETY', prio=20, to=['Lawn Sports (TECH_LAWN_SPORTS)'],
  ors=[('TECH_HZ_ZOOLOGICAL_GARDENS', 'the menagerie of Versailles (1664) was one of the court\'s first spectacles')],
  dev='required by Lawn Sports: lawn tennis (1874) was made from real tennis, the jeu de paume of the courts; '
      'Mercantilism already shows four AND icons and Public Museums is frozen')
P('PLEASURE_GARDENS', prio=20, to=['Impressionism (TECH_IMPRESSIONISM)'],
  ors=[('TECH_HZ_PUBLIC_MUSEUMS', 'Vauxhall\'s supper-box paintings and its statue of Handel (1738) made the pleasure '
                                  'garden a public gallery, after the first public museum (Ashmolean, 1683)')],
  dev='required by Impressionism: the Impressionists painted the pleasure resorts - Monet and Renoir at La Grenouillere '
      '(1869), Renoir\'s Bal du moulin de la Galette (1876); Public Parks and Theme Parks are frozen')
P('SIGN_LANGUAGES', prio=20,
  ors=[('TECH_HZ_PSYCHIATRY', 'the Paris institute for the deaf and Pinel\'s reformed asylum were twin Enlightenment '
                              'institutions; Itard worked in both')])
P('POOR_RELIEF', prio=20,
  ors=[('TECH_HZ_MODERN_POLICING', 'the 18th-century science of police covered the poor: Patrick Colquhoun wrote on '
                                   'both the police of London (1796) and indigence (1806)')])
P('ROYAL_MANUFACTORIES', prio=30, to=['Assembly Line (TECH_ASSEMBLY_LINE)'],
  ors=[('TECH_HZ_COURT_SOCIETY', 'Colbert\'s royal manufactories - the Gobelins (1662) - furnished the court of '
                                 'Versailles')],
  dev='required by Assembly Line: the manufactory\'s division of labour (Smith\'s pin works, 1776) was carried to its end '
      'by the assembly line; Mercantilism already shows four AND icons')
P('PLATE_GLASS', prio=40,
  ors=[('TECH_HZ_ROYAL_MANUFACTORIES', 'Saint-Gobain, the royal glass manufactory, cast the first plate glass (1688)')])
P('FACTORY_SYSTEM', prio=40,
  ors=[('TECH_HZ_PROGRAMMABLE_AUTOMATA', 'Vaucanson, maker of automata, built an automatic silk loom (1745) before '
                                         'Arkwright\'s mills (1771)')])
# revision 5
P('CAMEL_SADDLES', cells=[(33, 19)], **{'or': 'Monarchy', 'and': [], 'drop_pre': [],
  'dev': 'ERA moved from Classical to Ancient: the incense road ran on domesticated camels from about 1000 BC, the first '
         'saddles being the South Arabian ones; arrow from Monarchy: the incense kingdoms of Arabia (Saba, Ma\'in) '
         'organized the camel caravans; Caravan Trade is no AND icon: Spice Trade, which requires this, already shows it'})
P('CANNON_FOUNDING', prio=15)
P('GEM_CUTTING', to=['Chemistry (TECH_CHEMISTRY)'],
  dev=MED + 'the facet cutting of diamonds spread in the 15th century (Bruges, Paris, Venice); required by Chemistry: '
      'Lavoisier burned a diamond (1772) and Tennant showed it to be pure carbon (1797); Marine Chronometer, the '
      'draft\'s dependent, is a frozen round-7 technology that no core technology requires')
P('STANDARD_LANGUAGES', cells=[('56', 17)])
# revision 6
P('CANNON_FOUNDING', eras=['RENAISSANCE'], cells=[], prio=30, col='60+2',
  ors=[('TECH_HZ_GUNNERY', 'the gunners\' science asked for true bores: the boring machines of Maritz (1713) and '
                           'Wilkinson (1774) followed Robins\' gunnery (1742)')],
  drop_to=['Naval Cannon (TECH_NAVAL_CANNON)'],
  dev='required by Steam Power only: John Wilkinson\'s cannon-boring mill (1774) bored the cylinders of Watt\'s engines; '
      'Naval Cannon stands left of every cell that Gunpowder, its prerequisite, allows')
P('SALT_COD_TRADE', to=['Food Preservation (TECH_FOOD_PRESERVATION)'],
  dev=MED + 'the stockfish trade of Bergen was a Hanseatic staple from the 13th century, and Basque and Bristol '
      'fishermen were taking cod off Newfoundland by about 1500; required by Food Preservation: salt cod was the '
      'preserved food of the Atlantic world before the can (Colonialism is full; Naval Tactics already takes the '
      'Herring Fishery, which this requires)')
P('DENTISTRY', to=['Medicine (TECH_MEDICINE)'],
  dev=MED + 'Guy de Chauliac\'s Chirurgia magna (1363) describes dental instruments; Fauchard (1728) later made a '
      'profession of it; required by Medicine: two dentists, Horace Wells (nitrous oxide, 1844) and William Morton '
      '(ether, 1846), brought anaesthesia into surgery (Anesthesia is a frozen round-7 technology)')
P('OBSTETRICS', to=['Antibiotics (TECH_ANTIBIOTICS)'],
  dev=MED + 'Eucharius Roesslin\'s Rosegarden for midwives (1513) was the first printed obstetric book; Midwifery is an '
      'AND icon; required by Antibiotics: childbed fever, Semmelweis\'s disease, was the first great cure of the '
      'sulphonamides (Colebrook, 1936); Germ Theory and Anesthesia are frozen round-7 technologies')
P('VETERINARY_SCHOOLS', to=['Medicine (TECH_MEDICINE)'],
  dev='required by Medicine: Jenner\'s cowpox vaccine (1796) and Pasteur\'s anthrax vaccine (1881) came out of '
      'veterinary medicine (Germ Theory, the draft\'s dependent, is a frozen round-7 technology)')
P('DIASPORAS', drop_pre=['Renaissance Lifestyle (TECH_RENAISSANCE_LIFESTYLE)'])
P('PARISH_REGISTERS', drop_pre=['Reformation (TECH_HZ_REFORMATION)'],
  dev='Reformation is no prerequisite: it stands in the same column as the only free cell; the registers came of '
      'Cromwell\'s injunction (1538) and of the Council of Trent (1563), whose canon law is the arrow')
P('POLITICAL_ARITHMETIC', prio=5)
P('PROGRAMMABLE_AUTOMATA', prio=30, col='60+3',
  ors=[('TECH_HZ_COURT_SOCIETY', 'automata were the toys of the courts: Vaucanson\'s and the Jaquet-Droz figures toured '
                                 'the courts of Europe (1730s-1770s)')])
P('POOR_RELIEF', ors=[('TECH_HZ_PSYCHIATRY', 'the Hopital general of Paris (1656) confined the poor and the mad '
                                             'together; the reform of relief and of the asylum went together')])
P('CELESTIAL_MECHANICS', prio=5, cells=[('60+1', 13)])
P('RIDING_ACADEMIES', prio=30, col='60+3', cells=[],
  ors=[('TECH_HZ_COURT_SOCIETY', 'the court kept the great riding school: the Grande Ecurie of Versailles, where '
                                 'Pluvinel\'s art of the manege was taught')])
P('ENCLOSED_DOCKS', to=['Imperialism (TECH_IMPERIALISM)', 'Railroad (TECH_RAILROAD)'],
  dev='required by Imperialism: the walled docks of London and Liverpool were the warehouses of the empire\'s trade '
      '(Modern Policing, the draft\'s dependent, is frozen)')
P('PLATE_GLASS', **{'or': 'TECH_HZ_ROYAL_MANUFACTORIES', 'and': [],
                    'dev': 'arrow from Royal Manufactories: Saint-Gobain, the royal glass manufactory (1665), cast the '
                           'first plate glass (1688); Lead Glass, the draft\'s prerequisite, is optional for Kardashev '
                           'Ascension and would become mandatory'})
# revision 7: rows that need Probability, Modern Policing or Court Society must not feed the techs that already show
# them as round-7 / round-8 icons (Statistics, Criminology, Lawn Sports)
P('SALT_COD_TRADE', drop_pre=['Full-Rigged Ships (TECH_HZ_FULL_RIGGED_SHIPS)'])
P('OBSTETRICS', drop_pre=['Printing Press (TECH_PRINTING_PRESS)'])
P('CELESTIAL_MECHANICS', to=['Theory of Relativity (TECH_THEORY_OF_RELATIVITY)'],
  dev='required by Theory of Relativity: Newton\'s and Laplace\'s celestial mechanics left one anomaly, the perihelion '
      'of Mercury, which general relativity explained (1915); Sextant stands left of every free cell and Geodesy is '
      'frozen')
P('PARISH_REGISTERS', to=['Statistics (TECH_STATISTICS)'],
  dev='Reformation is no prerequisite: it stands in the same column as the only free cell; the registers came of '
      'Cromwell\'s injunction (1538) and the Council of Trent (1563), whose canon law is the arrow; Probability, the '
      'draft\'s other dependent, is a frozen round-7 technology')
P('POLITICAL_ARITHMETIC', to=['Marxism (TECH_MARXISM)'],
  dev='required by Marxism: Marx called William Petty, the founder of political arithmetic, the founder of political '
      'economy; Economics and Statistics are fed by Industrial Lifestyle, whose ancestry this would give an implied '
      'Probability icon (Statistics shows round 7\'s Probability)')
P('STREET_LIGHTING', prio=40, col='60+3',
  ors=[('TECH_HZ_PLEASURE_GARDENS', 'Vauxhall\'s illuminations - thousands of lamps lit at once (1730s) - came before '
                                    'London\'s Lighting Act (1736) put oil lamps along its streets')])
P('ENCLOSED_DOCKS', to=['Railroad (TECH_RAILROAD)'],
  dev='required by Railroad: the Liverpool and Manchester Railway (1830) ran down to the docks through the Wapping '
      'tunnel; Modern Policing, the draft\'s dependent, is frozen')
P('CANNON_FOUNDING', to=['Machine Tools (TECH_MACHINE_TOOLS)', 'Steam Power (TECH_STEAM_POWER)'],
  dev='required by Machine Tools and Steam Power: John Wilkinson\'s cannon-boring mill (1774), the first precision '
      'machine tool, bored the cylinders of Watt\'s engines; Naval Cannon stands left of every cell that Gunpowder, its '
      'prerequisite, allows')
P('ROYAL_MANUFACTORIES', to=['Marxism (TECH_MARXISM)'],
  dev='required by Marxism: chapter 14 of Capital, "Division of Labour and Manufacture", is the analysis of the '
      'manufactory; Mercantilism already shows four AND icons and Assembly Line\'s ancestry would make an icon implied')
P('PLATE_GLASS', **{'or': 'TECH_HZ_COURT_SOCIETY', 'and': [],
                    'dev': 'arrow from Court Society: the Hall of Mirrors of Versailles (1684) called for the plate '
                           'glass that Saint-Gobain cast from 1688; Lead Glass, the draft\'s prerequisite, is optional '
                           'for Kardashev Ascension and would become mandatory'})
P('PROGRAMMABLE_AUTOMATA', ors=[('TECH_HZ_CELESTIAL_MECHANICS', 'the orrery (Graham and Tompion, c. 1704) set Newton\'s '
                                 'celestial mechanics in clockwork before Vaucanson\'s automata (1738)'),
                                ('TECH_HZ_ZOOLOGICAL_GARDENS', 'Vaucanson\'s digesting duck (1739) was built to imitate '
                                 'a living animal')])
P('POOR_RELIEF', to=['Economics (TECH_ECONOMICS)', 'Labor Unions (TECH_LABOR_UNIONS)'])
P('STANDARD_LANGUAGES', prio=3)
P('SALT_COD_TRADE', **{'or': 'TECH_HZ_HERRING_FISHERY', 'and': [], 'drop_pre': [],
  'dev': MED + 'the stockfish trade of Bergen was a Hanseatic staple from the 13th century, and Basque and Bristol '
         'fishermen took cod off Newfoundland by about 1500; arrow from Herring Fishery: the Hanse sold the Bergen '
         'stockfish beside the Scania herring; Full-Rigged Ships (Renaissance) cannot stand before a Medieval cell; '
         'required by Food Preservation: salt cod was the preserved food of the Atlantic world before the can '
         '(Colonialism is full; Naval Tactics already takes the Herring Fishery, which this requires)'})
P('PROGRAMMABLE_AUTOMATA', ors=[('TECH_HZ_ZOOLOGICAL_GARDENS', 'Vaucanson\'s digesting duck (1739) imitated the living '
                                 'animals that the royal menageries showed')])

# ---- INDUSTRIAL rows of c. 1780-1830 move to the Renaissance end (ERA -1), where the late-18th-century sources are --
REN = 'ERA moved from Industrial to Renaissance: '
AUTO_ANY_ERAS = ('INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'GALACTIC')
O('WAR_ROCKETS', eras=['RENAISSANCE'], prio=50, drop_pre=['Industrial Lifestyle (TECH_INDUSTRIAL_LIFESTYLE)'],
  ors=[('TECH_HZ_CANNON_FOUNDING', 'Congreve\'s rockets were made at the Royal Laboratory of the Woolwich Arsenal (1804), '
                                   'beside the gun foundry')],
  dev=REN + 'the iron rockets of Mysore (1780s) and Congreve\'s copies (1804) belong to the end of the 18th century')
O('PERCUSSION_IGNITION', eras=['RENAISSANCE'], prio=50,
  ors=[('TECH_HZ_GUNNERY', 'Alexander Forsyth\'s percussion lock (1807) answered the gunners\' old complaint of the '
                           'flintlock\'s flash and delay')],
  dev=REN + 'fulminating silver (Berthollet, 1788) and mercury fulminate (Howard, 1800) came before Forsyth\'s lock '
      '(1807)')
O('MASS_PETITIONS', eras=['RENAISSANCE'], prio=50,
  ors=[('TECH_HZ_PAMPHLETEERING', 'the abolitionists\' pamphlets (Clarkson, 1786) raised the first mass petitions to '
                                  'Parliament (1788-1792)')],
  dev=REN + 'the first mass petitions were the abolition petitions of 1788-1792')
O('MUTUAL_AID', eras=['RENAISSANCE'], prio=50, drop_pre=['Industrial Lifestyle (TECH_INDUSTRIAL_LIFESTYLE)'],
  **{'or': 'TECH_HZ_POOR_RELIEF', 'and': ['TECH_HZ_PROBABILITY'],
     'dev': REN + 'the friendly societies were given legal standing by Rose\'s Act (1793); arrow from Poor Relief: the '
            'Act encouraged self-help to lighten the poor rates; Industrial Lifestyle cannot stand before a Renaissance '
            'cell'})
O('GARDEN_CEMETERIES', eras=['RENAISSANCE'], prio=50, drop_pre=['Romanticism (TECH_ROMANTICISM)'],
  ors=[('TECH_HZ_PLEASURE_GARDENS', 'the garden cemetery borrowed the landscaped walks of the pleasure garden: '
                                    'Pere-Lachaise (1804)')],
  dev=REN + 'Pere-Lachaise opened in 1804; Romanticism (Industrial) cannot stand before a Renaissance cell')
O('DECIPHERMENT', eras=['RENAISSANCE'], prio=50,
  ors=[('TECH_HZ_PUBLIC_MUSEUMS', 'the Rosetta Stone, found in 1799, went to the British Museum (1802), whose casts '
                                  'and copies Champollion and Young worked from')],
  dev=REN + 'the Rosetta Stone was found in 1799 and Champollion read it in 1822')
O('LIGHTHOUSE_OPTICS', eras=['RENAISSANCE'], prio=50,
  ors=[('TECH_HZ_STREET_LIGHTING', 'Argand\'s oil lamp (1780) lit streets and lighthouses alike, set before mirrors '
                                   'and then before Fresnel\'s lens (1823)')],
  dev=REN + 'Smeaton\'s and Teulere\'s reflector lights (1780s) with Argand lamps opened modern lighthouse optics; '
      'Fresnel\'s lens followed in 1823')

# ---- INDUSTRIAL hand-vetted sources (the era-end cells see only round 7 / 8's late-19th-century techs) ---------------
P('GARDEN_CITIES', prio=40)
P('SYNTHETIC_GEMS', ors=[('TECH_HZ_PERIODIC_LAW', 'Fremy and Verneuil made rubies from alumina (1877-1902), an oxide '
                                                  'the new chemistry of the elements had classed')])
P('PHYSICAL_CULTURE', ors=[('TECH_HZ_SPORTS_FEDERATIONS', 'the gymnastic and sports federations (the Turnerschaft, '
                                                          '1868) spread the cult of the trained body')])
P('WORLD_EXHIBITIONS', ors=[('TECH_HZ_ALTERNATING_CURRENT', 'the World\'s Columbian Exposition (1893) was lit by '
                                                            'Westinghouse\'s alternating current')])
P('DOCUMENTARY_FILM', ors=[('Radio', 'documentary film grew up beside broadcasting: Grierson\'s Drifters (1929) and the '
                                     'public-service ideal of the BBC (1922)')])
# revision 8 (Industrial run 1)
P('PERCUSSION_IGNITION', ors=[('TECH_HZ_WAR_ROCKETS', 'the Ordnance that took up Congreve\'s rockets (1804) had Forsyth '
                                                      'try his percussion lock at the Tower of London (1806)')])
P('PROGRAMMABLE_AUTOMATA', ors=[('TECH_HZ_ZOOLOGICAL_GARDENS', 'Vaucanson\'s digesting duck (1739) imitated the living '
                                 'animals that the royal menageries showed'),
                                ('TECH_HZ_COURT_SOCIETY', 'automata were the toys of the courts: Vaucanson\'s and the '
                                 'Jaquet-Droz figures toured the courts of Europe (1730s-1770s)')],
  extra_to=['Assembly Line (TECH_ASSEMBLY_LINE)', 'Telegraph (TECH_TELEGRAPH)'])
P('FACTORY_SYSTEM', ors=[('TECH_HZ_PROGRAMMABLE_AUTOMATA', 'Vaucanson, maker of automata, built an automatic silk loom '
                          '(1745) before Arkwright\'s mills (1771)'),
                         ('TECH_HZ_ROYAL_MANUFACTORIES', 'the manufactory, with its division of labour under one roof, '
                          'became the powered factory')])
P('GARDEN_CEMETERIES', to=['Realism (TECH_REALISM)'],
  dev=REN + 'Pere-Lachaise opened in 1804; Romanticism (Industrial) cannot stand before a Renaissance cell; required by '
      'Realism: Courbet\'s A Burial at Ornans (1849-50), the manifesto of Realism, shows the first burial in the new '
      'cemetery laid out outside the village; Modern Sanitation is full and Public Parks frozen')
P('DECIPHERMENT', to=['Imperialism (TECH_IMPERIALISM)'],
  dev=REN + 'the Rosetta Stone was found in 1799 and Champollion read it in 1822; required by Imperialism: decipherment '
      'went with the empires - the Stone was surrendered to Britain in 1801 and Rawlinson, who read cuneiform (1846), '
      'was a political agent of British India (Comparative Religion is frozen)')
P('CELL_THEORY', to=['Molecular Biology (TECH_MOLECULAR_BIOLOGY)'],
  dev='required by Molecular Biology: the study of the cell led into the molecules of the cell; Germ Theory is frozen '
      'and Medicine stands left of every free Industrial cell')
O('FISH_HATCHERIES', eras=['INDUSTRIAL'], to=['Aquaculture (TECH_AQUACULTURE)'],
  dev='ERA moved from Renaissance to Industrial: Remy and Gehin hatched trout in 1842 and the French state hatchery at '
      'Huningue opened in 1852; required by Aquaculture, which grew from the hatcheries; Marine Biology and Wildlife '
      'Conservation stand left of every free Industrial cell')
O('FREE_PORTS', eras=['INDUSTRIAL'], to=['Globalization (TECH_GLOBALIZATION)'],
  dev='ERA moved from Renaissance to Industrial: the free ports of the free-trade century - Singapore (1819), Hong Kong '
      '(1841), Hamburg\'s Freihafen (1888); required by Globalization: the free port became the free-trade and export '
      'processing zone (Shannon, 1959); Toleration is frozen and Economics stands left of every free cell')
# revision 9: late eras - transitive fallback dependents, era moves into the eras with room
FALLBACK_DEPTH_MAX = 3
for _t in ('DIGITAL_IMAGING', 'MECHANISM_DESIGN', 'THERMAL_PROTECTION', 'OCEAN_LAUNCH_PLATFORMS'):
    P(_t, eras=['INFORMATION', 'ATOMIC'], era_pen=20)
for _t in ('CRYOGENIC_DEPOTS', 'MICROGRAVITY_CRYSTAL_GROWTH', 'MICROGRAVITY_FITNESS', 'ORBITAL_REFUELING',
           'SPACEBORN_CHILDHOOD', 'TELEROBOTICS', 'DIGITAL_AFTERLIFE', 'GENE_DRIVES', 'LUNAR_LANDING_FIELDS'):
    P(_t, eras=['NANOTECH', 'TRANSHUMAN'], era_pen=20)
for _t in ('EXTRATERRESTRIAL_SUBMERSIBLES', 'CREWED_OUTER_PLANET_EXPEDITIONS', 'FOUNDER_POPULATIONS', 'HYPERTELESCOPES',
           'INDUCED_TORPOR', 'LIFE_SUPPORT_RIGHTS', 'STATION_FESTIVALS'):
    P(_t, eras=['TRANSHUMAN', 'STELLAR'], era_pen=20)
# revision 10: last widening (each move is ONE era; the report lists every era move)
P('GARDEN_CITIES', eras=['INDUSTRIAL', 'ATOMIC'], era_pen=20)
P('REMEMBRANCE', eras=['INDUSTRIAL', 'ATOMIC'], era_pen=20)
for _t in ('MATERIALS_HANDLING', 'OFFSHORE_ENGINEERING', 'SATURATION_DIVING', 'OPERATIONAL_ART'):
    P(_t, eras=['ATOMIC', 'INFORMATION'], era_pen=20)
P('ANCIENT_DNA', eras=['INFORMATION', 'NANOTECH'], era_pen=20)
for _t in ('DIGITAL_STATEHOOD', 'PERSONAL_FABRICATION'):
    P(_t, eras=['NANOTECH', 'TRANSHUMAN'], era_pen=20)
for _t in ('MICROGRAVITY_FITNESS', 'ORBITAL_REFUELING', 'LUNAR_LANDING_FIELDS'):
    P(_t, eras=['NANOTECH', 'TRANSHUMAN', 'STELLAR'], era_pen=20)
# revision 11: every thread keeps its latest technology - those rows are placed first in their era
import csv as _csv
import os as _os
_ER = ['ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH',
       'TRANSHUMAN', 'STELLAR']
with open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'TECH_DRAFT_R11.tsv'), encoding='utf-8') as _f:
    _rows = [r for r in _csv.DictReader(_f, delimiter='\t') if r['priority'] == 'must']
LATEST = {}
for _r in _rows:
    if _ER.index(_r['era']) >= 7:
        cur = LATEST.get(_r['batch'])
        if cur is None or _ER.index(_r['era']) > _ER.index(cur[0]['era']):
            LATEST[_r['batch']] = [_r]
        elif _ER.index(_r['era']) == _ER.index(cur[0]['era']):
            cur.append(_r)
for _b, _lst in LATEST.items():
    for _r in _lst:
        _t = _r['type'][8:]
        o = OVR.setdefault('TECH_HZ_' + _t, {})
        o['prio'] = 1
        if not o.get('eras'):
            i = _ER.index(_r['era'])
            o['eras'] = [_r['era']] + ([_ER[i + 1]] if i + 1 < len(_ER) else [])
            o.setdefault('era_pen', 20)

FALLBACK_SPAN = 24
P('CREWED_OUTER_PLANET_EXPEDITIONS', eras=['STELLAR', 'TRANSHUMAN'])
P('INDUCED_TORPOR', eras=['TRANSHUMAN', 'STELLAR'])

# revision 12: thread "the Trek" lost two rows - its spare Guest Work restores five technologies in four eras
SPARES = set(['TECH_HZ_GUEST_WORK'])
P('GUEST_WORK', eras=['ATOMIC', 'INFORMATION'], prio=1, era_pen=20)

