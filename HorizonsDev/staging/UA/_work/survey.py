# -*- coding: utf-8 -*-
"""Read-only survey of every live unit (core + loaded modules): one TSV row each, plus English names."""
import json, os, re, sys, collections, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
TECH = R['techs']


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True, recover=True)).getroot()


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kt(el, name, d=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None else d


def lst(el, name):
    c = kid(el, name)
    if c is None:
        return []
    out = []
    for x in c:
        if not ln(x):
            continue
        if len(x):
            out.append('/'.join((y.text or '').strip() for y in x if ln(y)))
        else:
            out.append((x.text or '').strip())
    return out


# English text
text = {}
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    try:
        root = parse(p)
    except Exception:
        continue
    for e in root.iter():
        if ln(e) == 'TEXT':
            tag = kt(e, 'Tag')
            en = kid(e, 'English')
            if en is not None:
                if len(en):
                    s = kt(en, 'Text')
                else:
                    s = (en.text or '').strip()
                text.setdefault(tag, s)

units = collections.OrderedDict()
for rel in R['kinds']['UnitInfo']['files']:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) != 'UnitInfo':
            continue
        t = kt(e, 'Type')
        force = kt(e, 'bForceOverwrite') == '1'
        if t in units and not force:
            # module re-declaration: merge tags
            pass
        units[t] = (rel, e)

cols = ['Type', 'name', 'file', 'Combat', 'Domain', 'AI', 'tech', 'era', 'x', 'str', 'cost', 'moves', 'upg', 'obs',
        'cats', 'gates', 'bonus', 'special', 'subs']
out = open(os.path.join(HERE, 'units.tsv'), 'w', encoding='utf-8')
out.write('\t'.join(cols) + '\n')
for t, (rel, e) in units.items():
    tech = kt(e, 'PrereqTech')
    ti = TECH.get(tech, {})
    era = ti.get('era', '').replace('C2C_ERA_', '')
    gates = lst(e, 'PrereqAndBuildings') + ['OR:' + x for x in lst(e, 'PrereqOrBuildings')]
    bonus = [kt(e, 'BonusType')] + ['OR:' + x for x in lst(e, 'PrereqBonuses')]
    special = []
    for tag in ('iMaxPlayerInstances', 'iMaxGlobalInstances', 'Special', 'bAnimal', 'bNoBadGoodies', 'iBaseDiscover', 'iBaseHurry',
                'iBaseTrade', 'iBaseCulture', 'iBaseFoodChange', 'bSpy', 'bFoodProduction', 'bInvestigate', 'iInvisibleType',
                'bOnlyDefensive', 'iWithdrawalProb', 'iCollateralDamage', 'iBombardRate', 'iAirRange', 'iCargo', 'bMilitaryHappiness',
                'iNukeRange', 'iHolyCity', 'iBaseHeal', 'iHealRate', 'bCanBeRebel', 'iLeaderExperience', 'LeaderPromotion', 'bFound', 'iWorkRate', 'bGatherHerd', 'bNoAutoEquipToCombatClass'):
        v = kt(e, tag)
        if v and v not in ('0',):
            special.append('%s=%s' % (tag, v))
    for tag in ('Builds', 'Actions', 'Hurry', 'Greats', 'Buildings', 'ForceBuildings', 'Religions', 'Corporations'):
        if kid(e, tag) is not None:
            special.append(tag)
    row = [t, text.get(kt(e, 'Description'), kt(e, 'Description')), os.path.basename(rel).replace('_CIV4UnitInfos.xml', ''),
           kt(e, 'Combat').replace('UNITCOMBAT_', ''), kt(e, 'Domain').replace('DOMAIN_', ''), kt(e, 'DefaultUnitAI').replace('UNITAI_', ''),
           tech.replace('TECH_', ''), era, str(ti.get('x', '')), kt(e, 'iCombat'), kt(e, 'iCost'), kt(e, 'iMoves'),
           ','.join(x.replace('UNIT_', '') for x in lst(e, 'UnitUpgrades')), kt(e, 'ObsoleteTech').replace('TECH_', ''),
           ','.join(x.replace('MAPCATEGORY_', '') for x in lst(e, 'MapCategoryTypes')),
           ','.join(x.replace('BUILDING_', '') for x in gates), ','.join(x.replace('BONUS_', '') for x in bonus if x and x != 'OR:'),
           ' '.join(special), ','.join(x.replace('UNITCOMBAT_', '') for x in lst(e, 'SubCombatTypes'))]
    out.write('\t'.join(row) + '\n')
out.close()
json.dump(text, open(os.path.join(HERE, 'text.json'), 'w', encoding='utf-8'))
print(len(units), 'units')
