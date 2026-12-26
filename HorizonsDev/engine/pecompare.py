# -*- coding: utf-8 -*-
"""Compare two builds of the game DLL at the level the game's exe cares about: machine type, sections, the exported
functions (the exe links to the DLL by export name) and the imported DLLs / functions.

    python pecompare.py <original dll> <new dll>
"""
import struct, sys


def cstr(d, off):
    end = d.index(b'\0', off)
    return d[off:end].decode('latin-1')


class PE:
    def __init__(self, path):
        self.d = d = open(path, 'rb').read()
        pe = struct.unpack_from('<I', d, 0x3C)[0]
        assert d[pe:pe + 4] == b'PE\0\0'
        self.machine, nsec, self.timestamp = struct.unpack_from('<HHI', d, pe + 4)
        optsize, self.characteristics = struct.unpack_from('<HH', d, pe + 20)
        opt = pe + 24
        self.magic = struct.unpack_from('<H', d, opt)[0]
        self.linker = struct.unpack_from('<BB', d, opt + 2)
        self.image_base = struct.unpack_from('<I', d, opt + 28)[0]
        self.subsystem = struct.unpack_from('<H', d, opt + 68)[0]
        self.dirs = [struct.unpack_from('<II', d, opt + 96 + 8 * i) for i in range(16)]
        self.sections = []
        s = opt + optsize
        for i in range(nsec):
            name, vsize, vaddr, rsize, raw = struct.unpack_from('<8sIIII', d, s + 40 * i)
            flags = struct.unpack_from('<I', d, s + 40 * i + 36)[0]
            self.sections.append((name.rstrip(b'\0').decode(), vaddr, vsize, raw, rsize, flags))

    def off(self, rva):
        for name, vaddr, vsize, raw, rsize, flags in self.sections:
            if vaddr <= rva < vaddr + max(vsize, rsize):
                return raw + rva - vaddr
        raise ValueError(hex(rva))

    def exports(self):
        rva, size = self.dirs[0]
        if not rva:
            return {}
        d = self.d
        o = self.off(rva)
        nfunc, nnames, afunc, anames, aords = struct.unpack_from('<IIIII', d, o + 20)
        base = struct.unpack_from('<I', d, o + 16)[0]
        out = {}
        for i in range(nnames):
            n = cstr(d, self.off(struct.unpack_from('<I', d, self.off(anames) + 4 * i)[0]))
            ordv = struct.unpack_from('<H', d, self.off(aords) + 2 * i)[0]
            out[n] = ordv + base
        self.nfunc = nfunc
        return out

    def imports(self):
        rva, size = self.dirs[1]
        d = self.d
        out = {}
        o = self.off(rva)
        while True:
            ilt, ts, fwd, name, iat = struct.unpack_from('<IIIII', d, o)
            if not name:
                break
            dll = cstr(d, self.off(name)).lower()
            funcs = []
            t = self.off(ilt or iat)
            while True:
                v = struct.unpack_from('<I', d, t)[0]
                if not v:
                    break
                if v & 0x80000000:
                    funcs.append('#%d' % (v & 0xFFFF))
                else:
                    funcs.append(cstr(d, self.off(v) + 2))
                t += 4
            out[dll] = set(funcs)
            o += 20
        return out


def main():
    a, b = PE(sys.argv[1]), PE(sys.argv[2])
    ok = True
    for what in ('machine', 'magic', 'linker', 'characteristics', 'subsystem', 'image_base'):
        va, vb = getattr(a, what), getattr(b, what)
        same = va == vb
        ok &= same
        print('%-16s %s %s  %s' % (what, va if not isinstance(va, int) else hex(va), '' if same else '!= %s' % (vb if not isinstance(vb, int) else hex(vb)), 'same' if same else 'DIFFERENT'))
    print('sections (name, virtual size, raw size):')
    for sa, sb in zip(a.sections, b.sections):
        print('   %-8s %9d %9d   |   %-8s %9d %9d   %s' % (sa[0], sa[2], sa[4], sb[0], sb[2], sb[4], '' if sa[0] == sb[0] and sa[5] == sb[5] else 'DIFFERENT NAME/FLAGS'))
        ok &= sa[0] == sb[0] and sa[5] == sb[5]
    ok &= len(a.sections) == len(b.sections)
    ea, eb = a.exports(), b.exports()
    print('exports: %d vs %d names; only in original: %d, only in new: %d; ordinals equal for common names: %s' % (
        len(ea), len(eb), len(set(ea) - set(eb)), len(set(eb) - set(ea)), all(ea[n] == eb[n] for n in set(ea) & set(eb))))
    for n in sorted(set(ea) - set(eb))[:15]:
        print('   missing in new: ' + n[:150])
    for n in sorted(set(eb) - set(ea))[:15]:
        print('   new only:       ' + n[:150])
    ok &= set(ea) == set(eb)
    ia, ib = a.imports(), b.imports()
    print('imports: %d vs %d dlls' % (len(ia), len(ib)))
    for dll in sorted(set(ia) | set(ib)):
        fa, fb = ia.get(dll, set()), ib.get(dll, set())
        print('   %-22s %4d vs %4d functions%s' % (dll, len(fa), len(fb), '' if fa == fb else '   only original: %s   only new: %s' % (sorted(fa - fb)[:8], sorted(fb - fa)[:8])))
        ok &= dll in ia and dll in ib
        ok &= not (fb - fa) or dll in ia      # new imports are fine as long as the dll is one the original already used
    print('RESULT: %s' % ('compatible at the interface level' if ok else 'DIFFERENCES - look above'))


if __name__ == '__main__':
    main()
