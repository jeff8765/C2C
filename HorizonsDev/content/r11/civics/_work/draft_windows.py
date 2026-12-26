# Window [lo, hi] of each draft tech from the live columns of its from/also (lo = max+1) and to (hi = min-1).
# Draft techs named as prerequisites of other draft techs are resolved iteratively (lo only).
import csv, re, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
col = {}
name = {}
for r in csv.DictReader(open(HZ + r'\content\r11\scout\r11-scout-state\techs_live.tsv', encoding='utf-8'), delimiter='\t'):
    if r['x'] and r['dis'] != '1':
        col[r['type']] = int(r['x'])
        name[r['type']] = r['name']
rows = list(csv.DictReader(open(HZ + r'\content\r11\TECH_DRAFT_R11.tsv', encoding='utf-8'), delimiter='\t'))
T = re.compile(r'\((TECH_[A-Z0-9_]+)\)')
win = {}
for it in range(5):
    for r in rows:
        f = T.findall(r['from']) + T.findall(r['also'])
        t = T.findall(r['to'])
        lo = max([col.get(x, win.get(x, (0, 0))[0]) for x in f] or [0]) + 1
        hi = min([col.get(x, 999) for x in t] or [999]) - 1
        win[r['type']] = (lo, hi)
out = open(sys.argv[1], 'w', encoding='utf-8')
for r in rows:
    lo, hi = win[r['type']]
    flag = '' if lo <= hi else ' !!'
    out.write('%-38s %-28s %-5s %-11s %3d-%3d%s  %s\n' % (r['type'], r['name'][:28], r['priority'][:5], r['era'][:11], lo, hi, flag, r['thread']))
if len(sys.argv) > 2:
    for q in sys.argv[2:]:
        print(q, col.get(q), name.get(q))
