p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""    (98, 'INFORMATION: room at the end of the era (the edge into Nanotech is crossed by three arrows)'),\n"""
assert old in s
s=s.replace(old, old+"""    (98, 'INFORMATION: second column at the end of the era'),\n""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
for _t, _c in (('TECH_HZ_LANGUAGE_MODELS', '98+2'), ('TECH_HZ_EXISTENTIAL_RISK_STUDIES', '98+2'),
               ('TECH_HZ_ASTEROID_DEFLECTION', '98+2'), ('TECH_HZ_SPACE_WEATHER_FORECASTING', '98+1'),
               ('TECH_HZ_OCEAN_FLOOR_MINING', '98+1'), ('TECH_HZ_REUSABLE_LAUNCHERS', '98+1')):
    OVR.setdefault(_t, {})['col'] = _c
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
