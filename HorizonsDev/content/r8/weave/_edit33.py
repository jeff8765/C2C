p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
for _t, _c in (('TECH_HZ_PNEUMATIC_CHEMISTRY', '60+'), ('TECH_HZ_LANGUAGE_MODELS', '98+'), ('TECH_HZ_GAIANISM', '98+'),
               ('TECH_HZ_EXO_EARTH_IMAGING', '109+1'), ('TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', '109+1'),
               ('TECH_HZ_COMMONS_GOVERNANCE', '109+1')):
    OVR.setdefault(_t, {})['col'] = _c
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
