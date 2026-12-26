p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
OVR['TECH_HZ_SWARM_ORCHESTRATION']['ors'] = [('Statites', 'draft'),
                                             ('Planet Cracking', 'the swarm is built from a dismantled planet'),
                                             ('Launch Arcology', 'the lift capacity that builds the swarm')]
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
