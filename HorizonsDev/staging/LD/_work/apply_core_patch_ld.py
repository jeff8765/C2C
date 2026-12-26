# -*- coding: utf-8 -*-
"""Installer helper for batch LD: the Python core patches described in core_patch_LD.md.

    python apply_core_patch_ld.py check   [<mod root>]   report whether each patch is applied
    python apply_core_patch_ld.py apply   [<mod root>]   apply (backup <file>.pre-horizons.bak first; idempotent)

Only text insertions after a unique anchor line; nothing is removed. integrate.py uninstall restores the .bak files.
"""
import os, shutil, sys

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
BAK = '.pre-horizons.bak'

PATCHES = [
    # (file relative to the mod root, anchor (must occur exactly once), text inserted right after the anchor, required?)
    ('Assets/Python/EntryPoints/CvCultureLinkInterface.py',
     '\t\tcoords.append(GeographicalCoordinate("CIVILIZATION_ARAWAK", 14.53, -75.82))\n',
     '\t# Horizons (batch LD): the four new civilizations\n'
     '\tif (GC.getInfoTypeForString("CIVILIZATION_HZ_SCYTHIA", True) > -1):\n'
     '\t\tcoords.append(GeographicalCoordinate("CIVILIZATION_HZ_SCYTHIA", 47.480, 34.420))\n'
     '\tif (GC.getInfoTypeForString("CIVILIZATION_HZ_TIBET", True) > -1):\n'
     '\t\tcoords.append(GeographicalCoordinate("CIVILIZATION_HZ_TIBET", 29.650, 91.100))\n'
     '\tif (GC.getInfoTypeForString("CIVILIZATION_HZ_POLAND", True) > -1):\n'
     '\t\tcoords.append(GeographicalCoordinate("CIVILIZATION_HZ_POLAND", 50.061, 19.937))\n'
     '\tif (GC.getInfoTypeForString("CIVILIZATION_HZ_BENIN", True) > -1):\n'
     '\t\tcoords.append(GeographicalCoordinate("CIVILIZATION_HZ_BENIN", 6.335, 5.627))\n',
     True),
    ('Assets/Python/Contrib/DynamicCivNames.py',
     '\t\tGC.getInfoTypeForString("LEADER_THEODORA"),\n',
     '\t\tGC.getInfoTypeForString("LEADER_HZ_PUDUHEPA"),\n'
     '\t\tGC.getInfoTypeForString("LEADER_HZ_LADY_SIX_SKY"),\n'
     '\t\tGC.getInfoTypeForString("LEADER_HZ_ISABEL"),\n'
     '\t\tGC.getInfoTypeForString("LEADER_HZ_TOMYRIS"),\n',
     False),
]


def main(argv):
    mode = argv[0] if argv else 'check'
    root = argv[1] if len(argv) > 1 else MOD
    bad = 0
    for rel, anchor, text, required in PATCHES:
        path = os.path.join(root, rel.replace('/', os.sep))
        raw = open(path, 'rb').read().decode('latin-1')
        crlf = '\r\n' in raw
        src = raw.replace('\r\n', '\n')
        n = src.count(anchor)
        done = text in src
        state = 'applied' if done else ('anchor found' if n == 1 else 'ANCHOR FOUND %d TIMES' % n)
        print('%-55s %-9s %s' % (rel, 'required' if required else 'optional', state))
        if mode != 'apply' or done:
            continue
        if n != 1:
            bad += 1
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        out = src.replace(anchor, anchor + text, 1)
        if crlf:
            out = out.replace('\n', '\r\n')
        open(path, 'wb').write(out.encode('latin-1'))
        print('    -> patched (backup %s)' % os.path.basename(path + BAK))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
