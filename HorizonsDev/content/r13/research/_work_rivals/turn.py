import sys, struct
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows
for path in sys.argv[1:]:
    raw=c2csave.raw_body(path); names=save_rows.all_names(path, raw)
    for nm,t,off,n in save_rows.elements(raw,0,len(raw),names):
        if nm in ('CvGame::m_iElapsedGameTurns','CvGame::m_iGameTurn'):
            print(path[-40:], nm, struct.unpack_from('<i',raw,off)[0])
        if nm.startswith('CvGame::m_iElapsedGameTurns'): break
