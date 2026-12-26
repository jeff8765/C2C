# -*- coding: utf-8 -*-
"""Lists every tag in the installed building files (and in the staged batches) that names an open-space terrain,
to see how much yield a city's buildings can add to an open-space tile by itself (that part of a tile's yield is
counted for the improvement in place but for no candidate in CvCityAI::AI_findBestImprovementForPlot).

    python terrain_bonus.py
"""
import glob, os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
TERR = ('TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE')


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def path_of(el, stop):
    out = []
    while el is not None and el is not stop:
        out.append(ln(el))
        el = el.getparent()
    return '/'.join(reversed(out))


files = []
for pat in (os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'),
            os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml'),
            os.path.join(MOD, 'Assets', 'Modules', '**', '*TraitInfos.xml'),
            os.path.join(MOD, 'Assets', 'XML', '**', '*TraitInfos.xml'),
            os.path.join(MOD, 'Assets', 'Modules', '**', '*CivicInfos.xml'),
            os.path.join(MOD, 'Assets', 'XML', '**', '*CivicInfos.xml'),
            os.path.join(HZ, 'staging', '*', 'Modules', 'Horizons', '*BuildingInfos.xml')):
    files += glob.glob(pat, recursive=True)

seen = {}
for f in sorted(set(files)):
    try:
        root = etree.parse(f).getroot()
    except Exception as e:
        print('!! cannot parse %s: %s' % (f, e))
        continue
    for el in root.iter():
        if ln(el) is None or not el.text or el.text.strip() not in TERR:
            continue
        # climb to the info entry: root / container / entry / ...
        chain = [el]
        while chain[-1].getparent() is not None:
            chain.append(chain[-1].getparent())
        if len(chain) < 4:
            continue
        entry = chain[-3]
        typ = None
        for c in entry:
            if ln(c) == 'Type':
                typ = (c.text or '').strip()
        p = path_of(el, entry)
        par = el.getparent()
        nums = [(ln(x), (x.text or '').strip()) for x in par.iter() if ln(x) is not None and x is not el and (x.text or '').strip().lstrip('-').isdigit()]
        key = p.split('/')[0]
        seen.setdefault(key, []).append((os.path.basename(f), typ, el.text.strip(), p, nums))

for key in sorted(seen):
    print('\n## %s  (%d uses)' % (key, len(seen[key])))
    for fn, typ, terr, p, nums in seen[key]:
        print('   %-44s %-40s %-28s %s' % (fn[:44], typ, terr.replace('TERRAIN_', ''), ' '.join('%s=%s' % n for n in nums)))
