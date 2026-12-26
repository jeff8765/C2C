# Live ordinary buildings of the Martian / Lunar map categories at cost columns 118-137: yields, commerces, happiness.
import csv
import glob
import json
import os
import sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
COL = {r['type']: int(r['cost_col']) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t')}
lo, hi = int(sys.argv[1]), int(sys.argv[2])
cats = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else {'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_LUNAR'}


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return c
    return None


def vals(el):
    return [(x.text or '').strip() for x in el.iter() if ln(x) and not len(x)] if el is not None else []


files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml'), recursive=True)
seen = set()
for f in files:
    if 'zdepend' in os.path.basename(f).lower():
        continue
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        continue
    for b in root.iter():
        if ln(b) != 'BuildingInfo':
            continue
        t = kid(b, 'Type')
        if t is None or t.text.strip() in seen:
            continue
        t = t.text.strip()
        seen.add(t)
        mc = set(vals(kid(b, 'MapCategoryTypes')))
        if not (mc & cats):
            continue
        pt = kid(b, 'PrereqTech')
        pt = (pt.text or '').strip() if pt is not None else ''
        c = COL.get(pt)
        if c is None or not (lo <= c <= hi):
            continue
        ww = kid(b, 'iMaxGlobalInstances') is not None
        yc = vals(kid(b, 'YieldChanges'))
        cc = vals(kid(b, 'CommerceChanges'))
        hap = kid(b, 'iHappiness')
        hea = kid(b, 'iHealth')
        cost = kid(b, 'iCost')
        print('%-40s c%-4s %s cost %-7s Y %-14s C %-16s happy %-3s health %-3s %s' % (
            t, c, 'WW' if ww else '  ', cost.text if cost is not None else '?', yc, cc,
            hap.text if hap is not None else '', hea.text if hea is not None else '', sorted(mc)[:2]))
