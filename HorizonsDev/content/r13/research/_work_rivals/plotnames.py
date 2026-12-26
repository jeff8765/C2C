import sys
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows, collections
path=sys.argv[1]; raw=c2csave.raw_body(path); names=save_rows.all_names(path, raw)
c=collections.Counter()
for i,(s,e) in enumerate(save_rows.objects(raw,'CvPlot::write')):
    for nm,t,off,n in save_rows.elements(raw,s,e,names):
        c[(nm,t,n)]+=1
    if i>3000: break
for k,v in sorted(c.items()): print(k,v)
