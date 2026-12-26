# Round 9 bench (r9-bench, 2026-11-16): tables of Stage 2 from the runs' mega_snapshots.tsv (firmament_mega.py).
#   python mega_report.py            prints markdown for bench\FIRMAMENT_TESTS.md
import io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'out')
# what slots_check_r9.py section 5 predicts (staged files, 2026-11-16): r9 / live of the flat sums and of the percents
PRED = {   # (r9 / live at 340 citizens, r9 / live of the percent modifiers) as printed by section 5
    'cislunar': {'research': ('0.30', '0.29'), 'gold': ('0.21', '0.22'), 'production': ('0.24', '0.07'), 'culture': ('0.59', '4.07'),
                 'espionage': ('1.23', '-'), 'happiness': ('1.16', '-'), 'health': ('0.66', '-'), 'defence': ('0.32', '-'), 'food': ('0.01', '0.00')},
    'deep': {'research': ('0.06', '0.28'), 'gold': ('0.47', '0.30'), 'production': ('0.21', '0.09'), 'culture': ('0.62', '3.73'),
             'espionage': ('0.88', '-'), 'happiness': ('1.51', '-'), 'health': ('1.05', '-'), 'defence': ('0.89', '-'), 'food': ('0.01', '-')},
}


def read(run):
    p = os.path.join(OUT, run, 'mega_snapshots.tsv')
    if not os.path.isfile(p):
        return []
    lines = io.open(p, encoding='latin-1').read().splitlines()
    head = lines[0].split('\t')
    out = []
    for l in lines[1:]:
        v = l.split('\t')
        d = dict(zip(head, v))
        for k in list(d):
            if k != 'tag':
                d[k] = int(d[k])
        out.append(d)
    return out


def r(a, b):
    return '%.2f' % (float(b) / a) if a else '-'


def mega(run, key):
    s = read(run)
    s0 = [x for x in s if ' S0 ' in x['tag']][0]
    s1 = [x for x in s if ' S1 ' in x['tag']][0]
    s2 = [x for x in s if ' S2 ' in x['tag']][0]
    rows = [('food', 'food', None), ('production', 'prod', None), ('research', 'research', 'bresearch'), ('gold', 'gold', 'bgold'),
            ('culture', 'culture', 'bculture'), ('espionage', 'espionage', 'bespionage'), ('happiness', 'happy', None),
            ('health', 'health', None), ('maintenance (gold)', 'maint', None), ('defence (percent)', 'def', None),
            ('espionage defence (percent)', 'espdef', None), ('buildings', 'nb', None)]
    print('| %s, 340 citizens | before (S1) | after (S2) | after / before | live late adds (S0->S1) | round 9 adds (S1->S2) | r9 / live in the game | r9 / live predicted (flat; percent) |' % key)
    print('|---|---|---|---|---|---|---|---|')
    pk = 'cislunar' if key.startswith('cis') else 'deep'
    for name, k, bk in rows:
        a, b, z = s1[k], s2[k], s0[k]
        if k == 'maint':
            a, b, z = a / 100.0, b / 100.0, z / 100.0
        pred = PRED[pk].get(name.replace(' (percent)', ''))
        ptxt = '-'
        if pred:
            ptxt = '%s; %s' % pred
        fmt = '%.0f' if k == 'maint' else '%d'
        print(('| %s | ' + fmt + ' | ' + fmt + ' | %s | %+' + fmt[1:] + ' | %+' + fmt[1:] + ' | %s | %s |') % (name, a, b, r(a, b), a - z, b - a, r(a - z, b - a), ptxt))
        if bk:
            mk = 'm' + bk[1:]
            print('| %s: base before modifiers | %d | %d | %s | %+d | %+d | %s | |' % (name, s1[bk], s2[bk], r(s1[bk], s2[bk]), s1[bk] - s0[bk], s2[bk] - s1[bk],
                  r(s1[bk] - s0[bk], s2[bk] - s1[bk])))
            print('| %s: modifier (percent) | %d | %d | | %+d | %+d | %s | |' % (name, s1[mk], s2[mk], s1[mk] - s0[mk], s2[mk] - s1[mk], r(s1[mk] - s0[mk], s2[mk] - s1[mk])))
    print('| production: modifier (percent) | %d | %d | | %+d | %+d | %s | |' % (s1['prodmod'], s2['prodmod'], s1['prodmod'] - s0['prodmod'], s2['prodmod'] - s1['prodmod'],
          r(s1['prodmod'] - s0['prodmod'], s2['prodmod'] - s1['prodmod'])))
    print('| unhappy / sick (unchanged) | %d / %d | %d / %d | | | | | |' % (s1['unhappy'], s1['sick'], s2['unhappy'], s2['sick']))
    print('')


def eras(prefix='r9s2_era'):
    print('| stage | live buildings | + round 9 | food ceiling before -> after | happiness ceiling before -> after | binding | at the before ceiling: happy - unhappy | production / research / gold / culture at the ceiling, before -> after |')
    print('|---|---|---|---|---|---|---|---|')
    for k in (1, 2, 3, 4):
        run = '%s%d' % (prefix, k)
        p = os.path.join(OUT, run, 'bench.log')
        if not os.path.isfile(p):
            continue
        t = io.open(p, encoding='latin-1').read()
        m = re.search(r'R9 ERA ([^\n]+?): (\d+) live buildings, then (\d+) of round 9 .*?food ceiling (\d+) -> (\d+) .*?happiness ceiling (\d+) -> (\d+) .*?binding: (\w+) before, (\w+) after; at (\d+) citizens happy-unhappy ([+-]\d+) -> ([+-]\d+)', t)
        if not m:
            print('| %s | (no result) |' % run)
            continue
        s = read(run)
        b = [x for x in s if ' before ' in x['tag']][0]
        a = [x for x in s if 'after (+ round 9)' in x['tag']][0]
        hb = m.group(6) if int(m.group(6)) < 1000 else '>= 1000'
        ha = m.group(7) if int(m.group(7)) < 1000 else '>= 1000'
        print('| %s | %s | %s | %s -> %s (%+d) | %s -> %s | %s / %s | %s -> %s | %d / %d / %d / %d -> %d / %d / %d / %d |' % (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5),
              int(m.group(5)) - int(m.group(4)), hb, ha, m.group(8), m.group(9), m.group(11), m.group(12), b['prod'], b['research'], b['gold'], b['culture'],
              a['prod'], a['research'], a['gold'], a['culture']))
    print('')


if __name__ == '__main__':
    for run, key in (('r9s2_cis', 'cislunar'), ('r9s2_sol', 'deep space (inner solar system)')):
        if read(run):
            mega(run, key)
    eras()
    eras('r9s2_r3era')
