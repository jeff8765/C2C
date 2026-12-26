# -*- coding: utf-8 -*-
"""Batch UM's own rules (round 11).  python verify_um.py   -> last line  UM VERIFY: n errors, m warnings
Checks every staged unit against the plan and the batch conventions: plan Type / name / tech / clone strength; price
rule; iMaxGlobalInstances 1 right after Type; no UnitUpgrades, no ObsoleteTech, no merge file (no upgrade edges, so
the upgrade-hiding role scan has nothing to scan); exactly one added free promotion, eligible for the unit; Earth map
category; technology column after the cut-off; art define per unit (group 0, own button), every other mesh define
live; three texts per unit, pedia 90-160 words, ASCII, Help names the one-in-the-world rule; a sources entry in
notes_UM.md and a fact-check entry in factcheck_UM.md for every unit."""
import copy, os, re, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import gen_um as G
import promos as P

CUT = 24
errs, warns = [], []


def E(m):
    errs.append(m)


def W(m):
    warns.append(m)


MODS = os.path.join(C.UM, 'Modules', 'Horizons')
units = [u for u in etree.parse(os.path.join(MODS, 'Horizons_UM_CIV4UnitInfos.xml'), etree.XMLParser(remove_comments=True)).getroot().iter() if C.ln(u) == 'UnitInfo']
arts = {C.child(a, 'Type').text: a for a in etree.parse(os.path.join(MODS, 'Horizons_UM_CIV4ArtDefines_Unit.xml'), etree.XMLParser(remove_comments=True)).getroot().iter() if C.ln(a) == 'UnitArtInfo'}
txt = {}
for t in etree.parse(os.path.join(C.UM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UM_CIV4GameText.xml')).getroot().iter():
    if C.ln(t) == 'TEXT':
        txt[C.child(t, 'Tag').text] = C.child(t, 'English').text or ''
notes = open(os.path.join(C.UM, 'notes_UM.md'), encoding='utf-8').read() if os.path.exists(os.path.join(C.UM, 'notes_UM.md')) else ''
fc_p = os.path.join(HERE, 'factcheck_UM.md')
fc = open(fc_p, encoding='utf-8').read() if os.path.exists(fc_p) else ''

if any(f.lower().startswith('zdepend') for f in os.listdir(MODS)):
    E('a zDepend merge file exists: UM has no upgrade edges')
if len(units) != len(G.PLAN):
    E('units %d, plan %d' % (len(units), len(G.PLAN)))
rows = {('UNIT_HZ_' + r['key']): r for r in G.UNITS}
for u in units:
    t = C.child(u, 'Type').text.strip()
    row = G.PLAN.get(t)
    if row is None:
        E('%s not in plan' % t); continue
    r = rows[t]
    kids = [C.ln(c) for c in u if C.ln(c)]
    if kids[1] != 'iMaxGlobalInstances' or C.child(u, 'iMaxGlobalInstances').text != '1':
        E('%s: iMaxGlobalInstances 1 must follow Type' % t)
    for tag in ('UnitUpgrades', 'ObsoleteTech', 'iMaxPlayerInstances'):
        if C.child(u, tag) is not None:
            E('%s: has %s' % (t, tag))
    if C.child(u, 'PrereqTech').text != row['tech']:
        E('%s: tech %s, plan %s' % (t, C.child(u, 'PrereqTech').text, row['tech']))
    if int(row['tech_col']) <= CUT:
        E('%s: tech column %s at or before the cut-off' % (t, row['tech_col']))
    clone = C.LIVE[row['clone']]
    st = G.clone_strength_tag(clone)
    s_new, s_old = int(C.child(u, st).text), int(C.child(clone, st).text)
    if s_new != G.plan_strength(row):
        E('%s: strength %d, plan %d' % (t, s_new, G.plan_strength(row)))
    if not 1.15 <= s_new / float(s_old) <= 1.6:
        W('%s: strength %d is %.2f x the clone' % (t, s_new, s_new / float(s_old)))
    cost = int(C.child(u, 'iCost').text)
    if cost != G.price(row)[0]:
        E('%s: cost %d, rule %d' % (t, cost, G.price(row)[0]))
    ratio = cost / float(C.child(clone, 'iCost').text)
    if not 1.6 <= ratio <= 2.6:
        W('%s: cost %.2f x the clone (rule carries the clone price to the unit column)' % (t, ratio))
    mc = [(e.text or '').strip() for e in C.child(u, 'MapCategoryTypes')]
    if mc != ['MAPCATEGORY_EARTH']:
        E('%s: map categories %s' % (t, mc))
    # promotions: the clone's list plus exactly one, eligible
    def plist(x):
        fp = C.child(x, 'FreePromotions')
        return [] if fp is None else [(e.text or '').strip() for e in fp.iter() if C.ln(e) == 'PromotionType']
    added = [p for p in plist(u) if p not in plist(clone)]
    if not r['promo']:   # install r11d: the three squadrons get +icept interception instead of a free promotion
        if plist(u) != plist(clone):
            E('%s: free promotions %s against clone %s (none may be added)' % (t, plist(u), plist(clone)))
        ui, ci = int(C.child(u, 'iInterceptionProbability').text), int(C.child(clone, 'iInterceptionProbability').text)
        if ui != ci + r['icept']:
            E('%s: interception %d, clone %d + %d' % (t, ui, ci, r['icept']))
        h = txt.get('TXT_KEY_%s_HELP' % t, '')
        if ('interception chance %d' % ui) not in h or 'Interception I' in h:
            E('%s: Help does not state the interception chance' % t)
    elif len(added) != 1 or len(plist(u)) != len(plist(clone)) + 1:
        E('%s: free promotions %s against clone %s' % (t, plist(u), plist(clone)))
    else:
        ok, why = P.eligible(row['clone'], added[0])
        if not ok:
            E('%s: %s not open to the unit classes' % (t, added[0]))
        if added[0] not in G.PROMO_NAMES or G.PROMO_NAMES[added[0]] not in txt.get('TXT_KEY_%s_HELP' % t, ''):
            E('%s: Help does not name the free promotion' % t)
    # art
    groups = [g for g in C.child(u, 'UnitMeshGroups') if C.ln(g) == 'UnitMeshGroup']
    g0 = C.child(groups[0], 'EarlyArtDefineTag').text
    if g0 != G.art_type(r) or g0 not in arts:
        E('%s: group 0 define %s missing / not own' % (t, g0))
    else:
        b = C.child(arts[g0], 'Button').text
        if b != 'Art/Interface/Buttons/Horizons/hz_%s.dds' % r['key'].lower():
            E('%s: button %s' % (t, b))
    for g in groups[1:]:
        d = C.child(g, 'EarlyArtDefineTag').text
        if d not in C.ARTS:
            E('%s: mesh define %s not live' % (t, d))
        for tag in ('MiddleArtDefineTag', 'LateArtDefineTag'):
            if C.child(g, tag) is not None:
                E('%s: %s left in a mesh group' % (t, tag))
    # texts
    for k in ('TXT_KEY_%s' % t, 'TXT_KEY_%s_PEDIA' % t, 'TXT_KEY_%s_HELP' % t):
        if k not in txt:
            E('%s: text %s missing' % (t, k))
    ped = txt.get('TXT_KEY_%s_PEDIA' % t, '')
    n = len(ped.split())
    if not 90 <= n <= 160:
        E('%s: pedia %d words' % (t, n))
    if 'One in the world' not in txt.get('TXT_KEY_%s_HELP' % t, ''):
        E('%s: Help lacks the one-in-the-world sentence' % t)
    for k in ('TXT_KEY_%s' % t, 'TXT_KEY_%s_PEDIA' % t, 'TXT_KEY_%s_HELP' % t):
        v = txt.get(k, '')
        if re.search(r'[^\x20-\x7e]|%', v):
            E('%s: non-ASCII or percent sign' % k)
    if txt.get('TXT_KEY_%s' % t) != row['name']:
        E('%s: name differs from plan' % t)
    # sources
    if ('`%s`' % t) not in notes:
        E('%s: no sources entry in notes_UM.md' % t)
    if ('`%s`' % t) not in fc:
        E('%s: no entry in factcheck_UM.md' % t)
for e in errs:
    print('ERROR', e)
for w in warns:
    print('WARN ', w)
print('UM VERIFY: %d errors, %d warnings (%d units, %d art defines, %d texts)' % (len(errs), len(warns), len(units), len(arts), len(txt)))
sys.exit(1 if errs else 0)
