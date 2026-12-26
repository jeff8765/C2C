# -*- coding: ascii -*-
"""The batch's own rules (round 17 author brief, "Checks"):  python -B verify_fq.py [FQ|FH]
  - every plan row of the batch (research/thin_techs_r17.tsv) has at least `need` staged buildings homed on it;
  - every staged building's PrereqTech is a plan technology of the batch, TechTypes (if any) at an earlier column;
  - one button row per building and one splash row per World Wonder in _work/art_<B>.tsv, each with a brief;
  - texts: pedia 90-160 words, strategy without digits, no ':' in a name.
Reads the staged files only (the batch folder is the parent of this script's folder unless a code is given). Exit 1
on any failure."""
import csv
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
B = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(os.path.dirname(HERE))
ROOT = os.path.join(R17, 'staging', B)
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402

bad = []
plan = [r for r in csv.DictReader(io.open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8'),
                                  delimiter='\t') if r['batch'] == B]
need = dict((r['tech'], int(r['need'])) for r in plan)


def loc(t):
    return t.split('}')[-1]


root = ET.parse(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)).getroot()
items = []
for el in root.iter():
    if loc(el.tag) != 'BuildingInfo':
        continue
    k = dict((loc(c.tag), c) for c in el)
    typ, tech = k['Type'].text, k['PrereqTech'].text
    kind = 'WW' if 'iMaxGlobalInstances' in k else 'NW' if 'iMaxPlayerInstances' in k else 'REG'
    items.append((typ, tech, kind))
    if tech not in need:
        bad.append('%s: PrereqTech %s is not a plan technology of %s' % (typ, tech, B))
        continue
    col = C.tech_info(tech)[0]
    if 'TechTypes' in k:
        for t in k['TechTypes']:
            if C.tech_info(t.text)[0] >= col:
                bad.append('%s: TechTypes %s not at an earlier column than %s' % (typ, t.text, tech))
have = dict((t, 0) for t in need)
for _, tech, _ in items:
    if tech in have:
        have[tech] += 1
for t, n in sorted(need.items()):
    if have[t] < n:
        bad.append('plan row %s: need %d, staged %d' % (t, n, have[t]))
    elif have[t] > n + 1:
        bad.append('plan row %s: need %d, staged %d (more than need + 1)' % (t, n, have[t]))
cap = int(sum(need.values()) * 1.15)
if len(items) > cap:
    bad.append('batch above need + 15 percent: %d > %d' % (len(items), cap))
nw = sum(1 for i in items if i[2] != 'REG')
if 4 * nw < len(items):
    bad.append('wonders %d of %d: under a quarter' % (nw, len(items)))

# art requests
art = list(csv.DictReader(io.open(os.path.join(HERE, 'art_%s.tsv' % B), encoding='ascii'), delimiter='\t'))
ids = set((r['id'], r['kind']) for r in art if r['brief'].strip())
for typ, _, kind in items:
    i = 'hz_' + typ[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in ids:
        bad.append('%s: no button request' % typ)
    if kind in ('WW', 'NW') and (i, 'splash') not in ids:  # decision 16
        bad.append('%s: no splash request' % typ)

# texts
tx = ET.parse(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)).getroot()
T = {}
for el in tx.iter():
    if loc(el.tag) == 'TEXT':
        k = dict((loc(c.tag), c.text or '') for c in el)
        T[k['Tag']] = k['English']
for typ, _, _ in items:
    key = 'TXT_KEY_' + typ
    name, ped, st = T.get(key, ''), T.get(key + '_PEDIA', ''), T.get(key + '_STRATEGY', '')
    if not name or ':' in name:
        bad.append('%s: name missing or with a colon' % typ)
    w = len(ped.split())
    if not 90 <= w <= 160:
        bad.append('%s: pedia %d words' % (typ, w))
    if re.search(r'\d', st) or not st:
        bad.append('%s: strategy empty or with digits' % typ)
    for s in (name, ped, st):
        if re.search(r'[^\x20-\x7e]|%', s):
            bad.append('%s: non-ASCII or percent sign' % typ)

print('%s: %d buildings (REG %d, NW %d, WW %d) on %d plan rows; need %d' % (
    B, len(items), sum(1 for i in items if i[2] == 'REG'), sum(1 for i in items if i[2] == 'NW'),
    sum(1 for i in items if i[2] == 'WW'), len(need), sum(need.values())))
for b in bad:
    print('FAIL ' + b)
print('VERIFY %s: %s' % (B, 'OK' if not bad else '%d failure(s)' % len(bad)))
sys.exit(1 if bad else 0)
