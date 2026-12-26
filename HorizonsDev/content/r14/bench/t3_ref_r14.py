"""T3 reference (r14-bench): what final/ says round 14 defines, for the in-game census (offline, read only).

    python -I t3_ref_r14.py      -> R14/bench/ref/r14_types.tsv, r14_buildings.tsv, r14_civics.tsv, r14_techs.tsv
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R14 = os.path.join(HZ, 'content', 'r14')
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r14  # noqa: E402

FIN = os.path.join(HZ, 'final', 'Assets', 'Modules', 'Horizons')
OUT = os.path.join(R14, 'bench', 'ref')
os.makedirs(OUT, exist_ok=True)


def strip(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def txt(el, tag):
    x = el.find(tag)
    return (x.text or '').strip() if x is not None and x.text else ''


types = []
blds = []
civs = []
for code in hz_r14.UNIT:
    for fn in sorted(os.listdir(FIN)):
        if not fn.startswith('Horizons_%s_' % code) or not fn.endswith('.xml'):
            continue
        root = strip(ET.parse(os.path.join(FIN, fn)).getroot())
        kind = re.sub(r'^Horizons_%s_CIV4|Infos?\.xml$' % code, '', fn)
        for el in root.iter():
            t = el.find('Type')
            if t is None or not t.text or el.tag in ('PrereqBuilding',):
                continue
            ty = t.text.strip()
            if not re.match(r'^[A-Z0-9_]+$', ty) or el.tag.endswith('s'):
                continue
            types.append((el.tag, ty, code, fn))
            if el.tag == 'BuildingInfo':
                gate = []
                pab = el.find('PrereqAmountBuildings')
                if pab is not None:
                    for pb in pab.findall('PrereqBuilding'):
                        gate.append('%s=%s' % (txt(pb, 'BuildingType'), txt(pb, 'iNumBuildingNeeded')))
                terr = []
                pot = el.find('PrereqOrTerrain')
                if pot is not None:
                    for pt in pot.findall('PrereqTerrain'):
                        terr.append('%s=%s' % (txt(pt, 'TerrainType'), txt(pt, 'bPrereqTerrain')))
                repl = []
                rb = el.find('ReplacementBuildings')
                if rb is not None:
                    repl = [(x.text or '').strip() for x in rb.findall('BuildingType')]
                blds.append([ty, code, txt(el, 'BuildingClass') or '-', txt(el, 'SpecialBuildingType') or '-', txt(el, 'PrereqTech') or '-',
                             txt(el, 'ObsoletesToBuilding') or '-', ' '.join(repl) or '-', ' '.join(gate) or '-', ' '.join(terr) or '-',
                             txt(el, 'ArtDefineTag') or '-', txt(el, 'MovieDefineTag') or '-', txt(el, 'iMaxGlobalInstances') or '-',
                             txt(el, 'iMaxPlayerInstances') or '-',
                             ' '.join((x.text or '').strip() for x in el.findall('MapCategoryTypes/MapCategoryType')) or '-'])
            elif el.tag == 'CivicInfo':
                civs.append([ty, code, txt(el, 'CivicOptionType'), txt(el, 'TechPrereq') or '-', txt(el, 'Button') or '-'])

with open(os.path.join(OUT, 'r14_types.tsv'), 'w', encoding='ascii') as f:
    f.write('kind\ttype\tbatch\tfile\n')
    for r in types:
        f.write('\t'.join(r) + '\n')
with open(os.path.join(OUT, 'r14_buildings.tsv'), 'w', encoding='ascii') as f:
    f.write('type\tbatch\tclass\tspecial\tprereq_tech\tobsoletes_to\treplacements\tgate\tor_terrain\tart\tmovie\tmax_global\tmax_player\tmapcat\n')
    for r in blds:
        f.write('\t'.join(r) + '\n')
with open(os.path.join(OUT, 'r14_civics.tsv'), 'w', encoding='ascii') as f:
    f.write('type\tbatch\toption\ttech\tbutton\n')
    for r in civs:
        f.write('\t'.join(r) + '\n')

# technologies: the plan (cell + prerequisites) for all round-14 rows
hdr = None
rows = []
for line in open(os.path.join(R14, 'TECH_PLAN_R14.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if hdr is None:
        hdr = f
        continue
    r = dict(zip(hdr, f))
    if r.get('round') == '14':
        rows.append([r['type'], r['x_new'], r['y'], r.get('or', '') or '-', r.get('and', '') or '-'])
with open(os.path.join(OUT, 'r14_techs.tsv'), 'w', encoding='ascii') as f:
    f.write('type\tx\ty\tor\tand\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
from collections import Counter
print('types', len(types), Counter(t[0] for t in types))
print('buildings', len(blds), 'with gate', sum(1 for b in blds if b[7] != '-'), 'or_terrain', sum(1 for b in blds if b[8] != '-'),
      'movie', sum(1 for b in blds if b[10] != '-'))
print('civics', len(civs), Counter(c[2] for c in civs))
print('techs', len(rows))
