def sub(p, old, new, n=1):
    s=open(p,encoding='utf-8').read()
    assert s.count(old)==n, (p, old[:70], s.count(old))
    s=s.replace(old,new)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
for line in ["""    (49, 'MEDIEVAL: second column at the end of the era'),\n""",
             """    (60, 'RENAISSANCE: second column at the end of the era'),\n""",
             """    (70, 'INDUSTRIAL: fifth column at the end of the era'),\n""",
             """    (85, 'ATOMIC: fourth column at the end of the era'),\n""",
             """    (98, 'INFORMATION: second column at the end of the era'),\n"""]:
    sub(p, line, '')
p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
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
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
