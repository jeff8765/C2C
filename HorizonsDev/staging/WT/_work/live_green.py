# -*- coding: utf-8 -*-
"""Live improvements valid on TERRAIN_GREEN_MARS / TERRAIN_GREEN_MOON and their AI value (10F + 8P + 6C) as the
research advances (techs taken in grid-column order; tech data from content\\r8\\tech_tree_r8.tsv).

    python live_green.py
"""
import os, io, re, collections
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def tree():
    T = {}
    lines = io.open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for l in lines[1:]:
        d = dict(zip(head, l.split('\t')))
        T[d['type']] = d
    return T


def load_imps(path):
    out = {}
    for e in parse(path).iter():
        if ln(e) != 'ImprovementInfo':
            continue
        d = dict((ln(c), c) for c in e if ln(c))
        t = d['Type'].text.strip()
        base = [int(c.text) for c in d['YieldChanges']] if 'YieldChanges' in d else []
        base += [0] * (3 - len(base))
        rungs = {}
        if 'TechYieldChanges' in d:
            for r in d['TechYieldChanges']:
                if ln(r) == 'TechYieldChange':
                    rd = dict((ln(c), c) for c in r if ln(c))
                    ys = [int(c.text) for c in rd['TechYields']]
                    rungs[rd['PrereqTech'].text.strip()] = ys + [0] * (3 - len(ys))
        terr = []
        if 'TerrainMakesValids' in d:
            for r in d['TerrainMakesValids']:
                rd = dict((ln(c), c) for c in r if ln(c))
                if rd.get('bMakesValid') is not None and rd['bMakesValid'].text.strip() == '1':
                    terr.append(rd['TerrainType'].text.strip())
        flags = dict((k, d[k].text.strip()) for k in ('bRequiresFlatlands', 'bGraphicalOnly', 'bMilitaryStructure',
                                                       'ImprovementUpgrade', 'iUpgradeTime', 'bOutsideBorders',
                                                       'iHealthPercent') if k in d)
        out[t] = dict(tech=d['PrereqTech'].text.strip() if 'PrereqTech' in d else None, base=base, rungs=rungs,
                      terr=terr, flags=flags, file=os.path.basename(path))
    return out


def all_live():
    files = [os.path.join(MOD, 'Assets', 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')]
    for root, dirs, fs in os.walk(os.path.join(MOD, 'Assets', 'Modules')):
        for f in fs:
            if f.endswith('ImprovementInfos.xml'):
                files.append(os.path.join(root, f))
    imps = {}
    for f in files:
        if 'Multimaps' in f:
            continue
        imps.update(load_imps(f))
    return imps


def value(y):
    return 10 * y[0] + 8 * y[1] + 6 * y[2]


def yields_at(imp, known):
    y = list(imp['base'])
    for t, r in imp['rungs'].items():
        if t in known:
            y = [a + b for a, b in zip(y, r)]
    return y


if __name__ == '__main__':
    T = tree()
    imps = all_live()
    for terr in ('TERRAIN_GREEN_MARS', 'TERRAIN_GREEN_MOON'):
        print('=====', terr)
        cand = dict((k, v) for k, v in imps.items() if terr in v['terr'] and 'bGraphicalOnly' not in v['flags'])
        techs = set()
        for v in cand.values():
            techs.add(v['tech'])
            techs |= set(v['rungs'])
        techs = sorted((t for t in techs if t in T), key=lambda t: (int(T[t]['iGridX']), int(T[t]['iGridY'])))
        missing = [t for v in cand.values() for t in list(v['rungs']) + [v['tech']] if t not in T]
        if missing:
            print('  techs not in tree (disabled / unknown):', sorted(set(missing)))
        for k, v in sorted(cand.items()):
            print('  %-40s %-34s base %s rungs %s %s' % (k, v['tech'], v['base'],
                  ' '.join('%s:%s' % (t.replace('TECH_', ''), r) for t, r in v['rungs'].items()), v['flags']))
        known = set()
        print('  -- best by column order (x = grid column)')
        for t in techs:
            known.add(t)
            rows = []
            for k, v in cand.items():
                if v['tech'] in known:
                    y = yields_at(v, known)
                    rows.append((value(y), k, y))
            rows.sort(reverse=True)
            print('  x%-4s %-38s top: %s' % (T[t]['iGridX'], t, '; '.join('%s %s=%d' % (k.replace('IMPROVEMENT_', ''), y, val) for val, k, y in rows[:4])))
