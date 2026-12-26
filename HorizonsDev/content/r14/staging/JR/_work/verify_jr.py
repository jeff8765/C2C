# -*- coding: ascii -*-
"""The batch's own checks (round 14 thread batch), read-only:  python verify_nx.py [BATCH]

1. every plan row of plan\\thread_buildings_r14.tsv for this thread is staged under its Type (or excused in EXCUSED);
2. every building's home technology is alive: a round-14 planned tech of column >= 40, or a live enabled tech of live
   column >= 40 (bGlobal is judged by validate_r14.py R14-HOME / R11-GLOBAL);
3. every planned technology of the thread has its four texts; techs_<B>.tsv has one row per tech;
4. chains: every ReplacementBuildings target is a building of this batch at the same or a later technology column; a
   building that is replaced is never a PrereqAmountBuildings / PrereqInCityBuildings prerequisite, and every
   PrereqOrBuildings list that names it names its replacement too;
5. art: one icon per building and per technology, one splash per wonder;
6. texts ASCII, no percent sign, no ':' in a building or tech name.
Exit 1 on any FAIL."""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
BDIR = os.path.dirname(HERE)
B = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(BDIR)
R14 = os.path.dirname(os.path.dirname(BDIR))
REFS = json.load(io.open(os.path.join(R14, 'tools', 'hz_refs_r14.json'), encoding='utf-8'))
EXCUSED = {'BUILDING_HZ_ROYAL_FLYING_DOCTOR_SERVICE': 'subject live as BUILDING_HZ_AERIAL_MEDICAL_SERVICE (PG)'}          # Type -> why a plan row is not staged
SUBSTITUTE = {'BUILDING_HZ_FREEDOM_HOUSE_AMBULANCE_SERVICE': 'BUILDING_HZ_ROYAL_FLYING_DOCTOR_SERVICE'}       # staged Type -> the plan Type it replaces (name failed; notes say why)


def tsv(p):
    ls = io.open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t')
    return [dict(zip(h, l.split('\t'))) for l in ls[1:] if l.strip()]


def loc(t):
    return t.split('}')[-1]


PT = dict((d['type'], d) for d in tsv(os.path.join(R14, 'plan', 'techs_r14.tsv')))
MYT = [t for t, d in PT.items() if d['thread'] == B]
PB = [d for d in tsv(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv')) if d['thread'] == B]
fails = []


def fail(m):
    fails.append(m)
    print('FAIL', m)


def col(t):
    if t in PT:
        return int(PT[t]['x_new'])
    r = REFS['techs'].get(t)
    if r is None or not r.get('enabled'):
        return None
    return int(r['gx'])


bx = os.path.join(BDIR, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)
blds = {}
for b in ET.parse(bx).getroot().iter():
    if loc(b.tag) == 'BuildingInfo':
        k = {loc(c.tag): c for c in b}
        blds[k['Type'].text] = k
texts = {}
gx = os.path.join(BDIR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)
raw = io.open(gx, encoding='utf-8').read()
for t in ET.fromstring(raw).iter():
    if loc(t.tag) == 'TEXT':
        k = {loc(c.tag): (c.text or '') for c in t}
        texts[k['Tag']] = k['English']

# 1 plan rows
for d in PB:
    if d['type'] not in blds and d['type'] not in EXCUSED:
        fail('plan row %s (%s) not staged' % (d['type'], d['name']))
for t in blds:
    if t not in [d['type'] for d in PB] and t not in SUBSTITUTE:
        fail('%s is not a plan row of %s' % (t, B))
# 2 homes
for t, k in blds.items():
    tech = k['PrereqTech'].text
    c = col(tech)
    if c is None:
        fail('%s: home %s unknown or disabled' % (t, tech))
    elif c < 40:
        fail('%s: home %s at column %d (< 40)' % (t, tech, c))
    plan = [d for d in PB if d['type'] == SUBSTITUTE.get(t, t)]
    if plan and plan[0]['tech'] != tech:
        print('NOTE %s: re-homed from the plan\'s %s to %s (column %s) - see notes_%s.md' % (t, plan[0]['tech'], tech, c, B))
# 3 tech texts
for t in MYT:
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in texts:
            fail('missing text TXT_KEY_%s%s' % (t, suf))
    if texts.get('TXT_KEY_' + t) != PT[t]['name']:
        fail('tech name of %s differs from the plan' % t)
trows = tsv(os.path.join(BDIR, 'techs_%s.tsv' % B))
if sorted(r['type'] for r in trows) != sorted(MYT):
    fail('techs_%s.tsv rows differ from the plan' % B)
# 4 chains
replaced = {}
for t, k in blds.items():
    if k.get('ReplacementBuildings') is not None:
        for r in k['ReplacementBuildings']:
            if r.text not in blds:
                fail('%s replaced by %s, not of this batch' % (t, r.text))
            elif col(blds[r.text]['PrereqTech'].text) < col(k['PrereqTech'].text):
                fail('%s replaced by an EARLIER building %s' % (t, r.text))
            replaced.setdefault(t, []).append(r.text)
for t, k in blds.items():
    for tag in ('PrereqAmountBuildings', 'PrereqInCityBuildings'):
        if k.get(tag) is not None:
            for x in k[tag].iter():
                if loc(x.tag) == 'BuildingType' and x.text in replaced:
                    fail('%s: %s needs %s, which is replaced' % (t, tag, x.text))
    if k.get('PrereqOrBuildings') is not None:
        names = [x.text for x in k['PrereqOrBuildings']]
        for n in names:
            for r in replaced.get(n, []):
                if r not in names:
                    fail('%s: PrereqOrBuildings names %s but not its replacement %s' % (t, n, r))
# 5 art
art = tsv(os.path.join(BDIR, 'art_%s.tsv' % B))
ids = set((a['id'], a['kind']) for a in art)
for t, k in blds.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in ids:
        fail('no icon for %s' % t)
    if (k.get('iMaxGlobalInstances') is not None or k.get('iMaxPlayerInstances') is not None) and (i, 'splash') not in ids:
        fail('no splash for %s' % t)
for t in MYT:
    if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in ids:
        fail('no icon for %s' % t)
# 6 text form
for kk, v in texts.items():
    try:
        v.encode('ascii')
    except UnicodeError:
        fail('non-ASCII in %s' % kk)
    if '%' in v:
        fail('percent sign in %s' % kk)
    if not re.search(r'_(PEDIA|QUOTE|STRATEGY)$', kk) and ':' in v:
        fail('colon in name %s' % kk)
print('%s: %d buildings, %d techs, %d texts, %d art rows; %d FAIL' % (B, len(blds), len(MYT), len(texts), len(art), len(fails)))
sys.exit(1 if fails else 0)
