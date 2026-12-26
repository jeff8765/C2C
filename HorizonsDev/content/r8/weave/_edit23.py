p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
old="""    'TECH_HZ_HORSE_RACING': {'tos': [('Selective Breeding', 'draft'),
                                     ('Statistics', 'Galton studied heredity from pedigrees')]},"""
assert old in s
s=s.replace(old,"""    'TECH_HZ_HORSE_RACING': {'tos': [('Statistics', 'Galton studied heredity from pedigrees')]},""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
