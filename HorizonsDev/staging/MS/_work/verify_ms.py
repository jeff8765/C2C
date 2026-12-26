# -*- coding: utf-8 -*-
"""Checker for the rules of batch MS (read-only).  python verify_ms.py
Reads the generated XML (not the generator's table) plus the live game, the tech table and NS's sub-combat table."""
import os, re, sys, csv, glob
from lxml import etree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from livelib import load_live, ln, MOD, MS, HZ

BTS = os.path.abspath(os.path.join(MOD, '..', '..'))
fails = []
def ok(cond, msg):
    if not cond:
        fails.append(msg)
    return cond

def parse(rel):
    return etree.parse(os.path.join(MS, rel), etree.XMLParser(remove_comments=True)).getroot()

def kid(e, t):
    for c in e:
        if ln(c) == t:
            return c
    return None

def val(e, t, d=None):
    c = kid(e, t)
    return c.text.strip() if c is not None and c.text else d

def items(e, t):
    c = kid(e, t)
    if c is None:
        return []
    if t in ('UnitAIs', 'NotUnitAIs'):
        return [val(x, 'UnitAIType') for x in c if ln(x)]
    return [x.text.strip() if len(x) == 0 else x for x in c if ln(x)]

def ivals(e, t):
    return [x.text.strip() for x in kid(e, t).iter() if ln(x) and len(x) == 0 and x.text] if kid(e, t) is not None else []

LIVE, LIVE_MERGES = load_live('UnitInfo')
units = {val(u, 'Type'): u for u in parse('Modules/Horizons/Horizons_MS_CIV4UnitInfos.xml').iter() if ln(u) == 'UnitInfo'}
arts = {val(a, 'Type'): a for a in parse('Modules/Horizons/Horizons_MS_CIV4ArtDefines_Unit.xml').iter() if ln(a) == 'UnitArtInfo'}
merges = [u for u in parse('Modules/Horizons/zDepend_Horizons_MS_CIV4UnitInfos.xml').iter() if ln(u) == 'UnitInfo']
text = {}
for t in parse('XML/GameText/Modules/Horizons/Horizons_MS_CIV4GameText.xml'):
    if ln(t) == 'TEXT':
        text[val(t, 'Tag')] = val(t, 'English')

# tech table: Type -> (era, x, enabled)
TECH = {}
for row in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    TECH[row['type']] = (row['era'], int(row['iGridX']), row['enabled'])

def col(u):
    return TECH[val(u, 'PrereqTech')][1]

print('== 1. count, Types, texts')
ok(len(units) == 26, 'expected 26 units, got %d' % len(units))
for t, u in units.items():
    ok(t.startswith('UNIT_HZ_') and t not in LIVE, '%s: Type must be new UNIT_HZ_*' % t)
    for k in ('TXT_KEY_' + t, 'TXT_KEY_%s_PEDIA' % t, 'TXT_KEY_%s_HELP' % t):
        ok(k in text, '%s: text %s missing' % (t, k))
    ok(val(u, 'Description') == 'TXT_KEY_' + t and val(u, 'Civilopedia') == 'TXT_KEY_%s_PEDIA' % t and val(u, 'Help') == 'TXT_KEY_%s_HELP' % t,
       '%s: text keys not wired' % t)
    n = len(text.get('TXT_KEY_%s_PEDIA' % t, '').split())
    ok(75 <= n <= 130, '%s: pedia %d words' % (t, n))
for k, v in text.items():
    ok(not re.search(r'[<>&%]', v) and all(ord(ch) < 128 for ch in v) and '--' not in v, '%s: forbidden character' % k)

print('== 2. display names unique (names_existing_r8.tsv + other staged batches)')
existing = {}
for row in csv.reader(open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8'), delimiter='\t'):
    if len(row) > 2:
        existing.setdefault(row[2].strip().lower(), row[1])
staged = {}
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'MS' + os.sep in f:
        continue
    for m in re.finditer(r'<Tag>([^<]+)</Tag>\s*<English>([^<]*)</English>', open(f, encoding='utf-8', errors='replace').read()):
        if not m.group(1).endswith(('_PEDIA', '_HELP', '_STRATEGY', '_QUOTE')):
            staged.setdefault(m.group(2).strip().lower(), m.group(1))
names = [text['TXT_KEY_' + t] for t in units]
ok(len(set(n.lower() for n in names)) == len(names), 'duplicate display name inside MS')
for t in units:
    n = text['TXT_KEY_' + t].lower()
    ok(n not in existing, '%s: display name "%s" exists already (%s)' % (t, n, existing.get(n)))
    ok(n not in staged, '%s: display name "%s" staged by another batch (%s)' % (t, n, staged.get(n)))

print('== 3. technologies: live, enabled, Transhuman or Stellar')
for t, u in units.items():
    tech = val(u, 'PrereqTech')
    ok(tech in TECH and TECH[tech][2] == 'yes' and TECH[tech][0] in ('Transhuman', 'Stellar'), '%s: tech %s' % (t, tech))
    obs = val(u, 'ObsoleteTech')
    if obs:
        ok(obs in [val(units[x], 'PrereqTech') for x in items(u, 'UnitUpgrades') if x in units], '%s: ObsoleteTech is not the tech of an upgrade target' % t)

print('== 4. map categories: present, never EARTH or GALACTIC')
SPACE = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN',
         'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC'}
for t, u in units.items():
    cats = set(items(u, 'MapCategoryTypes'))
    ok(cats and cats <= SPACE, '%s: categories %s' % (t, sorted(cats)))
    ok(bool(items(u, 'PrereqOrBuildings')), '%s: no build gate' % t)

def gates(u):
    return set(items(u, 'PrereqOrBuildings')) | set(items(u, 'PrereqAndBuildings'))

def unit_any(t):
    return units.get(t) if t in units else LIVE.get(t)

print('== 5. upgrade edges (own and merged): target exists, later or equal column, trainable where the source is built')
edges = [(t, x) for t, u in units.items() for x in items(u, 'UnitUpgrades')]
for m in merges:
    ok([ln(c) for c in m] == ['Type', 'UnitUpgrades', 'FormationType'] and val(m, 'FormationType') == 'FORMATION_TYPE_DEFAULT',
       'merge %s: only Type, UnitUpgrades, FormationType DEFAULT allowed' % val(m, 'Type'))
    src = val(m, 'Type')
    ok(src in LIVE, 'merge %s: not a live unit' % src)
    lu = LIVE.get(src)
    if lu is not None:
        for lost in ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier'):
            ok(kid(lu, lost) is None, 'merge %s: live unit has %s, which the merge would lose' % (src, lost))
    edges += [(src, x) for x in items(m, 'UnitUpgrades')]
for s, d in edges:
    su, du = unit_any(s), unit_any(d)
    if not ok(su is not None and du is not None, 'edge %s -> %s: unknown unit' % (s, d)):
        continue
    sx, dx = TECH[val(su, 'PrereqTech')][1], TECH[val(du, 'PrereqTech')][1]
    ok(dx >= sx, 'edge %s -> %s goes back in the tree (%d -> %d)' % (s, d, sx, dx))
    sc, dc = set(items(su, 'MapCategoryTypes')), set(items(du, 'MapCategoryTypes'))
    ok(sc & dc, 'edge %s -> %s: no common map category' % (s, d))
    sg, dg = gates(su), gates(du)
    ok(not dg or (sg and sg <= dg) or (sg & dg), 'edge %s -> %s: target not trainable in the source yards (%s / %s)' % (s, d, sorted(sg), sorted(dg)))
    sa, da = set(items(su, 'UnitAIs')), set(items(du, 'UnitAIs'))
    ok(val(su, 'DefaultUnitAI') in da, 'edge %s -> %s: target lacks the source default AI %s (AI would never upgrade)' % (s, d, val(su, 'DefaultUnitAI')))
    print('   %-30s x%3d -> %-30s x%3d' % (s, sx, d, dx))
for need in ('UNIT_HZ_PATROL_CORVETTE', 'UNIT_HZ_ASSAULT_LANDER', 'UNIT_ATTACKSHIP', 'UNIT_HZ_SWARM_GUARDIAN'):
    ok(any(need in e for e in edges), '%s has no place in an upgrade line' % need)

print('== 6. AI roles pass the capability tests of CvPlayerAI::AI_unitValue')
def iv(u, t):
    return int(val(u, t, '0'))
for t, u in units.items():
    comb, od = iv(u, 'iCombat'), iv(u, 'bOnlyDefensive')
    hasmod = kid(u, 'UnitCombatMods') is not None
    pm = kid(u, 'PropertyManipulators')
    psign = 0
    if pm is not None:
        for src in pm:
            prop, amt = val(src, 'PropertyType'), int(val(src, 'iAmountPerTurn'))
            psign += {'PROPERTY_CRIME': -150, 'PROPERTY_DISEASE': -150}[prop] * amt
    for ai in items(u, 'UnitAIs'):
        cond = {'UNITAI_ATTACK': comb > 0 and not od, 'UNITAI_ATTACK_CITY': comb > 0 and not od and not iv(u, 'bNoCapture'),
                'UNITAI_COLLATERAL': comb > 0 and not od and iv(u, 'iCollateralDamage') > 0,
                'UNITAI_COUNTER': comb > 0 and not od and hasmod, 'UNITAI_RESERVE': comb > 0 and not od,
                'UNITAI_ESCORT': comb > 0, 'UNITAI_CITY_DEFENSE': comb > 0 and not iv(u, 'bNoDefensiveBonus'),
                'UNITAI_EXPLORE': comb > 0 and not iv(u, 'bNoRevealMap') and psign <= 0,
                'UNITAI_HEALER': iv(u, 'iNumHealSupport') > 0 and kid(u, 'HealUnitCombatTypes') is not None,
                'UNITAI_PROPERTY_CONTROL': psign > 0, 'UNITAI_INVESTIGATOR': iv(u, 'iInvestigation') > 0,
                'UNITAI_WORKER': kid(u, 'Builds') is not None, 'UNITAI_MERCHANT': True, 'UNITAI_ENGINEER': True}[ai]
        ok(cond, '%s: fails the AI capability test for %s' % (t, ai))
    ok(val(u, 'DefaultUnitAI') in items(u, 'UnitAIs'), '%s: default AI not in its list' % t)

print('== 7. sub-combats follow staging/NS/subcombats_NS.tsv (row "ms")')
NSR = {'ESCORT_FRIGATE': 'ESCORT', 'ORBITAL_INTERCEPTOR': 'ESCORT', 'TORCH_INTERCEPTOR': 'ESCORT', 'RECON_PROBE': 'ESCORT',
       'POLICE_CUTTER': 'ESCORT', 'CONSTABULARY_CUTTER': 'ESCORT', 'SIEGE_MONITOR': 'CAPITAL', 'BOMBARDMENT_MONITOR': 'CAPITAL',
       'STRIKE_CARRIER': 'CARRIER', 'FLEET_CARRIER': 'CARRIER', 'REPAIR_TENDER': 'CARRIER', 'FLEET_REPAIR_SHIP': 'CARRIER',
       'FLEET_HOSPITAL_SHIP': 'CARRIER', 'BOARDING_MARINES': 'INFANTRY', 'VOID_MARINES': 'INFANTRY', 'BELT_PROSPECTOR': 'CIVIL',
       'ICE_HAULER': 'CIVIL', 'ORBITAL_SURVEYOR': 'CIVIL', 'SHUTTLE_COURIER': 'CIVIL', 'RESCUE_TENDER': 'CIVIL'}
for t, u in units.items():
    key = t[len('UNIT_HZ_'):]
    subs = set(items(u, 'SubCombatTypes'))
    hz = {s[len('UNITCOMBAT_HZ_SPACE_'):] for s in subs if s.startswith('UNITCOMBAT_HZ_SPACE_')}
    if key.startswith('FLAGSHIP_'):
        want = {'HULL', 'CAPITAL'} | ({'CARRIER'} if key in ('FLAGSHIP_KOROLEV', 'FLAGSHIP_RIDE') else set())
    elif NSR[key] == 'INFANTRY':
        want = {'INFANTRY'}
    else:
        want = {'HULL', NSR[key]}
    ok(hz == want, '%s: NS sub-combats %s, want %s' % (t, sorted(hz), sorted(want)))
    for grp in ('QUALITY_', 'GROUP_', 'SIZE_'):
        ok(sum(1 for s in subs if s.startswith('UNITCOMBAT_' + grp)) == 1, '%s: needs exactly one %s sub-combat (Size Matters)' % (t, grp))

print('== 8. carriers and their wing, flagships, payload rules')
for t, u in units.items():
    if kid(u, 'iCargo') is not None:
        sp, dm = val(u, 'SpecialCargo'), val(u, 'DomainCargo')
        wing = [x for x, w in units.items() if val(w, 'Special') == sp and val(w, 'Domain') == dm]
        ok(len(wing) >= 2, '%s: nothing in the batch it can carry' % t)
    if t.startswith('UNIT_HZ_FLAGSHIP_'):
        ok(val(u, 'iMaxGlobalInstances') == '1' and val(u, 'iAdvancedStartCost') == '-1' and not items(u, 'UnitUpgrades'),
           '%s: flagship must be world-limited, not purchasable, not upgradable' % t)
    if kid(u, 'iBaseFoodChange') is not None:
        ok(int(val(u, 'iBaseFoodChange')) * 100 == 70 * int(val(u, 'iCost')), '%s: payload must be 70 percent of cost (UN rule)' % t)
        ok(not items(u, 'UnitUpgrades') and val(u, 'iHurryCostModifier') == '10000' and val(u, 'iAdvancedStartCost') == '-1',
           '%s: payload unit must not upgrade, hurry or be bought' % t)

print('== 9. art defines: one per unit, group-0 define = own, files exist in BtS')
for t, u in units.items():
    a_t = [x.text for x in u.iter() if ln(x) == 'EarlyArtDefineTag']
    ok(a_t == ['ART_DEF_UNIT_HZ_' + t[len('UNIT_HZ_'):]] and a_t[0] in arts, '%s: art define tag %s' % (t, a_t))
import json
CAT = json.load(open(os.path.join(HZ, 'tools', 'art_catalog.json'), encoding='utf-8'))
def art_ok(rel):
    return os.path.isfile(os.path.join(BTS, 'Assets', rel.replace('/', os.sep))) or rel.lower() in CAT
seen = {}
for a_t, a in arts.items():
    ok(val(a, 'Button') == 'Art/Interface/Buttons/Horizons/hz_%s.dds' % a_t[len('ART_DEF_UNIT_HZ_'):].lower(), '%s: button' % a_t)
    for tag in ('NIF', 'KFM', 'SHADERNIF'):
        ok(art_ok(val(a, tag)), '%s: %s %s not found' % (a_t, tag, val(a, tag)))
    sh = kid(kid(a, 'ShadowDef'), 'ShadowNIF').text
    ok(art_ok(sh), '%s: shadow %s not found (disk or HorizonsDev/tools/art_catalog.json)' % (a_t, sh))
    key = (val(a, 'NIF').lower(), val(a, 'fScale'))
    ok(key not in seen, '%s: same model and scale as %s' % (a_t, seen.get(key)))
    seen[key] = a_t
art_rows = list(csv.DictReader(open(os.path.join(MS, 'art_MS.tsv'), encoding='ascii'), delimiter='\t'))
ok(sorted(r['id'] for r in art_rows) == sorted('hz_' + t[len('UNIT_HZ_'):].lower() for t in units) and all(r['kind'] == 'icon' for r in art_rows),
   'art_MS.tsv must have one icon row per unit')

print('== 10. cost against the column median (cost_levels_r8.tsv, information)')
CL = {int(r['iGridX']): r for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8'), delimiter='\t') if r['iGridX']}
for t, u in sorted(units.items(), key=lambda kv: col(kv[1])):
    x = col(u)
    print('   x%3d %-32s cost %5s str %3s  column median unit %6s, regular building %s' % (x, t, val(u, 'iCost'), val(u, 'iCombat', '-'),
          CL[x]['median_unit'] or '-', CL[x]['rule_REG']))

print()
for f in fails:
    print('FAIL', f)
print('CHECK RESULT: %s (%d units, %d upgrade edges, %d merge entries)' % ('all checks passed' if not fails else '%d failures' % len(fails),
      len(units), len(edges), len(merges)))
sys.exit(1 if fails else 0)
