# -*- coding: utf-8 -*-
"""place_r8_ovr.py - the hand decisions of the round-8 placement (read by place_r8.py).

Per type:
  ors   [(name, why)]  the arrow sources allowed, best first.  A source outside the draft's from / also becomes the
                       OR and the draft's prerequisites stay as AND icons (the requirement is kept).  `why` says what
                       the source has to do with the technology; it is written into the deviation note.
  tos   [(name, why)]  dependents to use, best first, when none of the draft's `to` stands right of a free cell
  or / and             (older form) replace the prerequisites outright
  cells [(slot, row)]  cells to try first
  dev                  extra reason text, appended
Rule of thumb for every choice here: the arrow source must be about the same thing (craft, institution, science) as
the new technology - never a technology that merely happens to need the draft's prerequisite.
"""

OVR = {
    # ---------------------------------------------------------------- PREHISTORIC
    'TECH_HZ_RITUAL_MASKS': {
        'or': 'Animism', 'and': [],
        'dev': 'Shamanism is a religion leaf that nothing requires (optional for Kardashev Ascension): the arrow comes '
               'from Animism, the spirit world shamans and masked dancers serve'},
    # ---------------------------------------------------------------- ANCIENT
    'TECH_HZ_MENAGERIES': {
        'or': 'Monarchy', 'and': ['Falconry'],
        'dev': 'the royal animal park (Egyptian and Assyrian kings, the Chinese emperors) follows the crown: the arrow '
               'comes from Monarchy, Falconry stays an AND - the columns right of Falconry have no free cell'},
    'TECH_HZ_FORTIFICATION': {'ors': [('Monarchy', 'the walled royal city: Uruk\'s wall is credited to its king')]},
    'TECH_HZ_PERFUMERY': {'ors': [('Specialization', 'the full-time craft specialist - Tapputi was a palace perfumer'),
                                  ('Glass Blowing', 'the scent bottle')]},
    'TECH_HZ_FRESCO_PAINTING': {'ors': [('Ornamentation', 'the decorated wall surface fresco paints on')],
                                'drop_to': ['Ornamentation'],
                                'dev': 'Ornamentation becomes its source instead of its dependent: no free cell lies '
                                       'between Lime Mortar and Ornamentation'},
    'TECH_HZ_BALL_GAMES': {'ors': [('Resurrection', 'the Maya ball game is the Hero Twins\' contest with the lords of '
                                                    'death in the Popol Vuh, ending in their rebirth'),
                                   ('Leisure', 'play')]},
    'TECH_HZ_BON': {'ors': [('Astrology', 'Bon astrology and calculation (tsi)'), ('Divination', 'Bon divination (mo)'),
                            ('Reincarnation', 'the Tibetan doctrine of rebirth')]},
    'TECH_HZ_EPIC_POETRY': {'ors': [('Scriptures', 'the first long written texts'), ('Linguistics', 'written language')]},
    'TECH_HZ_CENSUS': {'ors': [('Scribal Schools', 'the scribes who kept the counts'),
                               ('Treaties', 'written administration')]},
    'TECH_HZ_PUBLIC_BATHS': {'ors': [('Central Heating', 'the hypocaust that heated the thermae'),
                                     ('Plumbing', 'water supply')]},
    'TECH_HZ_ASCETICISM': {'ors': [('Karma', 'draft'), ('Reincarnation', 'the cycle of rebirth the ascetic seeks to leave')]},
    # ---------------------------------------------------------------- CLASSICAL
    'TECH_HZ_PROVINCIAL_ADMINISTRATION': {
        'ors': [('City Planning', 'the provincial capitals laid out for governors'),
                ('Code of Laws', 'one law for the provinces'), ('Currency', 'provincial tribute and tax')],
        'tos': [('Paved Roads', 'the Royal Road and the Roman viae served the governors'),
                ('Civil Service', 'appointed officials')]},
    'TECH_HZ_SPYCRAFT': {
        'ors': [('Cryptography', 'secret writing for secret agents'), ('Monarchy', 'draft')],
        'tos': [('Civil Service', 'the Arthashastra\'s agents watched the king\'s officials')]},
    'TECH_HZ_FAMINE_RELIEF': {
        'ors': [('Currency', 'draft'), ('City Planning', 'the public granaries of the planned capital'),
                ('Mathematics', 'reckoning stores')],
        'tos': [('Insurance', 'draft'), ('Guilds', 'mutual aid')]},
    'TECH_HZ_CATOPTRICS': {'ors': [('Geometry', 'draft'), ('Geocentrism', 'Ptolemy wrote the Optics as well as the '
                                                                           'Almagest'), ('Mathematics', 'geometry of rays')]},
    'TECH_HZ_WIND_ROSE': {'ors': [('Geometry', 'draft'), ('Geography', 'Timosthenes\' twelve winds were a geographer\'s '
                                                                       'frame'), ('Calendar', 'the seasonal winds')]},
    'TECH_HZ_MITHRAISM': {'ors': [('Calendar', 'draft'), ('Military Training', 'the soldiers\' cult'),
                                  ('Geocentrism', 'the astral cosmology of the mithraeum')]},
    # ---------------------------------------------------------------- MEDIEVAL
    'TECH_HZ_CASTLE_BUILDING': {
        'ors': [('Vassalage', 'draft'), ('Feudalism', 'the fief the castle held')],
        'tos': [('Chivalry', 'the mounted knight lived from and fought out of the castle'),
                ('Heraldry', 'the knight\'s arms')],
        'dev': 'Vassalage and Feudalism stand in adjacent columns: there is no cell between them for a subdivision'},
    'TECH_HZ_CHANCERY': {'ors': [('Civil Service', 'draft'), ('Common Law', 'the writ and the enrolled record')]},
    'TECH_HZ_RAIN_GAUGES': {'ors': [('Civil Service', 'draft'), ('Surveying', 'measuring the land and its yield'),
                                    ('Agricultural Tools', 'the farm year')]},
    'TECH_HZ_MYSTERY_PLAYS': {'ors': [('Guilds', 'draft'), ('Polyphony', 'the church music of the liturgical drama'),
                                      ('Monasticism', 'the Regularis Concordia is a monastic rule')]},
    'TECH_HZ_KITES': {'ors': [('Paper', 'draft'), ('Woodblock Printing', 'paper crafts of Tang and Song China'),
                              ('Compass', 'Song China\'s instruments')]},
    'TECH_HZ_LANDSCAPE_PAINTING': {'ors': [('Paper', 'draft'), ('Perspective', 'depth in a painted landscape')]},
    'TECH_HZ_TRANSLATION_MOVEMENT': {'ors': [('Paper', 'draft'), ('Woodblock Printing', 'cheap copies'),
                                             ('Cartography', 'the geography of Ptolemy was among the books translated')]},
    # ---------------------------------------------------------------- RENAISSANCE
    'TECH_HZ_PNEUMATIC_CHEMISTRY': {'ors': [('Chemistry', 'draft'), ('Physics', 'draft'),
                                            ('Atmospheric Engine', 'the air pump and the study of air')]},
    'TECH_HZ_PSYCHIATRY': {'ors': [('Enlightenment', 'draft'), ('Elixirs and Tonics', 'the physicians of the asylum'),
                                   ('Representative Democracy', 'Pinel unchained the patients of the Bicetre in 1793, '
                                                                'in the Revolution')]},
    'TECH_HZ_FOLKLORE_STUDIES': {
        'ors': [('Encyclopedism', 'draft'), ('Nationalism', 'Herder\'s people and its songs')],
        'tos': [('Realism', 'the novel of peasant life drew on the collectors'),
                ('Compulsory Education', 'the national schoolbooks')]},
    'TECH_HZ_GRAND_TOUR': {
        'ors': [('Free Artistry', 'draft'), ('Scientific Expeditions', 'the learned journey'),
                ('Coffeehouses', 'the society of the Dilettanti')],
        'tos': [('Archeology', 'draft'), ('Paleontology', 'collecting'), ('Romanticism', 'draft')]},
    'TECH_HZ_LANDSCAPE_GARDENS': {
        'ors': [('Free Artistry', 'draft'), ('Botany', 'the planted landscape'), ('Coffeehouses', 'the society of taste')],
        'tos': [('Romanticism', 'draft'), ('Wildlife Conservation', 'the park and the protected landscape')]},
    # ---------------------------------------------------------------- INDUSTRIAL
    # (the era had four usable cells; its new columns stand at its end and only its last column reaches them)
    'TECH_HZ_SPECTROSCOPY': {'ors': [('Chemistry', 'draft'), ('Incandescent Lighting', 'light sources and their spectra'),
                                     ('X-Rays', 'the physics of radiation')]},
    'TECH_HZ_OPEN_PIT_MINING': {'ors': [('Civil Engineering', 'draft'), ('Steel', 'draft')],
                                'cells': [('69', 7)]},
    'TECH_HZ_SPORTS_FEDERATIONS': {'ors': [('Lawn Sports', 'draft'), ('Motorsports', 'organised sport: the governing '
                                                                                      'bodies of motor racing, 1904')],
                                   'tos': [('Modern Sports', 'draft')]},
    'TECH_HZ_COMICS': {'ors': [('Journalism', 'draft'), ('Animation', 'Winsor McCay drew both; the comic book (1938) '
                                                                       'and manga came after the animated cartoon')],
                       'tos': [('Pop Art', 'Lichtenstein\'s comic-strip paintings'), ('Mass Media', 'the syndicated '
                                                                                                     'strip')]},
    'TECH_HZ_VARIETY_THEATRE': {'ors': [('Gas Lighting', 'draft'), ('Motion Pictures', 'films were first shown as '
                                                                                       'variety turns'),
                                        ('Radio', 'the radio variety show')],
                                'tos': [('Mass Media', 'variety performers became the stars of film, radio and '
                                                       'television comedy')]},
    'TECH_HZ_SCIENCE_FICTION': {'ors': [('Electricity', 'draft'), ('Radio', 'The War of the Worlds broadcast, 1938'),
                                        ('Mechanical Computation', 'the machine age')]},
    'TECH_HZ_COSMISM': {'ors': [('Romanticism', 'draft'), ('Science Fiction', 'Tsiolkovsky wrote science fiction himself')]},
    'TECH_HZ_PERIODIC_LAW': {'ors': [('Research Universities', 'draft'), ('Spectroscopy', 'Bunsen and Kirchhoff\'s new '
                                                                                         'elements fed the table')]},
    'TECH_HZ_COMPARATIVE_RELIGION': {
        'ors': [('Research Universities', 'draft'), ('Compulsory Education', 'the study of religions as a school and '
                                                                             'university subject')],
        'tos': [('Psychology', 'draft'), ('Counterculture', 'the turn to Asian religions in the 1960s')]},
    'TECH_HZ_PUBLIC_PARKS': {
        'ors': [('Romanticism', 'draft'), ('Mass Transit', 'the city park reached by streetcar')],
        'tos': [('New Urbanism', 'Olmsted\'s parks and parkways are the model of planned green cities'),
                ('Highway Systems', 'the parkway')]},
    'TECH_HZ_CLIMATOLOGY': {'ors': [('Thermodynamics', 'draft'), ('Mechanical Computation', 'Richardson\'s numerical '
                                                                                            'weather computation, 1922')]},
    'TECH_HZ_PACKAGE_TOURS': {'ors': [('Railroad', 'draft'), ('Mass Transit', 'mass travel by rail')]},
    'TECH_HZ_SEASIDE_RESORTS': {'ors': [('Railroad', 'draft'), ('Package Tours', 'Cook\'s excursion trains to the sea'),
                                        ('Mass Transit', 'the railway resort')],
                                'tos': [('Water Sports', 'draft'), ('Extreme Sports', 'surfing grew up on the resort '
                                                                                      'beaches')]},
    'TECH_HZ_INTERNATIONAL_ORGANIZATIONS': {'ors': [('Telegraph', 'draft'), ('Foreign Policy', 'conference diplomacy')],
                                            'tos': [('Globalization', 'the bodies that set world standards')]},
    'TECH_HZ_SPIRITISM': {'ors': [('Pedagogy', 'draft'), ('Compulsory Education', 'Kardec was a schoolteacher')]},
    'TECH_HZ_STREETCARS': {'ors': [('Electricity', 'draft'), ('Mass Transit', 'electric traction of urban transit')],
                           'tos': [('Mass Transit', 'draft'), ('New Urbanism', 'the streetcar suburb and transit-oriented planning'),
                                   ('Highway Systems', 'urban transport')]},
    'TECH_HZ_PSYCHOANALYSIS': {'ors': [('Psychology', 'draft'), ('Expressionism', 'Vienna and Berlin around 1910: the '
                                                                                  'unconscious in art and in therapy')]},
    'TECH_HZ_MODERN_POLICING': {'ors': [('Industrial Lifestyle', 'draft'), ('Radio', 'the police radio patrol'),
                                        ('Mass Transit', 'the policed city')],
                                'tos': [('Criminology', 'draft'), ('Forensics', 'the police laboratory')]},
    'TECH_HZ_OIL_DRILLING': {'ors': [('Steam Power', 'draft'), ('Motorized Transportation', 'the motor car\'s demand '
                                                                                             'for oil'),
                                     ('Motorsports', 'the motor car')],
                             'tos': [('Refining', 'draft'), ('Plastics', 'oil as feedstock')]},
    'TECH_HZ_NEUROLOGY': {'ors': [('Voltaic Pile', 'draft'), ('Psychology', 'the nervous system and the mind'),
                                  ('X-Rays', 'medical imaging')],
                          'tos': [('Psychology', 'draft'), ('Neural Networks', 'the McCulloch-Pitts neuron (1943) came from neurology')]},
    'TECH_HZ_AERODYNAMICS': {'ors': [('Balloon', 'draft'), ('Motorized Transportation', 'the light petrol engine of '
                                                                                         'the Wright Flyer'),
                                     ('Motorsports', 'speed and streamlining')]},
    'TECH_HZ_BUILDING_CODES': {'ors': [('Firefighting', 'draft'), ('Elevators', 'the tall building the codes govern'),
                                       ('Incandescent Lighting', 'electrical codes'), ('Mass Transit', 'the dense city')],
                               'tos': [('Civil Engineering', 'draft'), ('Fire Suppression', 'sprinklers and fire '
                                                                                            'codes'),
                                       ('New Urbanism', 'zoning')]},
    'TECH_HZ_AIR_CONDITIONING': {'ors': [('Refrigeration', 'draft'), ('Home Appliances', 'the electric household '
                                                                                         'machine')]},
    'TECH_HZ_HOME_APPLIANCES': {'ors': [('Alternating Current', 'draft'), ('Radio', 'the electric home')]},
    'TECH_HZ_SECRET_SERVICES': {'ors': [('Foreign Policy', 'draft')],
                                'tos': [('Guerrilla Warfare', 'draft')]},
    # ---------------------------------------------------------------- ATOMIC
    'TECH_HZ_SIGNALS_INTELLIGENCE': {'ors': [('Radio', 'draft'), ('Atomic Lifestyle', 'the era gateway')],
                                     'tos': [('Decryption Machines', 'draft'), ('Cyberwarfare', 'intercepting traffic')]},
    'TECH_HZ_SEA_RESCUE': {'ors': [('Radio', 'draft'), ('Atomic Lifestyle', 'the era gateway')]},
    'TECH_HZ_PETROCHEMICALS': {'ors': [('Refining', 'draft'), ('Atomic Lifestyle', 'the era gateway'),
                                       ('Composites', 'polymer materials')],
                               'tos': [('Plastics', 'draft'), ('3D Printing', 'printing in plastics')]},
    'TECH_HZ_THEME_PARKS': {'ors': [('Animation', 'draft'), ('Urban Culture', 'leisure in the affluent society')]},
    'TECH_HZ_WORLD_HERITAGE': {'ors': [('Tourism', 'draft'), ('Urban Culture', 'the heritage of cities')]},
    'TECH_HZ_SUBURBIA': {'ors': [('Mass Transit', 'draft'), ('Urban Culture', 'the post-war metropolis')],
                         'tos': [('Franchises', 'draft'), ('New Urbanism', 'draft'), ('Megacities', 'the sprawling '
                                                                                                    'conurbation')]},
    'TECH_HZ_IMMERSIVE_CINEMA': {'ors': [('Television', 'draft'), ('3D Modelling', 'computer-made film images'),
                                         ('Urban Culture', 'the picture palace')]},
    'TECH_HZ_ELECTRONIC_GAMES': {'ors': [('Television', 'draft'), ('3D Modelling', 'computer graphics')],
                                 'tos': [('Personal Computers', 'draft'), ('Virtual Reality', 'games paid for the '
                                                                                              'headsets')]},
    'TECH_HZ_PHOTOLITHOGRAPHY': {'ors': [('Semiconductors', 'draft'), ('Microprocessor', 'the chip it prints'),
                                         ('Composites', 'materials science')],
                                 'tos': [('Microprocessor', 'draft'), ('Nanoelectronics', 'draft')]},
    'TECH_HZ_ELECTRON_MICROSCOPY': {'ors': [('Electronics', 'draft'), ('Genetics', 'seeing viruses and the cell'),
                                            ('Composites', 'materials science')]},
    'TECH_HZ_TRAFFIC_CONTROL': {'ors': [('Motorized Transportation', 'draft'), ('New Urbanism', 'urban traffic '
                                                                                               'planning'),
                                        ('Urban Culture', 'the motor city')]},
    'TECH_HZ_HIGH_SPEED_RAIL': {'ors': [('Electronics', 'draft'), ('Traffic Control', 'automatic train control and '
                                                                                     'signalling'),
                                        ('Urban Culture', 'fast trains between cities')]},
    'TECH_HZ_ATMOSPHERIC_CHEMISTRY': {
        'ors': [('Physical Chemistry', 'draft'), ('Astrogeology', 'the air of other planets: Venus and Mars'),
                ('Astrobiology', 'atmospheres and life')],
        'tos': [('Ecology', 'draft'), ('Climate Models', 'draft'), ('Ecological Engineering', 'repairing the '
                                                                                             'atmosphere')]},
    'TECH_HZ_UPPER_AIR_SOUNDINGS': {
        'ors': [('Flight', 'draft'), ('Atmospheric Chemistry', 'balloon soundings of ozone')],
        'tos': [('Advanced Aviation', 'draft'), ('Long-Range Forecasting', 'draft'), ('Chaos Theory', 'Lorenz\'s '
                                                                                                      'weather model')]},
    'TECH_HZ_AIRLINES': {'ors': [('Flight', 'draft'), ('Urban Culture', 'the jet age city')],
                         'tos': [('Advanced Aviation', 'draft'), ('Tourism', 'draft'), ('Space Tourism', 'airline '
                                                                                                      'travel to orbit')]},
    'TECH_HZ_AIR_TRAFFIC_CONTROL': {'ors': [('Radar', 'draft'), ('Airlines', 'the dense airline traffic it orders')]},
    'TECH_HZ_CIVIL_DEFENSE': {'ors': [('Aviation', 'draft'), ('New Urbanism', 'dispersal planning'),
                                      ('Urban Culture', 'the sheltered city')],
                              'tos': [('Highway Systems', 'draft'), ('Disaster Robots', 'civil protection')]},
    'TECH_HZ_INTEGRATED_AIR_DEFENSE': {'ors': [('Aviation', 'draft'), ('Civil Defense', 'defending cities from the air')],
                                       'tos': [('Radar', 'draft'), ('Stealth', 'built to defeat air defences')]},
    'TECH_HZ_BIOETHICS': {'ors': [('Genetics', 'draft')]},
    'TECH_HZ_ETHOLOGY': {'ors': [('Atomic Lifestyle', 'draft'), ('Genetics', 'the biology of behaviour')]},
    'TECH_HZ_GENE_BANKS': {'ors': [('Green Revolution', 'draft'), ('Genetics', 'keeping genetic diversity')]},
    'TECH_HZ_ARTIFICIAL_INTELLIGENCE': {
        'ors': [('Computer Science', 'draft'), ('Robotics', 'Shakey (1966-72) was artificial intelligence\'s first '
                                                            'test bed')],
        'tos': [('Robotics', 'draft'), ('Knowledge Management', 'draft')]},
    'TECH_HZ_COGNITIVE_SCIENCE': {'ors': [('Information Theory', 'draft'),
                                          ('Artificial Intelligence', 'both founded in 1956')]},
    # ---------------------------------------------------------------- INFORMATION
    'TECH_HZ_ADAPTIVE_OPTICS': {
        'ors': [('Laser', 'draft'), ('Planetary Exploration', 'telescopes for the planets')],
        'tos': [('Exoplanet Discovery', 'draft')], 'dep_later': True},
    'TECH_HZ_GAME_PLAYING_MACHINES': {'ors': [('Knowledge Management', 'draft'), ('War Simulations', 'war games and '
                                                                                                     'game theory')]},
    'TECH_HZ_GENERATIVE_ART': {'ors': [('Machine Learning', 'draft'), ('Streaming Media', 'digital media'),
                                       ('Virtual Society', 'online culture')]},
    'TECH_HZ_LANGUAGE_MODELS': {'ors': [('Machine Learning', 'draft'), ('Affective Algorithms', 'learning systems that '
                                                                                               'read people'),
                                        ('Media Psychology', 'language and media')]},
    'TECH_HZ_EXISTENTIAL_RISK_STUDIES': {'ors': [('Computational Sociology', 'draft'), ('Space Law', 'governance of '
                                                                                                    'new risks')],
                                         'tos': [('Synthetic Sentience', 'draft')]},
    'TECH_HZ_SPACE_WEATHER_FORECASTING': {'ors': [('Lunar Bases', 'draft'), ('Asteroid Belt Probes', 'deep-space '
                                                                                                    'probes measure '
                                                                                                    'the solar wind'),
                                                  ('Jovian Exploration', 'planetary radiation belts')]},
    'TECH_HZ_SPACE_DOMAIN_AWARENESS': {'ors': [('Satellite Navigation', 'draft'), ('Planetary Exploration', 'tracking '
                                                                                                            'spacecraft')]},
    'TECH_HZ_E_GOVERNMENT': {'ors': [('Communication Networks', 'draft'), ('Online Community', 'citizens online'),
                                     ('Cloud Computing', 'state registers in data centres')]},
    'TECH_HZ_HOME_AUTOMATION': {'ors': [('Communication Networks', 'draft'), ('Cloud Computing', 'the connected home'),
                                        ('Wearable Computers', 'everyday computing')]},
    'TECH_HZ_OCEAN_FLOOR_MINING': {'ors': [('Unmanned Naval Vehicles', 'draft'), ('Marine Architecture', 'seabed '
                                                                                                         'structures'),
                                           ('Military Robotics', 'remote machines')]},
    # ---------------------------------------------------------------- NANOTECH
    'TECH_HZ_MACHINE_ETHICS': {'ors': [('Synthetic Sentience', 'draft'), ('Droids', 'machines that act among people'),
                                       ('Affective Algorithms', 'machines that read people')]},
    'TECH_HZ_GROWN_ARCHITECTURE': {'ors': [('Biomimetics', 'draft'), ('Accelerated Germination', 'growing structures'),
                                           ('Vertical Farming', 'living buildings')]},
    'TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY': {'ors': [('Advanced Computers', 'draft'),
                                                  ('Amplified Wavelengths', 'photonic computing')]},
    'TECH_HZ_DEEP_TIME_ARCHIVES': {'ors': [('DNA Computing', 'draft'), ('Designer Microbiology', 'data written in '
                                                                                               'DNA'),
                                           ('Cybersocial Integration', 'the record of a society')]},
    'TECH_HZ_ROBOT_LEAGUES': {'ors': [('Automated Robotics', 'draft'), ('Battlefield Sports', 'machine sport'),
                                      ('Droids', 'walking robots')]},
    'TECH_HZ_MOLECULAR_MACHINES': {
        'ors': [('Nanotechnology', 'draft'), ('Nanomedicine', 'molecular devices in the body'),
                ('Nanorobotics', 'machines built from them'), ('Droids', 'machines')],
        'tos': [('Nanoelectronics', 'draft'), ('Nanorobotics', 'draft'), ('Nanomorphics', 'shape-changing matter'),
                ('Nano-Disassembly', 'molecular disassembly')]},
    'TECH_HZ_PRESSURIZED_ROVERS': {
        'ors': [('Lunar Bases', 'draft'), ('Lunar Manufacturing', 'vehicles built on the Moon'),
                ('Planetary Extraction', 'ranging prospectors'), ('Lunar Tourism', 'excursions'),
                ('Helium-3 Mining', 'regolith mining far from base')],
        'tos': [('Lunar Colonization', 'draft'), ('Planetary Colonization', 'draft'), ('Lunar Trade', 'moving goods '
                                                                                                     'on the Moon'),
                ('Planetary Economics', 'economies of the other worlds')]},
    'TECH_HZ_CIVILIZATIONAL_REFUGES': {
        'ors': [('Lunar Colonization', 'draft'), ('Planetary Colonization', 'settled worlds'),
                ('Vertical Farming', 'closed food supply'), ('Spin Gravity', 'habitats')],
        'tos': [('Planetary Colonization', 'draft'), ('Deep Space Colonies', 'the backup argument for settling space'),
                ('Planetary Trade', 'settled worlds')],
        'dev': 'Lunar Colonization and Planetary Colonization stand in adjacent columns: no cell between them for the '
               'subdivision'},
    'TECH_HZ_IN_SPACE_ASSEMBLY': {
        'ors': [('Automated Robotics', 'draft'), ('Orbital Flight', 'draft'), ('Space Tethers', 'orbital structures'),
                ('Superstrong Alloys', 'structural members'), ('Personal Robots', 'robot arms')],
        'tos': [('Orbital Megastructures', 'draft'), ('Planet Scouting', 'worldships')]},
    # ---------------------------------------------------------------- STELLAR
    'TECH_HZ_INTERPLANETARY_FEDERALISM': {
        'ors': [('Fusion Spacecraft', 'draft')],
        'tos': [('Cosmic Perspective', 'draft')], 'drop_to': ['Cultural Evolution'],
        'dev': 'Fusion Spacecraft and Cultural Evolution stand in adjacent columns: it can only be required by Cosmic '
               'Perspective, which Cultural Evolution feeds'},
}

# ---- second pass (2026-11-14): sources the explorer shows are still clean, chosen by subject --------------------
_UPD = {
    'TECH_HZ_FRESCO_PAINTING': {'ors': [('Dyeing', 'mineral and plant pigments'), ('Glazing', 'mineral colours'),
                                        ('Ornamentation', 'the decorated wall')], 'drop_to': [],
                                'tos': [('Ornamentation', 'draft'), ('Perspective', 'draft')]},
    'TECH_HZ_PUBLIC_BATHS': {'ors': [('Central Heating', 'the hypocaust that heated the thermae'), ('Plumbing', 'draft'),
                                     ('Leisure', 'bathing as public leisure'), ('Water Clocks', 'water engineering')]},
    'TECH_HZ_PROVINCIAL_ADMINISTRATION': {'ors': [('Meritocracy', 'governors chosen as officials, not born as client '
                                                                  'kings'),
                                                  ('Citizenship', 'the provincial and the citizen'),
                                                  ('City Planning', 'the provincial capitals'), ('Code of Laws', 'one law')]},
    'TECH_HZ_SPYCRAFT': {'ors': [('Cryptography', 'secret writing for secret agents'),
                                 ('Siege Warfare', 'military intelligence before the siege'),
                                 ('Meritocracy', 'the king\'s informers watched the officials')]},
    'TECH_HZ_FAMINE_RELIEF': {'ors': [('Currency', 'draft'), ('Canal Systems', 'grain moved by canal'),
                                      ('Qanats', 'irrigation and the harvest')]},
    'TECH_HZ_CATOPTRICS': {'ors': [('Geometry', 'draft'),
                                   ('Ancient Ballistics', 'Diocles\' On Burning Mirrors and the burning-mirror stories of '
                                                          'Archimedes belong to the engineers of war'),
                                   ('Geocentrism', 'Ptolemy wrote the Optics as well as the Almagest')]},
    'TECH_HZ_MITHRAISM': {'ors': [('Calendar', 'draft'), ('Military Training', 'draft'),
                                  ('Geocentrism', 'the astral cosmology of the mithraeum'),
                                  ('Siege Warfare', 'the soldiers\' cult of the frontier armies')]},
    'TECH_HZ_CASTLE_BUILDING': {'ors': [('Vassalage', 'draft'), ('Medieval Lifestyle', 'the era gateway: the castle is '
                                                                                       'the seat of medieval lordship')],
                                'tos': [('Feudalism', 'draft'), ('Chivalry', 'the mounted knight fought out of the '
                                                                             'castle'),
                                        ('Heraldry', 'the knight\'s arms')]},
    'TECH_HZ_CHANCERY': {'ors': [('Civil Service', 'draft'), ('Common Law', 'the writ and the enrolled record'),
                                 ('Medieval Lifestyle', 'the era gateway')]},
    'TECH_HZ_MYSTERY_PLAYS': {'ors': [('Guilds', 'draft'), ('Musical Notation', 'Quem quaeritis is a sung trope'),
                                      ('Poetry', 'the verse drama'), ('Polyphony', 'church music')]},
    'TECH_HZ_TRANSLATION_MOVEMENT': {'ors': [('Paper', 'draft'),
                                             ('Alchemy', 'the Arabic alchemy of Jabir was among the books Toledo '
                                                         'translated'),
                                             ('Infirmaries', 'Ibn Sina\'s Canon was translated by Gerard of Cremona')]},
    # Industrial: the order of the end-of-era chains matters; prio places them first
    'TECH_HZ_HEAVY_CHEMICALS': {'prio': 1},
    'TECH_HZ_SPECTROSCOPY': {'prio': 2, 'ors': [('Chemistry', 'draft'), ('Incandescent Lighting', 'light sources and '
                                                                                                  'their spectra'),
                                                ('X-Rays', 'the physics of radiation')]},
    'TECH_HZ_INTERNATIONAL_ORGANIZATIONS': {'prio': 3, 'ors': [('Telegraph', 'draft'), ('Foreign Policy', 'conference '
                                                                                                         'diplomacy'),
                                                               ('Artillery', 'the Hague conventions on the laws of '
                                                                             'war')],
                                            'tos': [('Foreign Policy', 'draft'), ('Globalization', 'the bodies that '
                                                                                                   'set world '
                                                                                                   'standards')]},
    'TECH_HZ_SECRET_SERVICES': {'prio': 4, 'ors': [('Foreign Policy', 'draft'), ('International Organizations', 'the '
                                                                                                             'intelligence '
                                                                                                             'of the great '
                                                                                                             'powers'),
                                                   ('Artillery', 'the general staffs\' intelligence bureaus')]},
    'TECH_HZ_NEUROLOGY': {'prio': 5, 'ors': [('Voltaic Pile', 'draft'), ('X-Rays', 'the new instruments of clinical '
                                                                                   'medicine'),
                                             ('Psychology', 'the nervous system and the mind')]},
    'TECH_HZ_PACKAGE_TOURS': {'prio': 10},
    'TECH_HZ_SEASIDE_RESORTS': {'prio': 11},
    'TECH_HZ_PUBLIC_PARKS': {'prio': 12},
    'TECH_HZ_BUILDING_CODES': {'prio': 13, 'ors': [('Firefighting', 'draft'), ('Elevators', 'the tall building the '
                                                                                             'codes govern'),
                                                   ('Public Parks', 'the urban reform that rebuilt Chicago after '
                                                                    '1871'),
                                                   ('Mass Transit', 'the dense city')]},
    'TECH_HZ_STREETCARS': {'prio': 14},
    'TECH_HZ_HOME_APPLIANCES': {'prio': 15},
    'TECH_HZ_AIR_CONDITIONING': {'prio': 16},
    'TECH_HZ_SPORTS_FEDERATIONS': {'prio': 17},
    'TECH_HZ_OIL_DRILLING': {'prio': 18},
    'TECH_HZ_OPEN_PIT_MINING': {'prio': 19, 'cells': [], 'ors': [('Civil Engineering', 'draft'),
                                                                 ('Oil Drilling', 'the extractive industries of the '
                                                                                  'motor age: steam shovels and drills')]},
    'TECH_HZ_AERODYNAMICS': {'prio': 20},
    'TECH_HZ_COMICS': {'prio': 21},
    'TECH_HZ_VARIETY_THEATRE': {'prio': 22},
    'TECH_HZ_SCIENCE_FICTION': {'prio': 23},
    'TECH_HZ_CLIMATOLOGY': {'prio': 24},
    'TECH_HZ_PSYCHOANALYSIS': {'prio': 25},
    'TECH_HZ_COMPARATIVE_RELIGION': {'prio': 26},
    'TECH_HZ_COSMISM': {'prio': 27, 'ors': [('Romanticism', 'draft'), ('Science Fiction', 'Tsiolkovsky wrote science '
                                                                                         'fiction himself'),
                                            ('Comparative Religion', 'a religious philosophy of the cosmos')]},
    'TECH_HZ_PERIODIC_LAW': {'prio': 28},
    'TECH_HZ_MODERN_POLICING': {'prio': 29},
    'TECH_HZ_SPIRITISM': {'prio': 30},
    # Atomic
    'TECH_HZ_SIGNALS_INTELLIGENCE': {'prio': 1},
    'TECH_HZ_SEA_RESCUE': {'prio': 2},
    'TECH_HZ_ATMOSPHERIC_CHEMISTRY': {'prio': 5},
    'TECH_HZ_UPPER_AIR_SOUNDINGS': {'prio': 6},
    'TECH_HZ_ARTIFICIAL_INTELLIGENCE': {'prio': 7},
    'TECH_HZ_COGNITIVE_SCIENCE': {'prio': 8},
    'TECH_HZ_AIRLINES': {'prio': 9},
    'TECH_HZ_AIR_TRAFFIC_CONTROL': {'prio': 10},
    'TECH_HZ_CIVIL_DEFENSE': {'prio': 11},
    'TECH_HZ_INTEGRATED_AIR_DEFENSE': {'prio': 12},
    'TECH_HZ_ETHOLOGY': {'prio': 13, 'ors': [('Atomic Lifestyle', 'draft'), ('Genetics', 'the biology of behaviour'),
                                             ('Astrobiology', 'the study of life')]},
    'TECH_HZ_GENE_BANKS': {'prio': 14, 'ors': [('Green Revolution', 'draft'), ('Genetics', 'keeping genetic diversity'),
                                               ('Ethology', 'the conservation sciences of the 1960s')]},
    'TECH_HZ_BIOETHICS': {'ors': [('Genetics', 'draft'), ('Minority Rights', 'the patients\' rights of the Belmont '
                                                                             'Report came out of the rights '
                                                                             'movements')]},
    'TECH_HZ_TRAFFIC_CONTROL': {'prio': 15},
    'TECH_HZ_HIGH_SPEED_RAIL': {'prio': 16},
    # Information
    'TECH_HZ_ADAPTIVE_OPTICS': {'ors': [('Laser', 'draft'), ('Planetary Exploration', 'telescopes for the planets'),
                                        ('Metamaterials', 'optics'), ('Jovian Exploration', 'imaging the planets')]},
    'TECH_HZ_SPACE_DOMAIN_AWARENESS': {'ors': [('Satellite Navigation', 'draft'),
                                               ('Missile Defense', 'the US Space Surveillance Network grew out of '
                                                                   'missile warning'),
                                               ('Planetary Exploration', 'tracking spacecraft')]},
    'TECH_HZ_GAME_PLAYING_MACHINES': {'ors': [('Knowledge Management', 'draft'), ('War Simulations', 'war games and '
                                                                                                     'game theory'),
                                              ('Virtual Reality', 'games')]},
    'TECH_HZ_EXISTENTIAL_RISK_STUDIES': {'ors': [('Computational Sociology', 'draft'),
                                                 ('Military Robotics', 'autonomous weapons are among the risks it '
                                                                       'studies'),
                                                 ('Brain-Machine Interface', 'machine minds')]},
    # Nanotech
    'TECH_HZ_EXO_EARTH_IMAGING': {'and_extra': ['Adaptive Optics'],
                                  'dev': 'Adaptive Optics becomes an AND: it is what lets a telescope image a planet'},
    'TECH_HZ_PRESSURIZED_ROVERS': {'ors': [('Lunar Bases', 'draft'), ('Lunar Trade', 'rovers carry the goods of the '
                                                                                     'Moon'),
                                           ('Lunar Manufacturing', 'vehicles built on the Moon'),
                                           ('Planetary Extraction', 'ranging prospectors')],
                                   'tos': [('Lunar Colonization', 'draft'), ('Planetary Colonization', 'draft'),
                                           ('Deep Space Colonies', 'crews living away from one base')]},
    'TECH_HZ_GROWN_ARCHITECTURE': {'ors': [('Biomimetics', 'draft'), ('Designer Microbiology', 'engineered microbes '
                                                                                               'that grow material'),
                                           ('Accelerated Germination', 'growing structures')]},
    'TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY': {'ors': [('Advanced Computers', 'draft'),
                                                  ('Quantum Computing', 'the threat it answers')],
                                          'tos': [('Quantum Computing', 'draft'),
                                                  ('Cybersocial Integration', 'the secure digital society'),
                                                  ('Cybernetics', 'secure machine links')]},
    'TECH_HZ_INTERPLANETARY_FEDERALISM': {'ors': [('Fusion Spacecraft', 'draft'),
                                                  ('Cultural Evolution', 'cohesion across worlds')]},
}
for _k, _v in _UPD.items():
    OVR.setdefault(_k, {}).update(_v)


# ---- third pass: the last 19 ---------------------------------------------------------------------------------
_UPD3 = {
    'TECH_HZ_MYSTERY_PLAYS': {'prio': 1},
    'TECH_HZ_CHANCERY': {'prio': 2, 'ors': [('Civil Service', 'draft'), ('Common Law', 'the writ and the enrolled record'),
                                            ('Parliaments', 'the chancery enrolled the statutes'),
                                            ('Medieval Lifestyle', 'the era gateway')]},
    'TECH_HZ_CASTLE_BUILDING': {'prio': 3, 'ors': [('Vassalage', 'draft'),
                                                   ('Medieval Lifestyle', 'the era gateway: the castle is the seat of '
                                                                          'medieval lordship'),
                                                   ('Tournaments', 'the chivalric world of the castle')]},
    'TECH_HZ_TRANSLATION_MOVEMENT': {'prio': 4},
    'TECH_HZ_NEUROLOGY': {'prio': 2},
    'TECH_HZ_SPECTROSCOPY': {'prio': 3},
    'TECH_HZ_OIL_DRILLING': {'prio': 6},
    'TECH_HZ_AERODYNAMICS': {'prio': 7},
    'TECH_HZ_OPEN_PIT_MINING': {'prio': 8},
    'TECH_HZ_PERIODIC_LAW': {'prio': 9},
    'TECH_HZ_SPORTS_FEDERATIONS': {'ors': [('Lawn Sports', 'draft'), ('Motorsports', 'organised sport: the governing '
                                                                                     'bodies of motor racing, 1904'),
                                           ('Public Parks', 'the playing fields of the city parks')]},
    'TECH_HZ_CLIMATOLOGY': {'ors': [('Thermodynamics', 'draft'), ('Mechanical Computation', 'Richardson\'s numerical '
                                                                                           'weather computation, 1922'),
                                    ('Radio', 'weather reports gathered by wireless')]},
    'TECH_HZ_COMPARATIVE_RELIGION': {'ors': [('Research Universities', 'draft'),
                                             ('Compulsory Education', 'religion as a school and university subject'),
                                             ('Psychoanalysis', 'Freud\'s Totem and Taboo and Jung: the psychology of '
                                                                'religion grew beside it')]},
    'TECH_HZ_SPIRITISM': {'ors': [('Pedagogy', 'draft'), ('Compulsory Education', 'Kardec was a schoolteacher'),
                                  ('Psychoanalysis', 'Jung\'s dissertation (1902) studied a spiritist medium')]},
    'TECH_HZ_ELECTRONIC_GAMES': {'ors': [('Television', 'draft'), ('3D Modelling', 'computer graphics'),
                                         ('Computer Networks', 'Spacewar! and the PLATO games ran on shared computers')]},
    'TECH_HZ_BIOETHICS': {'prio': 3},
    'TECH_HZ_GAME_PLAYING_MACHINES': {'prio': 1},
    'TECH_HZ_EXISTENTIAL_RISK_STUDIES': {'prio': 2},
    'TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY': {'ors': [('Advanced Computers', 'draft'),
                                                  ('Quantum Computing', 'the threat it answers'),
                                                  ('Cybersocial Integration', 'the secure digital society')],
                                          'tos': [('Quantum Computing', 'draft'),
                                                  ('Binary Legislation', 'law executed by machines needs secure keys'),
                                                  ('Cybernetics', 'secure machine links')]},
    'TECH_HZ_INTERPLANETARY_FEDERALISM': {'ors': [('Fusion Spacecraft', 'draft'),
                                                  ('Closed Economies', 'the self-sufficient economies of the worlds it '
                                                                       'federates'),
                                                  ('Cultural Evolution', 'cohesion across worlds')]},
}
for _k, _v in _UPD3.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- fourth pass ------------------------------------------------------------------------------------------------
_UPD4 = {
    'TECH_HZ_CASTLE_BUILDING': {'tos': [('Feudalism', 'draft'), ('Chivalry', 'the mounted knight fought out of the castle'),
                                        ('Gunpowder', 'siege cannon were built to break the castle')]},
    'TECH_HZ_TRANSLATION_MOVEMENT': {'ors': [('Paper', 'draft'),
                                             ('Alchemy', 'the Arabic alchemy of Jabir was among the books Toledo '
                                                         'translated'),
                                             ('Infirmaries', 'Ibn Sina\'s Canon was translated by Gerard of Cremona'),
                                             ('Education', 'the universities taught the translated books')]},
    'TECH_HZ_NEUROLOGY': {'prio': 2, 'ors': [('Voltaic Pile', 'draft'),
                                             ('Radio', 'valve amplifiers made nerve signals measurable: Berger\'s '
                                                       'EEG (1924), Adrian\'s nerve recordings (1925-28)'),
                                             ('X-Rays', 'the new instruments of clinical medicine')]},
    'TECH_HZ_PERIODIC_LAW': {'prio': 3, 'ors': [('Research Universities', 'draft'),
                                                ('X-Rays', 'Moseley\'s X-ray spectra (1913) gave the table its atomic '
                                                           'numbers'),
                                                ('Spectroscopy', 'Bunsen and Kirchhoff\'s new elements fed the table')]},
    'TECH_HZ_SPECTROSCOPY': {'prio': 4},
    'TECH_HZ_COMICS': {'ors': [('Journalism', 'draft'),
                               ('Animation', 'Winsor McCay drew both; the comic book (1938) and manga came after the '
                                             'animated cartoon'),
                               ('Science Fiction', 'the comic book grew out of the pulp magazines; Siegel and Shuster '
                                                   'came from science-fiction fandom')]},
    'TECH_HZ_WORLD_HERITAGE': {'ors': [('Tourism', 'draft'), ('Urban Culture', 'the heritage of cities'),
                                       ('Airlines', 'mass air travel to the monuments')]},
    'TECH_HZ_HOME_AUTOMATION': {'ors': [('Communication Networks', 'draft'), ('Cloud Computing', 'the connected home'),
                                        ('Wearable Computers', 'everyday computing'),
                                        ('Streaming Media', 'the networked home media centre')]},
    'TECH_HZ_LANGUAGE_MODELS': {'prio': 3, 'ors': [('Machine Learning', 'draft'),
                                                   ('Affective Algorithms', 'learning systems that read people'),
                                                   ('Media Psychology', 'language and media'),
                                                   ('Streaming Media', 'the text and media of the web they learn '
                                                                       'from')]},
}
for _k, _v in _UPD4.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- fifth pass -------------------------------------------------------------------------------------------------
_UPD5 = {
    'TECH_HZ_SPIRITISM': {'ors': [('Pedagogy', 'draft'), ('Compulsory Education', 'Kardec was a schoolteacher'),
                                  ('Psychoanalysis', 'Jung\'s dissertation (1902) studied a spiritist medium'),
                                  ('Comparative Religion', 'the new religious movements of the century')]},
    'TECH_HZ_COMICS': {'ors': [('Journalism', 'draft'),
                               ('Animation', 'Winsor McCay drew both; the comic book (1938) and manga came after the '
                                             'animated cartoon'),
                               ('Science Fiction', 'the comic book grew out of the pulp magazines; Siegel and Shuster '
                                                   'came from science-fiction fandom'),
                               ('Variety Theatre', 'the comic strip and the music hall were the popular entertainments '
                                                   'of the 1890s')]},
    'TECH_HZ_SPECTROSCOPY': {'ors': [('Chemistry', 'draft'), ('Incandescent Lighting', 'light sources and their spectra'),
                                     ('X-Rays', 'the physics of radiation'),
                                     ('Climatology', 'WEAK, forced by the full Industrial era: Tyndall\'s infrared '
                                                     'absorption measurements of gases (1859) belong to both')]},
    'TECH_HZ_REWILDING': {'prio': 1, 'ors': [('Conservation Biology', 'draft'),
                                             ('Industrial Ecology', 'restoring industrial land'),
                                             ('Marine Architecture', 'reef and coast restoration')]},
}
for _k, _v in _UPD5.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- sixth pass -------------------------------------------------------------------------------------------------
_UPD6 = {
    'TECH_HZ_SPECTROSCOPY': {'prio': 0, 'ors': [('Chemistry', 'draft'),
                                                ('Gas Lighting', 'draft: Bunsen\'s gas burner gave the clean flame of '
                                                                 'flame spectroscopy'),
                                                ('Incandescent Lighting', 'light sources and their spectra'),
                                                ('X-Rays', 'the physics of radiation')]},
    'TECH_HZ_HEAVY_CHEMICALS': {'prio': 1, 'ors': [('Chemistry', 'draft'),
                                                   ('Gas Lighting', 'coal gas works and their by-products'),
                                                   ('Synthetic Dyes', 'the dye works were the first big chemical firms'),
                                                   ('Organic Chemistry', 'industrial chemistry')]},
    'TECH_HZ_COMICS': {'prio': 23},
    'TECH_HZ_E_GOVERNMENT': {'ors': [('Communication Networks', 'draft'), ('Online Community', 'citizens online'),
                                     ('Cloud Computing', 'state registers in data centres'),
                                     ('Open Knowledge', 'open government data')]},
}
for _k, _v in _UPD6.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- seventh pass -------------------------------------------------------------------------------------------------
_UPD7 = {
    'TECH_HZ_HEAVY_CHEMICALS': {'era': 'RENAISSANCE',
                                'ors': [('Chemistry', 'draft'),
                                        ('Hot Air Balloon', 'Charles filled his balloon (1783) with hydrogen made from '
                                                            'iron and oil of vitriol')],
                                'dev': 'ERA moved from Industrial to Renaissance: the Industrial era has no free cell its '
                                       'arrows can reach, and the industry it names began in the 18th century '
                                       '(Roebuck 1746, Leblanc 1791, Tennant 1799)'},
    'TECH_HZ_E_GOVERNMENT': {'tos': [('Digitization', 'draft'), ('Binary Legislation', 'the state run as code')]},
}
for _k, _v in _UPD7.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- eighth pass ------------------------------------------------------------------------------------------------
_UPD8 = {
    'TECH_HZ_E_GOVERNMENT': {'prio': 1},
    'TECH_HZ_REUSABLE_LAUNCHERS': {'ors': [('Commercial Spaceflight', 'draft'),
                                           ('Space Tourism', 'New Shepard flew tourists on a reused booster'),
                                           ('Asteroid Belt Probes', 'cheap deep-space launches')]},
}
for _k, _v in _UPD8.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- ninth pass: review of the remaining automatic choices ------------------------------------------------------
_UPD9 = {
    'TECH_HZ_MANICHAEISM': {'ors': [('The Codex', 'draft: its illuminated books'), ('Dualism', 'draft'),
                                    ('Calligraphy', 'the Manichaean script'), ('Aesthetics', 'the art of the book')]},
    'TECH_HZ_PLAYING_CARDS': {'ors': [('Woodblock Printing', 'draft'), ('Algebra', 'the arithmetic of chance'),
                                      ('Tournaments', 'the games of the court'), ('Compass', 'Song China\'s inventions')]},
    'TECH_HZ_CRYPTANALYSIS': {'dep_later': True, 'tos': [('Political Philosophy', 'draft')]},
    'TECH_HZ_RESIDENT_EMBASSIES': {'and_extra': ['Cryptanalysis'],
                                   'dev': 'Cryptanalysis becomes an AND: the cipher secretaries of Milan and Venice read '
                                          'the dispatches of the resident ambassadors'},
    'TECH_HZ_HORSE_RACING': {'tos': [('Statistics', 'Galton studied heredity from pedigrees')]},
    'TECH_HZ_WATER_CLOSETS': {'ors': [('Atmospheric Engine', 'draft'),
                                      ('Replaceable Parts', 'Bramah, who patented the water closet (1778), was the '
                                                            'machine and lock maker of precision parts')],
                              'tos': [('Modern Sanitation', 'draft'), ('Modern Health Care', 'public health')]},
    'TECH_HZ_ASTEROID_DEFLECTION': {'ors': [('Asteroid Belt Probes', 'draft'),
                                            ('Weaponized Lasers', 'directed-energy deflection studies'),
                                            ('Jovian Exploration', 'deep-space navigation')],
                                    'tos': [('Asteroid Mining', 'draft'), ('Planetary Defenses', 'DART was a planetary '
                                                                                                 'defence test')]},
    'TECH_HZ_GENERATIVE_ART': {'ors': [('Machine Learning', 'draft'), ('Streaming Media', 'digital media'),
                                       ('Virtual Society', 'online culture'), ('3D Printing', 'generative design')]},
}
for _k, _v in _UPD9.items():
    OVR.setdefault(_k, {}).update(_v)

_UPD10 = {
    'TECH_HZ_MANICHAEISM': {'ors': [('The Codex', 'draft: its illuminated books'), ('Dualism', 'draft'),
                                    ('Calligraphy', 'the Manichaean script'), ('Aesthetics', 'the art of the book'),
                                    ('Poetry', 'the Manichaean psalm-books'),
                                    ('Geocentrism', 'its cosmology of light and the heavens')]},
    'TECH_HZ_WATER_CLOSETS': {'prio': 1, 'ors': [('Atmospheric Engine', 'draft'),
                                                 ('Replaceable Parts', 'Bramah, who patented the water closet (1778), '
                                                                       'made precision locks and machine parts'),
                                                 ('Coke Smelting', 'cast-iron soil pipes')]},
    'TECH_HZ_GENERATIVE_ART': {'prio': 4},
    'TECH_HZ_REUSABLE_LAUNCHERS': {'prio': 5},
}
for _k, _v in _UPD10.items():
    OVR.setdefault(_k, {}).update(_v)

_UPD11 = {
    'TECH_HZ_PNEUMATIC_CHEMISTRY': {'prio': 0},
    'TECH_HZ_HOME_AUTOMATION': {'prio': 2},
    'TECH_HZ_REUSABLE_LAUNCHERS': {'prio': 3, 'ors': [('Commercial Spaceflight', 'draft'),
                                                      ('Space Tourism', 'New Shepard flew tourists on a reused booster'),
                                                      ('Asteroid Belt Probes', 'cheap deep-space launches'),
                                                      ('Graphene Alloys', 'light, strong airframes')]},
}
for _k, _v in _UPD11.items():
    OVR.setdefault(_k, {}).update(_v)

# ---- twelfth pass: icons of earlier techs that a new link would make redundant -----------------------------------
_UPD12 = {
    'TECH_HZ_PROVINCIAL_ADMINISTRATION': {'ors': [('Meritocracy', 'governors chosen as officials, not born as client '
                                                                  'kings'),
                                                  ('City Planning', 'the provincial capitals'), ('Code of Laws', 'one law')]},
    'TECH_HZ_GLASSHOUSES': {'drop_to': ['Botany'],
                            'tos': [('Agricultural Engineering', 'forcing and acclimatising crops under glass')],
                            'dev': 'not required by Botany: Botany already shows the icon of Physic Gardens (round 7), '
                                   'which Glasshouses itself needs - a second icon would be redundant'},
    'TECH_HZ_PERIODIC_LAW': {'drop_to': ['Quantum Physics'],
                             'dev': 'not required by Quantum Physics: it already shows the icon of X-Rays (round 7), '
                                    'which Periodic Law itself needs'},
    'TECH_HZ_COSMISM': {'ors': [('Romanticism', 'draft'), ('Comparative Religion', 'a religious philosophy of the '
                                                                                   'cosmos'),
                                ('Science Fiction', 'Tsiolkovsky wrote science fiction himself')]},
    'TECH_HZ_AIRLINES': {'tos': [], 'dep_later': True,
                         'dev': 'required by Air Traffic Control (round 8), which orders airline traffic'},
    'TECH_HZ_MISSILE_DEFENSE': {'drop_to': ['Weaponized Lasers'],
                                'dev': 'not required by Weaponized Lasers: it already needs it through Asteroid Mining'},
    'TECH_HZ_CIVIL_DEFENSE': {'tos': [], 'dep_later': True,
                              'dev': 'required by Integrated Air Defense (round 8)'},
}
for _k, _v in _UPD12.items():
    OVR.setdefault(_k, {}).update(_v)

_UPD13 = {
    'TECH_HZ_GLASSHOUSES': {'tos': [('Agricultural Engineering', 'forcing and acclimatising crops under glass'),
                                    ('Hydroponics', 'growing without soil under glass')]},
    'TECH_HZ_SPACE_WEATHER_FORECASTING': {'prio': 2},
}
for _k, _v in _UPD13.items():
    OVR.setdefault(_k, {}).update(_v)

OVR['TECH_HZ_ADAPTIVE_OPTICS']['prio'] = 1

OVR['TECH_HZ_COSMISM']['ors'] = [('Romanticism', 'draft'), ('Comparative Religion', 'a religious philosophy of the cosmos')]

# ---- thirteenth pass: every inserted column holds at least three techs -----------------------------------------
for _t, _c in (('TECH_HZ_WINDOW_GLASS', '40+'), ('TECH_HZ_PUPPETRY', '40+'), ('TECH_HZ_FAMINE_RELIEF', '40+'),
               ('TECH_HZ_FOLKLORE_STUDIES', '60+'), ('TECH_HZ_ZOOLOGICAL_GARDENS', '60+'), ('TECH_HZ_WATER_CLOSETS', '60+'),
               ('TECH_HZ_COSMISM', '70+4'), ('TECH_HZ_MODERN_POLICING', '70+4'),
               ('TECH_HZ_WORLD_HERITAGE', '85+3'), ('TECH_HZ_GENE_BANKS', '85+3'), ('TECH_HZ_COGNITIVE_SCIENCE', '85+3'),
               ('TECH_HZ_ASTEROID_DEFLECTION', '98+'), ('TECH_HZ_OCEAN_FLOOR_MINING', '98+'),
               ('TECH_HZ_EXISTENTIAL_RISK_STUDIES', '98+'),
               ('TECH_HZ_GROWN_ARCHITECTURE', '109+2'), ('TECH_HZ_DEEP_TIME_ARCHIVES', '109+2'),
               ('TECH_HZ_PRESSURIZED_ROVERS', '109+2')):
    OVR.setdefault(_t, {})['col'] = _c
OVR.setdefault('TECH_HZ_TRAFFIC_CONTROL', {}).update({
    'drop_to': ['Automated Traffic', 'Highway Systems'], 'dep_later': True,
    'dev': 'required by High-Speed Rail (round 8, automatic train control); not by Automated Traffic, which already '
           'needs it through the Nanotech gateway, nor by Highway Systems, which stands left of the free cells'})

for _t, _c in (('TECH_HZ_PNEUMATIC_CHEMISTRY', '60+'), ('TECH_HZ_LANGUAGE_MODELS', '98+'), ('TECH_HZ_GAIANISM', '98+'),
               ('TECH_HZ_EXO_EARTH_IMAGING', '109+1'), ('TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', '109+1'),
               ('TECH_HZ_COMMONS_GOVERNANCE', '109+1')):
    OVR.setdefault(_t, {})['col'] = _c

OVR.setdefault('TECH_HZ_PUBLIC_MUSEUMS', {}).update({'col': '60+', 'ors': [
    ('Scientific Societies', 'draft'), ('Scientific Expeditions', 'the collections the expeditions brought home')]})
OVR['TECH_HZ_REUSABLE_LAUNCHERS']['prio'] = 1
OVR.setdefault('TECH_HZ_SPACE_WEATHER_FORECASTING', {})['col'] = '98+'

OVR['TECH_HZ_GENERATIVE_ART']['prio'] = 1


OVR['TECH_HZ_LANGUAGE_MODELS']['ors'] = OVR['TECH_HZ_LANGUAGE_MODELS']['ors'] + [('Brain-Machine Interface', 'speech neuroprostheses decode brain signals with language models')]


for _t, _c in (('TECH_HZ_LANGUAGE_MODELS', '98+2'), ('TECH_HZ_EXISTENTIAL_RISK_STUDIES', '98+2'),
               ('TECH_HZ_ASTEROID_DEFLECTION', '98+2'), ('TECH_HZ_SPACE_WEATHER_FORECASTING', '98+1'),
               ('TECH_HZ_OCEAN_FLOOR_MINING', '98+1'), ('TECH_HZ_REUSABLE_LAUNCHERS', '98+1')):
    OVR.setdefault(_t, {})['col'] = _c

OVR['TECH_HZ_ASTEROID_DEFLECTION']['col'] = '98+1'


OVR.setdefault('TECH_HZ_ELECTRIC_VEHICLES', {}).update({
    'col': '98+2',
    'ors': [('Lithium-Ion Batteries', 'draft'), ('Grid Storage', 'batteries'),
            ('Graphene Alloys', 'light, strong vehicle structures and battery electrodes')],
    'tos': [('Autonomous Vehicles', 'draft'), ('Automated Traffic', 'self-driving electric fleets')]})

# ---- part 2b (the destinies) ----------------------------------------------------------------------------------
_UPD2B = {
    'TECH_HZ_VERIFICATION_REGIMES': {'drop_to': ['Perpetual Peace (R8)'], 'dep_later': True,
                                     'dev': 'Perpetual Peace (round 8) takes it as an AND (declared on its side)'},
    'TECH_HZ_PERPETUAL_PEACE': {'and_extra': ['Verification Regimes']},
    'TECH_HZ_WEIGHTED_REPRESENTATION': {'tos': [('Precision Social Engineering', 'voting rules for a population of '
                                                                                 'many worlds'),
                                                ('Cultural Evolution', 'cohesion across worlds')],
                                        'dev': 'Colony Governance is optional for Kardashev Ascension (a dependent there '
                                               'would not weave it in, a prerequisite there would make it mandatory)'},
    'TECH_HZ_STELLAR_COMMONS': {'ors': [('Statites', 'draft'), ('Cosmic Perspective', 'the Sun as a shared inheritance')],
                                'tos': [('Astroengineering', 'draft')],
                                'dev': 'Colony Governance dropped: it is optional for Kardashev Ascension'},
    'TECH_HZ_SWARM_ORCHESTRATION': {'ors': [('Statites', 'draft'), ('Star Lifting', 'the swarm and the star it works'),
                                            ('Launch Loops', 'the lift capacity that builds the swarm')],
                                    'tos': [('Astroengineering', 'draft')]},
    'TECH_HZ_ANCESTRAL_RECONSTRUCTION': {'tos': [('Posthumanism', 'the reconstructed past joins the post-human present'),
                                                 ('Adaptive Radiation', 'the long view of descent')]},
    'TECH_HZ_ECOPOIESIS': {'prio': 1},
    'TECH_HZ_HABITAT_BIOSECURITY': {'prio': 2},
}
for _k, _v in _UPD2B.items():
    OVR.setdefault(_k, {}).update(_v)

OVR['TECH_HZ_SWARM_ORCHESTRATION']['ors'] = [('Statites', 'draft'),
                                             ('Planet Cracking', 'the swarm is built from a dismantled planet'),
                                             ('Launch Arcology', 'the lift capacity that builds the swarm')]

OVR.setdefault('TECH_HZ_INTERPLANETARY_POWER_BEAMING', {}).update({
    'or': 'Galactic Lifestyle', 'and': ['Beamed Propulsion'],
    'dev': 'Statites dropped as an AND: Star Lifting already shows the icon of Statites (round 7, frozen); a '
           'prerequisite of Star Lifting that needs Statites would make that icon redundant'})
OVR.setdefault('TECH_HZ_GOSSAMER_STRUCTURES', {}).update({
    'drop_to': ['Atomic Scale Engineering', 'Statites'],
    'tos': [('Star Lifting', 'sails, mirrors and statites are gossamer structures')],
    'dev': 'not required by Atomic Scale Engineering: Launch Loops (round 7) needs it, and Statites (round 7) would then '
           'carry a redundant Beamed Propulsion icon; Statites is round 7 (frozen)'})

OVR.setdefault('TECH_HZ_DIRECTED_ENERGY_DEFLECTION', {}).update({
    'ors': [('Photonic Satellites', 'draft'), ('Pulsar Navigation', 'deep-space tracking')],
    'tos': [('Planetary Defenses', 'draft')]})

OVR['TECH_HZ_DIRECTED_ENERGY_DEFLECTION']['prio'] = 0


# ---- repair pass (2026-11-15): sources must be TRUE predecessors (coordinator) -----------------------------------
_REP = {
    'TECH_HZ_HOME_APPLIANCES': [('Alternating Current', 'draft'), ('Electricity', 'draft')],
    'TECH_HZ_MODERN_POLICING': [('Industrial Lifestyle', 'draft'),
                                ('Telegraph', 'the police telegraph linked the station houses (Boston 1852, London 1867)')],
    'TECH_HZ_OIL_DRILLING': [('Steam Power', 'draft'), ('Geology', 'draft'),
                             ('Machine Tools', 'the drilling rig: cable tools, casing and the steam engine came from the '
                                               'machine shops')],
    'TECH_HZ_ETHOLOGY': [('Atomic Lifestyle', 'draft'), ('Ecology', 'animal ecology and the study of behaviour grew '
                                                                    'together (Elton 1927, Lorenz, Tinbergen)')],
    'TECH_HZ_ATMOSPHERIC_CHEMISTRY': [('Physical Chemistry', 'draft'),
                                      ('Long-Range Forecasting', 'the meteorological network that measured the air')],
    'TECH_HZ_PERIODIC_LAW': [('Research Universities', 'draft'), ('Chemistry', 'draft'),
                             ('Spectroscopy', 'Bunsen and Kirchhoff\'s spectroscopic elements (1860-61) were among those '
                                              'Mendeleev ordered')],
    'TECH_HZ_VARIETY_THEATRE': [('Gas Lighting', 'draft'), ('Incandescent Lighting', 'the lit stage of the music hall')],
    'TECH_HZ_SPIRITISM': [('Pedagogy', 'draft'), ('Journalism', 'draft: the Revue Spirite (1858)')],
}
for _k, _v in _REP.items():
    OVR.setdefault(_k, {})['ors'] = _v
    OVR[_k]['prio'] = -1
