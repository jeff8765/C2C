p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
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
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""    (49, 'MEDIEVAL: room at the end of the era (the edge into Renaissance is crossed by one arrow)'),"""
new="""    (40, 'CLASSICAL: room at the end of the era (the edge into Medieval is crossed by one arrow)'),
"""+old
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
