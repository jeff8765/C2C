import sys, re, io
sys.dont_write_bytecode = True
fn, pat = sys.argv[1], re.compile(sys.argv[2], re.I)
n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
t = io.open(fn, encoding='utf-8').read()
t = re.sub(r'\s+', ' ', t)
k = 0
for s in re.split(r'(?<=[.!?])\s+', t):
    if pat.search(s):
        print('-', s[:330]); k += 1
        if k >= n: break
