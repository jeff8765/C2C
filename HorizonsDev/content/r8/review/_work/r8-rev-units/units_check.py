# -*- coding: utf-8 -*-
"""Reviewer r8-rev-units: one cross-batch checker for the round-8 unit batches (MA MB MC MD MS MU).

    python units_check.py MA [MB ...]        per-batch table + findings
    python units_check.py --edges ALL       the whole upgrade graph touching round-8 units

Reads the staged XML (comments blanked), the live unit table research/r8-res-units/units_r8.tsv, the tech tables
tech_tree_r8.tsv / TECH_PLAN_R8.tsv / TECH_DRAFT_R8.tsv, the live art defines and the live core/module unit XML (for
merge-entry losses). Read-only.
"""
import os, re, io, sys, csv, glob
from collections import defaultdict

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R8 = os.path.join(HZ, 'content', 'r8')
ST = os.path.join(HZ, 'staging')
UNIT_BATCHES = ['MA', 'MB', 'MC', 'MD', 'MS', 'MU']
LOST = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')
HUMAN_ONLY_AI = {'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET', 'UNITAI_ARTIST',
                 'UNITAI_SCIENTIST', 'UNITAI_SPY', 'UNITAI_GREAT_HUNTER', 'UNITAI_GREAT_ADMIRAL'}


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def rd(p):
    return io.open(p, encoding='utf-8', errors='replace').read()


def g(b, tag):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, re.S)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''


def lst(b, tag, item):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, re.S)
    return [x.strip() for x in re.findall(r'<%s>(.*?)</%s>' % (item, item), m.group(1), re.S)] if m else []


def blocks(path, el='UnitInfo'):
    s = blank(rd(path))
    return [m.group(1) for m in re.finditer(r'<%s>(.*?)</%s>' % (el, el), s, re.S)]


# ---------------------------------------------------------------- live data
live = {}
for r in csv.DictReader(io.open(os.path.join(R8, 'research', 'r8-res-units', 'units_r8.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    live[r['Type']] = r

tech = {}
for r in csv.DictReader(io.open(os.path.join(R8, 'tech_tree_r8.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    tech[r['type']] = dict(era=r['era'], x=r['iGridX'], en=r['enabled'], src='live')
for r in csv.DictReader(io.open(os.path.join(R8, 'TECH_PLAN_R8.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    if r.get('round') == '8' or r['type'] not in tech:
        tech.setdefault(r['type'], dict(era=r['era'], x=r['x_new'], en='plan', src='plan%s' % r.get('round')))
for r in csv.DictReader(io.open(os.path.join(R8, 'TECH_DRAFT_R8.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    tech.setdefault(r['type'], dict(era=r['era'], x='?', en='draft', src='draft'))

live_art = set()
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Art', '*ArtDefines_Unit*.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*ArtDefines_Unit*.xml'), recursive=True):
    live_art.update(re.findall(r'<Type>(ART_DEF_UNIT_[^<]*)</Type>', blank(rd(p))))

# live raw unit blocks (for merge-loss checks): core + loaded modules
mlf = rd(os.path.join(MOD, 'Assets', 'Modules', 'MLF_CIV4ModularLoadingControls.xml'))
off = set(re.findall(r'<Directory>([^<]+)</Directory>\s*<bLoad>0</bLoad>', mlf))
live_raw = defaultdict(list)
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*_CIV4UnitInfos.xml'), recursive=True):
    rel = os.path.relpath(p, os.path.join(MOD, 'Assets'))
    parts = rel.split(os.sep)
    if parts[0] == 'Modules' and parts[1] in off:
        continue
    for b in blocks(p):
        t = g(b, 'Type')
        live_raw[t].append((rel, b))


# ---------------------------------------------------------------- staged data
def staged(bt):
    d = os.path.join(ST, bt, 'Modules', 'Horizons')
    new, merge, art = {}, {}, {}
    if not os.path.isdir(d):
        return new, merge, art
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if f.endswith('_CIV4UnitInfos.xml'):
            for b in blocks(p):
                t = g(b, 'Type')
                (merge if f.startswith('zDepend') else new)[t] = b
        elif 'ArtDefines_Unit' in f:
            for b in blocks(p, 'UnitArtInfo'):
                art[g(b, 'Type')] = b
    return new, merge, art


ALL = {b: staged(b) for b in UNIT_BATCHES}
texts = {}
for b in UNIT_BATCHES + ['NS', 'NT', 'NV']:
    p = os.path.join(ST, b, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % b)
    if os.path.exists(p):
        for m in re.finditer(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', rd(p), re.S):
            texts[m.group(1)] = m.group(2)
staged_types = {}
for b, (new, merge, art) in ALL.items():
    for t in new:
        staged_types[t] = b


def col(t):
    tt = tech.get(t)
    return tt['x'] if tt else '??'


def era(t):
    tt = tech.get(t)
    return (tt['era'][:3] if tt else '???')


def name(t):
    if t in live:
        return live[t]['name']
    for b, (new, merge, art) in ALL.items():
        if t in new:
            return texts.get(g(new[t], 'Description'), t)
    return t


def unit_col(t):
    if t in live:
        return live[t]['x']
    for b, (new, merge, art) in ALL.items():
        if t in new:
            return col(g(new[t], 'PrereqTech'))
    return '?'


# ---------------------------------------------------------------- per batch
def peers(u, b):
    """four live units of the same Combat, nearest column."""
    c = g(b, 'Combat')
    x = col(g(b, 'PrereqTech'))
    try:
        x = int(x)
    except ValueError:
        return []
    cand = []
    for r in live.values():
        if r['Combat'] == c.replace('UNITCOMBAT_', '') and r['status'] == 'live' and r['kind'] in ('general', 'pack') and r['x']:
            try:
                cand.append((abs(int(r['x']) - x), r))
            except ValueError:
                pass
    cand.sort(key=lambda z: z[0])
    return [r for d, r in cand[:4]]


def check_batch(bt):
    new, merge, art = ALL[bt]
    print('=' * 100)
    print('BATCH %s: %d new units, %d merge entries, %d art defines' % (bt, len(new), len(merge), len(art)))
    probs = []
    for t, b in new.items():
        pt = g(b, 'PrereqTech')
        cats = [c.replace('MAPCATEGORY_', '') for c in lst(b, 'MapCategoryTypes', 'MapCategoryType')]
        ais = [a.replace('UNITAI_', '') for a in lst(b, 'UnitAIs', 'UnitAIType')]
        if not ais:
            ais = [a.replace('UNITAI_', '') for a in re.findall(r'<UnitAIType>(.*?)</UnitAIType>', g(b, 'UnitAIs') or '')]
        nais = re.findall(r'<UnitAIType>(.*?)</UnitAIType>', re.search(r'<NotUnitAIs>(.*?)</NotUnitAIs>', b, re.S).group(1)) if '<NotUnitAIs>' in b else []
        ups = re.findall(r'<UnitType>(.*?)</UnitType>', re.search(r'<UnitUpgrades>(.*?)</UnitUpgrades>', b, re.S).group(1)) if '<UnitUpgrades>' in b else []
        subs = lst(b, 'SubCombatTypes', 'SubCombatType')
        dai = g(b, 'DefaultUnitAI')
        early = re.findall(r'<EarlyArtDefineTag>(.*?)</EarlyArtDefineTag>', b)
        print('\n%s "%s"  [%s x%s %s]  cost %s  str %s  mv %s  %s %s  AI %s %s  cats %s' % (
            t, texts.get(g(b, 'Description'), '?'), era(pt), col(pt), pt.replace('TECH_', ''), g(b, 'iCost'), g(b, 'iCombat'),
            g(b, 'iMoves'), g(b, 'Combat').replace('UNITCOMBAT_', ''), g(b, 'Domain').replace('DOMAIN_', ''),
            dai.replace('UNITAI_', ''), ais, cats))
        extra = []
        for tag in ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'iBaseUpkeep', 'iAIWeight', 'iWorkRate', 'iCargo',
                    'SpecialCargo', 'DomainCargo', 'iBaseTrade', 'iBaseHurry', 'iBaseFoodChange', 'iAirCombat', 'iAirRange',
                    'iInterceptionProbability', 'iBombardRate', 'iCollateralDamage', 'iWithdrawalProb', 'bOnlyDefensive',
                    'bNoCapture', 'iHurryCostModifier', 'iAdvancedStartCost', 'ObsoleteTech', 'BonusType', 'Capture',
                    'bMilitaryHappiness', 'bAlwaysHostile', 'bHiddenNationality', 'iInvestigation', 'bInvestigate',
                    'bBlendIntoCity', 'iInsidiousness', 'FormationType', 'Special'):
            bb = b
            if tag == 'BonusType':
                bb = re.sub(r'<(BonusProductionModifiers|PrereqBonuses|PrereqOrBonuses|PrereqVicinityBonuses|TrainCondition|PrereqOrVicinityBonuses)>.*?</\1>', '', b, flags=re.S)
            v = g(bb, tag)
            if v:
                extra.append('%s=%s' % (tag, v.replace('UNITCOMBAT_', '').replace('TECH_', 'T:')))
        print('   ' + ' '.join(extra))
        gates = []
        for tag, it in (('PrereqAndBuildings', 'BuildingType'), ('PrereqOrBuildings', 'BuildingType'),
                        ('PrereqBonuses', 'BonusType'), ('PrereqOrBonuses', 'BonusType'), ('PrereqAndTechs', 'TechType')):
            v = lst(b, tag, it)
            if v:
                gates.append('%s=%s' % (tag, ','.join(v)))
        if '<TrainCondition>' in b:
            gates.append('TrainCondition=' + re.sub(r'\s+', '', g(b, 'TrainCondition'))[:160])
        if '<Actions>' in b:
            gates.append('Actions=%d' % b.count('<Action>'))
        if '<PropertyManipulators>' in b:
            gates.append('PropertyManip')
        if '<Builds>' in b:
            gates.append('Builds=%d' % b.count('<BuildType>'))
        print('   gates: ' + '; '.join(gates))
        print('   upgrades -> %s ; subcombats %d ; free promos %s' % (
            ', '.join('%s(x%s)' % (u, unit_col(u)) for u in ups), len(subs),
            re.findall(r'<PromotionType>(.*?)</PromotionType>', g(b, 'FreePromotions'))))
        hz = [s for s in subs if 'UNITCOMBAT_HZ_' in s]
        if hz:
            print('   HZ subcombats: %s' % hz)
        for r in peers(t, b):
            print('     peer %-34s %-28s x%-4s cost %-6s str %-4s mv %s' % (r['Type'], r['name'][:28], r['x'], r['cost'], r['str'], r['moves']))
        # ---- checks
        if not cats:
            probs.append('%s: no MapCategoryTypes' % t)
        if not g(b, 'FormationType'):
            probs.append('%s: no FormationType' % t)
        if dai and dai.replace('UNITAI_', '') not in ais:
            probs.append('%s: DefaultUnitAI %s not in UnitAIs' % (t, dai))
        if set('UNITAI_' + a for a in ais) and set('UNITAI_' + a for a in ais) <= HUMAN_ONLY_AI:
            probs.append('%s: only human-only UnitAIs %s' % (t, ais))
        if pt and pt not in tech:
            probs.append('%s: PrereqTech %s unknown' % (t, pt))
        elif pt and tech[pt]['en'] not in ('yes', 'plan', 'draft'):
            probs.append('%s: PrereqTech %s not enabled (%s)' % (t, pt, tech[pt]['en']))
        ot = g(b, 'ObsoleteTech')
        if ot and ot not in tech:
            probs.append('%s: ObsoleteTech %s unknown' % (t, ot))
        for u in ups:
            if u not in live and u not in staged_types:
                probs.append('%s: upgrade target %s unknown' % (t, u))
        if not early:
            probs.append('%s: no EarlyArtDefineTag' % t)
        else:
            if early[0] not in art:
                probs.append('%s: group-0 art define %s is not the batch\'s own (button comes from it)' % (t, early[0]))
            for a in early:
                if a not in art and a not in live_art:
                    probs.append('%s: art define %s unknown' % (t, a))
        for k in ('Description', 'Civilopedia', 'Help'):
            v = g(b, k)
            if not v:
                probs.append('%s: no %s' % (t, k))
            elif v not in texts:
                probs.append('%s: %s key %s has no text' % (t, k, v))
    for t, b in merge.items():
        if t not in live:
            probs.append('merge %s: not a live unit' % t)
            continue
        tags = re.findall(r'^\s*<(\w+)>', b, re.M)
        ups = re.findall(r'<UnitType>(.*?)</UnitType>', b)
        print('\nmerge %-34s "%s" x%s  tags %s  adds %s' % (t, live[t]['name'], live[t]['x'], tags,
                                                           ', '.join('%s(x%s)' % (u, unit_col(u)) for u in ups)))
        if g(b, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
            probs.append('merge %s: FormationType not restated as DEFAULT' % t)
        for rel, lb in live_raw.get(t, []):
            for tag in LOST:
                if re.search(r'<%s>' % tag, lb) and not re.search(r'<%s>' % tag, b):
                    probs.append('merge %s: live %s has %s, not restated' % (t, rel, tag))
    print('\nPROBLEMS %s: %d' % (bt, len(probs)))
    for p in probs:
        print('  ' + p)


def edges():
    """upgrade edges touching any round-8 unit (new units' own lists + merge entries)."""
    E = []
    for bt, (new, merge, art) in ALL.items():
        for t, b in new.items():
            for u in re.findall(r'<UnitType>(.*?)</UnitType>', g(b, 'UnitUpgrades')):
                E.append((t, u, bt + ' own'))
        for t, b in merge.items():
            for u in re.findall(r'<UnitType>(.*?)</UnitType>', g(b, 'UnitUpgrades')):
                E.append((t, u, bt + ' merge'))
    # live edges into / out of the same units
    tgt = defaultdict(list)
    for a, u, s in E:
        tgt[u].append((a, s))
    print('%d edges' % len(E))
    for a, u, s in sorted(E, key=lambda z: (z[1], z[0])):
        print('%-10s %-34s x%-4s -> %-34s x%-4s  (%s -> %s)' % (s, a, unit_col(a), u, unit_col(u), name(a)[:24], name(u)[:24]))
    # targets reached by two batches
    print('\n-- targets with edges from two or more batches:')
    for u, src in tgt.items():
        bs = set(s.split()[0] for a, s in src)
        if len(bs) > 1:
            print('  %s <- %s' % (u, src))
    # sources upgraded into several targets by different batches
    srcs = defaultdict(list)
    for a, u, s in E:
        srcs[a].append((u, s))
    print('\n-- sources given targets by two or more batches:')
    for a, l in srcs.items():
        bs = set(s.split()[0] for u, s in l)
        if len(bs) > 1:
            print('  %s -> %s' % (a, l))


if __name__ == '__main__':
    if sys.argv[1] == '--edges':
        edges()
    elif sys.argv[1] == '--live':
        tags = sys.argv[2].split(',')
        for u in sys.argv[3:]:
            for rel, b in live_raw.get(u, []):
                print('%-26s %-44s %s' % (u, rel[-44:], ' '.join('%s=%s' % (t, g(b, t)) for t in tags if g(b, t))))
    else:
        for bt in sys.argv[1:]:
            check_batch(bt)
