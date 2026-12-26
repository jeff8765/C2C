import csv, os, sys
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8', errors='replace'), delimiter='\t'))
print(len(rows))
def gx(r):
    try: return int(r['EffGridX'])
    except: return -1
ww = [r for r in rows if r['Class'] == 'WW' and 86 <= gx(r) <= 100]
print('WW x86-100', len(ww))
for r in sorted(ww, key=lambda r: (gx(r), r['Type'])):
    print(r['Type'], '|', r['EnglishName'], '|', r['SubClass'], '|', r['EffTech'], r['EffGridX'], '|', r['iCost'], '|', r['Buildable'], r['EarthBuildable'], '|', os.path.basename(r['SourceFile'].replace(chr(92), '/')), '|', r['MapCategories'], '|', r['ObsoleteTech'])
