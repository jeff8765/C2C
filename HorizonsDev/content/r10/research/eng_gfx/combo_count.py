# -*- coding: utf-8 -*-
"""Round 10 ENGINE_MAP_GFX: how many visual combinations would pre-merged / composite render-only improvement Types
need? Read only; prints a table. Inputs: models_table.tsv (from model_survey.py table) and the live improvement XML.

Complementary set = the modmod's 23 bSecondaryLayer Types (version 0 list of ROUND10_GUIDE section 4) plus, as a
sensitivity case, N extra hypothetical new complementary Types (Stage 2 content: solar rungs 2-3, wind rung, ...).
Families = connected components of the upgrade / pillage links among the complementary Types.
Two Types can share a tile in this rough model if both are water or both land, neither is graphical-only, and their
TerrainMakesValids lists intersect (an empty list counts as 'any terrain'). Upper bound: ignores features, hills,
rivers, bonuses, tech eras and the land-use marks (solar refuses farms) - those cut the count further.

Usage: python -I combo_count.py
"""
import os
import re
import sys
import glob
import itertools
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from model_survey import parse, xml_files, t, norm  # noqa: E402


def load():
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'models_table.tsv'), encoding='ascii')]
    head, rows = rows[0], rows[1:]
    tab = {r[0]: dict(zip(head, r)) for r in rows}
    info = {}
    for f in xml_files('*CIV4ImprovementInfos.xml'):
        r = parse(f)
        for e in r.iter('ImprovementInfo'):
            typ = t(e, 'Type')
            if not typ:
                continue
            terr = set()
            for tm in e.iter('TerrainMakesValid'):
                tt = t(tm, 'TerrainType')
                if tt and t(tm, 'bMakesValid', '1') != '0':
                    terr.add(tt)
            info[typ] = dict(terr=terr, up=t(e, 'ImprovementUpgrade'), pil=t(e, 'ImprovementPillage'))
    return tab, info


def families(types, info):
    parent = {x: x for x in types}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for x in types:
        for y in (info.get(x, {}).get('up'), info.get(x, {}).get('pil')):
            if y in parent:
                parent[find(x)] = find(y)
    return {x: find(x) for x in types}


def share(a, b, tab, info):
    ta, tb = tab[a], tab[b]
    if (ta['water'] == 'water') != (tb['water'] == 'water'):
        return False
    sa, sb = info.get(a, {}).get('terr', set()), info.get(b, {}).get('terr', set())
    if sa and sb and not (sa & sb):
        return False
    return True


def main():
    tab, info = load()
    comp = sorted(k for k, r in tab.items() if r['modmod_sec'] == 'SEC')
    prim = sorted(k for k, r in tab.items() if r['modmod_sec'] != 'SEC' and r['gfxonly'] != 'gfxonly')
    fam = families(comp, info)
    print('complementary (version 0):', len(comp), 'families', len(set(fam.values())))
    print('primaries (not graphical-only):', len(prim), 'of which water', sum(1 for p in prim if tab[p]['water'] == 'water'))
    nifs_c = set(norm(tab[c]['nif']) for c in comp)
    nifs_p = set(norm(tab[p]['nif']) for p in prim)
    print('distinct art-define NIFs: complementary', len(nifs_c), 'primary', len(nifs_p))

    def count(comp, fam):
        two = 0      # primary (or none) + 1 complementary
        three = 0    # primary (or none) + 2 complementary from different families
        pairs = [(a, b) for a, b in itertools.combinations(comp, 2) if fam[a] != fam[b] and share(a, b, tab, info)]
        for c in comp:
            two += 1 + sum(1 for p in prim if share(p, c, tab, info))
        for a, b in pairs:
            three += 1 + sum(1 for p in prim if share(p, a, tab, info) and share(p, b, tab, info))
        return two, three, len(pairs)

    two, three, npairs = count(comp, fam)
    print('VERSION 0: Type combinations  primary+1 = %d   primary+2 = %d   (complementary pairs %d)   total %d' % (
        two, three, npairs, two + three))
    # distinct VISUAL combinations: collapse Types that share one NIF (e.g. 3 lighthouses, 2 watchtowers)
    vis = {}
    for k in comp + prim:
        vis[k] = norm(tab[k]['nif'])
    vc = sorted(set(vis[c] for c in comp))
    vp = sorted(set(vis[p] for p in prim))
    print('visual collapse: %d complementary models, %d primary models -> at most %d x %d = %d two-model and '
          '%d x %d = %d three-model pictures (before era / art-style variants)' % (
              len(vc), len(vp), len(vp) + 1, len(vc), (len(vp) + 1) * len(vc),
              len(vp) + 1, len(vc) * (len(vc) - 1) // 2, (len(vp) + 1) * len(vc) * (len(vc) - 1) // 2))
    # sensitivity: add N hypothetical land complementary types in their own families, any terrain
    for extra in (10, 25, 40):
        c2 = comp + ['NEW_%d' % i for i in range(extra)]
        for i in range(extra):
            tab['NEW_%d' % i] = dict(water='', gfxonly='', nif='new%d' % i)
            info['NEW_%d' % i] = dict(terr=set(), up='', pil='')
        f2 = families(c2, info)
        two, three, npairs = count(c2, f2)
        print('+%2d new land complementaries: primary+1 = %d  primary+2 = %d  total %d' % (extra, two, three, two + three))


if __name__ == '__main__':
    main()
