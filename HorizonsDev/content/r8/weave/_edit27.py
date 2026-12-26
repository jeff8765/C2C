p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
_UPD13 = {
    'TECH_HZ_GLASSHOUSES': {'tos': [('Agricultural Engineering', 'forcing and acclimatising crops under glass'),
                                    ('Hydroponics', 'growing without soil under glass')]},
    'TECH_HZ_SPACE_WEATHER_FORECASTING': {'prio': 2},
}
for _k, _v in _UPD13.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
