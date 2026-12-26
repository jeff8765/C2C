# Compact list of TECH_DRAFT_R11.tsv rows: batch thread priority type name era | from | also | to
import csv, sys
R11 = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r11"
out = open(sys.argv[1], 'w', encoding='utf-8')
for r in csv.DictReader(open(R11 + r'\TECH_DRAFT_R11.tsv', encoding='utf-8'), delimiter='\t'):
    out.write('%s %-12s %-5s %-38s %-30s %-11s | %s | %s | %s\n' % (r['batch'], r['thread'][:12], r['priority'][:5], r['type'], r['name'][:30], r['era'][:11],
              r['from'][:60], r['also'][:60], r['to'][:70]))
