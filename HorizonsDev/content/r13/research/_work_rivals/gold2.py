import sys, struct
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows
path=sys.argv[1]; raw=c2csave.raw_body(path); names=save_rows.all_names(path, raw)
keys=['m_iGold','m_iMinTaxIncome','m_iMaxTaxIncome','m_iTotalMaintenance','m_iUnitUpkeepCivilian100','m_iUnitUpkeepMilitary100','m_iBaseFreeUnitUpkeepCivilian','m_iBaseFreeUnitUpkeepMilitary','m_iFreeUnitUpkeepCivilianPopPercent','m_iFreeUnitUpkeepMilitaryPopPercent','m_iCivicUpkeep','m_iFinalUnitUpkeep','m_iCulture']
print('pid '+' '.join(k[3:] for k in keys))
for s,e in save_rows.objects(raw,'CvPlayer::write'):
    pid=None; d={}
    for nm,t,off,n in save_rows.elements(raw,s,e,names):
        k=nm.split('::')[-1]
        if nm=='CvPlayer::m_eID' and pid is None: pid=struct.unpack_from('<i',raw,off)[0]
        if nm.startswith('CvPlayer::') and k in keys and k not in d:
            d[k]=struct.unpack_from('<q' if n==8 else '<i',raw,off)[0]
    if pid is not None and pid<20: print(pid,' '.join(str(d.get(k,'-')) for k in keys))
