# -*- coding: utf-8 -*-
"""READ-ONLY: python bonusinfo.py BONUS_X ... -> TechReveal / TechCityTrade with the round-8 grid column
(content/r8/tech_tree_r8.tsv), plus the earliest live building that produces the bonus (FreeBonus / ExtraFreeBonuses)."""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
X = {}
for row in csv.DictReader(open(os.path.join(S, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    X[row['type']] = (row['iGridX'], row['enabled'])
want = set(sys.argv[1:])
for rel in R['kinds']['BonusInfo']['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<BonusInfo>.*?</BonusInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        if t in want:
            out = [t]
            for tag in ('TechReveal', 'TechCityTrade', 'TechObsolete'):
                v = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b)
                v = v.group(1) if v else '-'
                out.append('%s=%s(%s)' % (tag, v, X.get(v, ('', ''))[0]))
            print(' '.join(out), os.path.basename(rel))
# producers
best = {}
for rel in R['kinds']['BuildingInfo']['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<BuildingInfo>.*?</BuildingInfo>', s, flags=re.S):
        b = m.group(0)
        tt = re.search(r'<Type>(.*?)</Type>', b)
        pt = re.search(r'<PrereqTech>(.*?)</PrereqTech>', b)
        if not tt or not pt:
            continue
        x, en = X.get(pt.group(1), ('999', 'no'))
        if en != 'yes':
            continue
        for bon in want:
            if re.search(r'<(FreeBonus|BonusType)>%s</' % bon, b) and ('ExtraFreeBonuses' in b or '<FreeBonus>%s<' % bon in b):
                if re.search(r'<FreeBonus>%s</FreeBonus>' % bon, b) or re.search(r'<ExtraFreeBonus>\s*<BonusType>%s</BonusType>' % bon, b) or re.search(r'<FreeBonuses>.*?<BonusType>%s</BonusType>' % bon, b, flags=re.S):
                    c = best.setdefault(bon, [])
                    c.append((int(x) if x.isdigit() else 999, tt.group(1), pt.group(1)))
for bon in sorted(best):
    print(bon, 'producers:', sorted(best[bon])[:4])
