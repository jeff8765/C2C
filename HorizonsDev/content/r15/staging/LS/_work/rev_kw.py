# Reviewer's search: python rev_kw.py <dir> "<file substring>" "<regex>" [more regex...] -> matching sentences (short)
import os, re, sys
d, sub = sys.argv[1], sys.argv[2].lower()
for fn in sorted(os.listdir(d)):
    if sub not in fn.lower():
        continue
    txt = open(os.path.join(d, fn), encoding='utf-8').read()
    sents = re.split(r'(?<=[.!?])\s+|\n+', txt)
    for pat in sys.argv[3:]:
        n = 0
        for s in sents:
            if re.search(pat, s, re.I):
                print('[%s | %s] %s' % (fn[:-4], pat, s.strip()[:330].encode('ascii', 'replace').decode()))
                n += 1
                if n >= 4:
                    break
        if n == 0:
            print('[%s | %s] -- NOT FOUND' % (fn[:-4], pat))
