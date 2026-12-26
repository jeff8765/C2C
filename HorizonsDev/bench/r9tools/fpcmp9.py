# Round 9 bench (r9-bench, 2026-11-16): the state digests of two runs of the player's save (ab.py ctl:fingerprint=2),
# compared field by field - as r8tools\fpcmp.py, but the two fields "can construct" (count, hash) are reported apart:
# round 9 adds buildings a city can build, so they must differ where an orbital city meets a round-9 building.
#   python fpcmp9.py <run without round 9> <run with round 9>
import io, os, re, sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')
NAMES = ['id', 'x', 'y', 'pop', 'food', 'prodprogress', 'culture', 'y_food', 'y_prod', 'y_comm', 'gold', 'research', 'culture_rate', 'espionage',
         'happy', 'unhappy', 'health', 'sick', 'nbuildings', 'maintenance', 'gpp', 'production_name', 'nbonus', 'bonus_hash', 'has', 'active', 'active_hash',
         'can', 'can_hash']


def load(run):
    log = io.open(os.path.join(OUT, run, 'bench.log'), encoding='latin-1').read()
    log = log.split('START LOAD', 1)[1] if 'START LOAD' in log else log
    fps = []
    for l in log.splitlines():
        if l.startswith('FP '):
            fps.append(re.sub(r' \([\d.]+ s\)$', '', l))
            if re.match(r'FP t\d+ player=0 ', l):
                break
    tags = set(l.split()[1] for l in fps)
    rows = []
    for l in io.open(os.path.join(OUT, run, 'bench.log.cities.tsv'), encoding='latin-1').read().splitlines():
        v = l.split('\t')
        if v[0] in tags:
            rows.append(v)
    return fps, rows


def main():
    a, b = sys.argv[1], sys.argv[2]
    fa, ra = load(a)
    fb, rb = load(b)
    strip = lambda l: re.sub(r'hash=\w+ ', '', l)
    pdiff = [(x, y) for x, y in zip(fa, fb) if strip(x) != strip(y)]
    print('player lines: %d / %d; differing outside the hash: %d' % (len(fa), len(fb), len(pdiff)))
    for x, y in pdiff[:8]:
        print('  A ' + x[:200])
        print('  B ' + y[:200])
    print('city rows: %d / %d' % (len(ra), len(rb)))
    other = []
    can = []
    for x, y in zip(ra, rb):
        for k in range(2, min(len(x), len(y))):
            if x[k] != y[k]:
                nm = NAMES[k - 2] if k - 2 < len(NAMES) else str(k)
                if nm in ('can', 'can_hash'):
                    if nm == 'can':
                        can.append((x[0], x[1], x[2], int(y[k]) - int(x[k])))
                else:
                    other.append((x[0], x[1], x[2], nm, x[k], y[k]))
    print('fields other than "can construct" that differ: %d %s' % (len(other), other[:12]))
    print('city rows whose "can construct" count differs: %d (by tag: %s); changes %s' % (len(can), sorted(set(c[0] for c in can)),
          sorted(set(c[3] for c in can))))
    print('VERDICT %s' % ('PASS' if not other and not pdiff and len(ra) == len(rb) else 'DIFFERENT'))


if __name__ == '__main__':
    main()
