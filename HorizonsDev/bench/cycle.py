# -*- coding: utf-8 -*-
"""The whole wait after "End Turn" on a saved game, per DLL variant.

    python cycle.py <prefix> <save file> [minidle=SECONDS] [final=<variant>] [linger=SECONDS] [ctl:key=value ...]
                    <variant> [<variant> ...]
    python cycle.py parse <run name> [<run name> ...]        re-read finished runs in out\\

The hook stamps every player's turn start / end and (ctl:gaps=1) every stall of the game's main loop longer than
0.3 s.  From those, for each run:

    AI turns     from the first AI player's turn start to the start of the stall that holds the human player's turn:
                 the AI players' turn processing and unit moves, animals and barbarians
    block        that one stall, during which the game does not respond at all:
                   before   the game's own new-turn work
                   empire   the human player's turn processing (the hook's "P 0 end" time)
                   after    more work before the main loop runs again
    wait         AI turns + block: first AI turn start until the game responds again
    tail         further stalls in the linger window after that (the game responds, but jerkily)

The human player's own units are removed in memory first (see ab.py), so their automation is not in any number, and
saving is not either.  With ctl:killhuman=auto only the units that are NOT automated are removed: the automated
workers and the like then do their work in the "after" part of the block.  Results also go to out\\<prefix>_cycle.txt.
"""
import os, re, sys, io, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench   # noqa: E402

SWAP = os.path.join(os.path.dirname(HERE), 'engine', 'dllswap.py')


def parse(log):
    with io.open(log, encoding='latin-1') as f:
        txt = f.read()
    if 'START LOAD' not in txt:
        return None
    after = txt.split('START LOAD', 1)[1]
    ev = []
    for m in re.finditer(r'^(P (\d+) (begin|end)[^@\n]*|GAP ([\d.]+) )@([\d.]+)', after, re.M):
        if m.group(2) is not None:
            ev.append(('P', int(m.group(2)), m.group(3), float(m.group(5))))
        else:
            ev.append(('GAP', float(m.group(4)), None, float(m.group(5))))
    first_ai = next((e[3] for e in ev if e[0] == 'P' and e[1] != 0 and e[2] == 'begin'), None)
    p0b = next((e[3] for e in ev if e[0] == 'P' and e[1] == 0 and e[2] == 'begin'), None)
    p0e = next((e[3] for e in ev if e[0] == 'P' and e[1] == 0 and e[2] == 'end'), None)
    if None in (first_ai, p0b, p0e):
        return None
    gaps = [(e[3] - e[1], e[3]) for e in ev if e[0] == 'GAP']             # (start, end) of every stall
    block = next((g for g in gaps if g[0] <= p0b + 0.05 and g[1] >= p0e - 0.05), None)
    b0, b1 = block if block else (p0b, p0e)
    tail = [g[1] - g[0] for g in gaps if g[0] >= b1 - 0.05]
    return {
        'ai': b0 - first_ai,
        'ai_doturn': sum(float(x) for x in re.findall(r'^P (?!0 )\d+ end ([\d.]+)', after, re.M)),
        'before': p0b - b0, 'empire': p0e - p0b, 'after': b1 - p0e, 'block': b1 - b0,
        'wait': b1 - first_ai, 'tail': sum(tail), 'n_tail': len(tail), 'whole_block_seen': block is not None,
    }


def fmt(name, v, d):
    if not d:
        return '%-20s %-9s no result' % (name, v)
    return ('%-20s %-9s AI turns %6.2f s (turn processing %5.2f)   block %6.2f s = before %5.2f + empire %6.2f + after %5.2f'
            '   WAIT %6.2f s   tail %5.2f s in %d stalls%s'
            % (name, v, d['ai'], d['ai_doturn'], d['block'], d['before'], d['empire'], d['after'], d['wait'], d['tail'],
               d['n_tail'], '' if d['whole_block_seen'] else '   (no stall line found around the human turn: gaps=1 missing?)'))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'parse':
        for name in sys.argv[2:]:
            log = os.path.join(HERE, 'out', name, 'bench.log')
            print(fmt(name, name.split('_')[-1], parse(log) if os.path.isfile(log) else None))
        return
    prefix, save = sys.argv[1], sys.argv[2]
    opts = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a and not a.startswith('ctl:'))
    extra = [a for a in sys.argv[3:] if a.startswith('ctl:')]      # passed on to ab.py, e.g. ctl:killhuman=auto
    variants = [a for a in sys.argv[3:] if '=' not in a]
    minidle = float(opts.get('minidle', 0))
    linger = opts.get('linger', '15')
    before = re.search(r'in use: (\S+)', subprocess.run([sys.executable, SWAP, 'status'], capture_output=True, text=True).stdout).group(1)
    final = opts.get('final', before)
    res = os.path.join(HERE, 'out', prefix + '_cycle.txt')
    try:
        for i, v in enumerate(variants):
            idle, fg = bench.user_activity()
            if idle < minidle:
                print('stopped before run %d: last input %.0f s ago (foreground window %r)' % (i + 1, idle, fg), flush=True)
                break
            name = '%s_%d_%s' % (prefix, i + 1, v)
            r = subprocess.run([sys.executable, os.path.join(HERE, 'ab.py'), name, save, 'dll=' + v, 'maxwait=480',
                                'ctl:gaps=1', 'linger=' + linger] + extra, capture_output=True, text=True, encoding='utf-8', errors='replace')
            log = os.path.join(HERE, 'out', name, 'bench.log')
            d = parse(log) if os.path.isfile(log) else None
            line = fmt(name, v, d)
            if 'settings restored' not in r.stdout:
                line += '   !!! settings line missing'
            print(line, flush=True)
            io.open(res, 'a', encoding='utf-8').write(line + '\n')
            if 'SOMEBODY IS USING THE PC' in r.stdout:
                print('stopped: somebody started using the PC', flush=True)
                break
            if not d:
                print(r.stdout[-1200:], flush=True)
                print(r.stderr[-600:], flush=True)
    finally:
        r = subprocess.run([sys.executable, SWAP, 'use', final], capture_output=True, text=True)
        print((r.stdout.strip().splitlines() or [r.stderr.strip()])[-1], flush=True)
        if bench.stop_steam_if_started():
            print('the Steam client that was started for these runs is closed again', flush=True)


if __name__ == '__main__':
    main()
