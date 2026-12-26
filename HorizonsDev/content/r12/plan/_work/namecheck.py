"""r12-design: name clash check.  python -I namecheck.py names.txt   (one candidate per line; '#' comments)
Exact clash = same text after lower-casing, dropping a leading 'the ' and punctuation.  Also prints near hits
(every live name that contains all words of the candidate, or is contained in it) so a human can judge."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9 ]+", ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    if s.startswith('the '):
        s = s[4:]
    return s


live = {}
with open(os.path.join(HERE, 'names_all.tsv'), encoding='utf-8') as f:
    next(f)
    for line in f:
        p = line.rstrip('\n').split('\t')
        if len(p) < 2:
            continue
        live.setdefault(norm(p[1]), []).append(p[0])

cands = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip() and not l.startswith('#')]
seen = {}
for c in cands:
    n = norm(c)
    tag = 'ok   '
    extra = ''
    if n in live:
        tag = 'CLASH'
        extra = ' <- ' + ', '.join(live[n][:4])
    elif n in seen:
        tag = 'DUP  '
    seen[n] = 1
    words = [w for w in n.split() if len(w) > 3]
    near = []
    if tag == 'ok   ' and words:
        for k, tags in live.items():
            if k == n:
                continue
            kw = k.split()
            if (all(w in kw for w in words) and len(kw) <= len(words) + 2) or (len(kw) >= 2 and all(w in n.split() for w in kw) and len(k) > 7):
                near.append('%s [%s]' % (k, tags[0]))
    print('%s %s%s' % (tag, c, extra))
    for x in near[:5]:
        print('        near: ' + x)
