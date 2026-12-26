p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
OVR.setdefault('TECH_HZ_DIRECTED_ENERGY_DEFLECTION', {}).update({
    'ors': [('Photonic Satellites', 'draft'), ('Pulsar Navigation', 'deep-space tracking')],
    'tos': [('Planetary Defenses', 'draft')]})
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
