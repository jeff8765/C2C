import sys, struct
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows
path=sys.argv[1]; raw=c2csave.raw_body(path); names=save_rows.all_names(path, raw)
for i,(s,e) in enumerate(save_rows.objects(raw,'CvPlayer::write')):
    pid=None; got=[]
    for nm,t,off,n in save_rows.elements(raw,s,e,names):
        if nm=='CvPlayer::m_eID' and pid is None: pid=struct.unpack_from('<i',raw,off)[0]
        if nm in ('CvPlayer::eUnit',): got.append(('u',struct.unpack_from('<ii',raw,off)[1]))
        if nm=='CvPlayer::iCost': got.append(('c',struct.unpack_from('<i',raw,off)[0]))
    print(pid, got[:12])
