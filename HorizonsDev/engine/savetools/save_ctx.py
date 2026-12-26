"""Show what lies around an offset of a raw save body: enclosing object starts and the named elements nearby."""
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2csave  # noqa: E402
import save_rows  # noqa: E402


def main(path, off, off_b=None, path_b=None):
    raw = c2csave.raw_body(path)
    names = save_rows.all_names(path, raw)
    last = None
    for m in re.finditer(b'\xfe\xff\xff\xff\x01(.)([A-Za-z_][A-Za-z0-9_:<> ]{3,60})', raw[max(0, off - 3000000):off], re.S):
        last = (m.start() + max(0, off - 3000000), m.group(2)[:m.group(1)[0]])
    print('last object start before %d: %s' % (off, last))
    # walk elements from that start to a bit past the offset
    start = last[0] + 6 + len(last[1])
    for name, t, o, n in save_rows.elements(raw, start, min(len(raw), off + 600), names):
        if o + n >= off - 200:
            print('  %9d %-50s type %2d size %5d  %s' % (o - 4, name[:50], t, n, raw[o:o + min(n, 24)].hex()))
    if path_b:
        rb = c2csave.raw_body(path_b)
        print('A: %s' % raw[off - 16:off + 48].hex())
        print('B: %s' % rb[off_b - 16:off_b + 48].hex())
        # how long until they agree again at any shift
        for d in range(-8, 9):
            k = 0
            while raw[off + 64 + k] == rb[off_b + 64 + d + k] and k < 4096:
                k += 1
            if k > 200:
                print('  agree again with shift %d (for %d+ bytes after +64)' % (d, k))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None)
