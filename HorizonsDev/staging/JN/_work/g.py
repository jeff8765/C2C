import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='ascii', errors='replace')
def g(f, pat, n=12):
    t = open(f, encoding='utf-8').read()
    k = 0
    for s in re.split(r'(?<=[.!?])\s+', t):
        if re.search(pat, s, re.I):
            print('-', s.strip()[:330]); k += 1
            if k >= n: break
    print('=====')
if __name__ == '__main__':
    g(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
