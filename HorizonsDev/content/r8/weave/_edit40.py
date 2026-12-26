p='weave_report_r8.py'
s=open(p,encoding='utf-8').read()
old="""  Stellar era keeps its free cells (7 of its new techs are round-8 Stellar/finale rows placed so far: 2 drafted + the
  leaves none); Kardashev Ascension stays alone in the last column with its prerequisites."""
new="""  Stellar era gained only 2 round-8 techs so far (Interplanetary Federalism, Astroethics) and keeps its free cells
  for them; Kardashev Ascension stays alone in the last column with its prerequisites unchanged."""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
