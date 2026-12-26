# -*- coding: utf-8 -*-
"""Choose which game DLL the mod uses (Assets\\CvGameCoreDLL.dll).

    python dllswap.py status
    python dllswap.py use original     the mod's own DLL, exactly as shipped with build v44.BETA.8419
    python dllswap.py use onebyte      the mod's own DLL with the one-byte patch (see binpatch.py)
    python dllswap.py use rebuilt      the DLL compiled from engine\\c2c with the Horizons performance patches (round 1)
    python dllswap.py use rebuilt2     the same with the round-2 patches as well
    python dllswap.py use rebuilt6     rounds 1-5 plus "Automate Tour" for the Horizons troupes (the variant in use)

The variants live here:
    original   Assets\\CvGameCoreDLL.dll.pre-horizons-perf.bak   (+ CvGameCoreDLL.pdb.pre-horizons-perf.bak, its symbols)
    onebyte    made from "original" on the fly
    <name>     engine\\dll\\<name>\\CvGameCoreDLL.dll (+ .pdb) - every folder there is a variant of that name

The symbol file (.pdb) next to the DLL is switched along with it; the game itself does not need it, crash dumps and
bench\\sampler.ps1 do.  Refuses to do anything while the game is running.
"""
import os, sys, shutil, hashlib, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets')
DLL = os.path.join(ASSETS, 'CvGameCoreDLL.dll')
PDB = os.path.join(ASSETS, 'CvGameCoreDLL.pdb')
BAK = DLL + '.pre-horizons-perf.bak'
PDB_BAK = PDB + '.pre-horizons-perf.bak'
REBUILT = os.path.join(HERE, 'dll', 'rebuilt', 'CvGameCoreDLL.dll')
REBUILT_PDB = os.path.join(HERE, 'dll', 'rebuilt', 'CvGameCoreDLL.pdb')

sys.path.insert(0, HERE)
from binpatch import rva_to_offset, RVA, SIZE, EXPECT_SHA1   # noqa: E402


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def read(p):
    with open(p, 'rb') as f:
        return f.read()


def game_running():
    out = subprocess.run(['tasklist', '/NH', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe'], capture_output=True, text=True).stdout
    return 'Civ4BeyondSword.exe' in out


def variants():
    """name -> (dll bytes or None, pdb path or None)"""
    v = {}
    if os.path.isfile(BAK):
        orig = read(BAK)
        off, _ = rva_to_offset(orig, RVA)
        if sha1(orig[off:off + SIZE]) != EXPECT_SHA1:
            raise SystemExit('the backup %s is not the DLL of build v44.BETA.8419' % os.path.basename(BAK))
        pdb = PDB_BAK if os.path.isfile(PDB_BAK) else None
        v['original'] = (orig, pdb)
        one = bytearray(orig)
        one[off] = 0xC3
        v['onebyte'] = (bytes(one), pdb)
    d = os.path.join(HERE, 'dll')
    if os.path.isdir(d):
        for name in sorted(os.listdir(d)):      # any folder under engine\dll is a variant of that name
            p = os.path.join(d, name, 'CvGameCoreDLL.dll')
            if os.path.isfile(p):
                pdb = os.path.join(d, name, 'CvGameCoreDLL.pdb')
                v[name] = (read(p), pdb if os.path.isfile(pdb) else None)
    return v


def identify(v=None):
    v = v or variants()
    live = sha1(read(DLL))
    for name, (data, pdb) in v.items():
        if sha1(data) == live:
            return name
    return 'unknown'


# Variants that know AUTOMATE_PERFORM ("Automate Tour" of the Horizons troupes, apply_patches6.py).  The module file
# below names that automation type; an older DLL does not know it.
AUTOMATE_FILE = os.path.join(ASSETS, 'Modules', 'Horizons', 'Horizons_QP_CIV4AutomateInfos.xml')
KNOWS_AUTOMATE_PERFORM = ('rebuilt14', 'rebuilt13', 'rebuilt12', 'rebuilt11', 'rebuilt10', 'rebuilt9', 'rebuilt8', 'rebuilt6', 'rebuilt7', 'rebuilt7g', 'rebuilt8-gfxprobe', 'rebuilt8-e1', 'rebuilt7h', 'rebuilt8-rc3', 'rebuilt7g-trace', 'rebuilt7h-trace', 'rebuilt8-ctl1')


def knows_automate(data):
    """round 13 (r13-tools): the DLL's own strings decide. A DLL that registers AUTOMATE_PERFORM carries the type name as
    a literal (rebuilt6 and later: 1 occurrence; the mod's own DLL and rebuilt5: none), so no name list goes stale when a
    new variant (rebuilt16 ...) comes."""
    return b'AUTOMATE_PERFORM' in data


def warn_automate(name, data=None):
    if data is None:
        data = read(DLL)
    if not knows_automate(data) and os.path.isfile(AUTOMATE_FILE):
        print('WARNING: %s does not know AUTOMATE_PERFORM (the name is not among the DLL\'s strings), but %s is installed.\n'
              '         Delete that file (the troupes lose their "Automate Tour" button) or switch back to a DLL that knows it (%s).'
              % (name, os.path.relpath(AUTOMATE_FILE, os.path.dirname(ASSETS)), ' / '.join(KNOWS_AUTOMATE_PERFORM[:3]) + ' / rebuilt15b ...'))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'status':
        v = variants()
        print('in use: %s  (%d bytes, sha1 %s)' % (identify(v), os.path.getsize(DLL), sha1(read(DLL))[:12]))
        for name, (data, pdb) in sorted(v.items()):
            print('  available: %-9s %9d bytes, sha1 %s, symbols: %s' % (name, len(data), sha1(data)[:12], 'yes' if pdb else 'the mod\'s own (in place)'))
        warn_automate(identify(v), read(DLL))
        return
    if cmd == 'use' and len(sys.argv) > 2:
        want = sys.argv[2]
        if game_running():
            raise SystemExit('the game is running - close it first')
        if not os.path.isfile(BAK):
            # first time: the live DLL must be the mod's own (possibly with the one-byte patch) - keep it
            live = bytearray(read(DLL))
            off, _ = rva_to_offset(live, RVA)
            if live[off] == 0xC3:
                raise SystemExit('no backup of the original DLL and the live one is already patched - stop')
            if sha1(bytes(live[off:off + SIZE])) != EXPECT_SHA1:
                raise SystemExit('the live DLL is not the one of build v44.BETA.8419 - stop')
            shutil.copy2(DLL, BAK)
        if not os.path.isfile(PDB_BAK):
            # the pdb in Assets belongs to the mod's own DLL as long as no rebuilt DLL was ever installed
            if identify() in ('original', 'onebyte') and os.path.isfile(PDB):
                shutil.copy2(PDB, PDB_BAK)
        v = variants()
        if want not in v:
            raise SystemExit('variant %r is not available (have: %s)' % (want, ', '.join(sorted(v))))
        data, pdb = v[want]
        if identify(v) == want:
            print('already in use: %s' % want)
        else:
            tmp = DLL + '.tmp'
            with open(tmp, 'wb') as f:
                f.write(data)
            os.replace(tmp, DLL)
        if pdb and (not os.path.isfile(PDB) or os.path.getsize(PDB) != os.path.getsize(pdb) or sha1(read(PDB)) != sha1(read(pdb))):
            shutil.copy2(pdb, PDB)
        print('in use now: %s  (%d bytes, sha1 %s)' % (identify(), os.path.getsize(DLL), sha1(read(DLL))[:12]))
        warn_automate(want, read(DLL))
        return
    raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
