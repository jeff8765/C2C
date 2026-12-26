import sys,re,csv
sys.path.insert(0,'.')
import techweave as tw, weave_conf as conf
dr={r['type']:r for r in tw.read_tsv(conf.R8_DRAFT)}
n=0
for l in open('_place.txt',encoding='utf-8'):
    if not l.startswith('TECH_'): continue
    t=l.split()[0]
    m=re.search(r' or (.+?)\s{2,}and ',l)
    orn=m.group(1).strip() if m else '?'
    d=dr.get(t)
    if d and orn.lower()!=d['from'].replace('(R8)','').strip().lower():
        n+=1; print('%-34s %-5s OR %-28s draft %s'%(t[8:],l.split()[1],orn,d['from']))
print(n)
