# -*- coding: ascii -*-
"""Own checks of batch ZU (round 14, Part III wonders W6):  python verify_zu.py

1. every plan row of wonders_r14.tsv for the batch's slot is written or its absence explained (PLAN_ROWS of gen_zu.py);
   a row listed in plan\\wonders_taken_by_threads.tsv (if the file exists) must NOT be written (decision 10);
2. every technology home is live, enabled, not bGlobal (read from the live TechInfos XML), column 40 or later;
3. the staged XML holds exactly the generator's Types; every World Wonder priced at the house WW price.
Exit 1 on any fault.
"""
import csv
import glob
import io
import os
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BATCH = os.path.basename(OUT)
SLOT = {'ZS': 'W4', 'ZT': 'W5', 'ZU': 'W6'}[BATCH]
R14 = os.path.dirname(os.path.dirname(OUT))
MOD = os.path.dirname(os.path.dirname(os.path.dirname(R14)))
sys.path.insert(0, HERE)
gen = __import__('gen_%s' % BATCH.lower())
C = gen.C

bad = []


def tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def norm(s):
    return ''.join(ch for ch in s.lower() if ch.isalnum())


# 1. plan rows
plan = [r for r in tsv(os.path.join(R14, 'plan', 'wonders_r14.tsv')) if r['batch'] == SLOT]
taken_p = os.path.join(R14, 'plan', 'wonders_taken_by_threads.tsv')
taken = set()
if os.path.isfile(taken_p):
    for r in tsv(taken_p):
        for v in r.values():
            if v:
                taken.add(norm(v))
    print('wonders_taken_by_threads.tsv: %d rows read' % len(taken))
else:
    print('wonders_taken_by_threads.tsv: not there (decision 10 check skipped)')
rows = dict((norm(n), w) for n, w in gen.PLAN_ROWS)
keys = set(b['key'] for b in gen.ITEMS)
for r in plan:
    w = rows.get(norm(r['name']))
    if w is None:
        bad.append('plan row %s (%s) neither written nor explained' % (r['name'], r['slot']))
        continue
    if norm(r['name']) in taken and w in keys:
        bad.append('plan row %s is taken by a thread but written as %s' % (r['name'], w))
    print('%-7s %-46s -> %s' % (r['slot'], r['name'], w))
for n, w in gen.PLAN_ROWS:
    if w.startswith('HZ_') and w not in keys:
        bad.append('PLAN_ROWS names %s, not in ITEMS' % w)
written = set(w for n, w in gen.PLAN_ROWS if w.startswith('HZ_'))
for k in keys - written:
    bad.append('%s in ITEMS but in no plan row' % k)

# 2. technology homes
glob_techs, disabled = set(), set()
for p in glob.glob(os.path.join(MOD, 'Assets', '**', '*TechInfos*.xml'), recursive=True):
    try:
        root = ET.parse(p).getroot()
    except ET.ParseError:
        continue
    for t in root.iter():
        if t.tag.split('}')[-1] != 'TechInfo':
            continue
        k = dict((c.tag.split('}')[-1], (c.text or '').strip()) for c in t)
        if k.get('bGlobal') == '1':
            glob_techs.add(k.get('Type'))
        if k.get('bDisable') == '1':
            disabled.add(k.get('Type'))
for b in gen.ITEMS:
    info = C.tech_info(b['tech'])
    if info is None:
        bad.append('%s: technology %s unknown' % (b['key'], b['tech']))
        continue
    col, cc, era, src = info
    msg = []
    if not src.startswith('live') or 'DISABLED' in src or b['tech'] in disabled:
        msg.append('not live / disabled')
    if b['tech'] in glob_techs:
        msg.append('bGlobal')
    if col is None or col < 40:
        msg.append('column %s < 40' % col)
    if msg:
        bad.append('%s: %s %s' % (b['key'], b['tech'], ', '.join(msg)))
    print('%-34s %-34s col %-4s %-20s %s' % (b['key'], b['tech'], col, era, 'ok' if not msg else ' '.join(msg)))

# 3. staged XML
x = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH)
root = ET.parse(x).getroot()
staged = {}
for e in root.iter():
    if e.tag.split('}')[-1] == 'BuildingInfo':
        k = dict((c.tag.split('}')[-1], (c.text or '').strip()) for c in e)
        staged[k['Type']] = k
want = set('BUILDING_' + k for k in keys)
if set(staged) != want:
    bad.append('staged Types differ from the generator: %s' % sorted(set(staged) ^ want))
for t, k in staged.items():
    if int(k['iCost']) != C.price('WW', k['PrereqTech']):
        bad.append('%s: iCost %s, house %s' % (t, k['iCost'], C.price('WW', k['PrereqTech'])))

for m in bad:
    print('FAULT', m)
print('verify_%s: %d plan rows, %d wonders, %d fault(s)' % (BATCH.lower(), len(plan), len(staged), len(bad)))
sys.exit(1 if bad else 0)
