# bq.py word [...]: building / unitcombat / specialist Types in the registry whose Type or name contains a word; shows state/dead
import csv, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
ws = [w.lower() for w in sys.argv[1:]]
for r in csv.DictReader(open(HZ + r'\content\r11\names_existing_r11.tsv', encoding='utf-8'), delimiter='\t'):
    if r['kind'] not in ('building', 'unitcombat', 'specialist', 'civic', 'promotion', 'tech', 'project', 'unit', 'improvement', 'bonus', 'civicoption'):
        continue
    s = (r['type'] + ' ' + r['name']).lower()
    if any(w in s for w in ws):
        print('%-10s %-50s %-34s %-8s %-6s %s %s' % (r['kind'], r['type'], r['name'][:34], r['source'][:8], r['state'][:6], r['tech'][:30], r['dead']))
