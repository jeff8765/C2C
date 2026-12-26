"""Aligned comparison of two raw save bodies: report every differing stretch (insertions allowed).  Read only.

    python -I save_rawcmp2.py <a> <b>
Uses difflib on 4 KB blocks to find where the bodies part, then narrows each stretch to bytes.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2csave  # noqa: E402


def mask_orderdata(path, raw):
    """CvCity::OrderData is a 16-byte struct written raw; its last three bytes are padding after a bool and hold
    whatever was in memory.  Zero them so that two saves of the same state compare equal."""
    import re
    import struct
    import save_rows
    names = save_rows.all_names(path, raw)
    ids = [k for k, v in names.items() if v[0] == 'CvCity::OrderData']
    out = bytearray(raw)
    n = 0
    for ident in ids:
        key = struct.pack('<ii', ident, 16)
        for m in re.finditer(re.escape(key), raw):
            p = m.start() + 8 + 13
            out[p:p + 3] = b'\0\0\0'
            n += 1
    print('  %s: %d order-queue entries, padding bytes zeroed' % (os.path.basename(path), n))
    return bytes(out)


def main(a, b):
    ra = mask_orderdata(a, c2csave.raw_body(a))
    rb = mask_orderdata(b, c2csave.raw_body(b))
    print('A %d bytes, B %d bytes' % (len(ra), len(rb)))
    ia = ib = 0
    stretches = []
    while ia < len(ra) and ib < len(rb) and len(stretches) < 40:
        # skip the common run
        step = 1 << 16
        while ia < len(ra) and ib < len(rb) and ra[ia:ia + step] == rb[ib:ib + step]:
            ia += step
            ib += step
        if ia >= len(ra) or ib >= len(rb):
            break
        while ra[ia] == rb[ib]:
            ia += 1
            ib += 1
        # resynchronise: find the smallest shift after which 64 bytes agree again
        found = None
        for d in range(0, 4096):
            for da, db in ((d, 0), (0, d)):
                for skip in range(0, 512):
                    xa = ia + skip + da
                    xb = ib + skip + db
                    if ra[xa:xa + 64] == rb[xb:xb + 64] and len(ra[xa:xa + 64]) == 64:
                        found = (skip + da, skip + db)
                        break
                if found:
                    break
            if found:
                break
        if not found:
            stretches.append((ia, ib, None, None))
            break
        la, lb = found
        stretches.append((ia, ib, ra[ia:ia + la], rb[ib:ib + lb]))
        ia += la
        ib += lb
    for sa, sb, xa, xb in stretches:
        if xa is None:
            print('at A %d / B %d: no resynchronisation - the rest differs' % (sa, sb))
        else:
            print('at A %d / B %d: A has %d bytes %r | B has %d bytes %r' % (sa, sb, len(xa), xa[:80], len(xb), xb[:160]))
    print('RESULT: %d differing stretches' % len(stretches))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
