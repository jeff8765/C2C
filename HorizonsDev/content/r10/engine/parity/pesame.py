# -*- coding: ascii -*-
"""Byte comparison of two PE files section by section (agent r10-eng-core1, 2026-11-17, decision 28 control C0).
    python pesame.py A.dll B.dll
Reports, for every section, size and the number of differing bytes; the header differences are listed by field
(TimeDateStamp, CheckSum and the debug directory's timestamp / PDB GUID / age are expected to differ between builds).
Read only."""
import struct
import sys


def sections(data):
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    nsec = struct.unpack_from('<H', data, pe + 6)[0]
    optsize = struct.unpack_from('<H', data, pe + 20)[0]
    tds = struct.unpack_from('<I', data, pe + 8)[0]
    opt = pe + 24
    chk = struct.unpack_from('<I', data, opt + 64)[0]
    secs = []
    off = opt + optsize
    for i in range(nsec):
        name = data[off:off + 8].rstrip(b'\0').decode('ascii')
        vsize, va, rsize, rptr = struct.unpack_from('<IIII', data, off + 8)
        secs.append((name, va, vsize, rptr, rsize))
        off += 40
    # debug directory (data directory 6)
    ddva, ddsize = struct.unpack_from('<II', data, opt + 96 + 6 * 8)
    return {'tds': tds, 'checksum': chk, 'secs': secs, 'debugdir': (ddva, ddsize), 'hdrsize': off}


def rva2off(info, rva):
    for name, va, vsize, rptr, rsize in info['secs']:
        if va <= rva < va + max(vsize, rsize):
            return rptr + rva - va
    return None


def main():
    a = open(sys.argv[1], 'rb').read()
    b = open(sys.argv[2], 'rb').read()
    ia, ib = sections(a), sections(b)
    print('file sizes: %d / %d' % (len(a), len(b)))
    print('TimeDateStamp: %08x / %08x; CheckSum: %08x / %08x' % (ia['tds'], ib['tds'], ia['checksum'], ib['checksum']))
    # mask the debug directory entries' timestamps and the CodeView record (GUID + age) for the .rdata comparison
    masks = []
    for info, data in ((ia, a), (ib, b)):
        m = set()
        ddva, ddsize = info['debugdir']
        o = rva2off(info, ddva)
        if o is not None:
            for e in range(ddsize // 28):
                eo = o + e * 28
                m.update(range(eo + 4, eo + 8))                       # TimeDateStamp of the entry
                size, rva, ptr = struct.unpack_from('<III', data, eo + 16)
                if data[ptr:ptr + 4] == b'RSDS':
                    m.update(range(ptr + 4, ptr + 24))                # GUID + age
        masks.append(m)
    total = 0
    for (na, vaa, vsa, pa, ra), (nb, vab, vsb, pb, rb) in zip(ia['secs'], ib['secs']):
        sa, sb = a[pa:pa + ra], b[pb:pb + rb]
        n = min(len(sa), len(sb))
        diff = [i for i in range(n) if sa[i] != sb[i] and (pa + i) not in masks[0] and (pb + i) not in masks[1]]
        extra = abs(len(sa) - len(sb))
        total += len(diff) + extra
        first = ('first at section offset 0x%x' % diff[0]) if diff else ''
        print('%-8s va %08x/%08x vsize %d/%d raw %d/%d: %d differing bytes%s %s' % (
            na if na == nb else na + '|' + nb, vaa, vab, vsa, vsb, ra, rb, len(diff),
            (', %d bytes only on one side' % extra) if extra else '', first))
    print('RESULT: %s' % ('IDENTICAL apart from timestamps / checksum / PDB id' if total == 0 else '%d bytes differ' % total))


if __name__ == '__main__':
    main()
