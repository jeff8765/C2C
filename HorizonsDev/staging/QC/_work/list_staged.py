# List every staged Horizons building (all batches): batch, Type, class, tech (x), name.  Read-only helper.
import os, re, sys, json, glob
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ST = os.path.join(HZ, 'staging')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
techs = R['techs']
names = {}
for f in glob.glob(os.path.join(ST, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>(TXT_KEY_BUILDING_HZ_[A-Z0-9_]+)</Tag>\s*<English>(.*?)</English>', s, re.S):
        names[m.group(1)] = m.group(2)
rows = []
for f in glob.glob(os.path.join(ST, '*', 'Modules', 'Horizons', '*BuildingInfos.xml')):
    b = f.split(os.sep)[-4]
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<BuildingInfo>(.*?)</BuildingInfo>', s, re.S):
        e = m.group(1)
        t = re.search(r'<Type>(.*?)</Type>', e).group(1)
        pt = re.search(r'<PrereqTech>(.*?)</PrereqTech>', e)
        pt = pt.group(1) if pt else ''
        cls = 'WW' if '<iMaxGlobalInstances>1<' in e else ('NW' if '<iMaxPlayerInstances>1<' in e else 'REG')
        cats = ','.join(x.replace('MAPCATEGORY_', '') for x in re.findall(r'<MapCategoryType>(.*?)</MapCategoryType>', e))
        x = techs.get(pt, {}).get('x', -1)
        era = techs.get(pt, {}).get('era', '')
        rows.append((x, b, t, cls, pt, era, cats, names.get('TXT_KEY_' + t, '?')))
rows.sort()
flt = [a.upper() for a in sys.argv[1:]]
for r in rows:
    line = '%3d %-3s %-44s %-3s %-32s %-22s %-14s %s' % r
    if not flt or any(f in line.upper() for f in flt):
        print(line)
print(len(rows), 'staged buildings')
