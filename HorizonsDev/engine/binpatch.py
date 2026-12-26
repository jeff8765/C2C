# -*- coding: utf-8 -*-
"""One-byte performance patch of the INSTALLED game DLL (Assets\\CvGameCoreDLL.dll, build v44.BETA.8419).

    python binpatch.py status      show whether the patch is applied
    python binpatch.py show        hex dump of the function
    python binpatch.py apply       back up the DLL (once) and apply
    python binpatch.py revert      restore the original byte

What it does: CvPlayer::recalculateAllResourceConsumption() is made to return immediately.  The function recomputes,
for every player every turn, how much of each of ~900 resources the empire "consumes" (every resource x every city x
every building).  The result is read in exactly one place, the Resource Depletion option's depletion roll
(CvPlot::doBonusDepletion).  With that option off - the default, and off in this player's settings - the work is pure
overhead: 19% of the turn processing of a 160-city empire in the profile of 2026-11-11.

Side effect: with the Resource Depletion option ON, the depletion odds would no longer scale with how heavily a
resource is used.  The proper fix (skip the recalculation only when the option is off) is one of the source patches
in apply_perf_patches.py and replaces this patch as soon as the DLL is rebuilt.

Safety: the byte is only written if the function's bytes match the expected ones for this exact build; a backup
(CvGameCoreDLL.dll.pre-horizons-perf.bak) is kept next to the DLL.
"""
import os, struct, sys, shutil, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
DLL = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'CvGameCoreDLL.dll')
BAK = DLL + '.pre-horizons-perf.bak'
RVA = 0x2C32C0          # CvPlayer::recalculateAllResourceConsumption (from CvGameCoreDLL.pdb), 51 bytes
SIZE = 51
EXPECT_SHA1 = '1609901799aaaf2f676b7f532402d222e56ee63b'   # the 51 original bytes: push esi / xor esi,esi / ... loop ... / pop esi / ret


def rva_to_offset(data, rva):
    pe = struct.unpack_from('<I', data, 0x3C)[0]
    nsec = struct.unpack_from('<H', data, pe + 6)[0]
    opt = struct.unpack_from('<H', data, pe + 20)[0]
    sec = pe + 24 + opt
    for i in range(nsec):
        name, vsize, vaddr, rsize, raw = struct.unpack_from('<8sIIII', data, sec + 40 * i)
        if vaddr <= rva < vaddr + max(vsize, rsize):
            return raw + (rva - vaddr), name.rstrip(b'\0').decode()
    raise SystemExit('rva not in any section')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    data = bytearray(open(DLL, 'rb').read())
    off, sec = rva_to_offset(data, RVA)
    body = bytes(data[off:off + SIZE])
    if cmd == 'show':
        print('file offset 0x%X in section %s, dll size %d' % (off, sec, len(data)))
        for i in range(0, SIZE, 16):
            print('  %04X  %s' % (i, ' '.join('%02X' % b for b in body[i:i + 16])))
        print('sha1 of the %d bytes: %s' % (SIZE, hashlib.sha1(body).hexdigest()))
        return
    if cmd in ('status', 'apply', 'revert') and os.path.exists(BAK):
        # the byte patch only makes sense on the mod's own DLL; a rebuilt DLL (see dllswap.py) has other code there
        ob = bytearray(open(BAK, 'rb').read())
        one = bytearray(ob)
        one[off] = 0xC3
        if bytes(data) not in (bytes(ob), bytes(one)):
            raise SystemExit('the DLL in use is not the mod\'s own build (a rebuilt DLL is installed) - '
                             'use "python dllswap.py status" / "python dllswap.py use original|onebyte" instead')
    patched = body[0] == 0xC3
    orig = body if not patched else None
    if cmd == 'status':
        print('patched' if patched else 'original', '(first byte %02X)' % body[0], '| backup present:', os.path.exists(BAK))
        return
    if cmd == 'apply':
        if patched:
            print('already applied')
            return
        if EXPECT_SHA1 and hashlib.sha1(body).hexdigest() != EXPECT_SHA1:
            raise SystemExit('the function bytes are not the expected ones for build v44.BETA.8419 - not patching')
        if not os.path.exists(BAK):
            shutil.copy2(DLL, BAK)
        data[off] = 0xC3
        open(DLL, 'wb').write(data)
        print('applied: byte at file offset 0x%X  %02X -> C3 (backup: %s)' % (off, body[0], os.path.basename(BAK)))
        return
    if cmd == 'revert':
        if not patched:
            print('not applied')
            return
        if not os.path.exists(BAK):
            raise SystemExit('no backup to take the original byte from')
        ob = open(BAK, 'rb').read()[off]
        data[off] = ob
        open(DLL, 'wb').write(data)
        print('reverted: byte at file offset 0x%X  C3 -> %02X' % (off, ob))
        return
    raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
