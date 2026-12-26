# -*- coding: ascii -*-
"""Explain the differing bytes of two builds of the same source (agent r10-eng-core1, 2026-11-17, control C0).
    python pereloc.py A.dll B.dll
Every differing byte of .text / .rdata / .data / .reloc is classed:
  reloc-pointer  inside a 4-byte slot that the base-relocation table of A relocates (an absolute address), both
                 values point into the image: the instruction is the same, only the address it names moved
  path-string    inside the build-copy path strings (__FILE__ of the two copies, which differ in name)
  other          anything else - this is what would mean different CODE.
A .text with only reloc-pointer differences is the same machine code with moved data."""
import struct
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from pesame import sections, rva2off


def relocs(data, info):
    opt = struct.unpack_from('<I', data, 0x3c)[0] + 24
    rva, size = struct.unpack_from('<II', data, opt + 96 + 5 * 8)
    o = rva2off(info, rva)
    out = set()
    end = o + size
    while o < end:
        page, bsize = struct.unpack_from('<II', data, o)
        if bsize == 0:
            break
        for i in range((bsize - 8) // 2):
            e = struct.unpack_from('<H', data, o + 8 + 2 * i)[0]
            if e >> 12 == 3:
                out.add(page + (e & 0xfff))
        o += bsize
    return out


def main():
    a = open(sys.argv[1], 'rb').read()
    b = open(sys.argv[2], 'rb').read()
    ia, ib = sections(a), sections(b)
    ra, rb = relocs(a, ia), relocs(b, ib)
    print('relocated slots: A %d, B %d, same set: %s' % (len(ra), len(rb), ra == rb))
    imgbase = 0x10000000
    for (na, va, vs, pa, rsz), (nb, vb, vsb, pb, rsb) in zip(ia['secs'], ib['secs']):
        if na == '.rsrc':
            continue
        counts = {'reloc-pointer': 0, 'path-string': 0, 'other': 0}
        shifts = {}
        others = []
        n = min(rsz, rsb)
        i = 0
        while i < n:
            if a[pa + i] == b[pb + i]:
                i += 1
                continue
            r = va + i
            slot = None
            for s in (r, r - 1, r - 2, r - 3):
                if s in ra and s in rb:
                    slot = s
                    break
            if slot is not None:
                o = slot - va
                x = struct.unpack_from('<I', a, pa + o)[0]
                y = struct.unpack_from('<I', b, pb + o)[0]
                counts['reloc-pointer'] += 1
                shifts[y - x] = shifts.get(y - x, 0) + 1
                i = o + 4
                continue
            ctx = a[pa + max(0, i - 120):pa + i + 120]
            if b'scratchpad' in ctx or b'c2cbuild' in ctx or b'.cpp' in ctx or b'.h\x00' in ctx:
                counts['path-string'] += 1
            else:
                counts['other'] += 1
                if len(others) < 8:
                    others.append('rva %08x A %02x B %02x' % (r, a[pa + i], b[pb + i]))
            i += 1
        top = sorted(shifts.items(), key=lambda kv: -kv[1])[:6]
        print('%-7s reloc-pointer slots %d (address moves: %s), path-string bytes %d, OTHER %d %s' % (
            na, counts['reloc-pointer'], ', '.join('%+d x%d' % kv for kv in top), counts['path-string'], counts['other'],
            ('; ' + '; '.join(others)) if others else ''))


if __name__ == '__main__':
    main()
