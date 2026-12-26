# -*- coding: ascii -*-
"""Own checks of batch FP (brief, step 5), read-only:

  - every FP plan row has at least `need` buildings homed on it (PrereqTech = the plan tech)
  - every PrereqTech is a plan technology of FP; every TechTypes entry at an earlier live column
  - batch size within need + 15 percent; wonders at least a quarter; production on at least a third of the ordinary
  - resource-gated buildings at most a third; no religion / corporation / civic gate
  - ObsoleteTech at least 12 live columns after the building's column; wonders never obsolete
  - every building has its three texts and its art define and its art request row(s); ASCII only

    python -B verify_fp.py      (last line VERIFY: PASS | FAIL)
"""
import csv
import io
import os
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R17 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402

B = 'FP'
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
bad = []


def fail(msg):
    bad.append(msg)
    print('FAIL ' + msg)


plan = {}
with io.open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['batch'] == B:
            plan[r['tech']] = int(r['need'])

bx = os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)
raw = io.open(bx, 'rb').read()
if any(c > 127 for c in raw):
    fail('non-ASCII byte in building XML')
root = ET.fromstring(raw)
blds = root.findall('.//' + NS + 'BuildingInfo')


def txt(e, tag):
    x = e.find(NS + tag)
    return x.text.strip() if x is not None and x.text else ''


def lst(e, tag):
    x = e.find(NS + tag)
    return [y.text.strip() for y in x.iter() if y is not x and y.text and y.text.strip()] if x is not None else []


homed = dict((t, 0) for t in plan)
kinds = {'REG': 0, 'NW': 0, 'WW': 0}
prod_reg = 0
res_gated = 0
for e in blds:
    t = txt(e, 'Type')
    tech = txt(e, 'PrereqTech')
    kind = 'WW' if txt(e, 'iMaxGlobalInstances') == '1' else ('NW' if txt(e, 'iMaxPlayerInstances') == '1' else 'REG')
    kinds[kind] += 1
    if tech not in plan:
        fail('%s PrereqTech %s is not an FP plan tech' % (t, tech))
        continue
    homed[tech] += 1
    col = C.tech_info(tech)[0]
    for tt in lst(e, 'TechTypes'):
        if C.tech_info(tt)[0] >= col:
            fail('%s TechTypes %s not earlier than %s' % (t, tt, tech))
    for g in ('PrereqReligion', 'PrereqCorporation', 'ReligionType', 'CivicOption', 'PrereqAndCivics',
              'PrereqOrCivics'):
        if e.find(NS + g) is not None:
            fail('%s has a %s gate' % (t, g))
    if e.find(NS + 'Bonus') is not None or e.find(NS + 'PrereqBonuses') is not None or \
            e.find(NS + 'VicinityBonus') is not None or e.find(NS + 'RawVicinityBonus') is not None:
        res_gated += 1
    ob = txt(e, 'ObsoleteTech')
    if kind != 'REG' and ob:
        fail('%s wonder obsoletes (%s); planned never' % (t, ob))
    if kind == 'REG':
        if not ob:
            fail('%s has no ObsoleteTech' % t)
        elif C.tech_info(ob)[0] - col < 12:
            fail('%s ObsoleteTech %s only %d columns later' % (t, ob, C.tech_info(ob)[0] - col))
    if kind == 'REG':
        y = e.find(NS + 'YieldChanges')
        vals = [int(v.text) for v in y.iter() if v is not y and v.text and v.text.strip().lstrip('-').isdigit()] \
            if y is not None else []
        if len(vals) > 1 and vals[1] > 0:
            prod_reg += 1
    if lst(e, 'MapCategoryTypes') != ['MAPCATEGORY_EARTH']:
        fail('%s MapCategoryTypes %s' % (t, lst(e, 'MapCategoryTypes')))

for tech, need in sorted(plan.items()):
    if homed[tech] < need:
        fail('%s has %d of %d needed' % (tech, homed[tech], need))
    if homed[tech] > need + 1:
        fail('%s has %d, need %d (+1 at most)' % (tech, homed[tech], need))
n = len(blds)
need = sum(plan.values())
if n > int(need * 1.15):
    fail('batch %d above need %d + 15 percent' % (n, need))
w = kinds['WW'] + kinds['NW']
if w * 4 < n:
    fail('wonders %d of %d under a quarter' % (w, n))
if prod_reg * 3 < kinds['REG']:
    fail('production on %d of %d ordinary, under a third' % (prod_reg, kinds['REG']))
if res_gated * 3 > n:
    fail('resource-gated %d of %d, over a third' % (res_gated, n))

# texts, art defines, art requests
gt = os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)
graw = io.open(gt, 'rb').read()
if any(c > 127 for c in graw):
    fail('non-ASCII byte in GameText')
gtxt = graw.decode('ascii', 'replace')
if '%' in gtxt:
    fail('percent sign in GameText')
ad = io.open(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % B),
             encoding='ascii').read()
art = io.open(os.path.join(HERE, 'art_%s.tsv' % B), encoding='ascii').read().splitlines()[1:]
art_rows = [a.split('\t') for a in art]
for e in blds:
    t = txt(e, 'Type')
    for k in ('', '_PEDIA', '_STRATEGY'):
        if '<Tag>TXT_KEY_%s%s</Tag>' % (t, k) not in gtxt:
            fail('%s text %s missing' % (t, k or 'name'))
    if 'PENDING' in gtxt:
        pass
    if '<Type>ART_DEF_%s</Type>' % t not in ad or txt(e, 'ArtDefineTag') != 'ART_DEF_' + t:
        fail('%s art define missing' % t)
    aid = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    ks = [r[1] for r in art_rows if r[0] == aid]
    if 'icon' not in ks:
        fail('%s no icon request' % t)
    if (txt(e, 'iMaxGlobalInstances') == '1' or txt(e, 'iMaxPlayerInstances') == '1') and 'splash' not in ks:  # decision 16
        fail('%s no splash request' % t)
pend = gtxt.count('TEXT PENDING')
if pend:
    fail('%d pedia(s) still TEXT PENDING' % pend)

print('%s: %d buildings (REG %d, NW %d, WW %d; wonders %d = %.0f of 100); production %d of %d ordinary; '
      'resource-gated %d; plan rows %d, need %d' % (B, n, kinds['REG'], kinds['NW'], kinds['WW'], w,
                                                   100.0 * w / n, prod_reg, kinds['REG'], res_gated, len(plan), need))
print('VERIFY: %s' % ('PASS' if not bad else 'FAIL (%d)' % len(bad)))
