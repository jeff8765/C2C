"""Peek inside one tagged object of a raw C2C save body: count 4-byte id occurrences. Read only.

Takes the Nth object of a class, and tallies how often each known dictionary id appears as an
aligned-or-not 4-byte value followed by plausible data.  Rough, but shows what repeats.
"""
import collections
import re
import struct
import sys


def main(path, cls, nth):
    raw = open(path, 'rb').read()
    names = {}
    for m in re.finditer(rb'\xff\xff\xff\xff(....)(.)\x00\x00\x00(.)([\x20-\x7e]{2,255})', raw, re.S):
        ident = struct.unpack('<i', m.group(1))[0]
        nlen = m.group(3)[0]
        if 0 <= ident < 100000 and nlen <= len(m.group(4)):
            names.setdefault(ident, (m.group(4)[:nlen].decode('latin-1'), m.group(2)[0]))
    key = b'\xfe\xff\xff\xff\x01' + bytes([len(cls)]) + cls.encode()
    starts = [m.start() for m in re.finditer(re.escape(key), raw)]
    endkey = b'\xfe\xff\xff\xff\x00'
    start = starts[nth]
    # object end: next start of same class or the matching end marker; take next start as a bound
    bound = starts[nth + 1] if nth + 1 < len(starts) else len(raw)
    obj = raw[start:bound]
    print('%s #%d of %d: offset %d, %d bytes to the next one' % (cls, nth, len(starts), start, len(obj)))
    # sequential walk using fixed sizes for simple types only; print the element sequence summary
    FIXED = {0: 1, 1: 1, 4: 1, 6: 2, 7: 2, 10: 4, 11: 4, 14: 4, 15: 4, 18: 8, 19: 8, 22: 4, 24: 8, 32: 8}
    pos = len(key)
    seq = collections.Counter()
    size = collections.Counter()
    order = []
    stuck = 0
    while pos < len(obj) - 4:
        ident = struct.unpack_from('<i', obj, pos)[0]
        if ident == -1:
            nlen = obj[pos + 12]
            pos += 13 + nlen
            continue
        if ident == -2:
            nlen = obj[pos + 5]
            nm = obj[pos + 6:pos + 6 + nlen].decode('latin-1')
            order.append('  [%s %s] at %d' % ('start' if obj[pos + 4] else 'end', nm, pos))
            pos += 6 + nlen
            continue
        if ident in names and names[ident][1] in FIXED:
            n, t = names[ident]
            if n not in seq:
                order.append(n)
            seq[n] += 1
            size[n] += 4 + FIXED[t]
            pos += 4 + FIXED[t]
            continue
        if ident in names:
            n, t = names[ident]
            order.append('  ARRAY/STRING %s type %d at %d: next ints %s' % (
                n, t, pos, struct.unpack_from('<4i', obj, pos + 4)))
            # arrays: id, count, data for plain arrays
            cnt = struct.unpack_from('<i', obj, pos + 4)[0]
            es = {2: 1, 3: 1, 5: 1, 8: 2, 9: 2, 12: 4, 13: 4, 16: 4, 17: 4, 20: 8, 21: 8, 23: 4, 25: 8}.get(t)
            if es and 0 <= cnt < 10000000:
                seq[n] += 1
                size[n] += 8 + cnt * es
                pos += 8 + cnt * es
                continue
            if t in (27, 28) and 0 <= cnt < 100000:
                pos += 8 + cnt
                seq[n] += 1
                size[n] += 8 + cnt
                continue
            if t in (26, 29) and 0 <= cnt < 100000:
                pos += 8 + 2 * cnt
                seq[n] += 1
                size[n] += 8 + 2 * cnt
                continue
            if t == 33:
                c2 = struct.unpack_from('<i', obj, pos + 8)[0]
                pos += 12 + 4 * c2
                seq[n] += 1
                size[n] += 12 + 4 * c2
                continue
            if t == 34:
                c2 = struct.unpack_from('<i', obj, pos + 8)[0]
                pos += 12 + c2
                seq[n] += 1
                size[n] += 12 + c2
                continue
        stuck += 1
        if stuck <= 5:
            order.append('  STUCK at %d: %s' % (pos, obj[pos:pos + 48].hex()))
        pos += 1
    print('stuck bytes %d' % stuck)
    print('--- biggest elements in this object')
    for n, b in size.most_common(40):
        print('%-60s x%-6d %9d bytes' % (n[:60], seq[n], b))
    print('--- notes')
    for line in order:
        if line.startswith('  '):
            print(line[:200])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
