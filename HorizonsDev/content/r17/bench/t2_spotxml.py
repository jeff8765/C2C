"""T2 spot items: the effect tags of each item as the staged XML writes them (offline, read only).

    python -B t2_spotxml.py  -> R17/bench/runs/t2_spotxml.txt
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ITEMS = ['ROYAL_COUNTING_TABLE', 'OSIREION', 'GORTYN_CODE', 'MAGISTRACY_OF_HEALTH', 'WAR_SCHOOL', 'TYRE_WORKS', 'EINSTEIN_TOWER',
         'GAMING_CONTROL_BOARD', 'HUMAN_BRAIN_PROJECT', 'GOSSIP_CIRCLE', 'LUNAR_AIR_COMMISSION']
SKIP = re.compile(r'<(Type|Description|Civilopedia|Strategy|Help|Advisor|ArtDefineTag|MovieDefineTag|iCost\w*|iHurryCostModifier|iConquestProb|iAsset|iPower|'
                  r'fVisibilityPriority|DCMBuildingDefense|Flavor\w*|iFlavor|FlavorType|iAIWeight)\b')
src = {}
for b in os.listdir(os.path.join(HZ, 'staging')):
    p = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
    if os.path.isfile(p):
        s = open(p, encoding='utf-8').read()
        for m in re.finditer(r'<BuildingInfo>\s*<Type>BUILDING_HZ_(\w+)</Type>(.*?)</BuildingInfo>', s, re.S):
            src[m.group(1)] = (b, m.group(2))
out = []
for it in ITEMS:
    b, blk = src[it]
    blk = re.sub(r'<Flavors>.*?</Flavors>', '', blk, flags=re.S)
    lines = [l.strip() for l in blk.split('\n') if l.strip() and not SKIP.match(l.strip())]
    out.append('== %s (%s)\n  %s' % (it, b, ' '.join(lines)))
open(os.path.join(HERE, 'runs', 't2_spotxml.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
