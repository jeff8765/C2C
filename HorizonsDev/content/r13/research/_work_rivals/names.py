"""List element names per object class (first object of each class), for rivals research.  Read only.
    python -I names.py <save> <out.txt>
"""
import sys
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa
import save_rows  # noqa

path = sys.argv[1]
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
out = open(sys.argv[2], 'w')
for cls in ('CvCity::write', 'CvUnit::write', 'CvPlayer::write', 'CvSelectionGroup::write', 'CvTeam::write'):
    objs = list(save_rows.objects(raw, cls))
    out.write('### %s  objects=%d\n' % (cls, len(objs)))
    if not objs:
        continue
    s, e = objs[0]
    seen = []
    for nm, t, off, n in save_rows.elements(raw, s, e, names):
        if nm not in seen:
            seen.append(nm)
            out.write('%s t%d n%d\n' % (nm, t, n))
out.close()
