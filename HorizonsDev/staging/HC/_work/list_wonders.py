import csv, sys
rows = list(csv.DictReader(open('survey/buildings_all.tsv', encoding='utf-8'), delimiter='\t'))
print(len(rows))
print(list(rows[0].keys()))
for era in ('CLASSICAL','MEDIEVAL'):
    print('=====', era, 'WW (GreatWonders file, buildable)')
    sel = [r for r in rows if r['Class']=='WW' and r['EffEra'].upper().endswith(era) and 'GreatWonders' in r['SourceFile'] and r['Buildable']=='1']
    sel.sort(key=lambda r:(int(r['EffGridX'] or 0), r['Type']))
    for r in sel:
        print('%s\t%s\t%s\tx%s\t%s\tobs=%s\trel=%s' % (r['Type'], r['EnglishName'], r['EffTech'], r['EffGridX'], r['iCost'], r['ObsoleteTech'], r['PrereqReligion'] or r['ReligionType'] or r['StateReligion']))
