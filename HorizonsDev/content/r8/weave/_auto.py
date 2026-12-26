import re,sys
sys.path.insert(0,'.')
import place_r8_ovr as O
for l in open('_place.txt',encoding='utf-8'):
    if not l.startswith('TECH_'): continue
    t=l.split()[0]
    o=O.OVR.get(t,{})
    if 'ors' in o or 'or' in o: continue
    m=re.search(r'arrow from ([^,(]+?)(, | \(|;)',l)
    w=re.search(r'required by ([^,]+?), which builds',l)
    if m or w: print(t, '| OR', m.group(1) if m else '-', '| dep', w.group(1) if w else '-')
