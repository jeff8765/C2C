p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- eighth pass ------------------------------------------------------------------------------------------------
_UPD8 = {
    'TECH_HZ_E_GOVERNMENT': {'prio': 1},
    'TECH_HZ_REUSABLE_LAUNCHERS': {'ors': [('Commercial Spaceflight', 'draft'),
                                           ('Space Tourism', 'New Shepard flew tourists on a reused booster'),
                                           ('Asteroid Belt Probes', 'cheap deep-space launches')]},
}
for _k, _v in _UPD8.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
