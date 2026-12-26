# -*- coding: utf-8 -*-
"""Batches GL / GW / GO, read-only helper: does an art path (NIF, KFM, texture) resolve to a real file?

    python lwo_art_resolve.py <Art/... path> [...]      -> where each one is found, or MISSING

Where the game looks (first hit wins; case-insensitive, '/' = '\\'):
  1. the staged round-10 batches   HZ\\staging\\G*\\Assets\\<path>        (files our install adds)
  2. the mod's loose files          <mod>\\Assets\\<path>
  3. the mod's FPKs                 <mod>\\Assets\\C2C0..3.FPK, C2CPatch0.FPK   (HZ\\art\\fpk.read_index, as tools\\fpk_extract.py)
  4. Beyond the Sword's loose files <BtS>\\Assets\\<path>, then Warlords' and the base game's
  5. the base game's FPK            <Civ4>\\Assets\\Art0.FPK              (holds e.g. the BtS windmill_mod.nif)
"""
import glob
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.dirname(HZ)
BTS = os.path.dirname(os.path.dirname(MOD))          # ...\Beyond the Sword
CIV4 = os.path.dirname(BTS)                          # ...\Sid Meier's Civilization IV Beyond the Sword
sys.path.insert(0, os.path.join(HZ, 'art'))
import fpk  # noqa: E402

MOD_FPKS = [os.path.join(MOD, 'Assets', n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]
BASE_FPKS = [os.path.join(CIV4, 'Assets', 'Art0.FPK')]
LOOSE = [os.path.join(MOD, 'Assets'), os.path.join(BTS, 'Assets'), os.path.join(CIV4, 'Warlords', 'Assets'),
         os.path.join(CIV4, 'Assets')]
_IDX = None


def _index():
    global _IDX
    if _IDX is None:
        _IDX = {}
        for a in MOD_FPKS + BASE_FPKS:
            if os.path.isfile(a):
                for name in fpk.read_index(a):
                    _IDX.setdefault(name.lower().replace('\\', '/'), os.path.basename(a))
    return _IDX


def _loose(base, rel):
    """Case-insensitive file lookup below base (Windows is case-insensitive; isfile does it)."""
    p = os.path.join(base, rel.replace('/', os.sep))
    return p if os.path.isfile(p) else None


def resolve(path):
    """-> description of where the file is found, or None."""
    rel = path.strip().replace('\\', '/')
    if not rel:
        return None
    for st in sorted(glob.glob(os.path.join(HZ, 'staging', 'G*', 'Assets'))):
        p = _loose(st, rel)
        if p:
            return 'staged ' + os.path.relpath(p, HZ)
    p = _loose(LOOSE[0], rel)
    if p:
        return 'mod loose'
    key = rel.lower()
    hit = _index().get(key)
    if hit:
        return hit
    for base in LOOSE[1:]:
        p = _loose(base, rel)
        if p:
            return 'loose ' + base
    return None


if __name__ == '__main__':
    for a in sys.argv[1:]:
        print('%-90s %s' % (a, resolve(a) or 'MISSING'))
