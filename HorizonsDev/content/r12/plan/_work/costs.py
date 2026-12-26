"""r12-design: live column -> cost_col -> house-rule costs, with the live World Wonder costs of that column.
python -I costs.py [cols...]   (no args: writes cost_by_col.tsv for columns 25-181)
cost_col: an inserted column takes after_old_col (content\r11\weave\columns.tsv); any other live column x is old column
x - (number of inserted columns left of x).  Rule (HZ\survey\house_cost_rule.txt): REG, NW x2, WW x6, project x8."""
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
HERE = os.path.dirname(os.path.abspath(__file__))
ins = {}
for i, l in enumerate(open(os.path.join(HZ, 'content', 'r11', 'weave', 'columns.tsv'), encoding='utf-8')):
    if i == 0:
        continue
    p = l.rstrip('\n').split('\t')
    ins[int(p[1])] = int(p[0])
base = {}
for l in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    if len(p) >= 6 and p[0].isdigit():
        base[int(p[0])] = (p[1], int(p[2]))
ww = {}
for i, l in enumerate(open(os.path.join(HERE, 'ww_by_col.tsv'), encoding='utf-8')):
    if i == 0:
        continue
    p = l.rstrip('\n').split('\t')
    ww[int(p[0])] = p


def cost_col(x):
    if x in ins:
        return ins[x]
    return x - sum(1 for k in ins if k < x)


def row(x):
    cc = cost_col(x)
    era, b = base.get(cc, ('?', 0))
    w = ww.get(x, [''] * 8)
    return (x, cc, era, b, 2 * b, 6 * b, 8 * b, w[1], w[2], w[7][:90])


head = ['col', 'cost_col', 'era_of_cost_col', 'REG', 'NW', 'WW', 'PROJECT', 'n_live_ww', 'median_live_ww_cost', 'live_ww_examples']
if len(sys.argv) > 1:
    for a in sys.argv[1:]:
        print('\t'.join(str(v) for v in row(int(a))))
else:
    with open(os.path.join(HERE, 'cost_by_col.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(head) + '\n')
        for x in range(25, 182):
            f.write('\t'.join(str(v) for v in row(x)) + '\n')
    print('cost_by_col.tsv')
