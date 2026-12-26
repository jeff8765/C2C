p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
old="""OVR.setdefault('TECH_HZ_HORSE_RACING', {}).update({'col': '60+', 'ors': [
    ('Cavalry Tactics', 'draft'), ('Selective Breeding', 'pedigree breeding: the General Stud Book (1791)')]})"""
assert old in s
s=s.replace(old,"""OVR['TECH_HZ_REUSABLE_LAUNCHERS']['prio'] = 1""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
