from lib import *
import sys, collections
lo, hi = int(sys.argv[1]), int(sys.argv[2])
rows = []
for t, b in B.items():
    if not is_live(b): continue
    if cats(b) != ['MAPCATEGORY_EARTH']: continue
    if b.get('iMaxGlobalInstances') or b.get('iMaxPlayerInstances') or b.get('bAutoBuild') == '1': continue
    x = x_of(b) or 0
    if not (lo <= x <= hi): continue
    if not b.get('iCost'): continue
    eff = []
    for tag in ('YieldChanges', 'YieldModifiers', 'CommerceChanges', 'CommerceModifiers'):
        v = vals(b, tag)
        if v: eff.append('%s=%s' % (tag.replace('Changes', 'Ch').replace('Modifiers', 'Mod'), '/'.join(v)))
    for tag in ('iHealth', 'iHappiness', 'iMaintenanceModifier', 'iTradeRoutes', 'iTradeRouteModifier', 'iGreatPeopleRateChange', 'iDefense', 'iMilitaryProductionModifier', 'iFoodKept', 'iPower', 'bPower'):
        if b.get(tag): eff.append('%s=%s' % (tag, b.get(tag)))
    for tag in ('SpecialistCounts', 'FreeSpecialistCounts', 'ExtraFreeBonuses', 'BonusYieldChanges', 'BonusYieldModifiers', 'BonusHealthChanges', 'BonusHappinessChanges', 'BonusCommercePercentChanges', 'BonusProductionModifiers', 'PropertyManipulators'):
        v = vals(b, tag)
        if v: eff.append('%s=%s' % (tag[:14], ','.join(x_.replace('BONUS_', '').replace('SPECIALIST_', '').replace('PROPERTYSOURCE_CONSTANT', '').replace('PROPERTY_', '') for x_ in v)))
    rows.append((x, t.replace('BUILDING_', ''), b.get('iCost'), ' '.join(eff)))
rows.sort()
for r in rows:
    print(('x%-3d %-38s c=%-6s %s' % r)[:330])
print(len(rows))
