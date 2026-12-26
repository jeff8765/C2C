# Civic changes of the AI players in a tapestry_ai.py run (lines "R7 G5 turn N player P (CIV): OPTION: A -> B").
#   python civic_flips.py <run> [<run> ...]
# Per run: revolutions and changes per player, changes per category, the pairs that went back and forth, and how
# many changes involve a new civic (HZ_).  Writes <run>\civic_changes.tsv.
import io, os, re, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
PAT = re.compile(r'^R7 G5 turn (\d+) player (\d+) \((\w+)\): (\w+): (\w+) -> (\w+)')
for run in sys.argv[1:]:
    d = os.path.join(HZ, 'bench', 'out', run)
    ch = []
    for l in io.open(os.path.join(d, 'bench.log'), encoding='latin-1'):
        m = PAT.match(l)
        if m:
            ch.append((int(m.group(1)), int(m.group(2)), m.group(3), m.group(4), m.group(5), m.group(6)))
    io.open(os.path.join(d, 'civic_changes.tsv'), 'w', newline='\n').write(
        'turn\tplayer\tciv\toption\tfrom\tto\n' + ''.join('%d\t%d\t%s\t%s\t%s\t%s\n' % c for c in ch))
    print('=== %s: %d civic changes' % (run, len(ch)))
    players = sorted(set((c[1], c[2]) for c in ch))
    for p, civ in players:
        mine = [c for c in ch if c[1] == p]
        turns = sorted(set(c[0] for c in mine))
        new = [c for c in mine if c[5].startswith('HZ_') or c[4].startswith('HZ_')]
        # a change A -> B that is undone (B -> A) within 5 turns
        back = []
        for k, c in enumerate(mine):
            for e in mine[:k]:
                if e[3] == c[3] and e[4] == c[5] and e[5] == c[4] and c[0] - e[0] <= 5:
                    back.append(c)
                    break
        win = max([len([t for t in turns if a <= t < a + 10]) for a in turns] or [0])
        print('  player %d %-12s changes %3d in %2d revolutions; most in 10 turns %d; undone within 5 turns %d (%d of them between two old civics); '
              'changes with a new civic %d' % (p, civ, len(mine), len(turns), win, len(back),
                                               len([b for b in back if not b[4].startswith('HZ_') and not b[5].startswith('HZ_')]), len(new)))
    opts = {}
    for c in ch:
        o = opts.setdefault(c[3], [0, 0])
        o[0] += 1
        if c[5].startswith('HZ_') or c[4].startswith('HZ_'):
            o[1] += 1
    print('  per category (all changes / with a new civic): ' + ', '.join('%s %d/%d' % (o, v[0], v[1]) for o, v in sorted(opts.items(), key=lambda kv: -kv[1][0])))
    pairs = {}
    for c in ch:
        key = (c[3],) + tuple(sorted((c[4], c[5])))
        pairs[key] = pairs.get(key, 0) + 1
    top = sorted(pairs.items(), key=lambda kv: -kv[1])[:14]
    print('  most frequent pairs (either direction, all players): ' + '; '.join('%s %s<>%s x%d' % (k[0], k[1], k[2], n) for k, n in top if n >= 3))
    # revolutions per 10-turn block, all players
    blocks = {}
    for p, civ in players:
        for t in sorted(set(c[0] for c in ch if c[1] == p)):
            blocks[t // 10] = blocks.get(t // 10, 0) + 1
    print('  revolutions per block of 10 turns (all players): ' + ', '.join('%d-%d: %d' % (b * 10, b * 10 + 9, n) for b, n in sorted(blocks.items())))
