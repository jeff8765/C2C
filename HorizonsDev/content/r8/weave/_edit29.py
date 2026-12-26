p='place_r8.py'
s=open(p,encoding='utf-8').read()
s=s.replace("""            names = [x for x in d['to'].split(';') if x.strip()] if 'to' not in o else [x[0] for x in o['to']]""","""            names = [x.strip() for x in d['to'].split(';') if x.strip()] if 'to' not in o else [x[0] for x in o['to']]""")
import re
start=s.index('NEW_COLS = [')
end=s.index(']\n',start)
block=s[start:end]
lines=block.split('\n')
keep=[]
drop_keys=["(40, 'CLASSICAL","(60, 'RENAISSANCE: room","(70, 'INDUSTRIAL: fourth","(85, 'ATOMIC: third","(98, 'INFORMATION: room","(109, 'NANOTECH: second"]
removed=[]
for l in lines:
    if any(k in l for k in drop_keys):
        removed.append(l.strip()); continue
    keep.append(l)
s=s[:start]+'\n'.join(keep)+s[end:]
open(p,'w',encoding='utf-8',newline='\n').write(s)
print('\n'.join(removed))
