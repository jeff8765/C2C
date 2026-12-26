p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
i=s.rindex("\nfor _t, _c in (('TECH_HZ_SILVICULTURE'")
s=s[:i]+'''
OVR.setdefault('TECH_HZ_PUBLIC_MUSEUMS', {}).update({'col': '60+', 'ors': [
    ('Scientific Societies', 'draft'), ('Scientific Expeditions', 'the collections the expeditions brought home')]})
OVR.setdefault('TECH_HZ_HORSE_RACING', {}).update({'col': '60+', 'ors': [
    ('Cavalry Tactics', 'draft'), ('Selective Breeding', 'pedigree breeding: the General Stud Book (1791)')]})
OVR.setdefault('TECH_HZ_SPACE_WEATHER_FORECASTING', {})['col'] = '98+'
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
