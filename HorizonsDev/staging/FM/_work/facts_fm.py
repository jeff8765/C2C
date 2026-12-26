# -*- coding: ascii -*-
"""Fact check of batch FM's pedia texts: every claim (a regex) must be found in the named fetched source under
_work\\src. Prints a snippet per claim, or MISSING. Read only.   python -B facts_fm.py [KEY ...]"""
import io
import os
import re
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
F = {}


def text(name):
    if name not in F:
        F[name] = re.sub(r'\s+', ' ', io.open(os.path.join(SRC, name + '.txt'), encoding='utf-8', errors='replace').read())
    return F[name]


C = {
    'MARKET_CROSS': ('Market_cross', [r'monarch, bishop or baron', r'7th century', r'Stalbridge', r'Chichester Cross',
                                      r'Malmesbury', r'Wymondham', r'mercat cross', r'kirk', r'Canada', r'Australia',
                                      r'crossroads|religious']),
    'TRES_RICHES_HEURES': ('Tr_s_Riches_Heures_du_Duc_de_Berry', [r'1412', r'1416', r'Limbourg', r'Charles V',
                                                                 r'206', r'66 large', r'65 small', r'Colombe',
                                                                 r'1485', r'Savoy', r'Cond', r'plague', r'peasant',
                                                                 r'lapis|pigment']),
    'FIRE_LOOKOUT_TOWER': ('Fire_lookout_tower', [r'1405', r'Lausanne', r'hinomi', r'alarm bell|bell', r'Edo',
                                                  r'kalancha', r'ladder', r'time']),
    'FIRE_LOOKOUT_TOWER2': ('Lausanne_Cathedral', [r'1405', r'10 ?pm|ten', r'2 ?am|two', r'hour', r'fire']),
    'KITE_FISHERS_HUT': ('Kite_fishing', [r'Tobi', r'spider', r'coconut', r'leaf', r'drop', r'reef|coral',
                                          r'boat']),
    'KITE_FISHERS_HUT2': ('Kite', [r'Malay', r'Singapore', r'Mozi', r'Lu Ban', r'5th century BC', r'Polynesia',
                                   r'New Zealand']),
    'MUSTER_FIELD': ('Marchfield_assembly', [r'Mayfield|Campus Madius', r'6th', r'8th', r'Lombard', r'armed',
                                             r'muster', r'Roman', r'war', r'treason', r'Childebert', r'1 March',
                                             r'Liutprand', r'Ratchis', r'Aistulf', r'reward|punish']),
    'HANGMANS_HOUSE': ('Franz_Schmidt_executioner', [r'Hof', r'1573', r'1578', r'1617', r'361', r'345',
                                                     r'45 years|45-year', r'drowning', r'sword', r'heal',
                                                     r'medical', r'Ferdinand', r'honou?r', r'jurist|salary',
                                                     r'residence|house', r'slaughter', r'gravedigger']),
    'TEMPLAR_PRECEPTORY': ('en_Knights_Templar', [r'Council of Troyes', r'1129', r'preceptor', r'commander',
                                                   r'1150', r'letters of credit', r'early form of banking',
                                                   r'Vox in excelso', r'1312']),
    'TEMPLAR_PRECEPTORY2': ('en_Cressing_Temple', [r'1136', r'earliest', r'largest', r'1400-acre',
                                                   r'two or three knights or sergeants', r'chaplain', r'bailiff',
                                                   r'160 tenant', r'bakehouse', r'brewery', r'dairy', r'smithy',
                                                   r'watermill', r'windmill', r'Crusader states', r'Hospitaller',
                                                   r'c\. 1220', r'around 1280', r'two barns']),
    'MONTSEGUR': ('en_Siege_of_Monts_gur', [r'May 1243', r'16 March 1244', r'seat and head', r'1233',
                                            r'Guilhabert de Castres', r'limestone', r'renounce', r'burned',
                                            r'destroyed', r'later time', r'stele']),
    'MONTSEGUR2': ('en_Ch_teau_de_Monts_gur', [r'1,200', r'Pyrenees', r'safe hill', r'1204', r'Raymond de P.reille',
                                               r'surrendered', r'later period', r'17th century']),
    'MONTSEGUR3': ('fr_Ch_teau_de_Monts_gur', [r'garnison', r'XVIIe', r'Monts.gur III', r'ras.s', r'16 mars']),
    'MONTSEGUR4': ('fr_Si_ge_de_Monts_gur', [r'mai 1243', r'plus de deux cents', r'16 mars']),
    'MONTSEGUR5': ('en_Monts_gur', [r'museum in the village', r'names']),
    'MONTSEGUR6': ('en_Catharism', [r'dualist', r'Albigensian Crusade', r'Inquisition', r'1321',
                                    r'last known Cathar perfect']),
    'HORSE_MILL': ('Horse_mill', [r'Carthagin', r'4th century BC', r'Sardinia', r'375', r'Mallorca|Majorca',
                                  r'3rd century BC|Italy', r'camel', r'oxen', r'pump', r'threshing', r'four horses',
                                  r'gin', r'coal']),
    'STUDIUM_GENERALE': ('Studium_generale', [r'thirteenth|13th', r'students from', r'arts', r'theology',
                                              r'Salerno', r'ubique docendi', r'1233', r'Gregory IX', r'Toulouse',
                                              r'1229', r'1292', r'benefice|income', r'bishop', r'masters']),
    'PALACE_OF_THE_POPES': ('Palais_des_Papes', [r'1309', r'Clement V', r'Benedict XII', r'Doms', r'Rh.ne',
                                                 r'Palais Vieux', r'Clement VI', r'Palais Neuf', r'1364',
                                                 r'largest Gothic', r'conclave', r'1334', r'1394', r'Machaut',
                                                 r'Vitry', r'Ars Nova', r'1377', r'1403', r'1995', r'cloister',
                                                 r'fortif']),
    'STADDLE_GRANARY': ('Staddle_stones', [r'rat|rodent|vermin', r'mushroom', r'step', r'water', r'stathel',
                                           r'stathol', r'wood', r'Norway', r'stabbur', r'Galicia', r'Asturias',
                                           r'1731', r'Weald']),
    'NIGHT_SOIL_YARD': ('Gong_farmer', [r'sixteen|16', r'30,000|thirty thousand', r'Tudor', r'night', r'nightm',
                                        r'night soil', r'boundar', r'Dung Wharf', r'barge', r'manure|fields',
                                        r'two shillings|2 shillings|shillings', r'1326|1325', r'Richard the Raker',
                                        r'drown', r'rotten', r'ton']),
    'PLATE_ARMOURERS_WORKSHOP': ('Plate_armour', [r'coat of plates', r'1420', r'Milan', r'southern German|German',
                                                  r'Greenwich', r'Flemish', r'munition', r'Negroli', r'relief',
                                                  r'Italian', r'upper']),
    'PRIVY_WARDROBE': ('Royal_Armouries', [r'Privy Wardrobe', r'Office of the Armoury', r'1423',
                                           r'Master of the King', r'White Tower', r'Ordnance', r'Woolwich',
                                           r'Portsmouth', r'Greenwich', r'1545', r'oldest museum', r'oldest']),
    'MAGISTRACY_OF_HEALTH': ('Quarantine', [r'1348', r'three guardians', r'1377', r'Ragusa', r'thirty|30 days',
                                            r'1448', r'forty|40 days', r'quarantena|quaranta', r'1403',
                                            r'lazaret', r'1467', r'Genoa']),
    'MAGISTRACY_OF_HEALTH2': ('Plague_doctor', [r'Orvieto', r'Matteo', r'four times', r'eighteen|18',
                                                r'one of|only one', r'public|municipal', r'records', r'rich and poor|poor']),
    'DESTRIER_STUD': ('Destrier', [r'Great Horse', r'stallion', r'rare', r'courser', r'rouncey', r'Museum of London',
                                   r'14 (to|-) ?15|fourteen', r'15 (to|-) ?16', r'Royal Armouries', r'Edward III',
                                   r'1339', r'Bohun', r'100', r'Flanders', r'Northampton']),
    'PALAZZO_PUBBLICO': ('Palazzo_Pubblico', [r'Campo', r'concave|curv', r'1297', r'Podest', r'Nine', r'executive',
                                              r'1325', r'1344', r'Memmi', r'Florence', r'tallest', r'Lorenzetti',
                                              r'Good and Bad Government', r'Martini', r'Maest', r'England|English']),
    'SQUIRES_HALL': ('Squire', [r'seven|7', r'fourteen|14', r'esquier', r'shield', r'scutifer', r'armiger',
                                r'horse', r'armou?r', r'valet', r'man-at-arms|men-at-arms', r'country squire',
                                r'lord of the manor', r'page']),
    'WINCHESTER_ROUND_TABLE': ('Round_Table', [r'5\.5', r'1\.2', r'1155', r'Wace', r'Roman de Brut', r'1250',
                                               r'1280', r'Edward I', r'five', r'1299', r'Biddle', r'20 April 1290',
                                               r'betrothal', r'Henry VIII', r'dendro']),
    'BELL_PIT_COLLIERY': ('Bell_pit', [r'shaft', r'bucket', r'winch|windlass', r'bell', r'prop|support', r'collapse',
                                       r'flood', r'prehistoric|Bronze|Iron Age', r'Yorkshire', r'Forest of Dean',
                                       r'Leicestershire', r'Ford', r'Northumberland', r'twentieth|20th']),
    'COAL_STAITHE': ('History_of_coal_mining', [r'1215', r'sea coal|sea-coal', r'1228', r'London', r'1306',
                                                r'proclamation', r'charcoal', r'Edward III', r'writ', r'Calais']),
    'COAL_STAITHE2': ('Wharf', [r'staith', r'Norse|Old Norse', r'landing', r'Northumb|North East', r'coal',
                                r'chute|ramp']),
    'POTTERY_STONE_WORKS': ('Petuntse', [r'kaolin', r'little white bricks', r'equal|1:1|half', r'two parts|2:1',
                                         r'pottery stone|porcelain stone', r'geolog|alter']),
    'POTTERY_STONE_WORKS2': ('Jingdezhen_porcelain', [r'1004', r'Zhenzong', r'Jiangxi', r'pine', r'Yuan',
                                                      r'bureau', r'Ming', r'imperial kiln', r'1402', r'twelve|12']),
    'SHIRE_HALL': ('Shire_court', [r'shire moot', r'tax', r'magnate', r'sheriff', r'reeve', r'Norman', r'twice',
                                   r'civil', r'land', r'hundred', r'1846']),
    'SHIRE_HALL2': ('Knight_of_the_shire', [r'1265', r'Montfort', r'two knights', r'1430', r'forty shillings|40 shillings',
                                            r'freehold', r'county court']),
    'RIDDERZAAL': ('Ridderzaal', [r'Hall of Knights', r'Binnenhof', r'13th', r'Floris IV', r'Floris V', r'lake',
                                  r'grandson', r'book', r'Westminster Hall', r'market', r'drill', r'record',
                                  r'hospital', r'lottery', r'1898', r'1904', r'Prinsjesdag', r'throne']),
    'TOLBOOTH': ('Tolbooth', [r'burgh', r'nineteenth|19th', r'mercat cross', r'kirk', r'twelfth|12th', r'toll',
                              r'customs', r'provost', r'bailie', r'magistrat', r'council', r'court', r'jail|gaol',
                              r'debtor', r'whipping', r'stocks', r'jougs', r'bell', r'steeple', r'clock',
                              r'Musselburgh', r'1590', r'Canongate', r'1591', r'ninety|90']),
    'INHERITANCE_RECKONERS_OFFICE': ('Islamic_inheritance_jurisprudence', [r'faraid|fara.id', r'Quran', r'mother',
                                                                           r'daughter', r'residuar', r'twice']),
    'INHERITANCE_RECKONERS_OFFICE2': ('Al_Jabr', [r'820', r'Baghdad', r'Persian', r'inheritance', r'half',
                                                  r'Robert of Chester', r'1145', r'sixteenth|16th', r'universit',
                                                  r'first.order|linear', r'restoration|completion', r'balancing']),
    'IMPERIAL_SCHOOL_OF_MATHEMATICS': ('Guozijian', [r'Sui', r'Law School|law', r'Arithmetic', r'Calligraphy',
                                                     r'Tang', r'30|thirty']),
    'IMPERIAL_SCHOOL_OF_MATHEMATICS2': ('Ten_Computational_Canons', [r'Li Chunfeng', r'650s|656', r'examination',
                                                                     r'Nine Chapters', r'Sea Island', r'Zhou',
                                                                     r'thousand|1000', r'Sunzi', r'Five Administrative',
                                                                     r'one year', r'three years', r'four years',
                                                                     r'Interpolation|Zhui Shu', r'Song', r'print']),
    'GEAR_CUTTERS_SHOP': ('Richard_of_Wallingford', [r'blacksmith', r'six years', r'Oxford', r'St Albans', r'1327',
                                                     r'abbot', r'Tractatus Horologii', r'mean time|equal',
                                                     r'British Isles', r'Dondi', r'Walsham', r'1336', r'1539',
                                                     r'Albion', r'eclipse', r'tables']),
    'PRAGUE_ASTRONOMICAL_CLOCK': ('Prague_astronomical_clock', [r'Old Town Hall', r'south', r'1410', r'Kada',
                                                                r'indel', r'Charles University', r'9 October',
                                                                r'Sun', r'Moon', r'1490', r'calendar dial',
                                                                r'Gothic sculpture', r'Apostles', r'skeleton',
                                                                r'Death', r'rooster', r'1865', r'8 May 1945',
                                                                r'uprising', r'Man.s', r'1948']),
    'COPPERAS_WORKS': ('Iron_II_sulfate', [r'green vitriol', r'copperas', r'ancient', r'pyrite|iron sulfide|sulphide',
                                           r'weather', r'trough|beds', r'sea water|seawater', r'several years|years',
                                           r'bacteri', r'sulfuric', r'mordant', r'dye', r'leather', r'iron gall',
                                           r'oak gall', r'Middle Ages', r'eighteenth|18th', r'blue copperas',
                                           r'white copperas', r'zinc']),
    'TILTYARD': ('Tiltyard', [r'enclosed', r'joust', r'Tudor', r'Henry VIII', r'Whitehall', r'Horse Guards',
                              r'Accession Day', r'Elizabeth', r'James I', r'permanent', r'10,000|ten thousand',
                              r'12,000|twelve thousand', r'Hampton Court', r'Tiltyard Tower', r'1595',
                              r'costume', r'Kenilworth', r'dam']),
    'BARBER_SURGEONS_HALL': ('Worshipful_Company_of_Barbers', [r'1308', r'Richard le Barbour', r'Aldermen',
                                                               r'monks', r'papal', r'1368', r'1462', r'1540',
                                                               r'Act of Parliament', r'Vicary', r'Holbein',
                                                               r'dissection', r'four times', r'Great Hall',
                                                               r'Monkwell', r'1745']),
    'BELL_DIVERS_BARGE': ('Diving_bell', [r'1535', r'Lorena', r'lake', r'Rome', r'minutes', r'1642', r'Bendall',
                                          r'barrel', r'lead', r'Charlestown', r'Boston', r'salvage', r'1663',
                                          r'1665', r'Treileben', r'Vasa', r'1628', r'Stockholm', r'1691', r'Halley',
                                          r'window', r'1789', r'Smeaton', r'pump']),
    'POLEARM_SMITHY': ('Halberd', [r'spike', r'hook', r'Swiss', r'Winterthur', r'Morgarten', r'1315',
                                   r'14th and early 15th|fourteenth', r'pike', r'Charles the Bold', r'Nancy',
                                   r'Burgund', r'peasant', r'landsknecht', r'musket', r'1588', r'9 ?%|nine',
                                   r'Dutch', r'17th|seventeenth']),
    'IMPERIAL_POST': ('Thurn_und_Taxis_family', [r'1290', r'Omodeo', r'thirty-two|32', r'Bergamo', r'Milan',
                                                 r'Venice', r'Rome', r'1450', r'Vienna', r'Brussels', r'1480',
                                                 r'Janetto', r'1489', r'Innsbruck', r'1490', r'Maximilian',
                                                 r'1512', r'1517', r'Johann Baptista', r'1615', r'Hereditary',
                                                 r'1806', r'1867', r'Charles V', r'Spain|Spanish']),
    'TOOTHBRUSH_MAKER': ('Toothbrush', [r'Tang', r'hog', r'Song', r'bone', r'chew stick', r'Sumer|Babylon',
                                        r'3500', r'Egypt', r'3000', r'Yijing|I-tsing|Yi Jing', r'tongue',
                                        r'miswak', r'7th|seventh', r'prayer', r'pious']),
    'NOTARIAL_ARCHIVE': ('Civil_law_notary', [r'Charlemagne', r'bishop', r'abbot', r'count', r'Naples',
                                              r'10th|tenth', r'college', r'apprentice', r'eleventh|11th',
                                              r'consul', r'Bologna', r'Languedoc', r'Bruges', r'protocol',
                                              r'register', r'witness', r'authentic', r'seal']),
}


def main(keys):
    for k, (src, pats) in C.items():
        if keys and k.rstrip('2') not in keys and k not in keys:
            continue
        t = text(src)
        out = []
        for p in pats:
            m = re.search(p, t, re.I)
            if m:
                a = max(0, m.start() - 70)
                out.append('   ok  %-28s ...%s...' % (p[:28], t[a:m.end() + 70]))
            else:
                out.append('   MISSING  %s' % p)
        print('== %s (%s)' % (k, src))
        print('\n'.join(x.encode('ascii', 'replace').decode() for x in out))


if __name__ == '__main__':
    main(sys.argv[1:])
