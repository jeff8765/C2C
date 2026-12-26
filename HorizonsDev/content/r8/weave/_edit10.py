p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s=s.rstrip()
assert s.endswith('}')
s=s[:-1]+'''}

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
                                 ('Meritocracy', 'the king\\'s informers watched the officials')]},
    'TECH_HZ_FAMINE_RELIEF': {'ors': [('Currency', 'draft'), ('Canal Systems', 'grain moved by canal'),
                                      ('Qanats', 'irrigation and the harvest')]},
    'TECH_HZ_CATOPTRICS': {'ors': [('Geometry', 'draft'),
                                   ('Ancient Ballistics', 'Diocles\\' On Burning Mirrors and the burning-mirror stories of '
                                                          'Archimedes belong to the engineers of war'),
                                   ('Geocentrism', 'Ptolemy wrote the Optics as well as the Almagest')]},
    'TECH_HZ_MITHRAISM': {'ors': [('Calendar', 'draft'), ('Military Training', 'draft'),
                                  ('Geocentrism', 'the astral cosmology of the mithraeum'),
                                  ('Siege Warfare', 'the soldiers\\' cult of the frontier armies')]},
    'TECH_HZ_CASTLE_BUILDING': {'ors': [('Vassalage', 'draft'), ('Medieval Lifestyle', 'the era gateway: the castle is '
                                                                                       'the seat of medieval lordship')],
                                'tos': [('Feudalism', 'draft'), ('Chivalry', 'the mounted knight fought out of the '
                                                                             'castle'),
                                        ('Heraldry', 'the knight\\'s arms')]},
    'TECH_HZ_CHANCERY': {'ors': [('Civil Service', 'draft'), ('Common Law', 'the writ and the enrolled record'),
                                 ('Medieval Lifestyle', 'the era gateway')]},
    'TECH_HZ_MYSTERY_PLAYS': {'ors': [('Guilds', 'draft'), ('Musical Notation', 'Quem quaeritis is a sung trope'),
                                      ('Poetry', 'the verse drama'), ('Polyphony', 'church music')]},
    'TECH_HZ_TRANSLATION_MOVEMENT': {'ors': [('Paper', 'draft'),
                                             ('Alchemy', 'the Arabic alchemy of Jabir was among the books Toledo '
                                                         'translated'),
                                             ('Infirmaries', 'Ibn Sina\\'s Canon was translated by Gerard of Cremona')]},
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
                                                   ('Artillery', 'the general staffs\\' intelligence bureaus')]},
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
    'TECH_HZ_BIOETHICS': {'ors': [('Genetics', 'draft'), ('Minority Rights', 'the patients\\' rights of the Belmont '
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
'''
open(p,'w',encoding='utf-8',newline='\n').write(s+'\n')
p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""        prereqs = []
        for nmx in src_names:"""
new="""        src_names = src_names + list(o.get('and_extra', []))
        prereqs = []
        for nmx in src_names:"""
assert old in s; s=s.replace(old,new)
old="""        return (tw.ERAS.index(tw.PLAN_ERA.get(d['era'], d['era'])), pl.xof(p) if p else 0, d['type'])
    for d in sorted(draft, key=key):
        pl.place(d)
    for t, r in pl.placed.items():"""
new="""        return (tw.ERAS.index(tw.PLAN_ERA.get(d['era'], d['era'])), OVR.get(d['type'], {}).get('prio', 50),
                pl.xof(p) if p else 0, d['type'])
    for d in sorted(draft, key=key):
        pl.place(d)
    for t, r in pl.placed.items():"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='explore_r8.py'
s=open(p,encoding='utf-8').read()
s=s.replace("""        return (tw.ERAS.index(tw.PLAN_ERA.get(d['era'], d['era'])), pl.xof(p) if p else 0, d['type'])""","""        return (tw.ERAS.index(tw.PLAN_ERA.get(d['era'], d['era'])), P.OVR.get(d['type'], {}).get('prio', 50),
                pl.xof(p) if p else 0, d['type'])""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
