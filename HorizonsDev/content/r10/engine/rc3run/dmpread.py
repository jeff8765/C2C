# dmpread.py: read a minidump's exception record, the faulting thread's stack words that fall in known modules, and
# the module list (read only, no debugger).  python dmpread.py <file.dmp>   (r10-bench, 2026-11-17, F8)
import struct, sys
d = open(sys.argv[1], 'rb').read()
sig, ver, nstreams, rva_dir = struct.unpack_from('<IIII', d, 0)
streams = {}
for i in range(nstreams):
    t, size, rva = struct.unpack_from('<III', d, rva_dir + 12 * i)
    streams[t] = (size, rva)
def mstr(rva):
    n = struct.unpack_from('<I', d, rva)[0]
    return d[rva + 4: rva + 4 + n].decode('utf-16-le')
mods = []
if 4 in streams:
    size, rva = streams[4]
    n = struct.unpack_from('<I', d, rva)[0]
    for i in range(n):
        o = rva + 4 + 108 * i
        base, msize, cks, ts, name_rva = struct.unpack_from('<QIIII', d, o)
        mods.append((base, msize, mstr(name_rva), ts))
def where(a):
    for base, msize, name, ts in mods:
        if base <= a < base + msize:
            return '%s+0x%x' % (name.split('\\')[-1], a - base)
    return None
tid_fault = None
if 6 in streams:
    size, rva = streams[6]
    tid_fault, _ = struct.unpack_from('<II', d, rva)
    code, flags, rec, addr, nparams = struct.unpack_from('<IIQQI', d, rva + 8)
    params = struct.unpack_from('<15Q', d, rva + 8 + 32)
    print('exception 0x%08x at 0x%x = %s, thread %d, params %s' % (code, addr, where(addr), tid_fault, [hex(p) for p in params[:nparams]]))
    ctx_size, ctx_rva = struct.unpack_from('<II', d, rva + 8 + 152)
    # x86 CONTEXT: Eip at 0xb8, Esp at 0xc4, Ebp at 0xb4
    if ctx_size >= 0xcc:
        ebp, eip = struct.unpack_from('<II', d, ctx_rva + 0xb4)
        esp = struct.unpack_from('<I', d, ctx_rva + 0xc4)[0]
        regs = dict(zip(['edi', 'esi', 'ebx', 'edx', 'ecx', 'eax'], struct.unpack_from('<6I', d, ctx_rva + 0x9c)))
        print('eip 0x%x (%s) esp 0x%x ebp 0x%x %s' % (eip, where(eip), esp, ebp, ' '.join('%s=%x' % kv for kv in regs.items())))
if 3 in streams and tid_fault is not None:
    size, rva = streams[3]
    n = struct.unpack_from('<I', d, rva)[0]
    for i in range(n):
        o = rva + 4 + 48 * i
        tid, sc, prio, pclass, teb = struct.unpack_from('<IIIIQ', d, o)
        start, msize, mrva = struct.unpack_from('<QII', d, o + 24)
        if tid != tid_fault:
            continue
        hits = []
        for k in range(0, msize - 3, 4):
            w = struct.unpack_from('<I', d, mrva + k)[0]
            wh = where(w)
            if wh and not wh.lower().startswith(('ntdll', 'kernel', 'msvcr', 'user32', 'kernelbase')):
                hits.append('[esp+0x%x] %s' % (k, wh))
        print('stack words in modules (%d bytes of stack saved):' % msize)
        for h in hits[:60]:
            print('  ' + h)
print('modules: %d' % len(mods))
for base, msize, name, ts in mods:
    if 'Caveman' in name or 'Civ4' in name:
        print('  0x%08x %8x %s ts %x' % (base, msize, name, ts))
