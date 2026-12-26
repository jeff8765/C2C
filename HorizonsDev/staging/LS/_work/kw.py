# python kw.py "<page title>" word1 word2 ...   -> 300-char windows round each match (case-insensitive)
import os, re, sys
sys.stdout.reconfigure(encoding='ascii', errors='replace')
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web')
t = open(os.path.join(W, sys.argv[1] + '.txt'), encoding='utf-8').read()
seen = []
for k in sys.argv[2:]:
    for m in re.finditer(re.escape(k), t, re.I):
        a = max(0, m.start() - 170)
        if any(abs(a - s) < 150 for s in seen):
            continue
        seen.append(a)
        print('[%s] ...%s...' % (k, t[a:m.end() + 170].replace('\n', ' ')))
        print()
