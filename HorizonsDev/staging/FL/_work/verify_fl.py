# -*- coding: ascii -*-
"""Own checks of batch FL (round 17), read-only:  python -B verify_fl.py   (also usable for FR: python -B verify_fl.py FR)

- every plan row of the batch (research\\thin_techs_r17.tsv) has at least `need` buildings homed on its technology;
- every PrereqTech is a plan technology of the batch; no row above need + 1; batch within floor(need x 1.15);
- every building has ArtDefineTag ART_DEF_<Type>, a matching art define and button, texts (name, pedia, strategy);
- every WW has iMaxGlobalInstances 1, iConquestProb 100 and a movie tag; every NW iMaxPlayerInstances 1, bNeverCapture;
- wonder share >= 25 percent; production share of ordinary buildings >= 1/3; staged XML ASCII only;
- art_<B>.tsv has an icon row per building and a splash row per wonder.
Exit 1 on any fault.
"""
import csv, os, sys
import xml.etree.ElementTree as ET

B = sys.argv[1] if len(sys.argv) > 1 else 'FL'
R17 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
ST = os.path.join(R17, 'staging', B)
faults = []


def strip(t):
    return t.split('}', 1)[-1]


def kids(el):
    return {strip(c.tag): c for c in el}


plan = {}
with open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['batch'] == B:
            plan[r['tech']] = int(r['need'])

bx = os.path.join(ST, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)
ax = os.path.join(ST, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B)
tx = os.path.join(ST, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)
for p in (bx, ax, tx):
    raw = open(p, 'rb').read()
    if any(b > 127 for b in raw):
        faults.append('non-ASCII byte in ' + os.path.basename(p))

blds = []
for el in ET.parse(bx).getroot().iter():
    if strip(el.tag) == 'BuildingInfo':
        blds.append(kids(el))
arts = {}
for el in ET.parse(ax).getroot().iter():
    if strip(el.tag) == 'BuildingArtInfo':
        k = kids(el)
        arts[k['Type'].text] = k['Button'].text
texts = set()
for el in ET.parse(tx).getroot().iter():
    if strip(el.tag) == 'TEXT':
        texts.add(kids(el)['Tag'].text)

homed = {t: 0 for t in plan}
kinds = {'REG': 0, 'NW': 0, 'WW': 0}
prod_reg = 0
wonders = []
for k in blds:
    t = k['Type'].text
    v = lambda tag: k[tag].text if tag in k else None
    kind = 'WW' if v('iMaxGlobalInstances') == '1' else 'NW' if v('iMaxPlayerInstances') == '1' else 'REG'
    kinds[kind] += 1
    pt = v('PrereqTech')
    if pt not in plan:
        faults.append('%s: PrereqTech %s is not a plan technology of %s' % (t, pt, B))
    else:
        homed[pt] += 1
    if v('ArtDefineTag') != 'ART_DEF_' + t:
        faults.append('%s: ArtDefineTag %s' % (t, v('ArtDefineTag')))
    if 'ART_DEF_' + t not in arts:
        faults.append('%s: no art define' % t)
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in texts:
            faults.append('%s: missing text TXT_KEY_%s%s' % (t, t, suf))
    if kind == 'WW':
        wonders.append(t)
        if v('iConquestProb') != '100' or v('MovieDefineTag') != 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]:
            faults.append('%s: WW conquest / movie tag' % t)
    if kind == 'NW':
        wonders.append(t)
        if v('bNeverCapture') != '1':
            faults.append('%s: NW without bNeverCapture' % t)
    if kind == 'REG':
        y = k.get('YieldChanges')
        ym = k.get('YieldModifiers')
        hammers = lambda e: e is not None and len(list(e)) > 1 and int(list(e)[1].text) > 0
        if hammers(y) or hammers(ym):
            prod_reg += 1

need = sum(plan.values())
for tech, n in sorted(plan.items()):
    if homed[tech] < n:
        faults.append('plan row %s: need %d, homed %d' % (tech, n, homed[tech]))
    if homed[tech] > n + 1:
        faults.append('plan row %s: need %d, homed %d (above need + 1)' % (tech, n, homed[tech]))
if len(blds) > int(need * 1.15):
    faults.append('batch %d above floor(need x 1.15) = %d' % (len(blds), int(need * 1.15)))
wshare = (kinds['NW'] + kinds['WW']) / float(len(blds))
pshare = prod_reg / float(kinds['REG'] or 1)
if wshare < 0.25:
    faults.append('wonder share %.2f under 0.25' % wshare)
if pshare < 1 / 3.0:
    faults.append('production share %.2f under 1/3' % pshare)

art = list(csv.DictReader(open(os.path.join(ST, '_work', 'art_%s.tsv' % B), encoding='ascii'), delimiter='\t'))
for k in blds:
    i = 'hz_' + k['Type'].text[len('BUILDING_HZ_'):].lower()
    rows = [r['kind'] for r in art if r['id'] == i]
    if 'icon' not in rows:
        faults.append('%s: no icon request' % i)
    if k['Type'].text in wonders and 'splash' not in rows:
        faults.append('%s: no splash request' % i)

for f in faults:
    print('FAULT ' + f)
print('%s: %d buildings (REG %d, NW %d, WW %d), need %d, %d plan rows met of %d; wonder share %.2f; production '
      'share %d/%d = %.2f; %d fault(s)' % (B, len(blds), kinds['REG'], kinds['NW'], kinds['WW'], need,
                                          sum(1 for t in plan if homed[t] >= plan[t]), len(plan), wshare, prod_reg,
                                          kinds['REG'], pshare, len(faults)))
sys.exit(1 if faults else 0)
