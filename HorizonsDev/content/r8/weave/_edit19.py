p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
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
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
