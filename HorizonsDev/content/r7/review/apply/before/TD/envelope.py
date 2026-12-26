# -*- coding: utf-8 -*-
"""Compact dump of LIVE space buildings whose technology lies in a range of cost columns (the envelope for batch TD).

    python envelope.py <lo col> <hi col> [REG|NW|WW] [name / Type fragment ...]
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M  # noqa: E402

SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset '
           'ConstructSound iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Help '
           'bGraphicalOnly iAIWeight iHurryCostModifier iConquestProb bNeverCapture bNukeImmune'.split())
LEAF = ('iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'TerrainType', 'BonusType')
SHORT = ('MAPCATEGORY_', 'BUILDING_', 'TECH_', 'SPECIALIST_', 'TERRAIN_', 'BONUS_', 'PROPERTY_', 'PROPERTYSOURCE_',
         'ATTRIBUTE_', 'FEATURE_', 'UNITCOMBAT_')


def comp(el):
    ks = [c for c in el if isinstance(c.tag, str)]
    if not ks:
        return (el.text or '').strip()
    out = []
    for c in ks:
        inner = [k for k in c if isinstance(k.tag, str)]
        if not inner and M.ln(c) in LEAF:
            out.append(comp(c))
        else:
            out.append('%s=%s' % (M.ln(c), comp(c)))
    return '{' + ' '.join(out) + '}'


def main():
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    rest = sys.argv[3:]
    cls_want = [a for a in rest if a in ('REG', 'NW', 'WW')]
    pats = [a.upper() for a in rest if a not in ('REG', 'NW', 'WW')]
    cc = {}
    with io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) >= 2 and p[1].strip().lstrip('-').isdigit():
                cc[p[0]] = int(p[1])
    m = M.build()
    rows = []
    for t, e in m.buildings.items():
        pt = M.txt(e.tags.get('PrereqTech')) if 'PrereqTech' in e.tags else None
        if pt not in cc or not lo <= cc[pt] <= hi:
            continue
        cats = [M.txt(c) for c in M.kids(e.tags['MapCategoryTypes'])] if 'MapCategoryTypes' in e.tags else []
        if not cats or 'MAPCATEGORY_EARTH' in cats:
            continue
        ww = M.txt(e.tags.get('iMaxGlobalInstances')) == '1' if 'iMaxGlobalInstances' in e.tags else False
        nw = M.txt(e.tags.get('iMaxPlayerInstances')) == '1' if 'iMaxPlayerInstances' in e.tags else False
        cls = 'WW' if ww else ('NW' if nw else 'REG')
        if cls_want and cls not in cls_want:
            continue
        name = M.english(m, M.txt(e.tags.get('Description'))) or ''
        if pats and not any(p in t or p in name.upper() for p in pats):
            continue
        out = []
        for k, v in e.tags.items():
            if k in SKIP or k in ('PrereqTech', 'iMaxGlobalInstances', 'iMaxPlayerInstances'):
                continue
            s = comp(v)
            for sh in SHORT:
                s = s.replace(sh, '')
            out.append('%s=%s' % (k, s))
        rows.append((cc[pt], cls, t, name, pt, '; '.join(out)))
    rows.sort()
    for c, cls, t, name, pt, s in rows:
        sys.stdout.write(('x%d %s %s | %s | %s\n   %s\n' % (c, cls, t, name, pt.replace('TECH_', ''), s)).encode('ascii', 'replace').decode())
    sys.stdout.write('%d buildings\n' % len(rows))


if __name__ == '__main__':
    main()
