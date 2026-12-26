# -*- coding: utf-8 -*-
"""never_r11.py <run dir>  - the round-11 units / buildings the column sweep never saw in the build list, with the gates
their staged XML gives them (r11-bench).  Reads <run>\\r11_sweep.tsv and the staged XML."""
import collections, io, os, re, sys
import xml.etree.ElementTree as ET

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ST = os.path.join(HZ, 'staging')
GATES = ('PrereqTech', 'TechTypes', 'ObsoleteTech', 'MapCategoryTypes', 'Bonus', 'BonusType', 'PrereqBonuses', 'PrereqAndBuildings',
         'PrereqOrBuildings', 'PrereqInCityBuildings', 'PrereqAmountBuildings', 'PrereqNotInCityBuildings', 'ConstructCondition',
         'TrainCondition', 'bWater', 'bRiver', 'bPrereqPower', 'iPrereqPopulation', 'PrereqOrTerrain', 'PrereqAndTerrain',
         'PrereqOrFeature', 'PrereqOrImprovement', 'PrereqVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqOrCivics', 'PrereqCorporation',
         'PrereqReligion', 'StateReligion', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'bRequiresStateReligionInCity', 'SpecialBuildingType',
         'NotGameOption', 'PrereqGameOption', 'iMinAreaSize', 'bFreshWater', 'PrereqBuildingClasses', 'iNumCitiesPrereq', 'iUnitLevelPrereq',
         'Domain', 'Combat', 'HolyCity', 'PrereqBuilding')


def ln(e):
    return e.tag.split('}')[-1]


def leaves(e):
    out = []
    for c in e.iter():
        if c is not e and (c.text or '').strip() and len(list(c)) == 0:
            out.append(c.text.strip())
    return out


def main():
    run = sys.argv[1]
    rows = [l.split('\t') for l in io.open(os.path.join(run, 'r11_sweep.tsv'), encoding='latin-1').read().splitlines()[1:]]
    never = set((r[0], r[1]) for r in rows if r[2] == 'None')
    defs = {}
    for dp, dn, fn in os.walk(ST):
        if '_work' in dp or 'Modules' not in dp:
            continue
        for f in fn:
            if f.endswith(('_CIV4BuildingInfos.xml', '_CIV4UnitInfos.xml')) and not f.startswith('zDepend'):
                for lst in ET.parse(os.path.join(dp, f)).getroot():
                    for e in lst:
                        t = e.find('{*}Type') if e.find('Type') is None else e.find('Type')
                        ty = (t.text or '').strip() if t is not None else ''
                        g = {}
                        for c in e:
                            if ln(c) in GATES:
                                v = leaves(c) or [(c.text or '').strip()]
                                g[ln(c)] = ','.join(v)
                        defs[ty] = (f[9:11], g)
    kinds = collections.Counter()
    for k, ty in sorted(never):
        if ty not in defs:
            continue
        b, g = defs[ty]
        sig = [x for x in g if x not in ('PrereqTech', 'ObsoleteTech', 'Domain', 'Combat', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'TechTypes')]
        for x in sig:
            kinds[x] += 1
        print('%s %s %s | %s' % (k, ty, b, '; '.join('%s=%s' % (x, g[x][:90]) for x in sorted(g))))
    print('gate tags among the never-visible: %s' % kinds.most_common())


if __name__ == '__main__':
    main()
