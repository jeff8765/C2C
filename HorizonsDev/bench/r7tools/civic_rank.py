# How the AI rates the new civics against the old ones of the same category (run A: the test civilization with every
# technology and two cities; CyPlayer.AI_civicValue).  Reads bench\out\<run>\civic_ai.tsv, writes civic_rank.tsv
# beside it and prints one line per category.
import io, os, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
run = sys.argv[1] if len(sys.argv) > 1 else 'r7a'
d = os.path.join(HZ, 'bench', 'out', run)
rows = io.open(os.path.join(d, 'civic_ai.tsv'), encoding='latin-1').read().split('\n')
head = rows[0].split('\t')
cs = [dict(zip(head, r.split('\t'))) for r in rows[1:] if r.strip()]
by = {}
for c in cs:
    by.setdefault(c['option'], []).append(c)
out = ['option\trank\tof\ttype\tnew\ttech_x\tupkeep\tai_value']
top_new = 0
print('%-12s %3s  %-34s %9s   %-34s %9s  %s' % ('category', 'n', 'best old civic', 'AI value', 'best new civic', 'AI value', 'ranks of the new civics'))
for o in sorted(by, key=lambda o: min(cs.index(c) for c in by[o])):
    L = sorted(by[o], key=lambda c: -int(c['ai_value']))
    for k, c in enumerate(L):
        out.append('%s\t%d\t%d\t%s\t%s\t%s\t%s\t%s' % (o, k + 1, len(L), c['type'], c['new'], c['tech_x'], c['upkeep'], c['ai_value']))
    old = [c for c in L if c['new'] == '0']
    new = [c for c in L if c['new'] == '1' and c['tech'] != 'NONE(-1)']
    ranks = [str(L.index(c) + 1) for c in new]
    if new and L[0]['new'] == '1':
        top_new += 1
    bo = old[0] if old else {'type': '-', 'ai_value': '0'}
    bn = new[0] if new else {'type': '-', 'ai_value': '0'}
    print('%-12s %3d  %-34s %9s   %-34s %9s  %s' % (o.replace('CIVICOPTION_', '')[:12], len(L), bo['type'].replace('CIVIC_', '')[:34], bo['ai_value'],
                                                bn['type'].replace('CIVIC_', '')[:34], bn['ai_value'], ' '.join(ranks)))
io.open(os.path.join(d, 'civic_rank.tsv'), 'w', newline='\n').write('\n'.join(out) + '\n')
vals = sorted(int(c['ai_value']) for c in cs if c['new'] == '1' and c['tech'] != 'NONE(-1)')
olds = sorted(int(c['ai_value']) for c in cs if c['new'] == '0')
print('categories whose top-rated civic is a new one: %d of %d' % (top_new, len(by)))
print('AI value of the 68 new civics: min %d, median %d, max %d; of the %d old civics: min %d, median %d, max %d' % (
    vals[0], vals[len(vals) // 2], vals[-1], len(olds), olds[0], olds[len(olds) // 2], olds[-1]))
