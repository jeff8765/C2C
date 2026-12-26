# -*- coding: ascii -*-
"""Checker for Horizons batch IB (round 11): the civic category Urbanism (CIVICOPTION_HZ_CITIES). Read-only.

    python verify_ib.py          (first run ~15 s: reads the live XML through live_types.py, cached in _live_civics_cache.pkl)

Checks the GENERATED files (not the generator's table) against:
  * the plan (content\\r11\\civics\\CIVICS_PLAN_R11.tsv, batch IB): the same Types and display names; each civic's
    technology = the planned one if it is live or placed in TECH_PLAN_R11.tsv, else the plan's fallback;
  * the new-category rules (ENGINE_FACTS_R7_CIVIC 6, PRIMER 4.6): one option file with exactly CIVICOPTION_HZ_CITIES,
    option name + TXT_KEY_CIVICOPTION_ABBR_HZ_CITIES; the FIRST civic is the only tech-less one and carries no effect
    tag, no Upkeep, no anarchy; all others: a technology at new-grid column >= 25, an Upkeep, iAnarchyLength 1
    (DECISIONS_R11 6); file order = default, then technology column (the ladder is by column);
  * tags: whitelist of ENGINE_FACTS_R7_CIVIC (a), nothing from its "Do NOT use" list, values in the sane ranges,
    iAIWeight 0..10, flavours live;
  * every building named: LIVE, its technology at or before the civic's column, not obsolete at the civic's column;
  * THE LADDER: every civic is at least as good in every effect line as every civic of an earlier column, except its
    sidegrade partner (branches 'earth' / 'space' of the Nanotech pair, read from table_IB.txt), and strictly better in
    at least two lines; upkeep and flavours are not effect lines;
  * the megacity table (340 citizens, 300 specialists, 160 cities) and each tag against the LIVE maximum of all civics;
  * the AI estimate (civ_ib.ai_estimate, my arithmetic): each rung beside the rungs below it on its era's model empire;
  * texts: keys, ASCII, no % < > & raw, pedia 90-150 words, strategy 1-2 sentences without digits; display names not
    in names_existing_r11.tsv; one icon row per civic in art_IB.tsv.
Last line: "IB verify: OK" or "IB verify: N problems".
"""
import os, sys, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import civ_ib as X
import grid_ib as G
import xml.etree.ElementTree as ET

problems, notes = [], []


def bad(m):
    problems.append(m)


IDENTITY = {'CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq'}
RANGES = {  # ENGINE_FACTS_R7_CIVIC (a), widest column; maintenance to -20 (live Polystate -50, see notes)
    'iAnarchyLength': (1, 1), 'iAIWeight': (0, 10),
    'YieldModifiers': (-5, 20), 'CapitalYieldModifiers': (-5, 15), 'TradeYieldModifiers': (-5, 10),
    'CommerceModifiers': (-20, 25), 'CapitalCommerceModifiers': (-5, 10),
    'iDistanceMaintenanceModifier': (-20, 20), 'iNumCitiesMaintenanceModifier': (-20, 20),
    'iHomeAreaMaintenanceModifier': (-20, 20), 'iOtherAreaMaintenanceModifier': (-20, 20),
    'iCivicHappiness': (-2, 8), 'iExtraHealth': (-2, 3), 'iLargestCityHappiness': (-2, 2),
    'iCivicPercentAnger': (-25, 20), 'SpecialistExtraCommerces': (0, 5),
    'BuildingHappinessChanges': (-3, 5), 'BuildingHealthChanges': (-3, 10), 'BuildingProductionModifiers': (5, 20),
    'Flavors': (0, 10),
}
DO_NOT_USE = {'iLandmarkHappiness', 'iCorporationSpreadRate', 'iEnslavementChance', 'iFreedomFighterChange', 'bFreedomFighter',
              'Categories', 'fRevIdxDistanceMod', 'iCityLimit', 'iCityOverLimitUnhappy', 'bMilitaryFoodProduction', 'bPolicy',
              'BonusMintedPercents', 'BonusCommerceModifiers', 'BuildingCommerceChanges', 'TerrainYieldChanges',
              'ImprovementHappinessChanges', 'ImprovementHealthPercentChanges', 'SpecialistYieldPercentChanges',
              'iReligionSpreadRate', 'iDistantUnitSupportCostModifier', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy',
              'bAllReligionsActive', 'bBansNonStateReligions', 'iInflation'}
WHITELIST = set(RANGES) | {'Upkeep'}
# ladder: tag -> +1 (more is better) / -1 (less is better)
LADDER = {'YieldModifiers': 1, 'CommerceModifiers': 1, 'CapitalCommerceModifiers': 1, 'SpecialistExtraCommerces': 1,
          'iExtraHealth': 1, 'iCivicHappiness': 1, 'iLargestCityHappiness': 1,
          'iNumCitiesMaintenanceModifier': -1, 'iDistanceMaintenanceModifier': -1, 'iOtherAreaMaintenanceModifier': -1,
          'iCivicPercentAnger': -1, 'BuildingHappinessChanges': 1}
UPKEEPS = ('UPKEEP_LOW', 'UPKEEP_MEDIUM', 'UPKEEP_HIGH', 'UPKEEP_EXTREME')


def lines(c):
    """effect lines of a civic as {line: value} (tuples split into components; building lists by building)"""
    out = {}
    for k, sgn in LADDER.items():
        v = c.get(k)
        if v is None:
            continue
        if k in X.TUPLES:
            for i, x in enumerate(v):
                out['%s[%d]' % (k, i)] = sgn * x
        elif isinstance(v, list):
            for t, n in v:
                out['%s:%s' % (k, t)] = sgn * n
        else:
            out[k] = sgn * X.num(c, k)
    return out


def main():
    lv = X.live()
    techs = lv['techs']
    civics = X.read_civics()
    text, dups = X.read_text()
    for d in dups:
        bad('text key twice: ' + d)

    # raw text rules
    for p in (X.CIV_FILE, X.OPT_FILE, X.TXT_FILE):
        s = open(p, 'rb').read()
        try:
            s = s.decode('ascii')
        except UnicodeDecodeError:
            bad('%s: not ASCII' % os.path.basename(p))
            continue
        if '%' in s:
            bad('%s: a percent sign' % os.path.basename(p))
        if re.search(r'&(?!(amp|lt|gt|quot|apos|#\d+);)', s):
            bad('%s: a raw &' % os.path.basename(p))

    # option file
    oroot = ET.parse(X.OPT_FILE).getroot()
    opts = [o for o in oroot.iter() if X.ns(o.tag) == 'CivicOptionInfo']
    if X.ns(oroot.tag) != 'Civ4CivicOptionInfos' or len(opts) != 1:
        bad('option file: root %s, %d options (expected Civ4CivicOptionInfos, 1)' % (X.ns(oroot.tag), len(opts)))
    else:
        d = dict((X.ns(x.tag), (x.text or '').strip()) for x in opts[0])
        if d != {'Type': X.OPTION, 'Description': 'TXT_KEY_' + X.OPTION}:
            bad('option entry: %r' % d)
    if X.OPTION in lv['types']['civicoption']:
        bad('%s is already a live option' % X.OPTION)
    if text.get('TXT_KEY_' + X.OPTION) != 'Urbanism':
        bad('option display name is %r, decision 6 says "Urbanism"' % text.get('TXT_KEY_' + X.OPTION))
    if not text.get('TXT_KEY_CIVICOPTION_ABBR_HZ_CITIES'):
        bad('missing TXT_KEY_CIVICOPTION_ABBR_HZ_CITIES')

    # plan rows + branches (table_IB.txt)
    plan = [r for r in G.tsv(os.path.join(G.R11, 'civics', 'CIVICS_PLAN_R11.tsv')) if r['batch'] == 'IB']
    pl = dict((r['type'], r) for r in plan)
    if set(pl) != set(c.get('Type') for c in civics):
        bad('Types differ from the plan: only plan %s, only file %s' % (
            sorted(set(pl) - set(c.get('Type') for c in civics)), sorted(set(c.get('Type') for c in civics) - set(pl))))
    branch = dict((r['type'], r['branch']) for r in G.tsv(os.path.join(HERE, 'table_IB.txt')))
    cols = G.columns()

    # names registry (exact, case-insensitive, a leading "The" and punctuation ignored)
    def norm(s):
        s = re.sub(r'[^a-z0-9 ]', '', s.lower()).strip()
        return s[4:] if s.startswith('the ') else s
    names = collections.defaultdict(list)
    for r in G.tsv(os.path.join(G.R11, 'names_existing_r11.tsv')):
        if r.get('name') and r.get('dead', '') != 'not-loaded':
            names[norm(r['name'])].append('%s %s' % (r.get('kind'), r.get('type')))
    art = dict((r['id'], r) for r in G.tsv(X.ART_FILE))
    flavors = lv['types']['flavor']

    techless = [c['Type'] for c in civics if c.get('TechPrereq', 'NONE') in ('', 'NONE')]
    if techless != [civics[0].get('Type')]:
        bad('tech-less civics %s: exactly one, and it must be the first' % techless)

    info = []      # (civic dict, col, era)
    last_col = -1
    for i, c in enumerate(civics):
        T = c.get('Type', '?')
        if c.get('CivicOptionType') != X.OPTION:
            bad('%s: CivicOptionType %s' % (T, c.get('CivicOptionType')))
        if T in lv['types']['civic']:
            bad('%s: a live civic Type' % T)
        key = T[len('CIVIC_HZ_'):].lower()
        for k, want in (('Description', 'TXT_KEY_' + T), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % T),
                        ('Strategy', 'TXT_KEY_%s_STRATEGY' % T),
                        ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % key)):
            if c.get(k) != want:
                bad('%s: %s is %r, expected %r' % (T, k, c.get(k), want))
        if art.get('hz_civic_' + key, {}).get('kind') != 'icon':
            bad('%s: no icon row hz_civic_%s in art_IB.tsv' % (T, key))
        name = text.get('TXT_KEY_' + T, '')
        pedia = text.get('TXT_KEY_%s_PEDIA' % T, '')
        strat = text.get('TXT_KEY_%s_STRATEGY' % T, '')
        # review r11-rev-c, decision 14: two display names renamed (Types stay)
        RENAMED = {'CIVIC_HZ_GRAND_BOULEVARDS': 'Great Renovation', 'CIVIC_HZ_HABITAT_CLUSTERS': 'Orbital Megalopolis'}
        if T in pl and name != pl[T]['name'] and RENAMED.get(T) != name:
            bad('%s: name %r, plan %r' % (T, name, pl[T]['name']))
        if norm(name) in names:
            bad('%s: display name %r exists: %s' % (T, name, names[norm(name)][:3]))
        nw = len(pedia.split())
        if not 90 <= nw <= 150:
            bad('%s: pedia %d words (90-150)' % (T, nw))
        ns_ = len(re.findall(r'[.!?](\s|$)', strat))
        if not 1 <= ns_ <= 2 or re.search(r'\d', strat):
            bad('%s: strategy needs 1-2 sentences and no digit' % T)
        tags = [k for k in c if k not in IDENTITY]
        tech = c.get('TechPrereq', 'NONE')
        if i == 0:
            if tags:
                bad('%s (default): tags %s - the default carries none' % (T, tags))
            info.append((c, 0, 'Prehistoric'))
            continue
        # technology: planned if placed / live, else the fallback
        if T in pl:
            planned = pl[T]['tech']
            fb = (pl[T]['fallback'] or '-').split()[0]
            want = planned if planned in cols else fb
            if T == 'CIVIC_HZ_HABITAT_ZONING':   # review r11-rev-c: kept on its fallback (gen_ib use_fallback)
                want = fb
            if tech != want:
                bad('%s: technology %s, expected %s (planned %s %s)' % (T, tech, want, planned,
                                                                       'placed' if planned in cols else 'not placed'))
            if tech != planned:
                notes.append('%s: FALLBACK %s (planned %s not placed yet)' % (T, tech, planned))
        x = cols.get(tech)
        if x is None:
            bad('%s: technology %s has no new-grid column' % (T, tech))
            x = 999
        if tech in techs and not techs[tech]['enabled']:
            bad('%s: technology %s is disabled' % (T, tech))
        if x < 25:
            bad('%s: technology %s at column %d (cut-off: 25 or later)' % (T, tech, x))
        if x < last_col:
            bad('%s: file order is not by column (%d after %d)' % (T, x, last_col))
        last_col = x
        era = X.era_of(tech, techs)
        if T in pl and era != pl[T]['era']:
            notes.append('%s: era of %s is %s, plan %s' % (T, tech, era, pl[T]['era']))
        info.append((c, x, era))
        # upkeep, anarchy
        if c.get('Upkeep') not in UPKEEPS:
            bad('%s: Upkeep %r' % (T, c.get('Upkeep')))
        if T in pl and c.get('Upkeep') != 'UPKEEP_' + pl[T]['upkeep']:
            notes.append('%s: upkeep %s, plan %s' % (T, c.get('Upkeep'), pl[T]['upkeep']))
        # tags
        for k in tags:
            if k in DO_NOT_USE:
                bad('%s: tag %s is on the do-not-use list' % (T, k))
            elif k not in WHITELIST and k != 'Flavors':
                bad('%s: tag %s is not on this batch\'s whitelist' % (T, k))
            v = c[k]
            lo, hi = RANGES.get(k, (None, None))
            vals = [x_ for x_ in v if x_] if isinstance(v, tuple) else [n for t, n in v] if isinstance(v, list) else \
                [X.num(c, k)] if k != 'Upkeep' else []
            if lo is not None:
                for x_ in vals:
                    if not lo <= x_ <= hi:
                        bad('%s: %s value %d outside %d..%d' % (T, k, x_, lo, hi))
        for f, n in c.get('Flavors', []):
            if f not in flavors:
                bad('%s: flavour %s is not live' % (T, f))
        # buildings named
        for k in ('BuildingHappinessChanges', 'BuildingHealthChanges', 'BuildingProductionModifiers'):
            for b, n in c.get(k, []):
                if b not in lv['buildings']:
                    bad('%s: %s names %s, not a LIVE building' % (T, k, b))
                    continue
                bd = lv['buildings'][b]
                bc = cols.get(bd['tech'])
                if bd['tech'] and (bc is None or bc > x):
                    bad('%s: %s is on %s (column %s), after the civic\'s column %d - not alive in its era' % (T, b, bd['tech'], bc, x))
                if bd['tech'] in techs and not techs[bd['tech']]['enabled']:
                    bad('%s: %s is on a disabled technology' % (T, b))
                ob = bd['obs']
                if ob and ob in techs and techs[ob]['enabled']:
                    oc = cols.get(ob)
                    if oc is not None and oc <= x:
                        bad('%s: %s is obsolete at %s (column %d) before the civic' % (T, b, ob, oc))
                    else:
                        notes.append('%s: %s obsoletes later, at %s (column %s)' % (T, b, ob, oc))
                notes.append('%s: %s %+d on %s (%s, column %s, maps %s)' % (T, k, n, b, bd['name'], bc, ','.join(
                    m.replace('MAPCATEGORY_', '') for m in bd['maps'])))

    # ---------------------------------------------------------------------------------------------- the ladder
    print('LADDER (by column; "=" a sidegrade pair, skipped):')
    for j, (cj, xj, ej) in enumerate(info):
        if j == 0:
            continue
        Lj = lines(cj)
        for i_, (ci, xi, ei) in enumerate(info[:j]):
            if xi > xj:
                continue
            if branch.get(ci['Type']) in ('earth', 'space') and branch.get(cj['Type']) in ('earth', 'space'):
                print('  %-34s = %s' % (cj['Type'], ci['Type']))
                continue
            Li = lines(ci)
            worse = [k for k in Li if Lj.get(k, 0) < Li[k]]
            better = [k for k in set(Li) | set(Lj) if Lj.get(k, 0) > Li.get(k, 0)]
            if worse:
                bad('LADDER %s (column %d) is worse than %s (column %d) in %s' % (cj['Type'], xj, ci['Type'], xi, worse))
            if len(better) < 2:
                bad('LADDER %s is not clearly better than %s (better only in %s)' % (cj['Type'], ci['Type'], better))
        print('  %-34s c%-4d beats every earlier rung line by line' % (cj['Type'], xj) if not [
            p for p in problems if p.startswith('LADDER ' + cj['Type'] + ' ')] else '  %-34s FAILS' % cj['Type'])

    # ---------------------------------------------------------------------------------------------- live maxima
    live_c = lv['civics']
    best = {}
    for lc in live_c:
        for k, sgn in LADDER.items():
            if k == 'BuildingHappinessChanges':
                continue
            v = lc.get(k)
            if v is None:
                continue
            vals = list(v) if k in X.TUPLES else [X.num(lc, k)]
            for idx, x_ in enumerate(vals):
                kk = '%s[%d]' % (k, idx) if k in X.TUPLES else k
                if sgn * x_ > best.get(kk, (-10 ** 9, ''))[0]:
                    best[kk] = (sgn * x_, lc['_name'])
    print('\nEACH LINE AGAINST THE LIVE MAXIMUM of all %d live civics (our best rung / live best and who):' % len(live_c))
    ours = {}
    for c, x, era in info[1:]:
        for k, v in lines(c).items():
            if k.startswith('BuildingHappinessChanges'):
                continue
            if v > ours.get(k, (-10 ** 9, ''))[0]:
                ours[k] = (v, c['Type'])
    for k in sorted(ours):
        sgn = LADDER[k.split('[')[0]]
        lb = best.get(k, (0, '-'))
        flag = '' if ours[k][0] <= lb[0] else '   ABOVE THE LIVE MAXIMUM'
        print('  %-36s ours %+4d (%s)   live %+4d (%s)%s' % (k, sgn * ours[k][0], ours[k][1].replace('CIVIC_HZ_', ''),
                                                           sgn * lb[0], lb[1], flag))
        if flag:
            bad('%s: our %+d is above every live civic (%+d, %s)' % (k, sgn * ours[k][0], sgn * lb[0], lb[1]))

    # ---------------------------------------------------------------------------------------------- megacity table
    POP, SPEC, CITIES = 340, 300, 160
    print('\nMEGACITY TABLE: one orbital city of %d citizens (%d specialists), an empire of %d cities' % (POP, SPEC, CITIES))
    print('  happy = civic + largest-city (if ranked) + anger percent x population; specialist commerce = base, before the'
          ' city\'s percent stack; maintenance = percent points on city-count / distance / other-area maintenance')
    print('  %-28s %6s %8s %6s %18s %22s %s' % ('civic', 'happy', '(anger)', 'health', 'spec base G/R', 'maint CM/DM/OAM',
                                              'upkeep at player scale'))
    UPK = {'UPKEEP_LOW': 691, 'UPKEEP_MEDIUM': 1383, 'UPKEEP_HIGH': 2734, 'UPKEEP_EXTREME': 5404}
    for c, x, era in info[1:]:
        ang = -X.num(c, 'iCivicPercentAnger') * POP // 100
        hap = X.num(c, 'iCivicHappiness') + X.num(c, 'iLargestCityHappiness') + ang
        sec = c.get('SpecialistExtraCommerces', (0, 0, 0, 0))
        print('  %-28s %+6d %8s %+6d %18s %22s %s gold' % (
            c['Type'].replace('CIVIC_HZ_', ''), hap, '(%d)' % ang, X.num(c, 'iExtraHealth'),
            '%d / %d' % (sec[0] * SPEC, sec[1] * SPEC),
            '%d / %d / %d' % (X.num(c, 'iNumCitiesMaintenanceModifier'), X.num(c, 'iDistanceMaintenanceModifier'),
                              X.num(c, 'iOtherAreaMaintenanceModifier')), UPK.get(c.get('Upkeep'), 0)))
    print('  live references (same terms): Sol Federation happy +8; Phronesis / Eco-Friendly anger -25 percent = 85 faces;'
          ' Gerontocracy +5 culture per specialist = 1,500 base; Technocracy / Gestalt Mind +1 research per specialist = 300;'
          ' Polystate city-count maintenance -50. Player: 1.3 billion gold, 3.25 million research a turn (memory, Nov 2026).')

    # ---------------------------------------------------------------------------------------------- AI estimate
    print('\nAI ESTIMATE (civ_ib.ai_estimate - my arithmetic, not a game run): each rung and every earlier rung on the model'
          ' empire of the rung\'s era; "cap" = every city at its happy / health cap')
    for j, (cj, xj, ej) in enumerate(info):
        if j == 0:
            continue
        C, P = X.MODEL.get(ej, (20, 30))
        vj, capj = X.ai_estimate(cj, C, P)
        row = []
        for ci, xi, ei in info[:j]:
            vi, capi = X.ai_estimate(ci, C, P) if ci.get('TechPrereq') not in (None, '', 'NONE') else (6 * C, 6 * C)
            row.append('%s %d/%d' % (ci['Type'].replace('CIVIC_HZ_', '')[:10], vi, capi))
            if vi > vj and capi > capj and not (branch.get(ci['Type']) in ('earth', 'space') and
                                                branch.get(cj['Type']) in ('earth', 'space')):
                notes.append('AI: %s (%d / %d) rated below %s (%d / %d) on a %s empire of %d x %d' % (
                    cj['Type'], vj, capj, ci['Type'], vi, capi, ej, C, P))
        print('  %-26s %-11s %3d x %-3d %6d / %-6d | below: %s' % (cj['Type'].replace('CIVIC_HZ_', ''), ej, C, P, vj, capj,
                                                                  '; '.join(row[-3:])))

    for n in notes:
        print('NOTE ' + n)
    for p in problems:
        print('PROBLEM ' + p)
    print('civics %d, options 1, text keys %d, art rows %d, plan final %s' % (len(civics), len(text), len(art),
                                                                             G.plan_is_final()))
    print('IB verify: OK' if not problems else 'IB verify: %d problems' % len(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
