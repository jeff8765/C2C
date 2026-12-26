# -*- coding: utf-8 -*-
"""Timing series on a saved game: runs ab.py once per listed DLL variant, one after the other, and prints for each run
the time the AI players and the human player's empire took to process their turn.

    python series.py <prefix> <save file> [minidle=SECONDS] [final=<variant>] <variant> [<variant> ...]

variants: original | onebyte | rebuilt | rebuilt2 ...  (see engine\\dllswap.py)
minidle   do not start a run unless there has been no keyboard / mouse input for that many seconds (the series
          stops otherwise).  Input also comes from programs, so this is a hint, not proof that nobody is there.
final     the DLL variant to switch to when the series ends, however it ends (default: the one in use before)

Results are appended to out\\<prefix>_series.txt as well.  Timings are only comparable when the PC does nothing else.
"""
import os, re, sys, io, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench   # noqa: E402

SWAP = os.path.join(os.path.dirname(HERE), 'engine', 'dllswap.py')


def main():
    prefix, save = sys.argv[1], sys.argv[2]
    opts = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
    variants = [a for a in sys.argv[3:] if '=' not in a]
    minidle = float(opts.get('minidle', 0))
    before = re.search(r'in use: (\S+)', subprocess.run([sys.executable, SWAP, 'status'], capture_output=True, text=True).stdout).group(1)
    final = opts.get('final', before)
    res = os.path.join(HERE, 'out', prefix + '_series.txt')
    try:
        for i, v in enumerate(variants):
            idle, fg = bench.user_activity()
            if idle < minidle:
                print('series stopped before run %d: last input %.0f s ago (foreground window %r)' % (i + 1, idle, fg), flush=True)
                break
            name = '%s_%d_%s' % (prefix, i + 1, v)
            r = subprocess.run([sys.executable, os.path.join(HERE, 'ab.py'), name, save, 'dll=' + v, 'maxwait=420'],
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
            out = r.stdout
            after = out.split('START LOAD', 1)[1] if 'START LOAD' in out else ''
            p = dict((int(a), float(b)) for a, b in re.findall(r'P (\d+) end ([\d.]+)', after))
            ai = sum(t for k, t in p.items() if k != 0)
            status = re.search(r'^(.*) after \d+ s', out, re.M)
            line = '%-22s %-9s own empire %6.2f s   AI and others %5.2f s   (%s)%s' % (
                name, v, p.get(0, float('nan')), ai, status.group(1) if status else 'no status',
                '' if 'settings restored' in out else '   !!! settings line missing')
            print(line, flush=True)
            io.open(res, 'a', encoding='utf-8').write(line + '\n')
            if 'SOMEBODY IS USING THE PC' in out:
                print('series stopped: somebody started using the PC', flush=True)
                break
            if r.returncode or 0 not in p:
                print(out[-1500:], flush=True)
                print(r.stderr[-800:], flush=True)
    finally:
        r = subprocess.run([sys.executable, SWAP, 'use', final], capture_output=True, text=True)
        print((r.stdout.strip().splitlines() or [r.stderr.strip()])[-1], flush=True)
        if bench.stop_steam_if_started():
            print('the Steam client that was started for these runs is closed again', flush=True)


if __name__ == '__main__':
    main()
