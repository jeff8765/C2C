"""T12 (r14-bench, 2026-12-06): the engine's city-AI log (BBAI.log) of two runs, rebuilt17 against rebuilt18.

    python -I t12_log.py values <run17> <run18> <cityA> <cityC>     (a)3 / (a)4: NEW-game runs of r14_T12_values.py
    python -I t12_log.py game <run17> <run18>                        (a)1 / (a)2 / (f): save runs of r14_T12_game.py

BBAI.log is written only when the game ends, so it cannot be cut by size at turn starts:
  values: stages = city A's choices (one per turn: its queue is emptied every turn); the boundary between two stages is
          the midpoint between two of A's choice times
  game:   the first turn = every line before the first time gap of > 2.5 s after the last city of the start has
          chosen ... too fragile: instead the first turn is cut at the second 'Begin best tech evaluation' of player 0
          is not logged either; we use the turn markers the scenario writes to bench.log through mark() (game time)
          -> cut by the first 'pushes production' of each city: a city's FIRST choice block in the run = turn 1
          (every queue was emptied at the start, so every city chooses in turn 1)
Records: (time, city, building description, flags, base value, final value); final = the next 'final value' line.
"""
import collections
import os
import re
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
OUT = os.path.join(HZ, 'content', 'r14', 'bench', 'runs')
RV = re.compile(r'^\[([\d.]+)\] City (.+?) base value for (.+) \(flags ([0-9a-f]+)\)=(-?\d+)$')
RF = re.compile(r'^\[([\d.]+)\]\s+final value (-?\d+)$')
RP = re.compile(r'^\[([\d.]+)\]\s+City (.+?) pushes production of (building|unit) (.+?)( with UNITAI .*)?$')


def parse(run):
    recs = []
    pushes = []
    last = None
    for line in open(os.path.join(HZ, 'bench', 'out', run, 'logs', 'BBAI.log'), encoding='latin-1', errors='replace'):
        line = line.rstrip('\r\n')
        m = RV.match(line)
        if m:
            last = [float(m.group(1)), m.group(2), m.group(3), m.group(4), int(m.group(5)), None]
            recs.append(last)
            continue
        m = RF.match(line)
        if m and last is not None and last[5] is None:
            last[5] = int(m.group(2))
            continue
        m = RP.match(line)
        if m:
            pushes.append((float(m.group(1)), m.group(2), m.group(3), m.group(4)))
    return recs, pushes


def clusters(times, gap=1.0):
    out = []
    for t in sorted(times):
        if not out or t - out[-1][-1] > gap:
            out.append([t])
        else:
            out[-1].append(t)
    return [c[0] for c in out]


def values(r17, r18, ca, cc):
    want = ['Land Registry Court', 'National Standards Laboratory', 'National Bibliographic Centre', 'Madison Avenue',
            'European Extremely Large Telescope', "Notary's Office", 'Cadastral Office', 'Parcel Map Office', 'Market']
    res = {}
    lines = []
    w = lines.append
    for tag, run in (('rebuilt17', r17), ('rebuilt18', r18)):
        recs, pushes = parse(run)
        ch = clusters([p[0] for p in pushes if p[1] == ca])
        bounds = [(ch[i] + ch[i + 1]) / 2.0 for i in range(len(ch) - 1)]
        w('# %s %s: %d value lines, %d pushes; %s choices at %s' % (tag, run, len(recs), len(pushes), ca, ['%.1f' % t for t in ch]))
        for p in pushes:
            if p[1] in (ca, cc):
                st = 1 + sum(1 for b in bounds if p[0] > b)
                w('  stage %d %s pushes %s %s' % (st, p[1], p[2], p[3]))
        for r in recs:
            if r[1] not in (ca, cc) or r[2] not in want:
                continue
            st = 1 + sum(1 for b in bounds if r[0] > b)
            res.setdefault((st, r[1], r[2], r[3]), {})[tag] = (r[4], r[5])
    w('')
    w('stage\tcity\tbuilding\tflags\tbase17\tfinal17\tbase18\tfinal18\tdiff_base')
    for k in sorted(res):
        a = res[k].get('rebuilt17', (None, None))
        b = res[k].get('rebuilt18', (None, None))
        d = (b[0] - a[0]) if a[0] is not None and b[0] is not None else ''
        w('%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s' % (k[0], k[1], k[2], k[3], a[0], a[1], b[0], b[1], d))
    txt = '\n'.join(lines)
    print(txt)
    open(os.path.join(OUT, 't12_values_%s_%s.txt' % (r17, r18)), 'w', encoding='utf-8').write(txt + '\n')


def game(r17, r18, meta=None):
    meta = meta or r17
    # building description -> type; carriers (GBEC sources) and their targets
    ty = {}
    lim = {}
    for l in open(os.path.join(HZ, 'bench', 'out', meta, 'btypes.tsv'), encoding='latin-1'):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 4:
            ty.setdefault(x[1], x[0])
            lim[x[0]] = int(x[2]) > 0 or int(x[3]) > 0
    src = set()
    tgt = set()
    for l in open(os.path.join(HZ, 'bench', 'out', meta, 'gbec.tsv'), encoding='latin-1'):
        s, t, c, v = l.rstrip('\n').split('\t')
        src.add(s)
        tgt.add(t)
    lines = []
    w = lines.append
    first = {}
    allrecs = {}
    for tag, run in (('rebuilt17', r17), ('rebuilt18', r18)):
        recs, pushes = parse(run)
        allrecs[tag] = (recs, pushes)
        # a city's first choice block: its value lines up to and including its first push cluster
        fp = {}
        for p in pushes:
            fp.setdefault(p[1], p[0])
        s = collections.Counter()
        for r in recs:
            if r[1] in fp and r[0] <= fp[r[1]] + 0.01:
                s[(r[1], r[2], r[3], r[4], r[5])] += 1
        first[tag] = s
        w('# %s %s: %d value lines, %d pushes, %d cities chose; first-turn value lines %d' % (tag, run, len(recs), len(pushes), len(fp), sum(s.values())))
    a, b = first['rebuilt17'], first['rebuilt18']
    cities = set(k[0] for k in a) & set(k[0] for k in b)

    def kind(desc):
        t = ty.get(desc, '?')
        if t in src:
            return 'carrier'
        if t in tgt:
            return 'target'
        return 'other'
    for name in ('other', 'target', 'carrier'):
        A = collections.Counter({k: v for k, v in a.items() if k[0] in cities and kind(k[1]) == name})
        Bq = collections.Counter({k: v for k, v in b.items() if k[0] in cities and kind(k[1]) == name})
        w('first turn, %d cities in both, %s buildings: lines %d / %d, only rebuilt17 %d, only rebuilt18 %d' % (len(cities), name, sum(A.values()), sum(Bq.values()),
                                                                                                         sum((A - Bq).values()), sum((Bq - A).values())))
        if name == 'other':
            for k in list((A - Bq).elements())[:15]:
                w('   only17 %s' % (k,))
            for k in list((Bq - A).elements())[:15]:
                w('   only18 %s' % (k,))
    # carriers and targets: paired comparison (city, building, flags) -> base / final
    def pair(cnt):
        d = {}
        for k in cnt:
            d.setdefault((k[0], k[1], k[2]), []).append((k[3], k[4]))
        return d
    pa, pb = pair(a), pair(b)
    w('')
    w('first turn, carriers and targets valued in both runs (city, building, flags: rebuilt17 base/final -> rebuilt18 base/final):')
    up = down = same = 0
    rows = []
    for k in sorted(set(pa) & set(pb)):
        if kind(k[1]) == 'other':
            continue
        va, vb = pa[k][0], pb[k][0]
        if vb[0] > va[0]:
            up += 1
        elif vb[0] < va[0]:
            down += 1
        else:
            same += 1
        rows.append('  %s | %s | %s | %s %s | %s/%s -> %s/%s' % (k[0], k[1], k[2], kind(k[1]), 'limited' if lim.get(ty.get(k[1], ''), False) else '', va[0], va[1], vb[0], vb[1]))
    w('  base value higher in rebuilt18: %d, lower: %d, equal: %d' % (up, down, same))
    lines += rows[:80]
    # (f): every rebuilt18 value line of a limited-wonder carrier over the whole run, against the city's choice
    w('')
    recs, pushes = allrecs['rebuilt18']
    cv = [r for r in recs if kind(r[2]) == 'carrier' and lim.get(ty.get(r[2], ''), False) and r[5] is not None]
    w('(f) rebuilt18, whole run: %d value lines of limited-wonder carriers (%d positive, %d negative, %d zero)' % (len(cv), sum(1 for r in cv if r[5] > 0),
                                                                                                         sum(1 for r in cv if r[5] < 0), sum(1 for r in cv if r[5] == 0)))
    recs17, pushes17 = allrecs['rebuilt17']
    cv17 = [r for r in recs17 if kind(r[2]) == 'carrier' and lim.get(ty.get(r[2], ''), False) and r[5] is not None]
    w('(f) rebuilt17, whole run: %d value lines of limited-wonder carriers (%d positive, %d negative, %d zero)' % (len(cv17), sum(1 for r in cv17 if r[5] > 0),
                                                                                                         sum(1 for r in cv17 if r[5] < 0), sum(1 for r in cv17 if r[5] == 0)))
    for tag, rr, pp in (('rebuilt17', recs17, pushes17), ('rebuilt18', recs, pushes)):
        c = [r for r in rr if kind(r[2]) == 'carrier' and lim.get(ty.get(r[2], ''), False) and r[5] is not None]
        c.sort(key=lambda r: r[5])
        # the call's best value: the highest final value of the same city and flags within 0.05 s
        def best(r):
            vals = [x[5] for x in rr if x[1] == r[1] and x[3] == r[3] and abs(x[0] - r[0]) < 0.05 and x[5] is not None]
            top = max(vals) if vals else None
            ch = [p for p in pp if p[1] == r[1] and 0 <= p[0] - r[0] < 1.0]
            return top, (ch[0][3] if ch else '-')
        w('  %s: 8 smallest' % tag)
        for r in c[:8]:
            top, ch = best(r)
            w('    %s | %s | flags %s | final %d | best in the call %s | next choice %s' % (r[1], r[2], r[3], r[5], top, ch))
        w('  %s: 8 largest' % tag)
        for r in c[-8:]:
            top, ch = best(r)
            w('    %s | %s | flags %s | final %d | best in the call %s | next choice %s' % (r[1], r[2], r[3], r[5], top, ch))
        chosen = [p for p in pp if p[2] == 'building' and kind(p[3]) == 'carrier']
        w('  %s: carrier pushes %d: %s' % (tag, len(chosen), collections.Counter(p[3] for p in chosen).most_common(12)))
    txt = '\n'.join(lines)
    print(txt)
    open(os.path.join(OUT, 't12_game_%s_%s.txt' % (r17, r18)), 'w', encoding='utf-8').write(txt + '\n')


if sys.argv[1] == 'values':
    values(*sys.argv[2:6])
else:
    game(*sys.argv[2:5])
