# -*- coding: utf-8 -*-
"""READ-ONLY: compact view of live units for batch UD: tech + column, cost, strength, gates, roles, upgrades.
python peek_ud.py UNIT_A UNIT_B ...   (or --plan: every clone / source / target of the UD plan rows)"""
import csv, os, sys
from live_ud import load, ln, kids, HZ

U = load('UnitInfo')
COL = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r11', 'units', '_work', 'live_units.tsv'), encoding='utf-8'),
                        delimiter='\t'):
    if r['tech']:
        COL.setdefault(r['tech'], r['col'])
# tech columns for any tech (live grid): names registry has none, use the planner's techs_by_col
for line in open(os.path.join(HZ, 'content', 'r11', 'units', '_work', 'techs_by_col.txt'), encoding='utf-8'):
    f = line.split(None, 2)
    if len(f) == 3 and f[0].isdigit():
        for part in f[2].split(';'):
            k = part.split('=')[0].strip()
            if k:
                COL['TECH_' + k] = f[0]

ROLE_TAGS = ('iBombardRate', 'iCollateralDamage', 'iInterceptionProbability', 'iCargo', 'SpecialCargo', 'DomainCargo',
             'iNumHealSupport', 'HealUnitCombatTypes', 'PropertyManipulators', 'iInvestigation', 'Builds', 'iWorkRate',
             'iDropRange', 'iAirRange', 'bOnlyDefensive', 'bNoCapture', 'bNoDefensiveBonus', 'iWithdrawalProb',
             'iFirstStrikes', 'iChanceFirstStrikes', 'iCityAttack', 'iCityDefense', 'UnitCombatMods', 'FreePromotions',
             'iEspionagePoints', 'bInvisible', 'InvisibleTypes', 'SeeInvisibleTypes', 'iInsidiousness', 'iBaseTrade',
             'bCanMoveImpassable', 'bAlwaysHostile', 'bHiddenNationality', 'iCaptureProbabilityModifier', 'bBlendIntoCity',
             'iBaseUpkeep', 'iAsset', 'iPower', 'Special', 'bStealPlans', 'bSabotage', 'iNukeRange', 'iAirCombat',
             'iCombatLimit', 'iMoves', 'TargetUnitCombats', 'DefenderUnitCombats', 'FlankingStrikes', 'iBombRate',
             'NotUnitAIs', 'bNoRevealMap', 'iCultureGarrison', 'bCanBeRebel', 'iVisibilityChange', 'iEnemyWithdrawalProb',
             'iBreakdownChance', 'iDamageModifier', 'iUpkeepModifier')


def t(e, tag):
    for c in kids(e):
        if ln(c) == tag:
            return c
    return None


def v(e, tag):
    c = t(e, tag)
    if c is None:
        return ''
    if kids(c):
        return ' '.join((x.text or '').strip() for x in c.iter() if ln(x) and not kids(x) and (x.text or '').strip())
    return (c.text or '').strip()


def peek(ty):
    e = U.get(ty)
    if e is None:
        print('=== %s (not found)' % ty)
        return
    tech = v(e, 'PrereqTech')
    techs = v(e, 'TechTypes')
    print('=== %s  [%s]  %s x%s%s  cost %s  str %s  moves %s  combat %s dom %s' % (
        ty, v(e, 'Description'), tech, COL.get(tech, '?'), (' +' + techs) if techs else '', v(e, 'iCost'),
        v(e, 'iCombat') or v(e, 'iAirCombat'), v(e, 'iMoves'), v(e, 'Combat'), v(e, 'Domain')))
    print('   up: %s | obsolete %s' % (v(e, 'UnitUpgrades') or '-', v(e, 'ObsoleteTech') or '-'))
    print('   gates: bonus %s | prereqbonuses %s | traincond %s | or-bld %s | and-bld %s' % (
        v(e, 'BonusType') or '-', v(e, 'PrereqBonuses') or '-', v(e, 'TrainCondition').replace('GOM_BONUS ', '') or '-',
        v(e, 'PrereqOrBuildings') or '-', v(e, 'PrereqAndBuildings') or '-'))
    print('   AI: default %s | %s' % (v(e, 'DefaultUnitAI'), v(e, 'UnitAIs')))
    print('   roles: ' + '; '.join('%s=%s' % (k, v(e, k)[:80]) for k in ROLE_TAGS if v(e, k)))
    print('   mesh: %s | form %s | maps %s' % (v(e, 'UnitMeshGroups'), v(e, 'FormationType'), v(e, 'MapCategoryTypes')))


if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['--plan']:
        seen = []
        for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r11', 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'),
                                delimiter='\t'):
            if r['batch'] != 'UD':
                continue
            print('############ %s %s %s (%s)' % (r['slot'], r['type'], r['name'], r['tech']))
            for x in [r['clone']] + r['upgrades_from'].split() + r['upgrades_to'].split():
                if x.startswith('UNIT_') and x in U:
                    peek(x)
                elif x.startswith('UNIT_'):
                    print('   (planned: %s)' % x)
    else:
        for a in args:
            peek(a)
