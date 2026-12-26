# -*- coding: ascii -*-
"""Show the differing byte runs of one section of two PE files (agent r10-eng-core1, 2026-11-17).
    python pediffshow.py A.dll B.dll .rdata [max_runs]
For each run: section offset, length, and the bytes of both sides with printable ASCII (strings show as text)."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from pesame import sections


def show(bs):
    return ''.join(chr(c) if 32 <= c < 127 else '.' for c in bs)


def main():
    a = open(sys.argv[1], 'rb').read()
    b = open(sys.argv[2], 'rb').read()
    want = sys.argv[3]
    maxruns = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    ia, ib = sections(a), sections(b)
    sa = sb = None
    for (na, va, vs, pa, ra), (nb, vb, vsb, pb, rb) in zip(ia['secs'], ib['secs']):
        if na == want:
            sa, sb, base = a[pa:pa + ra], b[pb:pb + rb], va
    runs = []
    i = 0
    n = min(len(sa), len(sb))
    while i < n:
        if sa[i] != sb[i]:
            j = i
            while j < n and (sa[j] != sb[j] or (j + 1 < n and sa[j + 1] != sb[j + 1])):
                j += 1
            runs.append((i, j))
            i = j
        i += 1
    print('%d runs' % len(runs))
    for s, e in runs[:maxruns]:
        lo, hi = max(0, s - 24), min(n, e + 24)
        print('0x%06x (rva %08x) len %d' % (s, base + s, e - s))
        print('   A: %s | %s' % (sa[s:e][:24].hex(), show(sa[lo:hi])))
        print('   B: %s | %s' % (sb[s:e][:24].hex(), show(sb[lo:hi])))


if __name__ == '__main__':
    main()
