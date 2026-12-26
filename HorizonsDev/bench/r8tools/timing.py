# Round 8 bench owner: timings of ab.py runs on the player's save, read from bench\out\<run>\bench.log.
#   python timing.py <run> [<run> ...]
# For each run: "P 0 end" (player 0's turn processing, the big-save benchmark), the AI players' turn processing of the
# loaded turn, the wall time from the end of the load to "P 0 end", the game turns (T lines) if any, and the PC load
# while the run was going (runs\load.log lines between the run's start and end in runs\batch.log).
import io, os, re, sys
R = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(R), 'out')


def window(run):
    """(start, end) HH:MM:SS of the run from batch.log, or None"""
    key = None
    st = en = None
    p = os.path.join(R, 'runs', 'batch.log')
    if not os.path.isfile(p):
        return None
    for l in io.open(p, encoding='latin-1').read().splitlines():
        m = re.match(r'(\d\d:\d\d:\d\d) RUN (\S+) (start|end)', l)
        if not m:
            continue
        name = ('r8t_' + m.group(2).lower()) if m.group(2).startswith('T') else None
        if name == run or m.group(2) == run:
            if m.group(3) == 'start':
                st = m.group(1)
            else:
                en = m.group(1)
    return (st, en) if st and en else None


def load_during(w):
    if not w:
        return '-'
    p = os.path.join(R, 'runs', 'load.log')
    tot, oth, n = [], [], 0
    for l in io.open(p, encoding='latin-1').read().splitlines():
        m = re.match(r'(\d\d:\d\d:\d\d) total (-?\d+)% \| other python ([\d.]+) CPU-s', l)
        if m and w[0] <= m.group(1) <= w[1]:
            tot.append(int(m.group(2)))
            oth.append(float(m.group(3)))
    if not tot:
        return '-'
    return 'PC %d%% (mean), other python %.0f CPU-s per 30 s = %.1f cores' % (sum(tot) / len(tot), sum(oth) / len(oth), sum(oth) / len(oth) / 30)


def main():
    for run in sys.argv[1:]:
        txt = io.open(os.path.join(OUT, run, 'bench.log'), encoding='latin-1').read()
        after = txt.split('START LOAD', 1)[1] if 'START LOAD' in txt else txt
        m0 = re.search(r'^LOADED @([\d.]+)', after, re.M)
        p0 = re.search(r'^P 0 end ([\d.]+) @([\d.]+)', after, re.M)
        ai = sum(float(x) for x in re.findall(r'^P [1-9]\d* end ([\d.]+)', after.split('P 0 begin')[0], re.M)) if 'P 0 begin' in after else -1
        ts = re.findall(r'^T (\d+) ([\d.]+)', after, re.M)
        w = window(run)
        print('%-12s P 0 end %6s s | AI players of the loaded turn %6.2f s | load -> P 0 end %7s s | %s | %s' % (
            run, p0.group(1) if p0 else '-', ai, ('%.1f' % (float(p0.group(2)) - float(m0.group(1)))) if p0 and m0 else '-',
            ('turns ' + ' '.join('%s:%s' % t for t in ts)) if ts else 'no T lines', load_during(w)))


if __name__ == '__main__':
    main()
