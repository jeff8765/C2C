# python q.py <file stem> <regex> [maxhits]: print the sentences of a fetched page that match
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
fn = os.path.join(HERE, 'web', sys.argv[1] + '.txt')
txt = open(fn, encoding='utf-8').read()
print(txt.split('\n', 1)[0])
sents = re.split(r'(?<=[.!?])\s+', txt.split('\n', 1)[1])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
k = 0
for s in sents:
    if re.search(sys.argv[2], s, re.I):
        print('-', s.strip().replace('\n', ' ')[:400])
        k += 1
        if k >= n:
            break
