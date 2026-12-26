"""Compare the raw (inflated) bodies of two C2C saves written by the same DLL.  Read only.

    python -I save_rawcmp.py <a> <b>

Reports whether the bodies are identical; if not, how many bytes differ and in which object classes the
differing stretches lie (by the innermost enclosing object start found before the offset).
"""
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2csave  # noqa: E402


def main(a, b):
    ra = c2csave.raw_body(a)
    rb = c2csave.raw_body(b)
    print('A %d bytes, B %d bytes' % (len(ra), len(rb)))
    if ra == rb:
        print('RESULT: IDENTICAL raw bodies')
        return 0
    n = min(len(ra), len(rb))
    # differing stretches (same-offset comparison; only meaningful while the lengths stay in step)
    step = 4096
    diffs = []
    for off in range(0, n, step):
        if ra[off:off + step] != rb[off:off + step]:
            for k in range(off, min(off + step, n)):
                if ra[k] != rb[k]:
                    diffs.append(k)
            if len(diffs) > 200000:
                break
    print('differing bytes (same offset): %d%s; first at %d' % (len(diffs), '+' if len(diffs) > 200000 else '', diffs[0] if diffs else -1))
    starts = [(m.start(), m.group(1).decode('latin-1')) for m in
              re.finditer(b'\xfe\xff\xff\xff\x01.([A-Za-z_][A-Za-z0-9_:<> ]{3,60}?(?:rite|rray|Wrapper))', ra, re.S)]
    import bisect
    keys = [s[0] for s in starts]
    by = collections.Counter()
    for k in diffs:
        i = bisect.bisect_right(keys, k) - 1
        by[starts[i][1] if i >= 0 else '(head)'] += 1
    for name, c in by.most_common(12):
        print('  %-44s %d' % (name, c))
    for k in diffs[:6]:
        print('  at %d: A %s | B %s' % (k, ra[max(0, k - 12):k + 12].hex(), rb[max(0, k - 12):k + 12].hex()))
    print('RESULT: DIFFERENT')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
