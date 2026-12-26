p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
OVR.setdefault('TECH_HZ_ELECTRIC_VEHICLES', {}).update({
    'col': '98+2',
    'ors': [('Lithium-Ion Batteries', 'draft'), ('Grid Storage', 'batteries'),
            ('Graphene Alloys', 'light, strong vehicle structures and battery electrodes')],
    'tos': [('Autonomous Vehicles', 'draft'), ('Automated Traffic', 'self-driving electric fleets')]})
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
