"""Read-only: live column ('gx' as the validator's R11-CUT reads it), cost column, era of technologies.
python cols.py TECH_A TECH_B ...     or    python cols.py --grep word"""
import os, sys, io, contextlib
HZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'tools'))
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import validate_r11 as V
    R = V.load_refs()
T = R['techs']
args = sys.argv[1:]
if args and args[0] == '--grep':
    ws = [a.lower() for a in args[1:]]
    sel = [t for t, r in T.items() if any(w in t.lower() or w in str(r.get('desc', '')).lower() for w in ws)]
else:
    sel = args
for t in sorted(sel, key=lambda t: (T.get(t, {}).get('gx', T.get(t, {}).get('x')) or 0)):
    r = T.get(t)
    if r is None:
        print('%-40s UNKNOWN' % t)
        continue
    print('%-40s gx %-5s x %-5s cc %-5s %-22s %-24s %s %s' % (t, r.get('gx'), r.get('x'), r.get('cc'), r.get('era'),
          r.get('desc'), 'R11:' + r['r11'] if r.get('r11') else '', '' if r.get('enabled', True) else 'DISABLED'))
