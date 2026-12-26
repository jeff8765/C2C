# Stage R3 (r13-bench, 2026-12-05): player 0's popups in a save of the packed format (rebuilt10+), read only.
# = bench\r8tools\savepopups.py with its reader swapped for engine\savetools\c2csave.raw_body (inflated AND unpacked).
#   python popcount_r13.py <save> [...]
import os
import sys
HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'bench', 'r8tools'))
sys.path.insert(0, os.path.join(HZ, 'engine', 'savetools'))
import c2csave
import savepopups
_p = {}
savepopups.game_part = lambda d: c2csave.raw_body(_p['path'])
for path in sys.argv[1:]:
    _p['path'] = path
    n, out = savepopups.popups(path)
    by = {}
    for o in out:
        by[o[0]] = by.get(o[0], 0) + 1
    print('%s: player 0 holds %s popups; by type %s' % (os.path.basename(path), n, sorted(by.items())))
