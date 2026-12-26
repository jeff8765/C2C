# -*- coding: utf-8 -*-
"""Checker for batch NB (round 11 role lines).  python verify_nb.py [-v]

Rules:
 1. 6-8 lines, 24-30 promotions; each line 3-5 ranks, iLinePriority 1..n contiguous, rank n>1 PromotionPrereq rank n-1
 2. technologies: every rank's tech exists (live, enabled, not TECH_DUMMY) or is a round-11 plan tech; rank I at
    live column >= 25 (grid_after x_old; a round-11 tech counts as new, after the cut-off); ranks strictly climb the
    post-weave grid (grid_after x_new)
 3. qualification: the line's combats are live UNITCOMBAT Types; at least 5 live units qualify
 4. every rank has an effect CvPlayerAI::AI_promotionValue scores; numbers inside the live ranges quoted in notes
    (caps below)
 5. texts (rank name, _PEDIA, line name) present, ASCII, no percent sign; art row per rank; a "* <LINE> <n>:" source
    line per rank in notes_NB.md
"""
import os, re, io, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
import gen_nb  # noqa

AI_KNOWN = {'iCombatPercent', 'iWithdrawalChange', 'iChanceFirstStrikesChange', 'iCityAttack', 'iVisibilityChange',
            'iMovesChange', 'iFriendlyHealChange', 'iNeutralHealChange', 'iEnemyHealChange', 'iUpkeepModifier',
            'iEvasionChange', 'iCaptureResistanceModifierChange', 'UnitCombatMods', 'iAttackCombatModifierChange'}
# per-rank caps = the live range of single earned promotions (pvals in notes_NB.md "Numbers")
CAP = {'iCombatPercent': 10, 'iWithdrawalChange': 15, 'iChanceFirstStrikesChange': 1, 'iCityAttack': 15,
       'iVisibilityChange': 1, 'iMovesChange': 1, 'iFriendlyHealChange': 10, 'iNeutralHealChange': 10,
       'iEnemyHealChange': 10, 'iUpkeepModifier': 20, 'iEvasionChange': 10, 'iCaptureResistanceModifierChange': 25,
       'UnitCombatMods': 20, 'iAttackCombatModifierChange': 15}


def blank(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def rd(p):
    return blank(io.open(p, encoding='utf-8', errors='replace').read())


def mod_files(suffix):
    return [os.path.join(r, f) for r, d, fs in os.walk(os.path.join(MOD, 'Assets', 'Modules')) for f in fs
            if f.lower().endswith(suffix)]


def live_techs():
    out = {}
    for f in [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')] + mod_files('_civ4techinfos.xml'):
        for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', rd(f), re.S):
            e = m.group(1)
            ty = re.search(r'<Type>(\w+)</Type>', e).group(1)
            out[ty] = out.get(ty, False) or ('<bDisable>1</bDisable>' in e)
    return out


def grid():
    g = {}
    p = os.path.join(HZ, 'content', 'r11', 'weave', 'grid_after.tsv')
    for l in io.open(p, encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        g[c[0]] = (int(c[1]) if c[1] else None, int(c[2]))
    return g


def live_combats():
    s = set()
    for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitCombatInfos.xml')) + mod_files('_civ4unitcombatinfos.xml'):
        s |= set(re.findall(r'<Type>(UNITCOMBAT_\w+)</Type>', rd(f)))
    return s


def live_units():
    units = {}
    for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitInfos.xml')) + mod_files('_civ4unitinfos.xml'):
        for m in re.finditer(r'<UnitInfo>(.*?)</UnitInfo>', rd(f), re.S):
            e = m.group(1)
            ty = re.search(r'<Type>(\w+)</Type>', e)
            tech = re.search(r'<PrereqTech>(\w+)</PrereqTech>', e)
            if not ty or (tech and tech.group(1) == 'TECH_DUMMY'):
                continue
            c = set(re.findall(r'<Combat>(\w+)</Combat>', e))
            sc = re.search(r'<SubCombatTypes>(.*?)</SubCombatTypes>', e, re.S)
            if sc:
                c |= set(re.findall(r'UNITCOMBAT_\w+', sc.group(1)))
            units.setdefault(ty.group(1), set()).update(c)
    return units


def main():
    errs, info = [], []
    xml = io.open(os.path.join(B, 'Modules', 'Horizons', 'Horizons_NB_CIV4PromotionInfos.xml'), encoding='utf-8').read()
    txt = io.open(os.path.join(B, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_NB_CIV4GameText.xml'), encoding='utf-8').read()
    texts = dict(re.findall(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', txt, re.S))
    notes = io.open(os.path.join(B, 'notes_NB.md'), encoding='utf-8').read()
    art = io.open(os.path.join(B, 'art_NB.tsv'), encoding='utf-8').read()
    entries = {re.search(r'<Type>(\w+)</Type>', e).group(1): e for e in re.findall(r'<PromotionInfo>(.*?)</PromotionInfo>', xml, re.S)}
    techs, g, combats, units = live_techs(), grid(), live_combats(), live_units()
    n_lines, n_promos = len(gen_nb.LINES), sum(len(L['ranks']) for L in gen_nb.LINES)
    if not 6 <= n_lines <= 8 or not 24 <= n_promos <= 30:
        errs.append('rule 1: %d lines / %d promotions (want 6-8 / 24-30)' % (n_lines, n_promos))
    for L in gen_nb.LINES:
        lt = 'PROMOTIONLINE_HZ_' + L['key']
        if not 3 <= len(L['ranks']) <= 5:
            errs.append('rule 1: %s has %d ranks' % (lt, len(L['ranks'])))
        if 'TXT_KEY_' + lt not in texts:
            errs.append('rule 5: line name text missing for %s' % lt)
        for c in L['combats']:
            if 'UNITCOMBAT_' + c not in combats:
                errs.append('rule 3: %s: UNITCOMBAT_%s not live' % (lt, c))
        q = set('UNITCOMBAT_' + c for c in L['combats'])
        reach = sorted(u for u, cs in units.items() if cs & q)
        if len(reach) < 5:
            errs.append('rule 3: %s reaches %d live units' % (lt, len(reach)))
        last_x, cols = -1, []
        for i, R in enumerate(L['ranks']):
            n = i + 1
            t = gen_nb.ptype(L, n)
            e = entries.get(t, '')
            if not e:
                errs.append('rule 1: %s not written' % t)
                continue
            if '<iLinePriority>%d</iLinePriority>' % n not in e or '<PromotionLine>%s</PromotionLine>' % lt not in e:
                errs.append('rule 1: %s line / priority wrong' % t)
            if n > 1 and '<PromotionPrereq>%s</PromotionPrereq>' % gen_nb.ptype(L, n - 1) not in e:
                errs.append('rule 1: %s lacks PromotionPrereq rank %d' % (t, n - 1))
            tech = re.search(r'<TechPrereq>(\w+)</TechPrereq>', e).group(1)
            if tech == 'TECH_DUMMY' or techs.get(tech) is True:
                errs.append('rule 2: %s on dead tech %s' % (t, tech))
            if tech not in techs and tech not in gen_nb.PLAN_TYPES:
                errs.append('rule 2: %s: unknown tech %s' % (t, tech))
            if tech not in g:
                errs.append('rule 2: %s: %s not in grid_after.tsv' % (t, tech))
                continue
            x_old, x_new = g[tech]
            if n == 1 and x_old is not None and x_old < 25:
                errs.append('rule 2: %s rank I on %s at live column %d (cut-off 24)' % (t, tech, x_old))
            if x_new <= last_x:
                errs.append('rule 2: %s: %s (column %d) does not climb past rank %d (column %d)' % (t, tech, x_new, n - 1, last_x))
            last_x = x_new
            cols.append('%s@%d' % (tech.replace('TECH_', ''), x_new))
            fx = R['fx']
            if not any(k in AI_KNOWN for k in fx):
                errs.append('rule 4: %s has no AI-valued effect' % t)
            for k, v in fx.items():
                if k not in AI_KNOWN:
                    errs.append('rule 4: %s: %s not AI-valued' % (t, k))
                vv = max(b for a, b in v) if k == 'UnitCombatMods' else abs(v)
                if vv > CAP.get(k, 10):
                    errs.append('rule 4: %s: %s=%s above the live range %d' % (t, k, vv, CAP.get(k, 10)))
            for key in ('TXT_KEY_' + t, 'TXT_KEY_%s_PEDIA' % t):
                s = texts.get(key)
                if s is None:
                    errs.append('rule 5: %s missing' % key)
                elif any(ord(ch) > 127 for ch in s) or '%' in s:
                    errs.append('rule 5: %s non-ASCII or percent' % key)
            if gen_nb.artid(L, n) not in art:
                errs.append('rule 5: no art row %s' % gen_nb.artid(L, n))
            if not re.search(r'^\* %s %d:' % (L['key'], n), notes, re.M):
                errs.append('rule 5: no source line "* %s %d:" in notes_NB.md' % (L['key'], n))
        info.append('%-36s %4d units  %s' % (lt, len(reach), ' > '.join(cols)))
    if '-v' in sys.argv:
        print('\n'.join(info))
    for e in errs:
        print('ERROR', e)
    print('verify_nb: %d lines, %d promotions, %d texts; %d errors' % (n_lines, len(entries), len(texts), len(errs)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
