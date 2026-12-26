# -*- coding: utf-8 -*-
# research helper for batch TH (read-only): bonus trade techs, producers of bonuses, compact building dumps
#   python look.py bonus MILK CHEESE ...      python look.py b TYPE_OR_NAME ...      python look.py tech TECH_X ...
import sys, os, pickle, json
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look.cache.pickle')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
TX = R['techs']


def x(t):
    return TX.get(t, {}).get('x', '?')


def comp(el):
    ks = [c for c in el if isinstance(c.tag, str)]
    if not ks:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (M.ln(c), comp(c)) if [k for k in c if isinstance(k.tag, str)] or M.ln(c) not in (
        'iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'BonusType', 'Bonus') else comp(c) for c in ks) + '}'


def model():
    m = M.build()
    files = [os.path.join(M.XML, 'Terrain', f) for f in os.listdir(os.path.join(M.XML, 'Terrain')) if f.endswith('BonusInfos.xml')]
    for d in m.leaves:
        files += M.files_matching(d, '_CIV4BonusInfos.xml')
    m.bonuses, _ = M.load_infos(files, 'BonusInfo')
    return m


m = model()
mode = sys.argv[1]
args = [a.upper() for a in sys.argv[2:]]
SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset '
           'ConstructSound iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier'.split())


def dump(t, e):
    out = []
    for k, v in e.tags.items():
        if k in SKIP:
            continue
        out.append('%s=%s' % (k, comp(v).replace('BUILDING_', '').replace('BONUS_', '').replace('TECH_', '')))
    pt = e.get('PrereqTech')
    print('## %s | %s | x%s\n   %s\n' % (t, M.english(m, e.get('Description')), x(pt), '; '.join(out)))


if mode == 'bonus':
    for a in args:
        bt = 'BONUS_' + a if not a.startswith('BONUS_') else a
        e = m.bonuses.get(bt)
        if e is None:
            print(bt, 'UNKNOWN'); continue
        ct = e.get('TechCityTrade'); rv = e.get('TechReveal')
        prod = []
        for t, b in m.buildings.items():
            ef = b.el('ExtraFreeBonuses')
            if ef is None:
                continue
            for fb in ef.iter():
                if M.ln(fb) == 'FreeBonus' and (fb.text or '').strip() == bt:
                    prod.append((x(b.get('PrereqTech')), t))
        prod.sort(key=lambda p: (p[0] if isinstance(p[0], int) else 999))
        print('%s trade=%s (x%s) reveal=%s cls=%s | producers: %s' % (bt, ct, x(ct), rv, e.get('BonusClassType'),
              ', '.join('%s@%s' % (t.replace('BUILDING_', ''), c) for c, t in prod[:12])))
elif mode == 'b':
    for t, e in m.buildings.items():
        name = (M.english(m, e.get('Description')) or '')
        if any(a == t or a in t or a in name.upper() for a in args):
            dump(t, e)
elif mode == 'tech':
    # buildings unlocked by these techs
    for a in args:
        for t, e in m.buildings.items():
            if e.get('PrereqTech') == a:
                dump(t, e)
elif mode == 'col':
    lo, hi = int(args[0]), int(args[1])
    cls = args[2] if len(args) > 2 else None
    for t, e in m.buildings.items():
        c = x(e.get('PrereqTech'))
        if isinstance(c, int) and lo <= c <= hi:
            bc = R['buildings'].get(t, {}).get('cls')
            cats = R['buildings'].get(t, {}).get('cats') or []
            if cls and bc != cls:
                continue
            if 'MAPCATEGORY_EARTH' not in cats:
                continue
            dump(t, e)
