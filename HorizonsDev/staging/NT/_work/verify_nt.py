# -*- coding: utf-8 -*-
"""Checker for batch NT (read-only). python verify_nt.py  -> prints problems and a last line 'verify_nt: N problems'."""
import os, re, io, csv, glob
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')
THREADS = 'ARENA BRUSH STAGE TALE INN LENS FLASK MINE WHEEL WING SEAL SHADOW WALL BELL ALTAR BEAST GROVE CLOUD HOME MIND'.split()
DESTINIES = 'SWARM VOYAGE GARDEN CONCORD CHRONICLE'.split()
# tags scored by CvPlayerAI::AI_promotionValue (CvPlayerAI.cpp 27146 ff., read 2026-11-14)
AI_TAGS = {'iCombatPercent', 'iCityDefense', 'iCityAttack', 'iExperiencePercent', 'iVisibilityChange', 'iMovesChange',
           'iFirstStrikesChange', 'iWithdrawalChange', 'iEvasionChange', 'iUpkeepModifier', 'iFriendlyHealChange',
           'iNeutralHealChange', 'iEnemyHealChange', 'iSameTileHealChange', 'iAdjacentTileHealChange', 'iVictoryHeal',
           'iCollateralDamageProtection', 'iCollateralDamageChange', 'iCelebrityHappy', 'iInvestigationChange',
           'bEnemyRoute', 'UnitCombatMods'}
problems = []


def bad(msg):
    problems.append(msg)


def blank(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def strip_ns(root):
    for e in root.iter():
        if '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return root


def load(rel):
    return strip_ns(ET.parse(os.path.join(B, rel)).getroot())


promos = load(r'Modules\Horizons\Horizons_NT_CIV4PromotionInfos.xml').find('PromotionInfos')
lines = load(r'Modules\Horizons\Horizons_NT_CIV4PromotionLineInfos.xml').find('PromotionLineInfos')
gt = load(r'XML\GameText\Modules\Horizons\Horizons_NT_CIV4GameText.xml')
texts = {t.find('Tag').text: t.find('English').text for t in gt.findall('TEXT')}

# live unit combats + NS's staged ones
live_uc = set()
for f in glob.glob(os.path.join(A, '**', '*CIV4UnitCombatInfos.xml'), recursive=True):
    live_uc |= set(re.findall(r'<Type>(UNITCOMBAT_\w+)</Type>', blank(io.open(f, encoding='utf-8', errors='replace').read())))
ns = os.path.join(HZ, 'staging', 'NS', 'subcombats_NS.tsv')
ns_uc = set(r['Type'] for r in csv.DictReader(io.open(ns, encoding='utf-8'), delimiter='\t') if r['kind'] == 'combat') \
    if os.path.exists(ns) else set()

# techs: live tree + draft
techs = set(r['type'] for r in csv.DictReader(io.open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t'))
draft = set(r['type'] for r in csv.DictReader(io.open(os.path.join(HZ, 'content', 'r8', 'TECH_DRAFT_R8.tsv'), encoding='utf-8'), delimiter='\t'))
plan_p = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
plan = set(r['type'] for r in csv.DictReader(io.open(plan_p, encoding='utf-8'), delimiter='\t')) if os.path.exists(plan_p) else set()

# schema order
schema = io.open(os.path.join(A, 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'), encoding='utf-8', errors='replace').read()
order = re.findall(r'<element type="(\w+)"', re.search(r'<ElementType name="PromotionInfo"[^>]*>(.*?)</ElementType>', schema, re.S).group(1))
lorder = re.findall(r'<element type="(\w+)"', re.search(r'<ElementType name="PromotionLineInfo"[^>]*>(.*?)</ElementType>', schema, re.S).group(1))

# names in use
names = {}
for r in csv.reader(io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    if len(r) > 2:
        names.setdefault(r[2].strip().lower(), r[1])

art = {r['id']: r for r in csv.DictReader(io.open(os.path.join(B, 'art_NT.tsv'), encoding='utf-8'), delimiter='\t')}


def check_text(key, where):
    if key not in texts or not (texts[key] or '').strip():
        bad('%s: missing text %s' % (where, key))
        return
    s = texts[key]
    if any(ord(c) > 126 for c in s) or '%' in s or '—' in s:
        bad('%s: non-ASCII or percent sign in %s' % (where, key))


def check_order(e, ordr, where):
    pos = [ordr.index(c.tag) if c.tag in ordr else -1 for c in e]
    if -1 in pos:
        bad('%s: tag not in schema %s' % (where, [c.tag for c in e if c.tag not in ordr]))
    if pos != sorted(pos):
        bad('%s: tags out of schema order' % where)


def combats(e):
    return [x.find('UnitCombatType').text for x in e.findall('UnitCombats/UnitCombat')]


def check_combats(cs, where):
    for c in cs:
        if c not in live_uc and c not in ns_uc:
            bad('%s: unknown unit combat %s' % (where, c))


ptypes = {}
for p in promos.findall('PromotionInfo'):
    t = p.find('Type').text
    if t in ptypes:
        bad('duplicate ' + t)
    ptypes[t] = p
    check_order(p, order, t)
    for tag in ('Description', 'Help', 'Sound', 'Button'):
        if p.find(tag) is None:
            bad('%s: no %s' % (t, tag))
    check_text(p.find('Description').text, t)
    check_text(p.find('Help').text, t)
    btn = p.find('Button').text
    aid = os.path.splitext(os.path.basename(btn))[0]
    if aid not in art or art[aid]['kind'] != 'promo':
        bad('%s: no promo art row for %s' % (t, aid))
    cs = combats(p)
    if not cs:
        bad('%s: EMPTY UnitCombats - a free grant would reach every unit (CvUnit::isPromotionValid 19711)' % t)
    check_combats(cs, t)
    disp = texts.get(p.find('Description').text, '')
    if disp.lower() in names:
        bad('%s: display name "%s" collides with %s' % (t, disp, names[disp.lower()]))

# traditions
for th in THREADS:
    t = 'PROMOTION_HZ_TRADITION_' + th
    p = ptypes.get(t)
    if p is None:
        bad('missing ' + t)
        continue
    if p.find('PromotionLine') is not None:
        bad(t + ': traditions must not be in a line (rank > 1 is refused even for free, CvUnit.cpp 19401)')
    if p.find('PromotionPrereq') is not None or p.find('PromotionPrereqOr1') is not None:
        bad(t + ': no prerequisite promotion wanted')
    if (p.find('TechPrereq') is None or p.find('TechPrereq').text != 'TECH_DUMMY'):
        bad(t + ': TechPrereq must be TECH_DUMMY (capstone-only gate)')
    if p.find('MinEraType') is not None or p.find('iLevelPrereq') is not None or p.find('OnGameOptions') is not None:
        bad(t + ': has a gate that also applies to free grants')
    if len([c for c in p if c.tag not in ('Type', 'Description', 'Help', 'Sound', 'TechPrereq', 'UnitCombats', 'Button')]) == 0:
        bad(t + ': no effect')
n_trad = len([t for t in ptypes if t.startswith('PROMOTION_HZ_TRADITION_')])
if n_trad != 20:
    bad('expected 20 traditions, found %d' % n_trad)

# veteran lines
ltypes = {}
for l in lines.findall('PromotionLineInfo'):
    t = l.find('Type').text
    ltypes[t] = l
    check_order(l, lorder, t)
    check_text(l.find('Description').text, t)
    check_combats([x.text for x in l.findall('UnitCombatPrereqTypes/UnitCombatPrereqType')], t)
for d in DESTINIES:
    lt = 'PROMOTIONLINE_HZ_VETERAN_' + d
    if lt not in ltypes:
        bad('missing line ' + lt)
        continue
    lc = sorted(x.text for x in ltypes[lt].findall('UnitCombatPrereqTypes/UnitCombatPrereqType'))
    for i in (1, 2, 3):
        t = 'PROMOTION_HZ_VETERAN_%s%d' % (d, i)
        p = ptypes.get(t)
        if p is None:
            bad('missing ' + t)
            continue
        if p.find('PromotionLine') is None or p.find('PromotionLine').text != lt:
            bad(t + ': wrong line')
        if int(p.find('iLinePriority').text) != i:
            bad(t + ': iLinePriority')
        pre = p.find('PromotionPrereq')
        if i > 1 and (pre is None or pre.text != 'PROMOTION_HZ_VETERAN_%s%d' % (d, i - 1)):
            bad(t + ': PromotionPrereq must be the rank before')
        tech = p.find('TechPrereq').text
        if tech not in techs and tech not in draft and tech not in plan:
            bad('%s: unknown tech %s' % (t, tech))
        if sorted(combats(p)) != lc:
            bad(t + ': UnitCombats differ from the line')
        fx = [c.tag for c in p if c.tag in AI_TAGS]
        if not fx:
            bad(t + ': no effect the AI scores (CvPlayerAI::AI_promotionValue)')
        if p.find('MinEraType') is None:
            bad(t + ': MinEraType missing (veteran lines are for late units)')

# traditions_NT.tsv agrees
rows = list(csv.DictReader(io.open(os.path.join(B, 'traditions_NT.tsv'), encoding='utf-8'), delimiter='\t'))
if [r['thread'] for r in rows] != THREADS:
    bad('traditions_NT.tsv: thread rows differ')
for r in rows:
    p = ptypes.get(r['promotion'])
    if p is not None and sorted('UNITCOMBAT_' + c for c in r['unit_combats'].split()) != sorted(combats(p)):
        bad('traditions_NT.tsv: combats differ for ' + r['promotion'])

# every text key used, no unused keys
used = set()
for p in list(ptypes.values()) + list(ltypes.values()):
    used.add(p.find('Description').text)
    if p.find('Help') is not None:
        used.add(p.find('Help').text)
for k in texts:
    if k not in used:
        bad('unused text key ' + k)

for m in problems:
    print('  ' + m)
print('verify_nt: %d promotions, %d lines, %d texts, %d art rows; %d problems'
      % (len(ptypes), len(ltypes), len(texts), len(art), len(problems)))
