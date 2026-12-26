# -*- coding: utf-8 -*-
"""F10: check the generated XX catalogue pages against the staged content."""
import os, re, glob, csv, json, collections
from lxml import etree

S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ST = os.path.join(S, 'staging')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c)]


def kid(e, n):
    for c in kids(e):
        if ln(c) == n:
            return c


def kt(e, n, d=''):
    c = kid(e, n)
    return (c.text or '').strip() if c is not None and c.text else d


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()


# text
TEXT = {}
for p in glob.glob(os.path.join(ST, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    for t in parse(p).iter():
        if ln(t) == 'TEXT':
            TEXT[kt(t, 'Tag')] = kt(t, 'English')
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
livetypes = set(R['types'])

# staged infos
def infos(suffix, node):
    out = {}
    for p in glob.glob(os.path.join(ST, '*', 'Modules', 'Horizons', '*' + suffix)):
        b = p.split(os.sep)[-4]
        for e in parse(p).iter():
            if ln(e) == node:
                out[kt(e, 'Type')] = (b, e)
    return out

B = infos('_CIV4BuildingInfos.xml', 'BuildingInfo')
BON = infos('_CIV4BonusInfos.xml', 'BonusInfo')
U = infos('_CIV4UnitInfos.xml', 'UnitInfo')
TRIG = infos('_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
EVT = infos('_CIV4EventInfos.xml', 'EventInfo')
CON = infos('_CIV4NewConceptInfos.xml', 'NewConceptInfo')
staged_types = set(B) | set(BON) | set(U) | set(TRIG) | set(EVT) | set(CON)

# techs
TECH = {}
for e in parse(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')).iter():
    if ln(e) == 'TechInfo':
        TECH[kt(e, 'Type')] = (kt(e, 'Era'), int(kt(e, 'iGridX', '0')), kt(e, 'Description'))
gt = {}
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '*.xml')):
    try:
        r = parse(p)
    except Exception:
        continue
    for t in r.iter():
        if ln(t) == 'TEXT':
            en = kid(t, 'English')
            if en is not None:
                gt[kt(t, 'Tag')] = (en.text or '').strip() if len(en) == 0 else ''
def techname(t):
    return gt.get(TECH.get(t, ('', 0, ''))[2], t)

out = []
def P(*a):
    out.append(' '.join(str(x) for x in a))

# 1. links
P('## LINK targets')
for k, v in TEXT.items():
    if not (k.startswith('TXT_KEY_CONCEPT_HZ_PACK') or k.startswith('TXT_KEY_HZ_PACK_HINT')):
        continue
    for tgt in re.findall(r'\[LINK=([A-Za-z0-9_]+)\]', v):
        if tgt not in staged_types and tgt not in livetypes:
            P('  MISSING link target', k, tgt)
    # markup / chars
    bad = re.sub(r'\[(ICON_[A-Z_0-9]+|COLOR_[A-Z_0-9]+|NEWLINE|PARAGRAPH:\d+|BOLD|\\BOLD|LINK=[A-Za-z0-9_]+|\\LINK)\]', '', v)
    if re.search(r'[\[\]<>&%]|[^\x00-\x7f]', bad):
        P('  CHAR/MARKUP', k, re.findall(r'[\[\]<>&%]|[^\x00-\x7f]', bad)[:5])
    if re.search(r'faster.than.light|\bFTL\b|warp|hyperspace|interstellar|alien|extraterrestrial life|other star', v, re.I):
        P('  LATE-GAME WORD', k)

# 2. wonder pages
P('## wonder pages')
pages = TEXT['TXT_KEY_CONCEPT_HZ_PACK_WONDERS_EARLY_PEDIA'] + TEXT['TXT_KEY_CONCEPT_HZ_PACK_WONDERS_LATE_PEDIA']
earth = {t: (b, e) for t, (b, e) in B.items() if b in ('HP', 'HA', 'HC', 'HR', 'HI', 'HT', 'HN')}
for t, (b, e) in sorted(earth.items()):
    n = pages.count('[LINK=%s]' % t)
    if n != 1:
        P('  appears %d times' % n, t)
    cls = 'WW' if kt(e, 'iMaxGlobalInstances') == '1' else 'REG'
    tech = kt(e, 'PrereqTech')
    name = TEXT.get(kt(e, 'Description'), '?')
    m = re.search(r'\[LINK=%s\]([^\[]*)\[\\LINK\]( - ([^\[]*)| \(([^)]*)\))' % t, pages)
    if m:
        if m.group(1) != name:
            P('  NAME', t, m.group(1), '!=', name)
        shown = m.group(3) or m.group(4)
        if shown != techname(tech):
            P('  TECH', t, shown, '!=', techname(tech), tech)
        if (cls == 'WW') != bool(m.group(3)):
            P('  CLASS', t, cls)
        # era section
        pos = pages.index('[LINK=%s]' % t)
        sec = re.findall(r'\[BOLD\]([A-Za-z]+) era\[\\BOLD\]', pages[:pos])
        era = TECH[tech][0].replace('C2C_ERA_', '').title()
        if not sec or sec[-1] != era:
            P('  ERA', t, sec[-1:] , era)
P('  earth staged:', collections.Counter(('WW' if kt(e, 'iMaxGlobalInstances') == '1' else 'REG') for b, e in earth.values()))

# 'technology that had no wonder - or no building - of its own'
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
livew = collections.defaultdict(list); liveany = collections.defaultdict(list)
for r in rows:
    if r['Buildable'] != '1':
        continue
    for tt in set([r['PrereqTech'], r['EffTech']]):
        if tt:
            liveany[tt].append(r['Type'])
            if r['Class'] == 'WW':
                livew[tt].append(r['Type'])
for t, (b, e) in sorted(earth.items()):
    tech = kt(e, 'PrereqTech'); cls = 'WW' if kt(e, 'iMaxGlobalInstances') == '1' else 'REG'
    if cls == 'WW' and livew.get(tech):
        P('  TECH HAS LIVE WW', t, tech, livew[tech][:4])
    if cls == 'REG' and liveany.get(tech):
        P('  TECH HAS LIVE BUILDING', t, tech, liveany[tech][:4])

# 3. legacy
P('## legacy')
leg = TEXT['TXT_KEY_CONCEPT_HZ_PACK_LEGACY_PEDIA']
hl = {t: e for t, (b, e) in B.items() if b == 'HL'}
P('  HL count', len(hl))
allB = {}
for f in ['Assets/XML/Buildings/GreatWonders_CIV4BuildingInfos.xml']:
    for e in parse(os.path.join(MOD, f)).iter():
        if ln(e) == 'BuildingInfo':
            allB[kt(e, 'Type')] = e
for t, (b, e) in B.items():
    allB[t] = e
for t, e in sorted(hl.items()):
    mem = [kt(pb, 'BuildingType') for pb in kid(e, 'PrereqAmountBuildings')] if kid(e, 'PrereqAmountBuildings') is not None else []
    seg = re.search(r'\[LINK=%s\][^\[]*\[\\LINK\] \(([^)]*)\) - (.*?)Reward: ([^\[]*)' % t, leg)
    if not seg:
        P('  not on page', t); continue
    shownmem = re.findall(r'\[LINK=([A-Z0-9_]+)\]', seg.group(2))
    if sorted(shownmem) != sorted(mem):
        P('  MEMBERS', t, shownmem, mem)
    if seg.group(1) != techname(kt(e, 'PrereqTech')):
        P('  TECH', t, seg.group(1), techname(kt(e, 'PrereqTech')))
    obs = [(m, kt(allB[m], 'ObsoleteTech') if m in allB else '?') for m in mem]
    cc = [c.text for c in kid(e, 'CommerceChanges')] if kid(e, 'CommerceChanges') is not None else []
    P('  %s tech=%s x%d obsT=%s culture=%s gp=%s maxP=%s | reward: %s | members obs: %s' % (
        t[12:], kt(e, 'PrereqTech')[5:], TECH[kt(e, 'PrereqTech')][1], kt(e, 'ObsoleteTech') or '-', cc[2] if len(cc) > 2 else 0,
        kt(e, 'iGreatPeopleRateChange') or 0, kt(e, 'iMaxPlayerInstances'), seg.group(3).strip(),
        ', '.join('%s:%s(x%s)' % (m[9:], o[5:] if o else '-', TECH.get(o, ('', '-'))[1]) for m, o in obs)))
    # reward tags dump
    for tag in ('iGlobalHappiness', 'iGlobalHealth', 'iGlobalMaintenanceModifier', 'iWorkerSpeedModifier', 'iGlobalGreatPeopleRateModifier',
                'iGlobalTradeRoutes', 'iFreeTechs'):
        if kt(e, tag):
            P('      ', tag, kt(e, tag))
    for tag in ('GlobalCommerceModifiers', 'CommerceModifiers'):
        if kid(e, tag) is not None:
            P('      ', tag, [c.text for c in kid(e, tag)])
    for tag in ('GlobalBuildingExtraCommerces', 'GlobalBuildingProductionModifiers', 'FreeSpecialistCounts'):
        if kid(e, tag) is not None:
            P('      ', tag, etree.tostring(kid(e, tag)).decode().replace('\n', ' ').replace('\t', '')[:400])

# 4. ice giants
P('## ice giants')
ice = TEXT['TXT_KEY_CONCEPT_HZ_PACK_ICE_GIANTS_PEDIA']
ig = {t: e for t, (b, e) in B.items() if b == 'IG'}
P('  IG count', len(ig))
for t, e in sorted(ig.items()):
    m = re.search(r'\[LINK=%s\][^\[]*\[\\LINK\] \(([^)]*)\)( - ([A-Za-z ]+))?' % t, ice)
    terr = []
    pot = kid(e, 'PrereqOrTerrain')
    if pot is not None:
        terr = [kt(pt, 'TerrainType')[8:] for pt in kids(pot)]
    inc = [c.text for c in kid(e, 'PrereqInCityBuildings')] if kid(e, 'PrereqInCityBuildings') is not None else []
    orb = [c.text for c in kid(e, 'PrereqOrBuildings')] if kid(e, 'PrereqOrBuildings') is not None else []
    cls = 'World Wonder' if kt(e, 'iMaxGlobalInstances') == '1' else ('National Wonder' if kt(e, 'iMaxPlayerInstances') == '1' else '')
    pos = ice.index('[LINK=%s]' % t) if m else -1
    sec = re.findall(r'\[BOLD\]([^\[]+)\[\\BOLD\]', ice[:pos]) if m else ['?']
    flag = ''
    if not m:
        flag = 'NOT ON PAGE'
    else:
        if m.group(1) != techname(kt(e, 'PrereqTech')):
            flag += ' TECH(%s)' % techname(kt(e, 'PrereqTech'))
        if (m.group(3) or '') != cls:
            flag += ' CLASS(%s)' % cls
    P('  %-40s sec=%-22s terr=%s incity=%s or=%s %s' % (t[12:], sec[-1], terr, [x[9:] for x in inc], [x[9:] for x in orb], flag))

# 5. trade goods
P('## trade goods')
tr = TEXT['TXT_KEY_CONCEPT_HZ_PACK_TRADE_GOODS_PEDIA']
for bt, (b, e) in sorted(BON.items()):
    prod, req, imp = [], [], []
    for t, (bb, be) in B.items():
        efb = kid(be, 'ExtraFreeBonuses')
        gives = efb is not None and any(kt(x, 'FreeBonus') == bt for x in kids(efb))
        needs = kt(be, 'Bonus') == bt or (kid(be, 'PrereqBonuses') is not None and bt in [c.text for c in kid(be, 'PrereqBonuses')])
        uses = False
        for tag in ('BonusProductionModifiers', 'BonusYieldModifiers', 'BonusYieldChanges', 'BonusCommercePercentChanges', 'BonusHealthChanges', 'BonusHappinessChanges', 'BonusCommerceModifiers'):
            c = kid(be, tag)
            if c is not None and bt in etree.tostring(c).decode():
                uses = True
        pab = kid(be, 'PrereqAmountBuildings')
        if gives:
            cats = [c.text[12:] for c in kid(be, 'MapCategoryTypes')] if kid(be, 'MapCategoryTypes') is not None else []
            (imp if pab is not None else prod).append((t, cats, [kt(x, 'BuildingType')[9:] + 'x' + kt(x, 'iNumBuildingNeeded') for x in kids(pab)] if pab is not None else None, kt(be, 'bForceNoPrereqScaling')))
        if needs:
            req.append(t)
        elif uses:
            pass
    seg = re.search(r'\[LINK=%s\][^\[]*\[\\LINK\] \(([^)]*)\) - (.*?)(\[NEWLINE\]|\[PARAGRAPH)' % bt, tr)
    P('  %s reveal=%s(%s) trade=%s(%s) page_tech=%s' % (bt[9:], kt(e, 'TechReveal')[5:], techname(kt(e, 'TechReveal')), kt(e, 'TechCityTrade')[5:], techname(kt(e, 'TechCityTrade')), seg.group(1) if seg else 'NOT ON PAGE'))
    P('     producers', [(p[0][12:], p[1]) for p in prod])
    P('     importers', [(p[0][12:], p[1], p[2], p[3]) for p in imp])
    P('     required by', [x[12:] for x in req])
    if seg:
        s2 = seg.group(2)
        def grab(lbl):
            m = re.search(lbl + r' (.*?)(;|$)', s2)
            return sorted(re.findall(r'\[LINK=BUILDING_([A-Z0-9_]+)\]', m.group(1))) if m else []
        if grab('made by') != sorted(p[0][9:] for p in prod): P('     !! made-by mismatch', grab('made by'))
        if grab('brought in by') != sorted(p[0][9:] for p in imp): P('     !! brought-in mismatch', grab('brought in by'))
        if grab('required by') != sorted(x[9:] for x in req): P('     !! required-by mismatch', grab('required by'))
# terminals: in-city prereqs
P('  terminal gates:')
for t, (b, e) in sorted(B.items()):
    if b == 'RS' and kid(e, 'PrereqAmountBuildings') is not None and kid(e, 'ExtraFreeBonuses') is not None:
        inc = [c.text for c in kid(e, 'PrereqInCityBuildings')] if kid(e, 'PrereqInCityBuildings') is not None else []
        orb = [c.text for c in kid(e, 'PrereqOrBuildings')] if kid(e, 'PrereqOrBuildings') is not None else []
        P('    ', t[12:], [c.text for c in kid(e, 'MapCategoryTypes')], 'incity', inc, 'or', orb, 'power', kt(e, 'bPrereqPower'), 'hurry', kt(e, 'iHurryCostModifier'))
P('  RS hurry cost by category:', collections.Counter((('EARTH' if 'MAPCATEGORY_EARTH' in etree.tostring(e).decode() else 'SPACE'), kt(e, 'iHurryCostModifier')) for t, (b, e) in B.items() if b == 'RS'))

# 6. events
P('## events')
mil = [t for t, (b, e) in TRIG.items() if kt(e, 'iWeight') == '-1']
P('  triggers', len(TRIG), 'milestones', len(mil))
for t in sorted(mil):
    e = TRIG[t][1]
    bs = [c.text for c in kid(e, 'BuildingsRequired')] if kid(e, 'BuildingsRequired') is not None else []
    P('    M', t, bs)
others = sorted(set(TRIG) - set(mil))
for t in others:
    e = TRIG[t][1]
    bs = [c.text for c in kid(e, 'BuildingsRequired')] if kid(e, 'BuildingsRequired') is not None else []
    evs = [c.text for c in kid(e, 'Events')] if kid(e, 'Events') is not None else []
    P('    O', t, bs[:6], 'events', len(evs))
    for ev in evs:
        ee = EVT.get(ev, (None, None))[1]
        if ee is None:
            continue
        costs = []
        for tag in ('iGold', 'iRandomGold', 'iHappy', 'iHealth', 'iFood', 'iFoodPercent', 'iCulture', 'iTechPercent', 'iHurryAnger', 'iRevoltTurns', 'iMinPillage', 'iMaxPillage', 'iPopulationChange', 'iUnitPromotion', 'iMaxNumReligions', 'iOurAttitudeModifier', 'iConvertOwnCities', 'iHappyTurns', 'iTechCostPercent', 'iBuildingChange'):
            v = kt(ee, tag)
            if v and v != '0':
                costs.append('%s=%s' % (tag, v))
        for tag in ('BuildingExtraYields', 'BuildingExtraCommerces', 'BuildingExtraHappies', 'BuildingExtraHealths', 'PrereqTech', 'BonusType', 'BuildingType', 'iBuildingChange', 'Properties', 'PropertiesAllCities', 'UnitClass', 'iNumFreeUnits', 'ObsoleteTech'):
            c = kid(ee, tag)
            if c is not None:
                costs.append(tag + ':' + re.sub(r'\s+', '', etree.tostring(c).decode())[:140])
        P('       ', ev[9:], ' '.join(costs))
open(os.path.join(S, 'review', 'f10_out.txt'), 'w').write('\n'.join(out))
print(len(out))
