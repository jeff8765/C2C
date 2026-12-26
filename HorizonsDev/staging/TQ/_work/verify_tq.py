# -*- coding: utf-8 -*-
"""verify_tq.py - batch TQ's own checks (what the general validator cannot know). Read-only.

    python verify_tq.py            all checks; last line "VERIFY TQ: n problems"
    python verify_tq.py --rehome   also re-runs tools\\rehome_check.py on every row of rehome_TQ.tsv

Checks: the plan's six TQ technologies each have a techs_TQ.tsv row, four texts with the plan's display name and at
least one ORDINARY building; every iCost equals the house table at the technology's cost_col x class factor; every
text is plain ASCII without percent sign, angle brackets, ampersand or long dashes; quotes have the form
"..." - Author and at most 220 characters; display names are new (names_existing_r7.tsv, any kind); every bonus
named (Bonus, PrereqBonuses, BonusYieldChanges, BonusHappinessChanges, ExtraFreeBonuses) trades no later than the
building's own technology; every live building named as a prerequisite exists no later than it; ObsoleteTech is
later than PrereqTech; the capstone's PrereqAmountBuildings name at least one building of the batch without
ObsoleteTech and its GlobalBuildingExtraCommerces name only buildings it requires or that exist; every wonder has an
icon and a splash row, every building and technology an icon row.
"""
import csv
import glob
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BATCHDIR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BATCHDIR))
MOD = os.path.dirname(HZ)
R7 = os.path.join(HZ, 'content', 'r7')
sys.path.insert(0, HERE)
import gen_tq as G  # noqa: E402

problems = []


def bad(msg):
    problems.append(msg)
    print('PROBLEM: ' + msg)


def tsv(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


# ---------------------------------------------------------------- reference data
plan = [r for r in tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')) if r['thread'] == 'TQ']
costcol = {}
for r in tsv(os.path.join(R7, 'cost_columns.tsv')):
    try:
        costcol[r['type']] = float(r['cost_col'])
    except ValueError:
        pass
for r in plan:
    costcol[r['type']] = float(r['cost_col'])
table = {}
for line in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.split('\t')
    if p and p[0].strip().isdigit() and len(p) >= 4:
        nums = [x for x in p[1:] if x.strip().isdigit()]
        if nums:
            table[int(p[0])] = int(nums[0])
existing = {}
for r in tsv(os.path.join(R7, 'names_existing_r7.tsv')):
    existing.setdefault((r.get('name') or '').strip().lower(), []).append(r['type'])


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


bonus_trade = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    s = blank_comments(open(f, encoding='utf-8', errors='replace').read())
    for m in re.finditer(r'<BonusInfo>.*?</BonusInfo>', s, flags=re.S):
        t = re.search(r'<Type>(.*?)</Type>', m.group(0))
        c = re.search(r'<TechCityTrade>(.*?)</TechCityTrade>', m.group(0))
        if t:
            bonus_trade[t.group(1)] = c.group(1) if c else None
live_b = {}
for r in tsv(os.path.join(HZ, 'survey', 'buildings_all.tsv')):
    live_b[r['Type']] = r


def col(tech):
    return costcol.get(tech)


# ---------------------------------------------------------------- technologies
ptypes = [r['type'] for r in plan]
gtypes = [t['type'] for t in G.TECHS]
if sorted(ptypes) != sorted(gtypes):
    bad('plan techs %s != generator techs %s' % (ptypes, gtypes))
pname = dict((r['type'], r['name']) for r in plan)
for t in G.TECHS:
    if t['name'] != pname.get(t['type']):
        bad('%s: name %r, plan says %r' % (t['type'], t['name'], pname.get(t['type'])))
    if col(t['type']) != G.COSTCOL[t['type']]:
        bad('%s: generator cost column %s, plan %s' % (t['type'], G.COSTCOL[t['type']], col(t['type'])))
    q = t['quote']
    if len(q) > 220 or not re.match(r'^"[^"]+" - \S', q):
        bad('%s: quote form or length (%d)' % (t['type'], len(q)))
    n = len(t['pedia'].split())
    if not 120 <= n <= 200:
        bad('%s: pedia %d words' % (t['type'], n))
ordinary = {}
for b in G.B:
    if b['cls'] == 'B':
        ordinary.setdefault(b['tech'], []).append(b['key'])
for t in gtypes:
    if not ordinary.get(t):
        bad('%s unlocks no ordinary building' % t)
rows = tsv(os.path.join(BATCHDIR, 'techs_TQ.tsv'))
if sorted(r['type'] for r in rows) != sorted(gtypes):
    bad('techs_TQ.tsv rows do not match the plan')
if sum(1 for r in rows if r['effects'].strip()) * 3 > len(rows):
    bad('more than a third of the technologies carry an effect')

# ---------------------------------------------------------------- texts
xmlp = os.path.join(BATCHDIR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TQ_CIV4GameText.xml')
raw = open(xmlp, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError as e:
    bad('game text is not ASCII: %s' % e)
root = ET.fromstring(raw)
ns = '{http://www.firaxis.com}'
texts = {}
for te in root.iter(ns + 'TEXT'):
    texts[te.find(ns + 'Tag').text] = te.find(ns + 'English').text or ''
for k, v in texts.items():
    if re.search(r'[%<>&]|--', v) or '—' in v:
        bad('%s: forbidden character in text' % k)
need = []
for t in G.TECHS:
    need += ['TXT_KEY_' + t['type'] + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
for b in G.B:
    need += ['TXT_KEY_BUILDING_' + b['key'] + s for s in ('', '_PEDIA', '_STRATEGY')]
for k in need:
    if not texts.get(k):
        bad('text %s missing or empty' % k)

# ---------------------------------------------------------------- buildings
bx = ET.parse(os.path.join(BATCHDIR, 'Modules', 'Horizons', 'Horizons_TQ_CIV4BuildingInfos.xml')).getroot()
ns = bx.tag[:bx.tag.index('}') + 1] if bx.tag.startswith('{') else ''
mine = {}
for info in bx.iter(ns + 'BuildingInfo'):
    mine[info.find(ns + 'Type').text] = info


def tx(info, tag):
    e = info.find(ns + tag)
    return e.text if e is not None else None


FACT = {'B': 1, 'NW': 2, 'WW': 6}
names_seen = set()
for b in G.B:
    t = 'BUILDING_' + b['key']
    info = mine.get(t)
    if info is None:
        bad('%s not in the XML' % t)
        continue
    tech = tx(info, 'PrereqTech')
    c = int(col(tech))
    want = table[c] * FACT[b['cls']]
    if int(tx(info, 'iCost')) != want:
        bad('%s: iCost %s, house table at column %d x%d = %d' % (t, tx(info, 'iCost'), c, FACT[b['cls']], want))
    nm = b['name'].strip().lower()
    if nm in existing:
        bad('%s: display name %r already exists (%s)' % (t, b['name'], ', '.join(existing[nm][:3])))
    if nm in names_seen:
        bad('%s: display name used twice in the batch' % t)
    names_seen.add(nm)
    ob = tx(info, 'ObsoleteTech')
    if ob and not col(ob) > c:
        bad('%s: ObsoleteTech %s (column %s) is not later than %s (%d)' % (t, ob, col(ob), tech, c))
    # bonuses
    bon = [e.text for e in info.iter() if e.tag in (ns + 'Bonus', ns + 'BonusType', ns + 'FreeBonus')]
    for x in bon:
        if x not in bonus_trade:
            bad('%s: unknown bonus %s' % (t, x))
            continue
        bt = bonus_trade[x]
        if bt is None or col(bt) is None or col(bt) > c:
            bad('%s: bonus %s trades with %s (column %s), later than %s (%d)' % (t, x, bt, col(bt), tech, c))
    # prerequisite buildings
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings'):
        el = info.find(ns + tag)
        if el is None:
            continue
        for e in el.iter(ns + 'BuildingType'):
            x = e.text
            if x in mine:
                xt = tx(mine[x], 'PrereqTech')
                if col(xt) > c:
                    bad('%s: needs own %s which arrives later (%s)' % (t, x, xt))
            elif x in live_b:
                lt = live_b[x]['PrereqTech'] or live_b[x]['EffTech']
                if lt and col(lt) is not None and col(lt) > c and tag != 'PrereqOrBuildings':
                    bad('%s: needs live %s which arrives later (%s, column %s)' % (t, x, lt, col(lt)))
            else:
                bad('%s: unknown building %s in %s' % (t, x, tag))
        if tag == 'PrereqOrBuildings':
            cols = []
            for e in el.iter(ns + 'BuildingType'):
                x = e.text
                lt = tx(mine[x], 'PrereqTech') if x in mine else (live_b.get(x, {}).get('PrereqTech') or
                                                                   live_b.get(x, {}).get('EffTech'))
                if lt and col(lt) is not None:
                    cols.append(col(lt))
            if not cols or min(cols) > c:
                bad('%s: no alternative of PrereqOrBuildings exists by column %d' % (t, c))
    ge = info.find(ns + 'GlobalBuildingExtraCommerces')
    if ge is not None:
        for e in ge.iter(ns + 'BuildingType'):
            if e.text not in mine and e.text not in live_b:
                bad('%s: GlobalBuildingExtraCommerces names unknown %s' % (t, e.text))
    if tx(info, 'ReplacementBuildings'):
        bad('%s: ReplacementBuildings not expected in this batch' % t)
# capstone
cap = [b for b in G.B if b['cls'] == 'NW']
if len(cap) != 1:
    bad('expected exactly one National Wonder (the capstone), found %d' % len(cap))
for b in cap:
    req = [x for x, n in b.get('amount', [])]
    if not any(x in mine and tx(mine[x], 'ObsoleteTech') is None for x in req):
        bad('capstone %s: every required building obsoletes (an obsolete prerequisite is waived)' % b['key'])
    mid = sorted(G.COSTCOL.values())
    if G.COSTCOL[b['tech']] < mid[len(mid) // 2 - 1]:
        bad('capstone %s sits on an early technology' % b['key'])

# ---------------------------------------------------------------- art
art = tsv(os.path.join(BATCHDIR, 'art_TQ.tsv'))
have = set((r['id'], r['kind']) for r in art)
for t in G.TECHS:
    if ('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t['type'])
for b in G.B:
    i = b['key'].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % b['key'])
    if b['cls'] != 'B' and (i, 'splash') not in have:
        bad('art: no splash for %s' % b['key'])
for r in art:
    if len(r['brief'].split()) < 12:
        bad('art %s %s: brief too short' % (r['id'], r['kind']))

# ---------------------------------------------------------------- re-homes
if '--rehome' in sys.argv:
    tool = os.path.join(HZ, 'tools', 'rehome_check.py')
    for r in tsv(os.path.join(BATCHDIR, 'rehome_TQ.tsv')):
        out = subprocess.run([sys.executable, tool, '--brief', r['type'], r['new_tech']], capture_output=True,
                             text=True).stdout.strip().splitlines()
        verdict = out[-1] if out else '?'
        print('rehome %-36s -> %-28s %s' % (r['type'], r['new_tech'], verdict))
        m = re.search(r'VERDICT: (\S+)', verdict)
        v = m.group(1) if m else '?'
        if v not in r['why']:
            bad('rehome %s: why does not carry the tool verdict %s' % (r['type'], v))
        if v in ('RISKY', 'FORBIDDEN'):
            bad('rehome %s: %s' % (r['type'], verdict))

print('buildings %d (ordinary %d, WW %d, NW %d); technologies %d' % (
    len(G.B), sum(b['cls'] == 'B' for b in G.B), sum(b['cls'] == 'WW' for b in G.B), sum(b['cls'] == 'NW' for b in G.B),
    len(G.TECHS)))
print('VERIFY TQ: %d problems' % len(problems))
sys.exit(1 if problems else 0)
