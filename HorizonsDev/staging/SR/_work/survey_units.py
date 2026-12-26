# -*- coding: utf-8 -*-
"""survey_units.py [filter ...] - live units (core XML/Units + loaded modules) with the facts a World Race goal needs.

Prints one line per unit: Type, English name, domain, unit combat (+ sub combats), PrereqTech (x, era), ObsoleteTech,
iCost, moves, map categories, upgrades, terrain / feature impassables, special movement flags, file.
Filters (any of, case-insensitive substrings) apply to Type, name, combat, domain or file.
Writes the full table to units_all.tsv next to this script.
"""
import os, re, sys, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()


def val(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


# loaded modules (MLF chain, top level only plus listed sub folders)
def loaded_module_dirs():
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        root = parse(mlf)
        for m in root.iter():
            if ln(m) == 'Module':
                dd, ld = val(m, 'Directory'), val(m, 'bLoad')
                if dd and ld == '1':
                    walk(os.path.join(d, dd))
    walk(os.path.join(A, 'Modules'))
    return out


def text_map():
    tm = {}
    files = glob.glob(os.path.join(A, 'XML', 'GameText', '*.xml')) + \
        glob.glob(os.path.join(A, 'XML', 'GameText', '**', '*.xml'), recursive=True)
    for f in files:
        try:
            r = parse(f)
        except Exception:
            continue
        for t in r.iter():
            if ln(t) == 'TEXT':
                k = val(t, 'Tag')
                e = val(t, 'English')
                if e is None:
                    for c in t:
                        if ln(c) == 'English':
                            e = ''.join(c.itertext()).strip()
                if k and e is not None and k not in tm:
                    tm[k] = e
    return tm


def techs():
    out = {}
    r = parse(os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml'))
    for t in r.iter():
        if ln(t) == 'TechInfo':
            ty = val(t, 'Type')
            out[ty] = dict(x=int(val(t, 'iGridX') or 0), era=(val(t, 'Era') or '').replace('C2C_ERA_', ''),
                           disabled=val(t, 'bDisable') == '1')
    return out


def main():
    filt = [a.lower() for a in sys.argv[1:]]
    T = techs()
    TM = text_map()
    files = sorted(glob.glob(os.path.join(A, 'XML', 'Units', '*CIV4UnitInfos.xml')))
    for d in loaded_module_dirs():
        files += sorted(glob.glob(os.path.join(d, '**', '*CIV4UnitInfos.xml'), recursive=True))
    units = {}
    for f in files:
        try:
            r = parse(f)
        except Exception as e:
            print('PARSE FAIL', f, e)
            continue
        for u in r.iter():
            if ln(u) != 'UnitInfo':
                continue
            ty = val(u, 'Type')
            if not ty:
                continue
            rel = os.path.relpath(f, A)
            d = units.get(ty, {})
            d.update(dict(type=ty, file=rel))
            for k in ('Description', 'Domain', 'Combat', 'PrereqTech', 'ObsoleteTech', 'iCost', 'iMoves', 'bCanMoveImpassable',
                      'bCanMoveAllTerrain', 'bOnlyDefensive', 'iAirRange', 'Special', 'DefaultUnitAI', 'iCombat',
                      'bNoBadGoodies', 'bFirstStrikeImmune', 'iMaxGlobalInstances', 'iMaxPlayerInstances'):
                v = val(u, k)
                if v is not None:
                    d[k] = v
            for blk, leaf, key in (('SubCombatTypes', 'UnitCombatType', 'sub'), ('UnitUpgrades', 'UnitType', 'upg'),
                                   ('MapCategoryTypes', 'MapCategoryType', 'maps'),
                                   ('TerrainImpassableTypes', 'TerrainType', 'timp'),
                                   ('FeatureImpassableTypes', 'FeatureType', 'fimp'),
                                   ('TechTypes', 'PrereqTech', 'techs2')):
                lv = leaves(u, blk, leaf)
                if lv:
                    d[key] = lv
            for c in u:
                if ln(c) == 'TerrainPassableTechs':
                    pairs = []
                    for p in c:
                        if ln(p) == 'TerrainPassableTech':
                            pairs.append('%s@%s' % ((val(p, 'TerrainType') or '').replace('TERRAIN_', ''),
                                                    (val(p, 'PassableTech') or '').replace('TECH_', '')))
                    d['tpass'] = pairs
                if ln(c) == 'FeaturePassableTechs':
                    pairs = []
                    for p in c:
                        if ln(p) == 'FeaturePassableTech':
                            pairs.append('%s@%s' % ((val(p, 'FeatureType') or '').replace('FEATURE_', ''),
                                                    (val(p, 'PassableTech') or '').replace('TECH_', '')))
                    d['fpass'] = pairs
            # TerrainImpassables may be nested <TerrainImpassable><TerrainType>..</TerrainType><bTerrainImpassable>
            units[ty] = d
    rows = []
    for ty, d in sorted(units.items(), key=lambda kv: (T.get(kv[1].get('PrereqTech') or '', {}).get('x', 0), kv[0])):
        pt = d.get('PrereqTech') or ''
        tx = T.get(pt, {})
        name = TM.get(d.get('Description') or '', '?')
        row = [ty, name, (d.get('Domain') or '').replace('DOMAIN_', ''), (d.get('Combat') or '').replace('UNITCOMBAT_', ''),
               ','.join(x.replace('UNITCOMBAT_', '') for x in d.get('sub', [])),
               '%s(x%s %s%s)' % (pt.replace('TECH_', ''), tx.get('x', '-'), tx.get('era', ''), ' DISABLED' if tx.get('disabled') else ''),
               (d.get('ObsoleteTech') or '').replace('TECH_', ''), d.get('iCost', ''), d.get('iMoves', ''),
               ','.join(m.replace('MAPCATEGORY_', '') for m in d.get('maps', [])),
               ','.join(d.get('upg', [])),
               ','.join(x.replace('TERRAIN_', '') for x in d.get('timp', [])) + (' PASS:' + ','.join(d['tpass']) if d.get('tpass') else ''),
               ','.join(x.replace('FEATURE_', '') for x in d.get('fimp', [])) + (' PASS:' + ','.join(d['fpass']) if d.get('fpass') else ''),
               ('IMPASS ' if d.get('bCanMoveImpassable') == '1' else '') + ('ALLTERRAIN ' if d.get('bCanMoveAllTerrain') == '1' else '')
               + ('air%s ' % d['iAirRange'] if d.get('iAirRange') else '') + ('AI=%s' % d.get('DefaultUnitAI', '')),
               d['file']]
        rows.append(row)
    with open(os.path.join(HERE, 'units_all.tsv'), 'w', encoding='utf-8') as f:
        f.write('\t'.join(['type', 'name', 'domain', 'combat', 'sub', 'prereq', 'obsolete', 'cost', 'moves', 'maps',
                           'upgrades', 'terrain_impassable', 'feature_impassable', 'flags', 'file']) + '\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    for r in rows:
        line = ' | '.join(r)
        if not filt or any(x in line.lower() for x in filt):
            print(line)
    print('units:', len(rows))


if __name__ == '__main__':
    main()
