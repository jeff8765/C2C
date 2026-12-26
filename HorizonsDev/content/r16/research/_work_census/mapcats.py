"""Map categories carried by the terrains present on the player's map (save copy grid). Read only."""
import json
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
W = os.path.join(HZ, r"content\r16\research\_work_census")
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

leaves, _ = cm.module_leaf_dirs('listed')
fs = [os.path.join(cm.XML, 'Terrain', 'CIV4TerrainInfos.xml')]
for d in leaves:
    fs += [p for p in cm.files_matching(d, 'CIV4TerrainInfos.xml')]
T, _ = cm.load_infos(fs, 'TerrainInfo')
g = json.load(open(os.path.join(W, 'save_grid.json')))
present = set(v[0] for v in g.values())
cats = {}
for t in sorted(present):
    e = T.get(t)
    el = e.el('MapCategoryTypes') if e is not None else None
    c = [cm.txt(x) for x in cm.kids(el)] if el is not None else ['(none = every category)']
    for x in c:
        cats.setdefault(x, []).append(t)
for k, v in sorted(cats.items()):
    print(k, len(v), v[:5])
