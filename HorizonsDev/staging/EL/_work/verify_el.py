# -*- coding: utf-8 -*-
"""verify_el.py - independent post-emit check of the three EL files against the live mod (not against gen_el.py's data).

Checks: element order against C2C_CIV4EventSchema.xml; every trigger has AndPreReqs < ObsoleteTechs (tech column x);
each required building unlocks before the trigger goes obsolete, is not obsolete itself inside the window, and is not
replaced inside the window (warns); free units and specialists exist; every text key exists; placeholders per text kind.
"""
import os, re, json, collections
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
B = json.load(open(os.path.join(HERE, 'core_buildings.json')))   # written by binfo.py from the live core building files


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def kids(el):
    return [c for c in el if ln(c)]


def txt(el):
    return (el.text or '').strip()


problems, notes = [], []
# ---- schema order
sch = etree.parse(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4EventSchema.xml')).getroot()
order = {}
for et in sch.iter():
    if ln(et) == 'ElementType' and et.get('name') in ('EventTriggerInfo', 'EventInfo'):
        order[et.get('name')] = [e.get('type') for e in et if ln(e) == 'element']

trig = etree.parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EL_CIV4EventTriggerInfos.xml')).getroot()
evs = etree.parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EL_CIV4EventInfos.xml')).getroot()
gt = etree.parse(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EL_CIV4GameText.xml')).getroot()
text = {}
for t in gt.iter():
    if ln(t) == 'TEXT':
        d = dict((ln(c), txt(c)) for c in kids(t))
        text[d['Tag']] = d['English']

for root, kind in ((trig, 'EventTriggerInfo'), (evs, 'EventInfo')):
    for el in root.iter():
        if ln(el) != kind:
            continue
        names = [ln(c) for c in kids(el)]
        pos = [order[kind].index(n) if n in order[kind] else -1 for n in names]
        if -1 in pos:
            problems.append('%s: element not in schema: %s' % (txt(kids(el)[0]), names[pos.index(-1)]))
        if pos != sorted(pos):
            problems.append('%s: elements out of schema order' % txt(kids(el)[0]))

E = {}
for el in evs.iter():
    if ln(el) == 'EventInfo':
        d = dict((ln(c), c) for c in kids(el))
        E[txt(d['Type'])] = d


def tx(t):
    return T[t]['x']


units = set(t for t in R['types'] if t.startswith('UNIT_'))
specs = set(t for t in R['types'] if t.startswith('SPECIALIST_'))
PH = re.compile(r'%s\d+_[a-z_]+')
rows = []
for el in trig.iter():
    if ln(el) != 'EventTriggerInfo':
        continue
    d = dict((ln(c), c) for c in kids(el))
    name = txt(d['Type'])
    pre = [txt(c) for c in kids(d['AndPreReqs'])] if 'AndPreReqs' in d else []
    obs = [txt(c) for c in kids(d['ObsoleteTechs'])] if 'ObsoleteTechs' in d else []
    blds = [txt(c) for c in kids(d['BuildingsRequired'])]
    pick_player = 'bPickPlayer' in d
    lo = max([tx(p) for p in pre] + [min(tx(B[b]['PrereqTech']) for b in blds)])
    hi = min(tx(o) for o in obs) if obs else 999
    if lo >= hi:
        problems.append('%s: window empty (opens x%d, obsolete x%d)' % (name, lo, hi))
    for b in blds:
        bi = B[b]
        if bi.get('ObsoleteTech') and tx(bi['ObsoleteTech']) < hi:
            problems.append('%s: required %s goes obsolete at x%d inside the window' % (name, b, tx(bi['ObsoleteTech'])))
        for r in re.findall(r'(BUILDING_\w+)', bi.get('ReplacementBuildings', '')):
            if r in B and B[r].get('PrereqTech') in T and tx(B[r]['PrereqTech']) < hi:
                notes.append('%s: %s can be replaced by %s (x%d) inside the window x%d-%d' % (name, b, r, tx(B[r]['PrereqTech']), lo, hi))
    rows.append((name, lo, hi, txt(d['iWeight'])))
    # texts
    body = text[txt(d['TriggerTexts'][0][0])]
    news = text[txt(d['WorldNewsTexts'][0])]
    ok_body = {'%s2_city', '%s1_civ_adjective'} if pick_player else {'%s2_city'}
    ok_news = {'%s1_civ_adjective', '%s2_city', '%s4_civ_adjective'} if pick_player else {'%s1_civ_adjective', '%s2_city'}
    if set(PH.findall(body)) - ok_body or set(PH.findall(news)) - ok_news:
        problems.append('%s: unexpected placeholder' % name)
    for ce in kids(d['Events']):
        e = E[txt(ce)]
        for k in ('Description', 'LocalInfoText'):
            if k in e and txt(e[k]) not in text:
                problems.append('%s: missing text %s' % (name, txt(e[k])))
        if 'FreeUnit' in e and txt(e['FreeUnit']) not in units:
            problems.append('%s: unknown unit %s' % (name, txt(e['FreeUnit'])))
        if 'FreeSpecialistCounts' in e:
            for s in e['FreeSpecialistCounts'].iter():
                if ln(s) == 'SpecialistType' and txt(s) not in specs:
                    problems.append('%s: unknown specialist %s' % (name, txt(s)))
        if ('iAttitudeModifier' in e) != ('iOurAttitudeModifier' in e):
            problems.append('%s: attitude modifiers must come in pairs (human other player)' % name)
        if ('iAttitudeModifier' in e or 'iEspionagePoints' in e) and not pick_player:
            problems.append('%s: relations effect without a picked player' % name)
        if 'AdditionalEvents' in e:
            for c in e['AdditionalEvents'].iter():
                if ln(c) == 'Event':
                    f = E.get(txt(c))
                    if f is None:
                        problems.append('%s: follow-up %s missing' % (name, txt(c)))
                    elif 'AdditionalEvents' in f or 'LocalInfoText' not in f:
                        problems.append('%s: follow-up %s nests or has no LocalInfoText' % (name, txt(c)))

print('live reference: %d techs, %d core buildings' % (len(T), len(B)))
print('triggers %d, events %d, text keys %d' % (len(rows), len(E), len(text)))
for n, lo, hi, w in rows:
    print('  %-48s window x%-3d .. x%-3s weight %s' % (n, lo, hi, w))
for n in notes:
    print('NOTE ' + n)
for p in problems:
    print('PROBLEM ' + p)
print('verify_el: %s' % ('all checks passed' if not problems else '%d problems' % len(problems)))
