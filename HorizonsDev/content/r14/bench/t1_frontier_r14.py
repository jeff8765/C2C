"""T1 (r14-bench): the player's tech frontier in round 12's live grid and in round 14's grid (offline, read only).

    python -I t1_frontier_r14.py
Inputs: research/save_copy_r14/newest + save_r14.json (read_save.py), weave/grid_after.tsv (x_old = live r12 grid,
x_new = r14), TECH_PLAN_R14.tsv (round-14 rows, required_by edges), final/weave TX (cross-check).
"""
import json
import os
import re
import struct
import sys
from collections import defaultdict

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R14 = os.path.join(HZ, 'content', 'r14')
sys.path.insert(0, os.path.join(HZ, 'engine', 'savetools'))
import c2csave  # noqa: E402

SAVE = os.path.join(R14, 'research', 'save_copy_r14', 'newest.CivBeyondSwordSave')
SJSON = os.path.join(R14, 'research', 'save_copy_r14', 'save_r14.json')


def class_map(path, want):
    data = open(path, 'rb').read()
    head = data[:c2csave._body_start(data)]
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return []
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if ct == want and 0 < cnt < 20000:
            out = []
            p = at + 12
            for _ in range(cnt):
                n = struct.unpack_from('<i', head, p)[0]
                out.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            return out
        pos = at + 4


grid = {}
for i, line in enumerate(open(os.path.join(R14, 'weave', 'grid_after.tsv'), encoding='utf-8')):
    f = line.rstrip('\n').split('\t')
    if i == 0:
        continue
    grid[f[0]] = (int(f[1]) if f[1] not in ('', '-') else None, int(f[2]), int(f[3]))

plan = []
hdr = None
for line in open(os.path.join(R14, 'TECH_PLAN_R14.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if hdr is None:
        hdr = f
        continue
    plan.append(dict(zip(hdr, f)))
r14 = [r for r in plan if r.get('round') == '14']

# final TX: AndPreReqs per tech (cross-check of the weave edge as the game will read it)
tx = open(os.path.join(HZ, 'final', 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'), encoding='utf-8', errors='replace').read() if os.path.isfile(os.path.join(HZ, 'final', 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')) else ''

live = {}
for i, line in enumerate(open(os.path.join(R14, 'research', '_work_census', 'out', 'techs_live_r14.tsv'), encoding='utf-8')):
    f = line.rstrip('\n').split('\t')
    if i:
        live[f[3]] = int(f[0])
for t in list(grid):
    grid[t] = (live.get(t), grid[t][1], grid[t][2])
CP = json.load(open(os.path.join(R14, 'weave', 'out', 'core_patch_techs.json')))['techs']
S = json.load(open(SJSON))
cmap = class_map(SAVE, 10)
team0 = S['teams'][0]
has = set(cmap[i] for i, v in enumerate(team0['m_pabHasTech']['v']) if v)
prog = dict((cmap[i], v) for i, v in enumerate(team0['m_paiResearchProgress']['v']) if v)
pl0 = S['players'][0]
researching = [cmap[i] for i, v in enumerate(pl0['m_pabResearchingTech']['v']) if v] if 'm_pabResearchingTech' in pl0 else []
queue_keys = dict((k, v) for k, v in pl0.items() if k.startswith('m_researchQueue'))
turn = S['game']['CvGame::m_iElapsedGameTurns']

out = []
out.append('save sha1 = the round-13 copy; elapsed turns %d; team 0 has %d techs; class map %d techs' % (turn, len(has), len(cmap)))
out.append('researching (m_pabResearchingTech): %s' % researching)
out.append('research queue keys: %s' % json.dumps(queue_keys)[:400])
out.append('progress on unknown techs: %s' % dict((k, v) for k, v in prog.items() if k not in has))
nogrid = sorted(t for t in has if t not in grid)
out.append('known techs not in grid_after: %d %s' % (len(nogrid), nogrid[:5]))
kn = [t for t in has if t in grid]
hi_old = max(grid[t][0] for t in kn if grid[t][0] is not None)
hi_new = max(grid[t][1] for t in kn)
watch = set(has) | set(researching) | set(k for k in prog)
hi_old_w = max(grid[t][0] for t in watch if t in grid and grid[t][0] is not None)
hi_new_w = max(grid[t][1] for t in watch if t in grid)
out.append('frontier: highest KNOWN column r12 grid %d, r14 grid %d; known/researching/with progress: r12 %d, r14 %d'
           % (hi_old, hi_new, hi_old_w, hi_new_w))
top = sorted(watch, key=lambda t: -grid.get(t, (0, 0, 0))[1])[:6]
out.append('top techs: %s' % ['%s r12=%s r14=%s %s' % (t, grid[t][0], grid[t][1], 'K' if t in has else ('R' if t in researching else 'P')) for t in top if t in grid])

# round-14 techs: lowest r14 column, lowest LIVE column (x_new mapped back: the live column it sits after)
low = min(r14, key=lambda r: int(r['x_new']))
out.append('round-14 techs %d; lowest x_new %s (%s)' % (len(r14), low['x_new'], low['type']))
r14types = set(r['type'] for r in r14)
known_r14 = r14types & has
out.append('round-14 techs the player knows: %d' % len(known_r14))
# would any round-14 tech be researchable at once (all prereqs known)?
def prereqs(r):
    o = [x for x in r.get('or', '').split() if x]
    a = [x for x in r.get('and', '').split() if x]
    return o, a
one = []
for r in r14:
    o, a = prereqs(r)
    if all(p in has for p in a) and (not o or any(p in has for p in o)):
        one.append(r['type'])
out.append('round-14 techs researchable at once from the save: %d %s' % (len(one), one))

# the installed techs that gain a prerequisite (required_by edges)
gain = defaultdict(list)
for r in r14:
    for e in [x for x in r.get('required_by', '').split() if x]:
        tgt = e.split(':')[0]
        if tgt not in r14types:
            gain[tgt].append((r['type'], e.split(':', 1)[1] if ':' in e else ''))
nand = sum(1 for t in gain if any(not f.startswith('a=') for _, f in gain[t]))
nor = sum(1 for t in gain if all(f.startswith('a=') for _, f in gain[t]))
out.append('installed techs that gain a round-14 prerequisite: %d (AND gained: %d; OR alternative swapped: %d)' % (len(gain), nand, nor))
rows = []
bad = []
nok = 0
for t in sorted(gain, key=lambda t: (grid.get(t, (0, 0, 0))[1], t)):
    g = grid.get(t, (None, None, None))
    st = 'KNOWN' if t in has else ('RESEARCHING' if t in researching else ('PROGRESS %d' % prog[t] if t in prog else '-'))
    m = re.search(r'<Type>%s</Type>.*?</TechInfo>' % re.escape(t), tx, re.S)
    chk = []
    for p, f in gain[t]:
        if m:
            blk = m.group(0)
            sect = re.search(r'<OrPreReqs>.*?</OrPreReqs>', blk, re.S) if f.startswith('a=') else re.search(r'<AndPreReqs>.*?</AndPreReqs>', blk, re.S)
            ok = bool(sect) and ('>%s<' % p) in sect.group(0)
            chk.append('TX-%s:%s' % ('OR' if f.startswith('a=') else 'AND', 'Y' if ok else 'N'))
        else:
            key = 'or' if f.startswith('a=') else 'and'
            cp = CP.get(t, {}).get(key)
            ok = bool(cp) and p in cp[-1]
            chk.append('core-%s:%s' % (key.upper(), 'Y' if ok else 'N'))
        nok += ok
    rows.append('G\t%s\tr12col %s\tr14col %s\t%s\t%s\t%s' % (t, g[0], g[1], st, ' '.join('%s(%s)' % pf for pf in gain[t]), ' '.join(chk)))
    if st != '-':
        bad.append(t)
out.append('edges present in final TX / core patch as planned: %d of %d' % (nok, sum(len(v) for v in gain.values())))
out.append('of them at or below the frontier (known / researching / progress): %d %s' % (len(bad), bad))
out.append('lowest r14 column of a re-linked tech: %s' % min(grid[t][1] for t in gain if t in grid))
out += rows
txt = '\n'.join(out) + '\n'
open(os.path.join(R14, 'bench', 'runs', 't1_frontier.txt'), 'w', encoding='ascii', errors='replace').write(txt)
print(txt[:6000])
