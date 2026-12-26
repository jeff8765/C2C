import sys
sys.argv=['x']
exec(open('stats.py').read().replace('\nmain()\n','\n'))
import csv,collections
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
live = {r['Type']: r for r in rows if r['Buildable'] == '1'}
f='Assets\XML\Buildings\GreatWonders_CIV4BuildingInfos.xml'
r=parse(os.path.join(MOD,f))
n=0;m=0
for info in r.iter():
    if ln(info)=='BuildingInfo':
        n+=1
        ty=[c.text for c in kids(info) if ln(c)=='Type']
        if ty and ty[0] in live: m+=1
        if n<3: print(ty, leaves(info)[:5], live.get(ty[0],{}).get('EffEra'), live.get(ty[0],{}).get('Class'))
print(n,m)
