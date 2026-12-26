# waitfor.py <file> <regex> [--max SECONDS]     (r11-timing, 2026-11-29)
# Foreground wait: polls <file> every 2 s until a line matches <regex> (printed, exit 0) or --max s pass (exit 1).
# Also prints the last matching-looking status lines (DONE / FATAL / HOOKERROR / T <turn>) seen so far at the end.
import io, os, re, sys, time

f, rx = sys.argv[1], re.compile(sys.argv[2])
mx = float(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 540
t0 = time.time()
last = []
while time.time() - t0 < mx:
    if os.path.isfile(f):
        raw = open(f, 'rb').read()
        txt = raw.decode('utf-16', 'replace') if raw[:2] == b'\xff\xfe' else raw.decode('latin-1')
        lines = txt.splitlines()
        hit = [l for l in lines if rx.search(l)]
        last = [l for l in lines if re.match(r'^(T \d+ |DONE|FATAL|HOOKERROR|R11T)', l)][-3:]
        if hit:
            print('MATCH after %.0f s: %s' % (time.time() - t0, hit[-1][:300]))
            sys.exit(0)
    time.sleep(2)
print('NO MATCH after %.0f s; last status lines: %s' % (time.time() - t0, last))
sys.exit(1)
