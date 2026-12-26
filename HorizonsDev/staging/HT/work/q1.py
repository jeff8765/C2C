import csv, sys, io, os, collections
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
rows = list(csv.DictReader(io.open(os.path.join(S, "survey", "buildings_all.tsv"), encoding='utf-8'), delimiter='\t'))
print(len(rows))
out = io.open(os.path.join(S, "staging", "HT", "work", "atomic_list.txt"), 'w', encoding='utf-8')


def gx(r):
    try:
        return int(r['EffGridX'] or r['TechGridX'] or -1)
    except Exception:
        return -1


sel = [r for r in rows if 69 <= gx(r) <= 87 and r['EarthBuildable'] == '1' and r['Buildable'] == '1']
sel.sort(key=lambda r: (r['Class'], gx(r), r['Type']))
for r in sel:
    out.write('\t'.join([r['Class'], r['SubClass'], str(gx(r)), r['EffTech'] or r['PrereqTech'], r['iCost'], r['Type'], r['EnglishName'], r['ObsoleteTech'], os.path.basename(r['SourceFile'].replace('\\', '/'))]) + '\n')
out.close()
c = collections.Counter((r['Class'], r['SubClass']) for r in sel)
print(c)
