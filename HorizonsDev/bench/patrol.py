# -*- coding: utf-8 -*-
"""Border-patrol test on a saved game, per DLL variant.

    python patrol.py <prefix> <save file> [final=<variant>] [units=PREFIX,PREFIX,...] <variant> [<variant> ...]

In memory only, the human player's police dogs, SWAT teams and most land military units (about 320 units in the
measured game) are switched to border-patrol automation and every other unit of that player is removed.  The units
act as soon as the save is loaded, so the first stall of the main loop after loading is their patrol turn.  For each
run: the length of that stall, and a digest of where every unit stands and of the routes / improvements on the
player's plots one turn later (UNITFP) - the digest must be the same on every engine.
Results also go to out\\<prefix>_patrol.txt.
"""
import os, re, sys, io, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench   # noqa: E402

SWAP = os.path.join(os.path.dirname(HERE), 'engine', 'dllswap.py')
UNITS = ('POLICE_DOG SWAT MODERN_ARMOR MODERN_INFANTRY MECHANIZED_INFANTRY INFANTRY AXEMAN ARMORED_CAR EXOARMORED '
         'HEAVY_AXEMAN SPEARMAN RIFLEMAN LIGHT_TANK TESLA TRENCH LONGBOWMAN').split()


def main():
    prefix, save = sys.argv[1], sys.argv[2]
    opts = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
    variants = [a for a in sys.argv[3:] if '=' not in a]
    before = re.search(r'in use: (\S+)', subprocess.run([sys.executable, SWAP, 'status'], capture_output=True, text=True).stdout).group(1)
    final = opts.get('final', before)
    units = opts['units'].split(',') if 'units' in opts else UNITS      # units=A,B,... : another set of unit type prefixes
    res = os.path.join(HERE, 'out', prefix + '_patrol.txt')
    try:
        for i, v in enumerate(variants):
            name = '%s_%d_%s' % (prefix, i + 1, v)
            subprocess.run([sys.executable, os.path.join(HERE, 'ab.py'), name, save, 'dll=' + v, 'maxwait=480',
                            'ctl:autoset=' + ','.join(u + ':8' for u in units), 'ctl:killhuman=autoset', 'ctl:gaps=1',
                            'ctl:unitfp=30', 'stop=^UNITSTATE|HOOKERROR'], capture_output=True, text=True, encoding='utf-8', errors='replace')
            log = os.path.join(HERE, 'out', name, 'bench.log')
            txt = io.open(log, encoding='latin-1').read() if os.path.isfile(log) else ''
            after = txt.split('START LOAD', 1)[1] if 'START LOAD' in txt else ''
            gap = re.search(r'^GAP ([\d.]+) ', after, re.M)
            fp = re.search(r'^UNITFP (.*)$', after, re.M)
            st = re.search(r'^UNITSTATE (.*)$', after, re.M)
            out = ' | '.join(m.replace('units_outside', 'out').replace('more_than_2_out', 'far').replace('sum_of_distances', 'dist')
                             for m in re.findall(r'^OUTSIDE (.*)$', txt, re.M))
            line = '%-18s %-9s patrol turn %6s s   %s   [%s]' % (name, v, gap.group(1) if gap else '?',
                                                               (fp.group(1) if fp else 'no digest')[:40], out)
            if 'HOOKERROR' in txt:
                line += '   HOOKERROR'
            print(line, flush=True)
            io.open(res, 'a', encoding='utf-8').write(line + '\n')
    finally:
        r = subprocess.run([sys.executable, SWAP, 'use', final], capture_output=True, text=True)
        print((r.stdout.strip().splitlines() or [r.stderr.strip()])[-1], flush=True)
        if bench.stop_steam_if_started():
            print('the Steam client that was started for these runs is closed again', flush=True)


if __name__ == '__main__':
    main()
