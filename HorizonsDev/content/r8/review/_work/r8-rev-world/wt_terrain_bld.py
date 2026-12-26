# Live buildings with TerrainYieldChanges on space terrains (Mars / Moon / green), their tech, cost, other big effects.
import csv
import glob
import json
import os
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
COL = {r['type']: int(r['cost_col']) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t')}


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return c
    return None


files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True) + \
    glob.glob(os.path.join(HZ, 'staging', 'WT', 'Modules', 'Horizons', '*BuildingInfos.xml'))
seen = set()
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        continue
    for b in root.iter():
        if ln(b) != 'BuildingInfo':
            continue
        t = kid(b, 'Type')
        if t is None:
            continue
        t = t.text.strip()
        tyc = kid(b, 'TerrainYieldChanges')
        if tyc is None:
            continue
        rows = []
        for e in tyc:
            if not ln(e):
                continue
            ter = None
            ys = []
            for x in e.iter():
                if ln(x) == 'TerrainType':
                    ter = (x.text or '').strip()
                if ln(x) == 'iYield':
                    ys.append((x.text or '').strip())
            rows.append('%s:%s' % (ter, '/'.join(ys)))
        if not any(('MARS' in r or 'MOON' in r or 'LUNAR' in r or 'MARTIAN' in r or 'REGOLITH' in r) for r in rows):
            continue
        key = (t, os.path.basename(f))
        if key in seen:
            continue
        seen.add(key)
        pt = kid(b, 'PrereqTech')
        pt = (pt.text or '').strip() if pt is not None else ''
        mg = kid(b, 'iMaxGlobalInstances')
        cost = kid(b, 'iCost')
        print('%-40s %-18s c%-4s %s cost %-7s %s' % (t, pt.replace('TECH_', '')[:18], COL.get(pt, '?'),
                                                   'WW' if mg is not None else '  ', cost.text if cost is not None else '?',
                                                   ' '.join(rows)[:150]))
