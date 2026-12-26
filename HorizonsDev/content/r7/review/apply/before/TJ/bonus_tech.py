# -*- coding: ascii -*-
"""Helper (research only): TechCityTrade (and its column) of bonuses.   python bonus_tech.py BONUS_A BONUS_B ..."""
import glob, json, os, re, sys
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
want = set(sys.argv[1:])
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*Bonus*.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True)
for f in files:
    s = open(f, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', s, re.S):
        b = m.group(1)
        t = re.search(r'<Type>(.*?)</Type>', b)
        if not t or (want and t.group(1) not in want):
            continue
        tt = re.search(r'<TechCityTrade>(.*?)</TechCityTrade>', b)
        tech = tt.group(1) if tt else '-'
        x = R['techs'].get(tech, {}).get('x', '?')
        print('%-32s %-34s x%s  %s' % (t.group(1), tech, x, os.path.basename(f)))
