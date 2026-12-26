# -*- coding: utf-8 -*-
"""Module wonders (FutureBuildings / P2K): cost vs house rule, movie tags; late-era Earth wonder inventory."""
import io, os, csv
from collections import Counter, defaultdict

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 56, 62, 68, 74, 80, 86, 92, 98, 104, 111, 118, 125, 132, 139, 146, 153, 160, 168, 176, 184, 192, 200, 208, 216, 225, 234, 243, 252, 261, 270, 280, 290, 300, 310, 320, 332, 344, 356, 368, 380, 395, 410, 425, 440, 455, 475, 495, 515, 535, 555, 580, 605, 630, 655, 680, 710, 740, 770, 800, 830, 870, 910, 950, 990, 1030, 1080, 1130, 1180, 1230, 1280, 1345, 1410, 1475, 1540, 1605, 1685, 1765, 1845, 1925, 2005, 2105, 2205, 2305, 2405, 2505, 2625, 2745, 2865, 2985, 3105, 3245, 3385, 3525, 3665, 3805, 3975, 4145, 4315, 4485, 4655, 4855, 5055, 5255, 5455, 5655, 5905, 6155, 6405, 6655, 6905, 7205, 7505, 7805, 8105, 8405, 8755, 9105, 9455, 9805, 10155, 10555, 10955, 11355, 11755, 12155, 12655, 13155, 13655, 14155, 14655, 15255, 15855, 16455, 17055, 17655, 18355, 19055, 19755, 20455, 21155, 21955, 22755, 23555, 24355, 25155, 26055, 26955, 27855, 28755, 29655, 30655]


def rd(name):
    with io.open(os.path.join(OUT, name), encoding='utf-8') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        hdr = next(r)
        return [dict(zip(hdr, row)) for row in r]


W = rd('wonders.tsv')
print("=== FutureBuildings wonders ===")
for r in W:
    if 'FutureBuildings' in r['SourceFile']:
        gx = int(r['EffGridX']) if r['EffGridX'] else None
        ratio = (float(r['iCost']) / BASE[gx]) if (gx is not None and r['iCost']) else None
        print("  %-44s %-3s %-30s x=%-4s cost=%-7s ratio=%-6s maps=%-28s movie=%s  [%s]" % (
            r['Type'], r['Class'], r['PrereqTech'], r['EffGridX'], r['iCost'], ('%.2f' % ratio) if ratio else '-', r['MapCategories'][:28], 'Y' if r['MovieDefineTag'] else '-', os.path.basename(r['SourceFile']).replace('_CIV4BuildingInfos.xml', '')))

print("\n=== wonders without MovieDefineTag by source/class (buildable, non-culture) ===")
c = Counter()
for r in W:
    if r['Buildable'] == '1' and r['SubClass'] != 'CULTURE' and not r['MovieDefineTag']:
        c[(os.path.basename(r['SourceFile']).replace('_CIV4BuildingInfos.xml', ''), r['Class'])] += 1
for k, v in sorted(c.items()):
    print("  %4d %s" % (v, k))
print("buildable non-culture WW: with movie %d / without %d" % (
    sum(1 for r in W if r['Class'] == 'WW' and r['Buildable'] == '1' and r['SubClass'] != 'CULTURE' and r['MovieDefineTag']),
    sum(1 for r in W if r['Class'] == 'WW' and r['Buildable'] == '1' and r['SubClass'] != 'CULTURE' and not r['MovieDefineTag'])))
print("buildable NW: with movie %d / without %d" % (
    sum(1 for r in W if r['Class'] == 'NW' and r['Buildable'] == '1' and r['MovieDefineTag']),
    sum(1 for r in W if r['Class'] == 'NW' and r['Buildable'] == '1' and not r['MovieDefineTag'])))

print("\n=== Earth buildable great WW + NW in Nanotech / Transhuman / Stellar (by PrereqTech) ===")
for era in ('NANOTECH', 'TRANSHUMAN', 'GALACTIC'):
    for cls in ('WW', 'NW'):
        sel = [r for r in W if r['TechEra'] == era and r['Class'] == cls and r['Buildable'] == '1' and r['EarthBuildable'] == '1' and r['SubClass'] != 'CULTURE']
        print("%s %s (%d): %s" % (era, cls, len(sel), "; ".join("%s[x%s%s]" % (r['EnglishName'], r['TechGridX'], '*' if r['StrandedBy(needs dead building)'] else '') for r in sel)))

print("\n=== cost outliers vs house rule among Earth great WW (ratio != 6) ===")
for r in W:
    if r['Class'] == 'WW' and r['Buildable'] == '1' and r['EarthBuildable'] == '1' and r['SubClass'] in ('', 'PUNK') and r['EffGridX']:
        gx = int(r['EffGridX'])
        if int(r['iCost']) != 6 * BASE[gx]:
            print("  %-40s %-30s x=%-4s cost=%-7s expected=%-7s ratio=%.2f  %s" % (r['Type'], r['PrereqTech'], gx, r['iCost'], 6 * BASE[gx], float(r['iCost']) / BASE[gx], os.path.basename(r['SourceFile']).replace('_CIV4BuildingInfos.xml', '')))
print("\n=== cost outliers among Earth NW (ratio != 2) ===")
for r in W:
    if r['Class'] == 'NW' and r['Buildable'] == '1' and r['EarthBuildable'] == '1' and r['EffGridX']:
        gx = int(r['EffGridX'])
        if int(r['iCost']) != 2 * BASE[gx]:
            print("  %-40s %-30s x=%-4s cost=%-7s expected=%-7s ratio=%.2f  %s" % (r['Type'], r['PrereqTech'], gx, r['iCost'], 2 * BASE[gx], float(r['iCost']) / BASE[gx], os.path.basename(r['SourceFile']).replace('_CIV4BuildingInfos.xml', '')))
