p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
for _t, _c in (('TECH_HZ_SILVICULTURE', '60+'), ('TECH_HZ_PUBLIC_MUSEUMS', '60+'), ('TECH_HZ_LITHOGRAPHY', '60+'),
               ('TECH_HZ_HORSE_RACING', '60+'), ('TECH_HZ_GLASSHOUSES', '60+'), ('TECH_HZ_LANDSCAPE_GARDENS', '60+'),
               ('TECH_HZ_GRAND_TOUR', '60+'),
               ('TECH_HZ_SPACE_WEATHER_FORECASTING', '98+'), ('TECH_HZ_GENERATIVE_ART', '98+'),
               ('TECH_HZ_ELECTRIC_VEHICLES', '98+'), ('TECH_HZ_SPACE_DOMAIN_AWARENESS', '98+'),
               ('TECH_HZ_HOME_AUTOMATION', '98+')):
    OVR.setdefault(_t, {})['col'] = _c
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
