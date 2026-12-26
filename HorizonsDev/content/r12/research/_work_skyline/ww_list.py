# Read-only: every Horizons World Wonder with name, technology, era, grid column, splash painting.
# usage: python -I ww_list.py   -> ww_list.tsv
import os, re, glob, csv, json
from xml.etree import ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.join(MOD, 'HorizonsDev')
LOADED = ['Alt_Timelines', 'Cultures', 'Pepper2000', 'FutureBuildings', 'Horizons', 'Thunderbrd', 'NotSoGood', 'Bad_Karma']
def parse(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    t = re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', t); t = re.sub(r'\sxsi:\w+="[^"]*"', '', t)
    return ET.fromstring(t.encode('utf-8'))
# techs
tech = {}
tfiles = [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')]
for m in LOADED:
    tfiles += glob.glob(os.path.join(MOD, 'Assets', 'Modules', m, '**', '*TechInfos.xml'), recursive=True)
for p in tfiles:
    for e in parse(p).iter('TechInfo'):
        t = e.findtext('Type'); d = tech.setdefault(t, {})
        for k in ('Era', 'iGridX', 'bDisable'):
            v = e.findtext(k)
            if v is not None: d[k] = v.strip()
# texts (English) - Horizons game text
txt = {}
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    try:
        r = parse(p)
    except Exception:
        continue
    for e in r.iter('TEXT'):
        tg = e.findtext('Tag'); en = e.find('English')
        if tg and en is not None:
            s = en.text if en.text and en.text.strip() else (en.findtext('Text') or '')
            txt.setdefault(tg, (s or '').strip())
# movies
mov = {}
for p in glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', '*ArtDefines_Movie.xml')):
    for e in parse(p).iter('MovieArtInfo'):
        mov[e.findtext('Type')] = e.findtext('Path')
# buildings (Horizons only)
rows = []
for p in sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', '*BuildingInfos.xml'))):
    for e in parse(p).iter('BuildingInfo'):
        if (e.findtext('iMaxGlobalInstances') or '').strip() != '1':
            continue
        t = e.findtext('Type'); pt = (e.findtext('PrereqTech') or '').strip()
        td = tech.get(pt, {})
        mv = (e.findtext('MovieDefineTag') or '').strip()
        path = mov.get(mv, '')
        stem = os.path.splitext(os.path.basename(path))[0] if path else ''
        png = os.path.join(HZ, 'art', 'prod', 'splash', stem + '.png') if stem else ''
        rows.append(dict(type=t, name=txt.get((e.findtext('Description') or '').strip(), ''), tech=pt,
                         era=td.get('Era', '').replace('C2C_ERA_', ''), col=td.get('iGridX', ''),
                         disabled=td.get('bDisable', '0'), batch=os.path.basename(p).split('_')[1],
                         splash=('HZ\\art\\prod\\splash\\%s.png' % stem) if stem and os.path.isfile(png) else ('(none) ' + path),
                         cost=(e.findtext('iCost') or '').strip()))
rows.sort(key=lambda r: (int(r['col'] or 999), r['type']))
with open(os.path.join(HERE, 'ww_list.tsv'), 'w', encoding='utf-8') as f:
    k = ['type', 'name', 'era', 'col', 'tech', 'disabled', 'batch', 'cost', 'splash']
    f.write('\t'.join(k) + '\n')
    for r in rows: f.write('\t'.join(r[x] for x in k) + '\n')
import collections
print(len(rows), collections.Counter(r['era'] for r in rows), 'no splash', sum(1 for r in rows if r['splash'].startswith('(none)')), 'disabled', sum(1 for r in rows if r['disabled'] == '1'))
