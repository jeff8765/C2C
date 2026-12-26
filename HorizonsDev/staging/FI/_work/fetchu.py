import sys, os, re, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch
out = sys.argv[1]
for t in sys.argv[2:]:
    t = t.encode('ascii').decode('unicode_escape')
    fn = os.path.join(out, re.sub(r'[^A-Za-z0-9]+', '_', t.encode('ascii', 'replace').decode()) + '.txt')
    if os.path.exists(fn):
        print('== have', t); continue
    real = txt = None
    for w in (3, 20, 45):
        time.sleep(w)
        try:
            real, txt = fetch.get(t); break
        except Exception as e:
            print('  retry', t, e)
    if txt:
        open(fn, 'w', encoding='utf-8').write('https://en.wikipedia.org/wiki/%s\n%s' % (real.replace(' ', '_'), txt))
    print('==', t, real, len(txt or ''))
