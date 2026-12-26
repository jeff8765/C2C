# -*- coding: utf-8 -*-
"""timing_stats.py <run> [<run> ...]          (r11-timing, 2026-11-29; record: content\\r11\\TIMING_R11.md)

Per bench run of go_timing.ps1: turn wall times from bench\\out\\<run>\\bench.log ("T <turn> <s>" lines of the hook),
the FIRST turn after the start / load reported separately and left out of the statistics; mean, median, min, max,
total; memwatch11's SUMMARY (INIT, start / load, memory at "settled", peak virtual); the CPU load of OTHER programs
(runs\\load_<run>.txt) inside the timed window (wall time of the first T line .. the last T line, from memwatch11's
log copy); the game state at start / end (timing_r11.py "R11T STATE" lines); the bench's save report (no "!!! PLAYER
SAVE" line, files moved out).  CLEAN = no stretch of >= 3 consecutive load samples (~30 s) with other programs above
25 % of the whole PC.  Prints a text block and keeps one row per run in runs\\timing_runs.tsv.
"""
import io, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
OUT = os.path.join(BENCH, 'out')
RUNS = os.path.join(HERE, 'runs')
TSV = os.path.join(RUNS, 'timing_runs.tsv')
LIMIT, STRETCH = 25.0, 3


def read(p):
    if not os.path.isfile(p):
        return []
    raw = open(p, 'rb').read()
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'):      # PowerShell 5.1 `*>` writes UTF-16
        return raw.decode('utf-16', 'replace').splitlines()
    return raw.decode('latin-1').splitlines()


def secs(hms):
    h, m, s = [int(x) for x in hms.split(':')]
    return h * 3600 + m * 60 + s


def one(run):
    log = read(os.path.join(OUT, run, 'bench.log'))
    T = [(int(m.group(1)), float(m.group(2)), m.group(3)) for m in (re.match(r'^T (\d+) ([\d.]+) (.*)$', l) for l in log) if m]
    res = {'run': run, 'turns': len(T)}
    lines = ['### %s' % run]
    if not T:
        lines.append('- no T lines in bench.log')
        return res, lines
    first, rest = T[0], T[1:]
    vals = [t[1] for t in rest]
    res.update(first_turn=first[0], first_s=first[1])
    if vals:
        res.update(n=len(vals), mean=statistics.mean(vals), median=statistics.median(vals), min=min(vals), max=max(vals),
                   total=sum(vals))
    lines.append('- turns %d (game turn %d -> %d); first turn after the start / load (left out): T %d = %.1f s' % (
        len(T), T[0][0], T[-1][0] + 1, first[0], first[1]))
    if vals:
        lines.append('- the other %d turns: **mean %.2f s, median %.2f s**, min %.2f, max %.2f, total %.1f s' % (
            len(vals), res['mean'], res['median'], res['min'], res['max'], res['total']))
        lines.append('- per turn: ' + ' '.join('%.1f' % v for v in vals))
    st = [l for l in log if l.startswith('R11T STATE')]
    for l in st:
        lines.append('- ' + l[5:])
    m = [l for l in log if l.startswith('R11T STATE end')]
    if m:
        mm = re.search(r'cities (\d+) units (\d+) buildings (\d+) pop (\d+)', m[0])
        if mm:
            res.update(end_cities=int(mm.group(1)), end_units=int(mm.group(2)), end_buildings=int(mm.group(3)), end_pop=int(mm.group(4)))
    errs = [l for l in log if l.startswith(('HOOKERROR', 'FATAL'))]
    lines.append('- HOOKERROR / FATAL lines: %d; DONE line: %s' % (len(errs), [l for l in log if l.startswith('DONE')][:1]))
    pe = os.path.join(OUT, run, 'logs', 'PythonErr.log')
    if os.path.isfile(pe):
        lines.append('- PythonErr.log of the run: %d bytes' % os.path.getsize(pe))
    # memory / load times
    mem = read(os.path.join(RUNS, 'mem_%s.txt' % run))
    for l in mem:
        if l.startswith('SUMMARY') and not l.startswith('SUMMARY run') and not l.startswith('SUMMARY markers'):
            lines.append('- mem: ' + l[8:])
        mm = re.search(r'peak virtual (\d+) MB', l)
        if mm:
            res['peak_virtual'] = int(mm.group(1))
        mm = re.search(r'watcher start -> INIT .*?: (\d+) s', l)
        if mm:
            res['init_s'] = int(mm.group(1))
        mm = re.search(r'INIT -> START NEW: (\d+) s', l)
        if mm:
            res['start_s'] = int(mm.group(1))
        mm = re.search(r'\(save load\): (\d+) s', l)
        if mm:
            res['load_s'] = int(mm.group(1))
        mm = re.search(r'memory at R11MEM settled .*?VIRTUAL (\d+) MB', l)
        if mm:
            res['settled_virtual'] = int(mm.group(1))
    peakws = [int(m.group(1)) for m in (re.search(r' ws (\d+) private', l) for l in mem) if m]
    if peakws:
        res['peak_ws'] = max(peakws)
        lines.append('- peak working set %d MB' % res['peak_ws'])
    tl = [(secs(m.group(1)), int(m.group(2))) for m in (re.match(r'^(\d\d:\d\d:\d\d) \+[\d.]+ LOG T (\d+) ', l) for l in mem) if m]
    # CPU load of other programs in the timed window
    load = []
    for l in read(os.path.join(RUNS, 'load_%s.txt' % run)):
        m = re.match(r'^(\d\d:\d\d:\d\d) total ([\d.]+) civ4 ([\d.]+) \((\d+)\) others ([\d.]+) top (.*)$', l)
        if m:
            load.append((secs(m.group(1)), float(m.group(2)), float(m.group(3)), int(m.group(4)), float(m.group(5)), m.group(6)))
    if tl and load:
        a, b = tl[0][0], tl[-1][0]
        if b < a:
            b += 86400
        win = [x for x in load if a <= (x[0] if x[0] >= a - 3600 else x[0] + 86400) <= b]
    else:
        win = load
    if win:
        oth = [x[4] for x in win]
        run_, best, at = 0, 0, None
        for x in win:
            run_ = run_ + 1 if x[4] > LIMIT else 0
            if run_ > best:
                best, at = run_, x
        res.update(others_mean=statistics.mean(oth), others_max=max(oth), others_stretch=best,
                   civ4_core=statistics.mean([x[3] for x in win]), total_mean=statistics.mean([x[1] for x in win]))
        res['clean'] = 'CLEAN' if best < STRETCH else 'NOT CLEAN'
        tops = {}
        for x in win:
            for part in x[5].split():
                k, _, v = part.rpartition(':')
                try:
                    tops[k] = tops.get(k, 0.0) + float(v)
                except ValueError:
                    pass
        top = sorted(tops.items(), key=lambda kv: -kv[1])[:4]
        lines.append('- load in the timed window (%d samples): whole PC mean %.1f %%; OTHER programs mean %.1f %%, max %.1f %%, '
                     'longest stretch above %d %%: %d samples; the game itself %.0f %% of one core on average; top others: %s -> **%s**' % (
                         len(win), res['total_mean'], res['others_mean'], res['others_max'], LIMIT, best, res['civ4_core'],
                         ', '.join('%s %.1f' % (k, v / len(win)) for k, v in top), res['clean']))
    else:
        res['clean'] = 'NO LOAD DATA'
        lines.append('- no load samples')
    # the bench's save report
    o = read(os.path.join(RUNS, '%s.out' % run))
    bad = [l for l in o if 'PLAYER SAVE' in l]
    rep = [l.strip() for l in o if l.startswith(('DONE', 'TIMEOUT', 'GAME EXITED', 'FATAL', 'FRONT')) or 'saves checked' in l or 'moved' in l.lower()]
    lines.append('- bench: %s; "!!! PLAYER SAVE" lines: %d' % ('; '.join(rep[:6]), len(bad)))
    res['player_save_lines'] = len(bad)
    return res, lines


COLS = ['run', 'turns', 'first_turn', 'first_s', 'n', 'mean', 'median', 'min', 'max', 'total', 'init_s', 'start_s', 'load_s',
        'settled_virtual', 'peak_virtual', 'peak_ws', 'end_cities', 'end_units', 'end_buildings', 'end_pop', 'others_mean',
        'others_max', 'others_stretch', 'civ4_core', 'total_mean', 'clean', 'player_save_lines']


def main():
    rows = {}
    if os.path.isfile(TSV):
        hdr = None
        for l in read(TSV):
            p = l.split('\t')
            if hdr is None:
                hdr = p
                continue
            rows[p[0]] = l
    for run in sys.argv[1:]:
        res, lines = one(run)
        print('\n'.join(lines))
        print()
        f = lambda v: ('%.2f' % v) if isinstance(v, float) else str(v)
        rows[run] = '\t'.join(f(res.get(c, '')) for c in COLS)
    with io.open(TSV, 'w', encoding='latin-1') as fh:
        fh.write('\t'.join(COLS) + '\n')
        for k in sorted(rows):
            fh.write(rows[k] + '\n')


if __name__ == '__main__':
    main()
