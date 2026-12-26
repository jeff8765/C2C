# -*- coding: utf-8 -*-
"""Reviewer r8-rev-units: for every round-8 upgrade edge (own and merge), compare what the source does with what
the target does. A target that is trainable hides its source (CvCity::canTrain 2301, allUpgradesAvailable), so a
target that lacks the source's role takes that role out of the build list. Also re-checks the column order."""
import re, sys, os
ARGV = list(sys.argv)
sys.argv = [sys.argv[0], 'MA']
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import units_check as U   # noqa: E402  (loads all data at import)


def block(t):
    for bt, (new, merge, art) in U.ALL.items():
        if t in new:
            return new[t], bt
    if t in U.live_raw:
        # the base definition (first non-sparse)
        for rel, b in U.live_raw[t]:
            if '<iCost>' in b or '<Combat>' in b:
                return b, rel
        return U.live_raw[t][0][1], U.live_raw[t][0][0]
    return '', '?'


def roles(b):
    r = {}
    r['ai'] = U.g(b, 'DefaultUnitAI').replace('UNITAI_', '')
    r['combat'] = U.g(b, 'Combat').replace('UNITCOMBAT_', '')
    r['prop'] = '<PropertyManipulators>' in b
    r['invest'] = U.g(b, 'iInvestigation') or ''
    r['intercept'] = U.g(b, 'iInterceptionProbability') or ''
    r['cargo'] = U.g(b, 'iCargo') or ''
    r['heal'] = '<HealUnitCombatTypes>' in b
    r['builds'] = '<Builds>' in b
    r['trade'] = U.g(b, 'iBaseTrade') or ''
    r['cats'] = ','.join(c.replace('MAPCATEGORY_', '') for c in U.lst(b, 'MapCategoryTypes', 'MapCategoryType'))
    r['bombard'] = int(U.g(b, 'iBombardRate') or 0)
    r['collateral'] = int(U.g(b, 'iCollateralDamage') or 0)
    r['aircombat'] = int(U.g(b, 'iAirCombat') or 0)
    r['food'] = U.g(b, 'iBaseFoodChange') or ''
    r['hurry'] = U.g(b, 'iBaseHurry') or ''
    r['actions'] = b.count('<Action>')
    r['spy'] = U.g(b, 'bSpy') == '1' or U.g(b, 'bInvestigate') == '1'
    r['specialcargo'] = U.g(b, 'SpecialCargo')
    r['domain'] = U.g(b, 'Domain')
    m = re.search(r'<UnitAIs>(.*?)</UnitAIs>', b, re.S)
    r['ais'] = set(re.findall(r'<UnitAIType>UNITAI_(.*?)</UnitAIType>', m.group(1))) if m else set()
    r['ups'] = re.findall(r'<UnitType>(.*?)</UnitType>', U.g(b, 'UnitUpgrades'))
    return r


edges = []
for bt, (new, merge, art) in U.ALL.items():
    for t, b in new.items():
        for u in re.findall(r'<UnitType>(.*?)</UnitType>', U.g(b, 'UnitUpgrades')):
            edges.append((t, u, bt + ' own'))
    for t, b in merge.items():
        for u in re.findall(r'<UnitType>(.*?)</UnitType>', U.g(b, 'UnitUpgrades')):
            edges.append((t, u, bt + ' merge'))
for t, u, src in sorted(edges, key=lambda e: e[2]):
    a, _ = block(t)
    c, _ = block(u)
    ra, rc = roles(a), roles(c)
    lost = []
    if ra['prop'] and not rc['prop']:
        lost.append('PropertyManipulators')
    if ra['invest'] and not rc['invest']:
        lost.append('investigation %s' % ra['invest'])
    if ra['intercept'] and int(ra['intercept'] or 0) > int(rc['intercept'] or 0) + 15:
        lost.append('interception %s -> %s' % (ra['intercept'], rc['intercept'] or 0))
    if ra['cargo'] and not rc['cargo']:
        lost.append('cargo %s' % ra['cargo'])
    if ra['heal'] and not rc['heal']:
        lost.append('healing')
    if ra['builds'] and not rc['builds']:
        lost.append('builds')
    if ra['trade'] and not rc['trade']:
        lost.append('trade')
    if ra['ai'] != rc['ai'] and ra['ai'] in ('PROPERTY_CONTROL', 'HEALER', 'WORKER', 'WORKER_SEA', 'SETTLE', 'MERCHANT',
                                             'INVESTIGATOR', 'INFILTRATOR', 'SPY', 'MISSIONARY'):
        lost.append('default AI %s -> %s' % (ra['ai'], rc['ai']))
    if ra['cats'] and rc['cats'] and not set(ra['cats'].split(',')) & set(rc['cats'].split(',')):
        lost.append('no shared map category %s / %s' % (ra['cats'], rc['cats']))
    if ra['bombard'] and rc['bombard'] < ra['bombard'] * 0.6:
        lost.append('bombard %d -> %d' % (ra['bombard'], rc['bombard']))
    if ra['collateral'] >= 20 and rc['collateral'] < ra['collateral'] * 0.5:
        lost.append('collateral %d -> %d' % (ra['collateral'], rc['collateral']))
    if ra['aircombat'] >= 20 and not rc['aircombat']:
        lost.append('air combat %d' % ra['aircombat'])
    if ra['food'] and not rc['food']:
        lost.append('hurry food')
    if ra['hurry'] and not rc['hurry']:
        lost.append('hurry production')
    if ra['actions'] and not rc['actions']:
        lost.append('%d outcome actions' % ra['actions'])
    if ra['spy'] and not rc['spy']:
        lost.append('spy / investigate')
    if ra['specialcargo'] and ra['specialcargo'] != rc['specialcargo'] and ra['cargo']:
        lost.append('special cargo %s -> %s' % (ra['specialcargo'], rc['specialcargo'] or '-'))
    if ra['domain'] and rc['domain'] and ra['domain'] != rc['domain']:
        lost.append('domain %s -> %s' % (ra['domain'], rc['domain']))
    key = {'COUNTER', 'CITY_DEFENSE', 'ATTACK_CITY', 'COLLATERAL', 'ESCORT_SEA', 'ATTACK_SEA', 'ASSAULT_SEA',
           'DEFENSE_AIR', 'ATTACK_AIR', 'CARRIER_SEA', 'MISSILE_CARRIER_SEA', 'EXPLORE', 'EXPLORE_SEA', 'HUNTER',
           'PROPERTY_CONTROL', 'HEALER', 'HEALER_SEA', 'INVESTIGATOR', 'WORKER', 'WORKER_SEA', 'SETTLER_SEA'}
    gone = sorted((ra['ais'] - rc['ais']) & key)
    if gone:
        lost.append('UnitAIs lost %s' % ','.join(gone))
    others = [x for x in ra['ups'] if x != u]
    if src.endswith('merge'):
        lost_note = ' (other targets: %s)' % (','.join(others) if others else 'NONE - new unit is the only target')
    else:
        lost_note = ''
    try:
        later = int(U.unit_col(u)) > int(U.unit_col(t))
    except ValueError:
        later = '?'
    flag = ('ROLE LOST: ' + '; '.join(lost) + lost_note) if lost else ''
    if (flag and (len(ARGV) < 2 or src.endswith(ARGV[1]))) or later is not True:
        print('%-9s %-30s x%-4s -> %-30s x%-4s later=%s %s' % (src, t, U.unit_col(t), u, U.unit_col(u), later, flag))
print('%d edges scanned' % len(edges))
