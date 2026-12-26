# Round 8, Stage 0 (bench owner): compare the state digests of two bench runs, as engine\verify_dll.py does, but
# between any two runs (verify_dll.py always compares against the cached reference of the ORIGINAL DLL, which cannot
# load today's XML: it does not know AUTOMATE_PERFORM).
#   python fpcmp.py fp  <runA> <runB>     the "FP ..." lines of bench\out\<run>\bench.log and the city rows of
#                                         bench.log.cities.tsv, from the load up to and including the first
#                                         "FP t<turn> player=0" line (what a run may do after that is not compared)
#   python fpcmp.py det <runA> <runB>     the per-turn "T <turn> ... fp=..." lines of two new-game runs (time removed)
# Prints PASS / DIFFERENT with the first difference; exit code 0 = identical.
import io, os, re, sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')


def fp(name):
    log = os.path.join(OUT, name, 'bench.log')
    txt = io.open(log, encoding='latin-1').read()
    txt = txt.split('START LOAD', 1)[1] if 'START LOAD' in txt else txt
    lines = []
    for l in txt.splitlines():
        if l.startswith('FP '):
            lines.append(re.sub(r' \([\d.]+ s\)$', '', l))
            if re.match(r'FP t\d+ player=0 ', l):
                break
    tags = set(l.split()[1] for l in lines)
    rows = []
    tsv = os.path.join(OUT, name, 'bench.log.cities.tsv')
    if os.path.isfile(tsv):
        for l in io.open(tsv, encoding='latin-1').read().splitlines():
            if l.split('\t', 1)[0] in tags:
                rows.append(l)
    return lines, rows


def det(name):
    log = os.path.join(OUT, name, 'bench.log')
    txt = io.open(log, encoding='latin-1').read()
    if '\nDONE' not in txt:
        return None
    return [re.sub(r'^T (\d+) [\d.]+ ', r'T \1 ', l) for l in txt.splitlines() if l.startswith('T ')]


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, x, y
    if len(a) != len(b):
        return min(len(a), len(b)), '(%d lines)' % len(a), '(%d lines)' % len(b)
    return None


def main():
    mode, a, b = sys.argv[1:4]
    if mode == 'fp':
        la, ra = fp(a)
        lb, rb = fp(b)
        d1 = first_diff(la, lb)
        d2 = first_diff(ra, rb)
        ok = bool(la) and d1 is None and d2 is None
        print('%s  fp %s vs %s: %d / %d digest lines (last: %s), %d / %d city rows' % (
            'PASS' if ok else 'DIFFERENT', a, b, len(la), len(lb), (la[-1].split(' hash')[0] if la else '-'), len(ra), len(rb)))
        if d1:
            print('  first digest difference at line %d:\n    %s\n    %s' % d1)
        if d2:
            print('  first city-row difference at row %d:\n    %s\n    %s' % (d2[0], d2[1][:300], d2[2][:300]))
            n = sum(1 for x, y in zip(ra, rb) if x != y)
            print('  city rows that differ: %d' % n)
    else:
        la, lb = det(a), det(b)
        if la is None or lb is None:
            print('DIFFERENT  det %s vs %s: a run did not finish (%s / %s)' % (a, b, la is not None, lb is not None))
            return 1
        d = first_diff(la, lb)
        ok = bool(la) and d is None
        print('%s  det %s vs %s: %d / %d turn lines' % ('PASS' if ok else 'DIFFERENT', a, b, len(la), len(lb)))
        if d:
            print('  first difference at line %d:\n    %s\n    %s' % d)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
