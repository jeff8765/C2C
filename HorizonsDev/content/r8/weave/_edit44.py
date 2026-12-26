p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
OVR.setdefault('TECH_HZ_INTERPLANETARY_POWER_BEAMING', {}).update({
    'or': 'Galactic Lifestyle', 'and': ['Beamed Propulsion'],
    'dev': 'Statites dropped as an AND: Star Lifting already shows the icon of Statites (round 7, frozen); a '
           'prerequisite of Star Lifting that needs Statites would make that icon redundant'})
OVR.setdefault('TECH_HZ_GOSSAMER_STRUCTURES', {}).update({
    'drop_to': ['Atomic Scale Engineering', 'Statites'],
    'tos': [('Star Lifting', 'sails, mirrors and statites are gossamer structures')],
    'dev': 'not required by Atomic Scale Engineering: Launch Loops (round 7) needs it, and Statites (round 7) would then '
           'carry a redundant Beamed Propulsion icon; Statites is round 7 (frozen)'})
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
