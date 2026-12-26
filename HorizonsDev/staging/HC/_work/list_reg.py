import csv, sys, os
rows = list(csv.DictReader(open('survey/buildings_all.tsv', encoding='utf-8'), delimiter='\t'))
lo, hi = int(sys.argv[1]), int(sys.argv[2])
cls = sys.argv[3] if len(sys.argv) > 3 else 'REG'
sel = [r for r in rows if r['Class'] == cls and r['Buildable'] == '1' and r['EarthBuildable'] == '1' and r['EffGridX'] and lo <= int(r['EffGridX']) <= hi]
sel.sort(key=lambda r: (int(r['EffGridX']), r['EffTech'], r['Type']))
for r in sel:
    src = r['SourceFile'].replace('/', os.sep).split(os.sep)[-1].replace('_CIV4BuildingInfos.xml', '')
    print('%s\t%s\t%s\tx%s\t%s\tobs=%s\t%s\t%s' % (r['Type'], r['EnglishName'].encode('ascii', 'replace').decode(), r['EffTech'], r['EffGridX'], r['iCost'], r['ObsoleteTech'], r['SubClass'], src))
