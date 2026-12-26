# -*- coding: utf-8 -*-
"""Checker for batch NS (round 8): the rules of guide section 7 and ENGINE_FACTS_R8_UNITS 5, 6, 11.2.

    python verify_ns.py        -> prints FAIL / WARN lines and a last line "verify_ns: N errors, M warnings"
"""
import csv, io, os, re, sys
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
R8 = os.path.join(HZ, 'content', 'r8')
sys.path.insert(0, HERE)
import gen_ns as G

errs, warns = [], []
def fail(m): errs.append(m)
def warn(m): warns.append(m)

NS = '{x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml}'
def load(name):
    t = ET.parse(os.path.join(B, 'Modules', 'Horizons', name)).getroot()
    for el in t.iter():
        if isinstance(el.tag, str) and el.tag.startswith(NS):
            el.tag = el.tag[len(NS):]
    return list(t[0])          # the entries inside <...Infos>

combats = load('Horizons_NS_CIV4UnitCombatInfos.xml')
lines = load('Horizons_NS_CIV4PromotionLineInfos.xml')
promos = load('Horizons_NS_CIV4PromotionInfos.xml')
units = load('zDepend_Horizons_NS_CIV4UnitInfos.xml')
gt = ET.parse(os.path.join(B, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_NS_CIV4GameText.xml')).getroot()
TEXT = {}
for t in gt:
    k = [c for c in t if c.tag.endswith('Tag')][0].text
    v = [c for c in t if c.tag.endswith('English')][0].text
    if k in TEXT:
        fail('duplicate text key ' + k)
    TEXT[k] = v

# ---- names: Types and display names new everywhere (names_existing_r8.tsv = every live Type and name, all kinds)
existing_types, existing_names = set(), set()
with io.open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8') as fh:
    for row in csv.DictReader(fh, delimiter='\t'):
        existing_types.add(row['type'])
        if row['name']:
            existing_names.add(row['name'].strip().lower())
new_types = [e.findtext('Type') for e in combats] + [e.findtext('Type') for e in lines] + [e.findtext('Type') for e in promos]
for t in new_types:
    if t in existing_types:
        fail('Type already exists in the game: ' + t)
    if not re.match(r'^(UNITCOMBAT|PROMOTIONLINE|PROMOTION)_HZ_SPACE_[A-Z0-9_]+$', t):
        fail('Type does not follow the naming rule: ' + t)
if len(set(new_types)) != len(new_types):
    fail('duplicate Type in the batch')
names = [TEXT.get(e.findtext('Description')) for e in list(combats) + list(lines) + list(promos)]
for n in names:
    if n is None:
        fail('missing display text')
    elif n.lower() in existing_names:
        fail('display name collides with a live name: ' + n)
if len(set(names)) != len(names):
    fail('duplicate display name inside the batch')
# other staged batches (display names written at the same time)
staged = {}
sdir = os.path.dirname(B)
for d in os.listdir(sdir):
    if d == 'NS' or not re.match(r'^[A-Z]{2}$', d):
        continue
    gdir = os.path.join(sdir, d, 'XML', 'GameText')
    for root, _, files in os.walk(gdir):
        for f in files:
            if f.endswith('.xml'):
                s = io.open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
                for m in re.finditer(r'<English>([^<]{1,60})</English>', s):
                    staged.setdefault(m.group(1).strip().lower(), d)
for n in names:
    if n and n.lower() in staged:
        fail('display name %r also used by staged batch %s' % (n, staged[n.lower()]))

# ---- texts: ASCII, no percent sign / raw markup (rules 1.2), every referenced key exists
for k, v in TEXT.items():
    if any(ord(c) > 127 for c in v):
        fail('non-ASCII text in ' + k)
    if '%' in v or '<' in v or '>' in v:
        fail('forbidden character in ' + k)
    if '--' in v or u'—' in v:
        fail('long dash in ' + k)
for e in list(combats) + list(lines) + list(promos):
    for tag in ('Description', 'Help'):
        k = e.findtext(tag)
        if k and k not in TEXT:
            fail('%s: text key %s missing' % (e.findtext('Type'), k))

# ---- art: every Button has an art row with the matching id
art = {}
with io.open(os.path.join(B, 'art_NS.tsv'), encoding='utf-8') as fh:
    for row in csv.DictReader(fh, delimiter='\t'):
        art[row['id']] = row
        if row['kind'] != 'promo':
            fail('art row kind must be promo: ' + row['id'])
        if len(row['brief']) < 80:
            warn('short art brief: ' + row['id'])
for e in list(combats) + list(lines) + list(promos):
    b = e.findtext('Button')
    m = re.match(r'^Art/Interface/Buttons/Horizons/(hz_[a-z0-9_]+)\.dds$', b or '')
    if not m:
        fail('%s: button path %s' % (e.findtext('Type'), b))
    elif m.group(1) not in art:
        fail('%s: no art row for %s' % (e.findtext('Type'), m.group(1)))

# ---- techs: live and enabled, or a round-8 technology of the draft / plan; columns rise within a line
techcol = {}
with io.open(os.path.join(R8, 'tech_tree_r8.tsv'), encoding='utf-8') as fh:
    for row in csv.DictReader(fh, delimiter='\t'):
        if row['enabled'] == 'yes':
            techcol[row['type']] = int(row['iGridX'])
r8techs = {}
for fn in ('TECH_DRAFT_R8.tsv', 'TECH_PLAN_R8.tsv'):
    with io.open(os.path.join(R8, fn), encoding='utf-8') as fh:
        for row in csv.DictReader(fh, delimiter='\t'):
            if row.get('type', '').startswith('TECH_HZ_'):
                r8techs[row['type']] = row
for L in G.LINES:
    for i, rank in enumerate(L['ranks']):
        if rank[1] and rank[1] not in techcol:
            fail('%s: live fallback tech %s is not a live enabled tech' % (G.promo_type(L, i), rank[1]))
        if rank[0] and rank[0] not in r8techs:
            fail('%s: round-8 tech %s is in neither TECH_DRAFT_R8 nor TECH_PLAN_R8' % (G.promo_type(L, i), rank[0]))
        if rank[0] and not rank[1]:
            fail('%s: a round-8 tech needs a live fallback' % G.promo_type(L, i))
    cols = [techcol.get(r[1], 0) if r[1] else 0 for r in L['ranks']]
    if cols != sorted(cols):
        fail('%s: fallback tech columns do not rise with the rank: %s' % (L['key'], cols))

# ---- promotions: line structure (5.2: rank n needs priority n-1), AI-scored effect (5.4), qualification
AI_SCORED = set(['iAttackCombatModifierChange', 'iDefenseCombatModifierChange', 'iCombatPercent', 'iWithdrawalChange',
                 'iCollateralDamageProtection', 'iCityAttack', 'iCityDefense', 'iCaptureResistanceModifierChange',
                 'iVisibilityChange', 'iMovesChange', 'iUpkeepModifier', 'iFriendlyHealChange', 'iNeutralHealChange',
                 'iEnemyHealChange', 'iSelfHealModifier', 'iSameTileHealChange', 'iFirstStrikesChange',
                 'iChanceFirstStrikesChange'])
ALLOWED = AI_SCORED | set(['Type', 'Description', 'Help', 'Sound', 'PromotionPrereq', 'TechPrereq', 'PromotionLine',
                           'iLinePriority', 'UnitCombats', 'NotOnUnitCombatTypes', 'Button'])
ours = set(e.findtext('Type') for e in combats)
line_by_type = dict((e.findtext('Type'), e) for e in lines)
byline = {}
for e in promos:
    t = e.findtext('Type')
    tags = [c.tag for c in e]
    for tg in tags:
        if tg not in ALLOWED:
            fail('%s: unexpected tag %s' % (t, tg))
    if not any(tg in AI_SCORED for tg in tags):
        fail('%s: no effect the AI scores' % t)
    for tg in ('Sound', 'Button', 'Help', 'iLinePriority', 'PromotionLine'):
        if e.find(tg) is None:
            fail('%s: missing %s' % (t, tg))
    ln_ = e.findtext('PromotionLine')
    if ln_ not in line_by_type:
        fail('%s: unknown line %s' % (t, ln_))
        continue
    byline.setdefault(ln_, []).append(e)
    pc = [c.findtext('UnitCombatType') for c in e.find('UnitCombats')]
    lc = [c.text for c in line_by_type[ln_].find('UnitCombatPrereqTypes')]
    if sorted(pc) != sorted(lc):
        fail('%s: UnitCombats differ from the line' % t)
    for c in pc:
        if c not in ours:
            fail('%s: qualifies a combat NS does not define: %s' % (t, c))
    lp = line_by_type[ln_].find('NotOnUnitCombatTypes')
    if (lp is None) != (e.find('NotOnUnitCombatTypes') is None):
        fail('%s: PACIFIST exclusion differs from the line' % t)
for ln_, ps in byline.items():
    pri = [int(p.findtext('iLinePriority')) for p in ps]
    if pri != list(range(1, len(ps) + 1)):
        fail('%s: priorities %s not contiguous' % (ln_, pri))
    for i, p in enumerate(ps):
        want = ps[i - 1].findtext('Type') if i else None
        if p.findtext('PromotionPrereq') != want:
            fail('%s: PromotionPrereq should be %s' % (p.findtext('Type'), want))
    if len(ps) != 5:
        fail('%s: %d ranks, guide wants five' % (ln_, len(ps)))
if len(promos) < 30:
    warn('only %d promotions (guide: about 30)' % len(promos))

# ---- merge entries: only allowed tags, units live, every HZ combat used, every live space hull covered
ALLOWED_U = set(['Type', 'SubCombatTypes', 'FormationType'] + list(G.LOST_TAGS))
live = G.live_unit_blocks()
carried = set()
for u in units:
    t = u.findtext('Type')
    if t not in live:
        fail('merge entry for a unit that is not live: ' + t)
        continue
    for c in u:
        if c.tag not in ALLOWED_U:
            fail('%s: merge entry holds tag %s' % (t, c.tag))
    if u.findtext('FormationType') != 'FORMATION_TYPE_DEFAULT':
        fail('%s: FormationType must be restated as FORMATION_TYPE_DEFAULT' % t)
    subs = [c.text for c in u.find('SubCombatTypes')]
    for s in subs:
        if s not in ours:
            fail('%s: adds a sub-combat NS does not define: %s' % (t, s))
        carried.add(s)
    if ('UNITCOMBAT_HZ_SPACE_INFANTRY' in subs) == ('UNITCOMBAT_HZ_SPACE_HULL' in subs):
        fail('%s: must be either a hull or infantry' % t)
    lb = G.blank_comments(live[t][1])
    for tag in G.LOST_TAGS:
        if re.search(r'<%s[>/]' % tag, lb) and u.find(tag) is None:
            fail('%s: live unit has %s, the merge entry must restate it' % (t, tag))
for c in ours:
    if c not in carried:
        (warn if c == 'UNITCOMBAT_HZ_SPACE_CARRIER' else fail)('no live unit carries %s (MS units will)' % c)
# coverage: every live general/pack unit with a non-Earth map category is merged or consciously skipped
covered = set(x[0] for x in G.UNITS) | set(x[0] for x in G.SKIPPED)
with io.open(os.path.join(R8, 'research', 'r8-res-units', 'units_r8.tsv'), encoding='utf-8') as fh:
    for row in csv.DictReader(fh, delimiter='\t'):
        if row['kind'] in ('general', 'pack') and row['status'] == 'live':
            cats = set(c for c in row['cats'].split(',') if c)
            if cats and not cats <= set(['EARTH']) and row['Type'] not in covered:
                fail('live space unit neither merged nor skipped: ' + row['Type'])

print('\n'.join('FAIL ' + m for m in errs))
print('\n'.join('WARN ' + m for m in warns))
print('verify_ns: %d errors, %d warnings (%d combats, %d lines, %d promotions, %d merge entries)'
      % (len(errs), len(warns), len(combats), len(lines), len(promos), len(units)))
sys.exit(1 if errs else 0)
