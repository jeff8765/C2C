p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- ninth pass: review of the remaining automatic choices ------------------------------------------------------
_UPD9 = {
    'TECH_HZ_MANICHAEISM': {'ors': [('The Codex', 'draft: its illuminated books'), ('Dualism', 'draft'),
                                    ('Calligraphy', 'the Manichaean script'), ('Aesthetics', 'the art of the book')]},
    'TECH_HZ_PLAYING_CARDS': {'ors': [('Woodblock Printing', 'draft'), ('Algebra', 'the arithmetic of chance'),
                                      ('Tournaments', 'the games of the court'), ('Compass', 'Song China\\'s inventions')]},
    'TECH_HZ_CRYPTANALYSIS': {'dep_later': True, 'tos': [('Political Philosophy', 'draft')]},
    'TECH_HZ_RESIDENT_EMBASSIES': {'and_extra': ['Cryptanalysis'],
                                   'dev': 'Cryptanalysis becomes an AND: the cipher secretaries of Milan and Venice read '
                                          'the dispatches of the resident ambassadors'},
    'TECH_HZ_HORSE_RACING': {'tos': [('Selective Breeding', 'draft'),
                                     ('Statistics', 'Galton studied heredity from pedigrees')]},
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
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""    (98, 'INFORMATION: room at the end of the era (the edge into Nanotech is crossed by three arrows)'),"""
new=old+"""
    (98, 'INFORMATION: second column at the end of the era'),"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
