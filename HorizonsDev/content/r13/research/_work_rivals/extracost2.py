import sys, struct
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows
path=sys.argv[1]; raw=c2csave.raw_body(path); names=save_rows.all_names(path, raw)
prev=None; pid=None; out=[]
for nm,t,off,n in save_rows.elements(raw,0,len(raw),names):
    if nm=='CvPlayer::m_eID': pid=struct.unpack_from('<i',raw,off)[0]
    if nm in ('CvPlayer::numUnitCosts','CvPlayer::iCost'):
        out.append((pid,nm.split('::')[1],t,n,struct.unpack_from('<i',raw,off)[0], prev))
    prev=(nm,t,n)
for o in out[:60]: print(o)
