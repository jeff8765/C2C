# tq.py word [word ...]: live techs whose name or type contains any word (case-insensitive), with column / era
import csv, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
ws = [w.lower() for w in sys.argv[1:]]
rows = []
for r in csv.DictReader(open(HZ + r'\content\r11\scout\r11-scout-state\techs_live.tsv', encoding='utf-8'), delimiter='\t'):
    if r['dis'] == '1' or not r['x']:
        continue
    s = (r['type'] + ' ' + r['name']).lower()
    if any(w in s for w in ws):
        rows.append((int(r['x']), r['era'][:5], r['type'], r['name']))
for x in sorted(rows):
    print('%3d %-5s %-40s %s' % x)
