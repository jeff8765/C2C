p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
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
    'TECH_HZ_CLIMATOLOGY': {'ors': [('Thermodynamics', 'draft'), ('Mechanical Computation', 'Richardson\\'s numerical '
                                                                                           'weather computation, 1922'),
                                    ('Radio', 'weather reports gathered by wireless')]},
    'TECH_HZ_COMPARATIVE_RELIGION': {'ors': [('Research Universities', 'draft'),
                                             ('Compulsory Education', 'religion as a school and university subject'),
                                             ('Psychoanalysis', 'Freud\\'s Totem and Taboo and Jung: the psychology of '
                                                                'religion grew beside it')]},
    'TECH_HZ_SPIRITISM': {'ors': [('Pedagogy', 'draft'), ('Compulsory Education', 'Kardec was a schoolteacher'),
                                  ('Psychoanalysis', 'Jung\\'s dissertation (1902) studied a spiritist medium')]},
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
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""    (49, 'MEDIEVAL: room at the end of the era (the edge into Renaissance is crossed by one arrow)'),"""
new=old+"""
    (49, 'MEDIEVAL: second column at the end of the era'),"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
