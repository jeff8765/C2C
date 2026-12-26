# Look for each planned civic name (and Urbanism) in the scouts' candidate files, the draft and the scout pages (proposals that may become names)
import csv, glob, os, re
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
plan = list(csv.DictReader(open(HZ + r'\content\r11\civics\CIVICS_PLAN_R11.tsv', encoding='utf-8'), delimiter='\t'))
names = [r['name'] for r in plan] + ['Urbanism', 'Family', 'Doctrine']
files = glob.glob(HZ + r'\content\r11\scout\candidates_*.tsv') + [HZ + r'\content\r11\TECH_DRAFT_R11.tsv'] + glob.glob(HZ + r'\content\r11\scout\*.md')
texts = {f: open(f, encoding='utf-8').read().lower() for f in files}
for n in names:
    hits = []
    for f, t in texts.items():
        k = t.count(n.lower())
        if k:
            hits.append('%s:%d' % (os.path.basename(f), k))
    if hits:
        print('%-28s %s' % (n, ' '.join(hits)))
