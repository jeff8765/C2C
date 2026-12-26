# Live ordinary buildings near a cost column: commerce modifiers, commerce changes, specialists, prereq buildings.
# usage: python xa_peers.py <col_lo> <col_hi> [filter: cm|all]
import csv
import glob
import json
import os
import sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COL = {r['type']: int(r['cost_col']) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t')}
lo, hi = int(sys.argv[1]), int(sys.argv[2])
mode = sys.argv[3] if len(sys.argv) > 3 else 'cm'


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return c
    return None


def lst(el):
    if el is None:
        return []
    return [(x.text or '').strip() for x in el.iter() if ln(x) and not len(x)]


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
        if t is None or (t.text or '').strip() in seen:
            continue
        t = t.text.strip()
        seen.add(t)
        info = R['buildings'].get(t, {})
        if not info.get('live', True) or info.get('cls') not in ('REG', None):
            continue
        pt = kid(b, 'PrereqTech')
        pt = (pt.text or '').strip() if pt is not None else ''
        c = COL.get(pt)
        if c is None or not (lo <= c <= hi):
            continue
        cm = lst(kid(b, 'CommerceModifiers'))
        ym = lst(kid(b, 'YieldModifiers'))
        tr = kid(b, 'iTradeRouteModifier')
        tr = (tr.text or '').strip() if tr is not None else ''
        if mode == 'cm' and not any(v not in ('0', '') for v in cm):
            continue
        if mode == 'ym' and not any(v not in ('0', '') for v in ym):
            continue
        if mode == 'tr' and tr in ('', '0'):
            continue
        cm = cm + ['YM'] + ym + ['TR', tr]
        cc = lst(kid(b, 'CommerceChanges'))
        sp = lst(kid(b, 'SpecialistCounts'))
        pb = lst(kid(b, 'PrereqInCityBuildings')) + lst(kid(b, 'PrereqOrBuildings'))
        print('%-36s c%-3s %-26s cost %-6s CM %-14s CC %-14s spec %s pre %s' % (
            t, c, pt.replace('TECH_', ''), (kid(b, 'iCost').text if kid(b, 'iCost') is not None else '?'), cm, cc, sp,
            pb[:3]))
