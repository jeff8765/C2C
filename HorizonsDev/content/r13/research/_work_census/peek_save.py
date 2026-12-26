"""Explore a save copy: names with Tech, the CvTeam / CvGame elements.  Read only."""
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402
import save_rows  # noqa: E402

path = sys.argv[1]
stats = {}
raw = c2csave.raw_body(path, stats)
names = save_rows.all_names(path, raw)
print('raw', len(raw), stats)
print('names', len(names))
for i, (n, t) in sorted(names.items()):
    if 'Tech' in n or n.startswith('CvGame::m_iGameTurn') or 'Year' in n or n.startswith('CvGame::m_iElapsed'):
        print(i, n, t)
for cls in ('CvGame::write', 'CvTeam::write', 'CvPlayer::write'):
    objs = save_rows.objects(raw, cls)
    print(cls, len(objs), objs[:3])
