# -*- coding: ascii -*-
"""Own checks of a round-14 thread batch (read only).   python verify_jd.py [CODE]   (default: this folder's batch)
  1. every plan row of plan\\thread_buildings_r14.tsv for the thread is staged (Type, kind, technology) - or listed
     in ABSENT with a reason; no staged building outside the plan
  2. every technology home: a planned tech of plan\\techs_r14.tsv with column >= 40 and status planned, or a live tech
     of hz_refs_r14.json that is enabled, not bGlobal, at live column >= 40
  3. chains: ObsoletesToBuilding = ReplacementBuildings = a staged building whose PrereqTech = this ObsoleteTech
  4. capstone: Type BUILDING_HZ_CAPSTONE_<WORD>, iMaxPlayerInstances 1, bForceNoPrereqScaling 1, PrereqAmountBuildings
     naming only staged ordinary buildings of the batch that never obsolete; no FreePromoTypes
  5. texts: every Description / Civilopedia / Strategy key and the 4 keys per technology exist; ASCII; no ':' in a
     Description; techs_<B>.tsv has one row per planned technology
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
B = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(ROOT)
ROOT = os.path.join(os.path.dirname(ROOT), B)
R14 = os.path.dirname(os.path.dirname(ROOT))
ABSENT = {}          # Type -> reason (plan rows not written)


def tsv(p):
    L = io.open(p, encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def strip(e):
    for x in e.iter():
        if '}' in x.tag:
            x.tag = x.tag.split('}', 1)[1]
    return e


errs = []
plan_t = dict((d['type'], d) for d in tsv(os.path.join(R14, 'plan', 'techs_r14.tsv')))
plan_b = [d for d in tsv(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv')) if d['thread'] == B]
refs = json.load(io.open(os.path.join(R14, 'tools', 'hz_refs_r14.json'), encoding='utf-8'))
bx = strip(ET.parse(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)).getroot())
tx = strip(ET.parse(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)).getroot())
texts = dict((t.findtext('Tag'), t.findtext('English')) for t in tx.iter('TEXT'))
blds = {}
for e in bx.iter('BuildingInfo'):
    blds[e.findtext('Type')] = e


def kind(e):
    return 'WW' if e.findtext('iMaxGlobalInstances') == '1' else ('NW' if e.findtext('iMaxPlayerInstances') == '1' else 'REG')


# 1
for d in plan_b:
    t = d['type']
    if t not in blds:
        if t not in ABSENT:
            errs.append('plan row missing: %s' % t)
        continue
    e = blds[t]
    if kind(e) != d['kind']:
        errs.append('%s kind %s, plan %s' % (t, kind(e), d['kind']))
    if e.findtext('PrereqTech') != d['tech'] and d['kind'] != 'WW':
        errs.append('%s tech %s, plan %s' % (t, e.findtext('PrereqTech'), d['tech']))
for t in blds:
    if t not in set(d['type'] for d in plan_b):
        errs.append('staged but not in plan: %s' % t)


# 2
def home_ok(tech):
    if tech in plan_t:
        p = plan_t[tech]
        return int(p['x_new']) >= 40 and p.get('status', 'planned') != 'dropped'
    i = refs['techs'].get(tech)
    return bool(i and i.get('enabled') and not i.get('global') and int(i.get('gx', 0) or 0) >= 40)


for t, e in blds.items():
    if not home_ok(e.findtext('PrereqTech')):
        errs.append('%s: tech home %s not alive / before column 40 / bGlobal' % (t, e.findtext('PrereqTech')))
# 3
for t, e in blds.items():
    o2b = e.findtext('ObsoletesToBuilding')
    rep = [x.text for x in e.iter('BuildingType') if e.find('ReplacementBuildings') is not None and x in list(e.find('ReplacementBuildings'))]
    if o2b or rep or e.findtext('ObsoleteTech'):
        # DECISIONS_R14 26 (reviewer r14-rev-t2): no free hand-over - ObsoletesToBuilding must be absent; the chain is
        # ObsoleteTech = the successor's tech + ReplacementBuildings = [successor]
        succ = rep[0] if len(rep) == 1 else None
        if o2b or not (succ and succ in blds and blds[succ].findtext('PrereqTech') == e.findtext('ObsoleteTech')):
            errs.append('%s: chain broken (ObsoleteTech %s, ObsoletesTo %s, Replacement %s)' % (t, e.findtext('ObsoleteTech'), o2b, rep))
# 4
caps = [t for t in blds if t.startswith('BUILDING_HZ_CAPSTONE_')]
if len(caps) != 1:
    errs.append('capstones: %s' % caps)
for t in caps:
    e = blds[t]
    if kind(e) != 'NW' or e.findtext('bForceNoPrereqScaling') != '1' or e.find('FreePromoTypes') is not None:
        errs.append('%s: capstone form' % t)
    pa = e.find('PrereqAmountBuildings')
    if pa is None:
        errs.append('%s: no PrereqAmountBuildings' % t)
    else:
        for pb in pa:
            b = pb.findtext('BuildingType')
            if b not in blds or kind(blds[b]) != 'REG' or blds[b].findtext('ObsoleteTech'):
                errs.append('%s: prerequisite %s not a lasting ordinary building of the batch' % (t, b))
# 5
for t, e in blds.items():
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        k = e.findtext(tag)
        if k not in texts:
            errs.append('%s: text %s missing' % (t, k))
    if ':' in texts.get(e.findtext('Description'), ''):
        errs.append('%s: colon in Description' % t)
mine = [t for t, p in plan_t.items() if p['thread'] == B]
for t in mine:
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in texts:
            errs.append('tech text missing: TXT_KEY_%s%s' % (t, suf))
for k, v in texts.items():
    try:
        v.encode('ascii')
    except UnicodeError:
        errs.append('non-ASCII text %s' % k)
    if re.search(r'_PEDIA"?$|^[A-Z_]+$|TBD|SPLASH', v or '') and not k.endswith('_QUOTE'):
        if v in ('LCO_PEDIA', 'LIS_PEDIA', 'LCB_PEDIA', 'PDB_PEDIA', 'CAPSTONE_PEDIA', 'TBD') or re.match(r'^[A-Z_]+$', v):
            errs.append('placeholder text %s' % k)
    w = len((v or '').split())
    if k.endswith('_PEDIA'):
        lo, hi = (120, 200) if k.startswith('TXT_KEY_TECH_') else (90, 160)
        if not lo <= w <= hi:
            errs.append('%s: %d words (house %d-%d)' % (k, w, lo, hi))
rows = tsv(os.path.join(ROOT, 'techs_%s.tsv' % B))
if sorted(r['type'] for r in rows) != sorted(mine):
    errs.append('techs_%s.tsv rows differ from the plan' % B)
art = io.open(os.path.join(ROOT, '_work', 'art_%s.tsv' % B), encoding='ascii').read()
if 'SPLASH' in art:
    errs.append('art placeholder')
for e in errs:
    print('ERROR ' + e)
print('verify %s: %d buildings, %d plan rows, %d techs, %d texts - ERRORS %d' % (B, len(blds), len(plan_b), len(mine), len(texts), len(errs)))
sys.exit(1 if errs else 0)
