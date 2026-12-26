# -*- coding: utf-8 -*-
"""Checker for batch NA (round 11 traditions).  python verify_na.py

Rules:
 1. exactly the 30 fixed Types PROMOTION_HZ_TRADITION_<THREAD> (guide 2), each once
 2. granted-only shape: TechPrereq TECH_DUMMY, no PromotionLine / MinEraType / OnGameOptions / iLevelPrereq / bStatus
 3. a non-empty UnitCombats list; every combat a live UNITCOMBAT Type; at least 5 live units qualify
    (primary combat or sub-combat; units on TECH_DUMMY skipped)
 4. every effect tag is one CvPlayerAI::AI_promotionValue scores (list below, read from CvPlayerAI.cpp 27146-31724)
 5. caps (none stronger than round 8's strongest tradition, notes_NA.md "Strength"): at most two effect tags;
    iCombatPercent <= 5; percent modifiers <= 10 (withdrawal, city, terrain, defence, experience, heal) except
    upgrade discount 20 / capture resistance 20 / revolt protection 10; iMovesChange only on non-combat units
 6. texts: name + _PEDIA present, ASCII, no percent sign, 300-650 characters
 7. every thread has a "Sources" line in notes_NA.md; art row per promotion
"""
import os, re, io, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
import gen_na  # noqa

THREADS = ('SWORD POWDER SADDLE CROWN FORUM TREK GUILD BAZAAR COURIER JEWEL KILN HARBOR CRADLE ALMS TOMB FEAST '
           'TONGUE STREET NET DOME HELIX GEAR SCREEN QUEST BEACON FROST QUANTUM LEDGER MIRROR FATHOM').split()
AI_KNOWN = {'iCombatPercent', 'iWithdrawalChange', 'iChanceFirstStrikesChange', 'iFirstStrikesChange', 'iCityAttack',
            'iCityDefense', 'iVisibilityChange', 'iMovesChange', 'iFriendlyHealChange', 'iNeutralHealChange',
            'iEnemyHealChange', 'iSameTileHealChange', 'iAdjacentTileHealChange', 'iNumHealSupport', 'iVictoryHeal',
            'iVictoryStackHeal', 'iExperiencePercent', 'iUpkeepModifier', 'iCollateralDamageChange',
            'iCollateralDamageProtection', 'iEvasionChange', 'iInterceptChange', 'iCaptureResistanceModifierChange',
            'iRevoltProtection', 'iInvestigationChange', 'iCelebrityHappy', 'UnitCombatMods', 'iUpgradeDiscount',
            'iBombardRateChange', 'iAirRangeChange', 'iDefenseCombatModifierChange', 'TerrainDefenses',
            'TerrainAttacks', 'TerrainDoubleMoves', 'FeatureDefenses', 'bAmphib', 'iWorkRateModifier'}
NOT_AI = {'iWorkRateModifier'}          # not valued by the AI: allowed only beside a valued tag
CAP = {'iCombatPercent': 5, 'iUpgradeDiscount': 20, 'iCaptureResistanceModifierChange': 20, 'iRevoltProtection': 10,
       'iBombardRateChange': 5, 'iChanceFirstStrikesChange': 1, 'iMovesChange': 1, 'iAirRangeChange': 1,
       'iVisibilityChange': 1, 'iNumHealSupport': 1, 'bAmphib': 1}
NONCOMBAT = {'SETTLER', 'DIPLOMAT', 'TRADE', 'EXECUTIVE', 'ENTERTAINER', 'HEALTH_CARE', 'WORKER', 'SEA_WORKER'}


def blank(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def live_combats():
    s = set()
    for f in [os.path.join(MOD, 'Assets', 'XML', 'Units', 'CIV4UnitCombatInfos.xml')] + \
            glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*_CIV4UnitCombatInfos.xml')) + \
            [os.path.join(r, f) for r, d, fs in os.walk(os.path.join(MOD, 'Assets', 'Modules')) for f in fs
             if f.lower().endswith('_civ4unitcombatinfos.xml')]:
        s |= set(re.findall(r'<Type>(UNITCOMBAT_\w+)</Type>', blank(io.open(f, encoding='utf-8', errors='replace').read())))
    return s


def live_units():
    files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitInfos.xml'))
    files += [os.path.join(r, f) for r, d, fs in os.walk(os.path.join(MOD, 'Assets', 'Modules')) for f in fs
              if f.lower().endswith('_civ4unitinfos.xml')]
    units = {}
    for f in files:
        t = blank(io.open(f, encoding='utf-8', errors='replace').read())
        for m in re.finditer(r'<UnitInfo>(.*?)</UnitInfo>', t, re.S):
            e = m.group(1)
            ty = re.search(r'<Type>(\w+)</Type>', e)
            if not ty:
                continue
            tech = re.search(r'<PrereqTech>(\w+)</PrereqTech>', e)
            if tech and tech.group(1) == 'TECH_DUMMY':
                continue
            c = set()
            pc = re.search(r'<Combat>(\w+)</Combat>', e)
            if pc:
                c.add(pc.group(1))
            sc = re.search(r'<SubCombatTypes>(.*?)</SubCombatTypes>', e, re.S)
            if sc:
                c |= set(re.findall(r'UNITCOMBAT_\w+', sc.group(1)))
            units.setdefault(ty.group(1), set()).update(c)
    return units


def main():
    errs, warns = [], []
    xml = io.open(os.path.join(B, 'Modules', 'Horizons', 'Horizons_NA_CIV4PromotionInfos.xml'), encoding='utf-8').read()
    txt = io.open(os.path.join(B, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_NA_CIV4GameText.xml'), encoding='utf-8').read()
    texts = dict(re.findall(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', txt, re.S))
    notes = io.open(os.path.join(B, 'notes_NA.md'), encoding='utf-8').read()
    art = io.open(os.path.join(B, 'art_NA.tsv'), encoding='utf-8').read()
    entries = re.findall(r'<PromotionInfo>(.*?)</PromotionInfo>', xml, re.S)
    types = [re.search(r'<Type>(\w+)</Type>', e).group(1) for e in entries]
    want = ['PROMOTION_HZ_TRADITION_' + t for t in THREADS]
    if sorted(types) != sorted(want):
        errs.append('rule 1: Types differ from the fixed list: missing %s extra %s' %
                    (sorted(set(want) - set(types)), sorted(set(types) - set(want))))
    combats_live = live_combats()
    units = live_units()
    reach = {}
    for T in gen_na.TRADITIONS:
        t = 'PROMOTION_HZ_TRADITION_' + T['thread']
        e = entries[types.index(t)] if t in types else ''
        if '<TechPrereq>TECH_DUMMY</TechPrereq>' not in e:
            errs.append('rule 2: %s not on TECH_DUMMY' % t)
        for bad in ('PromotionLine', 'MinEraType', 'OnGameOptions', 'iLevelPrereq', 'bStatus'):
            if '<%s>' % bad in e:
                errs.append('rule 2: %s has %s (blocks or breaks the free grant)' % (t, bad))
        if not T['combats']:
            errs.append('rule 3: %s has no UnitCombats (would reach every unit)' % t)
        for c in T['combats']:
            if 'UNITCOMBAT_' + c not in combats_live:
                errs.append('rule 3: %s: UNITCOMBAT_%s not a live unit combat' % (t, c))
        q = set('UNITCOMBAT_' + c for c in T['combats'])
        n = sorted(u for u, cs in units.items() if cs & q)
        reach[t] = n
        if len(n) < 5:
            errs.append('rule 3: %s reaches only %d live units' % (t, len(n)))
        fx = T['fx']
        if len(fx) > 2:
            errs.append('rule 5: %s has %d effect tags (max 2)' % (t, len(fx)))
        if not any(k in AI_KNOWN and k not in NOT_AI for k in fx):
            errs.append('rule 4: %s has no effect the AI values' % t)
        for k, v in fx.items():
            if k not in AI_KNOWN:
                errs.append('rule 4: %s: %s not in the AI-valued list' % (t, k))
            vals = [b for a, b in v] if (isinstance(v, list) and v and isinstance(v[0], tuple)) else \
                   ([1] * len(v) if isinstance(v, list) else [abs(v)])
            cap = CAP.get(k, 10)
            if max(vals) > cap:
                errs.append('rule 5: %s: %s = %s above the cap %d' % (t, k, max(vals), cap))
            if k == 'iMovesChange' and not set(T['combats']) <= NONCOMBAT:
                errs.append('rule 5: %s: +1 move on combat units' % t)
        for key in ('TXT_KEY_' + t, 'TXT_KEY_%s_PEDIA' % t):
            s = texts.get(key)
            if s is None:
                errs.append('rule 6: %s missing' % key)
                continue
            if any(ord(ch) > 127 for ch in s) or '%' in s:
                errs.append('rule 6: %s has non-ASCII or a percent sign' % key)
        p = texts.get('TXT_KEY_%s_PEDIA' % t, '')
        if not 300 <= len(p) <= 650:
            warns.append('rule 6: %s pedia %d characters (window 300-650)' % (t, len(p)))
        if not re.search(r'^\* %s:' % T['thread'], notes, re.M):
            errs.append('rule 7: no Sources line "* %s:" in notes_NA.md' % T['thread'])
        if 'hz_promo_tradition_' + T['thread'].lower() not in art:
            errs.append('rule 7: no art row for %s' % t)
    if '-v' in sys.argv:
        for t, n in reach.items():
            print('%-34s %4d units  e.g. %s' % (t, len(n), ' '.join(n[:4])))
    for w in warns:
        print('WARN ', w)
    for e in errs:
        print('ERROR', e)
    print('verify_na: %d traditions, %d texts; %d errors, %d warnings' % (len(entries), len(texts), len(errs), len(warns)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
