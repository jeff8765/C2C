import os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
W = os.path.dirname(os.path.abspath(__file__))
pat = re.compile(sys.argv[2], re.I)
n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
for t in sys.argv[1].split('|'):
    fn = os.path.join(W, 'web', t + '.txt')
    s = open(fn, encoding='utf-8').read()
    rev = s.split('\n')[1]
    body = re.sub(r'\s+', ' ', s)
    sents = re.split(r'(?<=[.;])\s+', body)
    hits = [x for x in sents if pat.search(x)][:n]
    print('==', t, rev)
    for h in hits: print('  -', h[:300])
