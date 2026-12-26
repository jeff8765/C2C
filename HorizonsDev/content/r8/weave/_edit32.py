p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""                if x in self.r8cols:
                    score -= COLUMN_FILL_BONUS"""
new="""                if x in self.r8cols:
                    score -= COLUMN_FILL_BONUS
                if o.get('col') and self.cols.label(x) == o['col']:
                    score -= 500"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- thirteenth pass: every inserted column holds at least three techs -----------------------------------------
for _t, _c in (('TECH_HZ_WINDOW_GLASS', '40+'), ('TECH_HZ_PUPPETRY', '40+'), ('TECH_HZ_FAMINE_RELIEF', '40+'),
               ('TECH_HZ_FOLKLORE_STUDIES', '60+'), ('TECH_HZ_ZOOLOGICAL_GARDENS', '60+'), ('TECH_HZ_WATER_CLOSETS', '60+'),
               ('TECH_HZ_COSMISM', '70+4'), ('TECH_HZ_MODERN_POLICING', '70+4'),
               ('TECH_HZ_WORLD_HERITAGE', '85+3'), ('TECH_HZ_GENE_BANKS', '85+3'), ('TECH_HZ_COGNITIVE_SCIENCE', '85+3'),
               ('TECH_HZ_ASTEROID_DEFLECTION', '98+'), ('TECH_HZ_OCEAN_FLOOR_MINING', '98+'),
               ('TECH_HZ_EXISTENTIAL_RISK_STUDIES', '98+'),
               ('TECH_HZ_GROWN_ARCHITECTURE', '109+2'), ('TECH_HZ_DEEP_TIME_ARCHIVES', '109+2'),
               ('TECH_HZ_PRESSURIZED_ROVERS', '109+2')):
    OVR.setdefault(_t, {})['col'] = _c
OVR.setdefault('TECH_HZ_TRAFFIC_CONTROL', {}).update({
    'drop_to': ['Automated Traffic', 'Highway Systems'], 'dep_later': True,
    'dev': 'required by High-Speed Rail (round 8, automatic train control); not by Automated Traffic, which already '
           'needs it through the Nanotech gateway, nor by Highway Systems, which stands left of the free cells'})
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
