# Median flat production (YieldChanges[1]) and flat production-% (YieldModifiers[1]) per 1000 iCost, by origin and
# kind, for buildings that carry them. Input: game XML (same parse as prod_visibility.py). Output: stdout and
# _work/prod_per_cost.tsv. A rough AI-side proxy: the production call ranks by value x 100 / (turns + 3)
# (CvCityAI.cpp 4399), so value per hammer decides between two buildings that both have production value.
import os, sys, csv, statistics, collections
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location('pv', os.path.join(HERE, 'prod_visibility.py'))
src = open(os.path.join(HERE, 'prod_visibility.py'), encoding='utf-8').read().replace('\nmain()\n', '\n')
pv = {'__file__': os.path.join(HERE, 'prod_visibility.py')}
exec(compile(src, 'prod_visibility.py', 'exec'), pv)

files = []
for root, dirs, fs in os.walk(pv['ASSETS']):
    for f in fs:
        if f.lower().endswith('.xml') and 'buildinginfos' in f.lower():
            files.append(os.path.join(root, f))
files.sort()
data = collections.defaultdict(lambda: {'flat': [], 'pct': []})
seen = set()
for p in files:
    org, batch = pv['origin_of'](p)
    try:
        tree = ET.parse(p)
    except Exception:
        continue
    for bi in tree.getroot().iter():
        if pv['strip'](bi.tag) != 'BuildingInfo':
            continue
        d = {pv['strip'](c.tag): c for c in bi}
        if 'Type' not in d or 'Description' not in d:
            continue
        typ = d['Type'].text.strip()
        if (typ, org) in seen:
            continue
        seen.add((typ, org))
        cost = pv['num'](d['iCost'].text) if 'iCost' in d else 0
        if cost <= 0:
            continue
        g = lambda t: [pv['num'](x.text) for x in d[t]] if t in d else []
        world = 'iMaxGlobalInstances' in d and pv['num'](d['iMaxGlobalInstances'].text) > 0
        lim = any(t in d and pv['num'](d[t].text) > 0 for t in ('iMaxTeamInstances', 'iMaxPlayerInstances'))
        kind = 'world' if world else ('limited' if lim else 'regular')
        yc = g('YieldChanges')
        ym = g('YieldModifiers')
        if len(yc) > 1 and yc[1] > 0:
            data[(org, kind)]['flat'].append(1000.0 * yc[1] / cost)
        if len(ym) > 1 and ym[1] > 0:
            data[(org, kind)]['pct'].append(1000.0 * ym[1] / cost)
with open(os.path.join(HERE, 'prod_per_cost.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['origin', 'kind', 'n_flat', 'median_flat_prod_per_1000_cost', 'n_pct', 'median_prod_pct_per_1000_cost'])
    for k in sorted(data):
        fl, pc = data[k]['flat'], data[k]['pct']
        row = [k[0], k[1], len(fl), '%.2f' % statistics.median(fl) if fl else '', len(pc),
               '%.2f' % statistics.median(pc) if pc else '']
        w.writerow(row)
        print(row)
