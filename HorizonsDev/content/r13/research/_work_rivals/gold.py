import sys, struct
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows
path=sys.argv[1]; raw=c2csave.raw_body(path); names=save_rows.all_names(path, raw)
want=('CvPlayer::m_iGold','CvPlayer::m_iGoldPerTurn','CvPlayer::m_iFinalUnitUpkeep','CvPlayer::m_iTotalMaintenance','CvPlayer::m_iUnitUpkeepMilitary100','CvPlayer::m_iUnitUpkeepCivilian100','CvPlayer::m_iCivicUpkeep')
for s,e in save_rows.objects(raw,'CvPlayer::write'):
    pid=None; d={}
    for nm,t,off,n in save_rows.elements(raw,s,e,names):
        if nm=='CvPlayer::m_eID' and pid is None: pid=struct.unpack_from('<i',raw,off)[0]
        if (nm in want or 'Upkeep' in nm and nm.startswith('CvPlayer::m_i') or 'Expense' in nm) and nm not in d:
            d[nm.split('::')[1]]=(t,n,struct.unpack_from('<q' if n==8 else '<i',raw,off)[0])
    if pid is not None and pid<20: print(pid,d)
