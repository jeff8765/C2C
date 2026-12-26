import csv, sys, os
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
out = []
for r in rows:
    era = r['TechEra'] or r['EffEra']
    if era != 'PREHISTORIC':
        continue
    f = os.path.basename(r['SourceFile']).replace('_CIV4BuildingInfos.xml', '')
    x = r['TechGridX'] or r['EffGridX']
    out.append((r['Class'], int(x or 0), r['Type'], r['EnglishName'], r['SubClass'], r['PrereqTech'] or ('~' + r['EffTech']), r['iCost'], r['Buildable'], r['ObsoleteTech'], r['bAutoBuild'], f, r['SpecialBuildingType']))
out.sort()
with open(os.path.join(S, 'staging', 'HP', '_work', 'prehistoric.tsv'), 'w', encoding='utf-8') as fh:
    for o in out:
        fh.write('\t'.join(str(v) for v in o) + '\n')
print(len(out))
import collections
print(collections.Counter(o[0] for o in out))
