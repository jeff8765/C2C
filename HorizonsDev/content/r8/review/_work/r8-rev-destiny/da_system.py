"""DA as a system (r8-rev-destiny): HzCrescendoData's tables against the six staged content batches."""
import glob, os, re, sys, importlib.util
import xml.etree.ElementTree as ET

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
spec = importlib.util.spec_from_file_location('HzCrescendoData', os.path.join(HZ, 'staging', 'DA', 'Python', 'Contrib', 'HzCrescendoData.py'))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)

def strip(t):
    return t.split('}')[-1]

def val(el, name):
    for c in el:
        if strip(c.tag) == name:
            return (c.text or '').strip()
    return None

def blds(batches):
    out = {}
    for b in batches:
        for f in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
            for bi in ET.parse(f).getroot().iter():
                if strip(bi.tag) != 'BuildingInfo':
                    continue
                t = val(bi, 'Type')
                vt = [(val(v, 'VictoryType'), val(v, 'iThreshold')) for v in bi.iter() if strip(v.tag) == 'VictoryThreshold']
                out[t] = dict(batch=b, cost=val(bi, 'iCost'), nc=val(bi, 'bNeverCapture'), cp=val(bi, 'iConquestProb'),
                              vt=vt, obs=val(bi, 'ObsoleteTech'), vp=val(bi, 'VictoryPrereq'),
                              mg=val(bi, 'iMaxGlobalInstances'), mp=val(bi, 'iMaxPlayerInstances'),
                              repl=[(c.text or '').strip() for c in bi.iter() if strip(c.tag) == 'ReplacementBuilding'],
                              cats=[(c.text or '').strip() for c in bi.iter() if strip(c.tag) == 'MapCategoryType'])
    return out

B = blds(['DS', 'DV', 'DG', 'DC', 'DK', 'DF'])
print('names in data module:', sorted(n for n in dir(D) if n.isupper()))
problems = []
# 1. carriers per victory
for v in ('VICTORY_HZ_VOYAGE', 'VICTORY_HZ_GARDEN', 'VICTORY_HZ_CONCORD', 'VICTORY_HZ_CHRONICLE'):
    car = sorted(t for t, e in B.items() if any(x[0] == v for x in e['vt']))
    print(v, len(car), car)
    if not car:
        problems.append('no carrier for ' + v)
    for t in car:
        e = B[t]
        if [x for x in e['vt'] if x[0] == v][0][1] != '1':
            problems.append('%s threshold not 1' % t)
        if e['obs'] or e['repl']:
            problems.append('%s obsoletes / is replaced' % t)
        if e['vp']:
            problems.append('%s VictoryPrereq' % t)
# any VictoryPrereq anywhere
for t, e in B.items():
    if e['vp']:
        problems.append('VictoryPrereq on ' + t)
# 2. markers in the data vs staged
mk = getattr(D, 'MARKERS', [])
print('MARKERS', len(mk))
for row in mk:
    sMarker, sRule, sGate, sOften = row
    e = B.get(sMarker)
    if e is None:
        problems.append('marker not staged: ' + sMarker)
        continue
    if e['cost'] != '-1' or e['nc'] != '1' or not e['vt']:
        problems.append('marker shape: %s %s' % (sMarker, e))
    if sGate and sGate not in B:
        problems.append('gate not staged: %s for %s' % (sGate, sMarker))
    print('   %-36s rule=%-9s gate=%-34s %s' % (sMarker, sRule, sGate, sOften))
staged_markers = sorted(t for t, e in B.items() if e['cost'] == '-1' and e['vt'])
print('staged markers', len(staged_markers), 'data markers', len(mk))
if sorted(r[0] for r in mk) != staged_markers:
    problems.append('marker sets differ: %s vs %s' % (sorted(r[0] for r in mk), staged_markers))
# 3. TRACKED = every iCost -1 building of the six batches except the halls
tr = sorted(getattr(D, 'TRACKED', []))
want = sorted(t for t, e in B.items() if e['cost'] == '-1' and not t.startswith('BUILDING_HZ_DEPARTURE_'))
print('TRACKED', len(tr), 'staged iCost -1 (no halls)', len(want))
if tr != want:
    problems.append('TRACKED differs: missing %s extra %s' % (sorted(set(want) - set(tr)), sorted(set(tr) - set(want))))
for t in tr:
    if t in B and B[t]['nc'] != '1':
        problems.append('TRACKED but capturable: ' + t)
# 4. halls
halls = sorted(getattr(D, 'DEPARTURE_HALLS', []))
print('HALLS', len(halls), halls)
# 5. capstones
c8 = getattr(D, 'CAPSTONES_R8', []); c7 = getattr(D, 'CAPSTONES_R7', [])
print('CAPSTONES_R8', len(c8), 'CAPSTONES_R7', len(c7))
# 6. charter votes vs DC
dc = open(os.path.join(HZ, 'staging', 'DC', 'Modules', 'Horizons', 'Horizons_DC_CIV4VoteInfo.xml'), encoding='utf-8').read()
votes = re.findall(r'<Type>(VOTE_[A-Z_]+)</Type>', dc)
sec = re.findall(r'<Type>(VOTE_[A-Z_]+)</Type>(?:(?!</VoteInfo>).)*<bSecretaryGeneral>1', dc, re.S)
print('CHARTER_VOTES', getattr(D, 'CHARTER_VOTES', None), 'DC votes', votes, 'secretary', sec)
if sorted(getattr(D, 'CHARTER_VOTES', [])) != sorted(v for v in votes if v not in sec):
    problems.append('charter votes differ')
# 7. filters vs filters_DF.tsv
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HZ, 'staging', 'DF', 'filters_DF.tsv'), encoding='utf-8')][1:]
F = getattr(D, 'FILTERS', [])
print('FILTERS', len(F), 'tsv rows', len(rows))
print('   first data row:', F[0] if F else None)
# 8. R8_TECHS
r8 = getattr(D, 'R8_TECHS', [])
print('R8_TECHS', len(r8))
plan = [l.rstrip('\n').split('\t') for l in open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8')]
hdr = plan[0]; plan = [dict(zip(hdr, r)) for r in plan[1:]]
r8plan = [p for p in plan if p.get('round') == '8']
fafb = [p['type'] for p in r8plan if p['thread'] in ('FA', 'FB')]
print('plan round-8 rows', len(r8plan), 'FA/FB', fafb)
r8types = [x if isinstance(x, str) else x[0] for x in r8]
for t in fafb:
    if t in r8types:
        problems.append('founding tech in R8_TECHS: ' + t)
print('first R8_TECHS rows:', r8[:3])
print()
print('PROBLEMS:', len(problems))
for p in problems:
    print('  ', p)
