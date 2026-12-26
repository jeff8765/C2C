# -*- coding: ascii -*-
"""The batch's own checks (round 14 thread; AUTHOR_BRIEF_R14 "Write" 5). Read-only.
    python verify_jy.py [<B>]          (default JY; the same file is copied to the batch's sister threads)
Checks: every plan row of the thread (techs_r14.tsv, thread_buildings_r14.tsv) present with its plan tech / kind /
name, or its absence explained in NOTE_ABSENT; every home a live or planned tech at column 40+, not bGlobal, not
disabled; obsolescence: ObsoleteTech later (cost_col) than PrereqTech, ObsoletesToBuilding = ReplacementBuildings =
a building of the batch whose tech is known by then; capstone prerequisites never obsolete; every PrereqOrBuildings /
PrereqInCityBuildings list of a building of the batch names the whole replacement chain; text lengths (PRIMER_R11 5)."""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
B = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(os.path.dirname(HERE))
ROOT = os.path.join(os.path.dirname(os.path.dirname(HERE)), B)
R14 = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402
NOTE_ABSENT = {}          # Type -> why a plan row is not written


def tsv(p):
    L = io.open(p, encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


def kids(e):
    return dict((c.tag.split('}')[-1], c) for c in e)


def words(s):
    return len(s.split())


err, warn = [], []
plan_t = [r for r in tsv(os.path.join(R14, 'plan', 'techs_r14.tsv')) if r['thread'] == B]
plan_b = [r for r in tsv(os.path.join(R14, 'plan', 'thread_buildings_r14.tsv')) if r['thread'] == B]
R = cost_r14.refs()
xml = ET.parse(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)).getroot()
blds = {}
for b in xml.iter():
    if b.tag.split('}')[-1] == 'BuildingInfo':
        k = kids(b)
        blds[k['Type'].text] = k
txt = {}
for t in ET.parse(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)).getroot():
    k = kids(t)
    txt[k['Tag'].text] = k['English'].text or ''


def col(t):
    i = cost_r14.tech_info(t)
    return i


def home_ok(t, who):
    i = col(t)
    if i is None:
        err.append('%s: tech %s unknown' % (who, t))
        return
    gx, cc, era, src = i
    if 'DISABLED' in src:
        err.append('%s: tech %s disabled' % (who, t))
    if gx is None or int(float(gx)) < 40:
        err.append('%s: tech %s at column %s (< 40)' % (who, t, gx))
    # bGlobal: the refs carry no flag; validate_r14 judges it (R14-HOME, R11-GLOBAL)


# plan rows
for r in plan_b:
    if r['type'] in NOTE_ABSENT:
        warn.append('absent by design: %s (%s)' % (r['type'], NOTE_ABSENT[r['type']]))
        continue
    k = blds.get(r['type'])
    if k is None:
        err.append('plan building missing: %s' % r['type'])
        continue
    if txt.get('TXT_KEY_' + r['type']) != r['name']:
        warn.append('name differs from plan: %s %r vs %r' % (r['type'], txt.get('TXT_KEY_' + r['type']), r['name']))
    if k['PrereqTech'].text != r['tech']:
        warn.append('home differs from plan: %s %s (plan %s)' % (r['type'], k['PrereqTech'].text, r['tech']))
    kind = 'WW' if 'iMaxGlobalInstances' in k else ('NW' if 'iMaxPlayerInstances' in k else 'REG')
    if kind != r['kind']:
        err.append('kind differs: %s %s (plan %s)' % (r['type'], kind, r['kind']))
extra = set(blds) - set(r['type'] for r in plan_b)
if extra:
    warn.append('buildings not in the plan: %s' % sorted(extra))
for r in plan_t:
    for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if not txt.get('TXT_KEY_' + r['type'] + s):
            err.append('tech text missing: %s%s' % (r['type'], s))
    if txt.get('TXT_KEY_' + r['type']) != r['name']:
        err.append('tech name differs from plan: %s' % r['type'])
    p = txt.get('TXT_KEY_' + r['type'] + '_PEDIA', '')
    if not 120 <= words(p) <= 200:
        warn.append('tech pedia %d words: %s' % (words(p), r['type']))
    q = txt.get('TXT_KEY_' + r['type'] + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+".* - \S', q):
        err.append('tech quote form / length %d: %s' % (len(q), r['type']))
    home_ok(r['type'], r['type'])

# buildings
obsolete = set()
succ = {}
for t, k in blds.items():
    home_ok(k['PrereqTech'].text, t)
    if 'ObsoleteTech' in k:
        obsolete.add(t)
        o = k['ObsoleteTech'].text
        home_ok(o, t + ' ObsoleteTech')
        c0, c1 = col(k['PrereqTech'].text)[1], col(o)[1]
        if not float(c1) > float(c0):
            err.append('%s: ObsoleteTech %s not later than PrereqTech' % (t, o))
        to = k.get('ObsoletesToBuilding')
        rep = [x.text for x in k['ReplacementBuildings']] if 'ReplacementBuildings' in k else []
        if to is None or rep != [to.text]:
            err.append('%s: ObsoletesToBuilding / ReplacementBuildings not one and the same' % t)
        elif to.text in blds:
            succ[t] = to.text
            st = blds[to.text]['PrereqTech'].text
            if float(col(st)[1]) > float(c1):
                err.append('%s: successor %s needs %s, later than ObsoleteTech %s' % (t, to.text, st, o))
    p = txt.get('TXT_KEY_' + t + '_PEDIA', '')
    if not 90 <= words(p) <= 160:
        warn.append('building pedia %d words: %s' % (words(p), t))
    s = txt.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        warn.append('digits in strategy: %s' % t)


def chain(t):
    out = [t]
    while out[-1] in succ:
        out.append(succ[out[-1]])
    return out


for t, k in blds.items():
    for tag in ('PrereqOrBuildings', 'PrereqInCityBuildings'):
        if tag in k:
            names = [x.text for x in k[tag]]
            for n in names:
                if n in blds:
                    miss = [c for c in chain(n) if c not in names]
                    if tag == 'PrereqInCityBuildings' and len(chain(n)) > 1:
                        err.append('%s: PrereqInCityBuildings %s has a replacement chain - use PrereqOrBuildings' % (t, n))
                    elif miss:
                        err.append('%s: %s lists %s but not its successors %s' % (t, tag, n, miss))
    if 'PrereqAmountBuildings' in k:
        for pb in k['PrereqAmountBuildings']:
            n = kids(pb)['BuildingType'].text
            if n in obsolete:
                err.append('%s: capstone prerequisite %s obsoletes (waived)' % (t, n))
        if 'bForceNoPrereqScaling' not in k:
            err.append('%s: capstone without bForceNoPrereqScaling' % t)

for s in txt.values():
    try:
        s.encode('ascii')
    except UnicodeEncodeError:
        err.append('non-ASCII text: %s' % s[:60])
for w in warn:
    print('WARN  ' + w)
for e in err:
    print('ERROR ' + e)
print('verify %s: %d plan techs, %d plan buildings, %d staged; ERRORS %d WARNINGS %d' % (
    B, len(plan_t), len(plan_b), len(blds), len(err), len(warn)))
sys.exit(1 if err else 0)
