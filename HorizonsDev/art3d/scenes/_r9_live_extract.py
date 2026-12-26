# -*- coding: utf-8 -*-
"""Round 9 (batch BR): copy the LIVE improvement models that BR's improvement art defines use today into
art3d/out/hz_r9_live/<name>/, read-only from the game's files, so the resource previews can show them for scale.

    Starbase   Art/Units/FinalFrontier_Starbase/Starbase.nif      (BtS Assets, loose)
    coremine   Art/Structures/Improvements/Core_Mine/coremine.nif (C2C FPK)
    condenser  Art/Structures/Improvements/Condenser/condenser.nif (already in out/hz_r8_live/condenser)
    lighthouse Art/Structures/buildings/Lighthouse/Lighthouse.nif (vanilla Assets Art0.FPK)
    soltown    Art/Structures/Improvements/Solar/soltown.nif      (C2C FPK)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
HZ = os.path.dirname(ART3D)
MOD = os.path.dirname(HZ)
BTS = os.path.dirname(os.path.dirname(MOD))                 # ...\Beyond the Sword
CIV = os.path.dirname(BTS)
sys.path.insert(0, os.path.join(HZ, 'art'))
import fpk  # noqa: E402

OUT = os.path.join(ART3D, 'out', 'hz_r9_live')
ARCH = [os.path.join(CIV, 'Assets', 'Art0.FPK')] + [os.path.join(BTS, 'Assets', n) for n in ('Art0.FPK',)] + \
       [os.path.join(MOD, 'Assets', n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]
LOOSE = [os.path.join(CIV, 'Assets'), os.path.join(BTS, 'Assets'), os.path.join(MOD, 'Assets')]   # later wins

WANT = {
    'starbase': 'art/units/finalfrontier_starbase/',
    'coremine': 'art/structures/improvements/core_mine/',
    'lighthouse': 'art/structures/buildings/lighthouse/',
    'soltown': 'art/structures/improvements/solar/',
}


def main():
    idx = {}
    for a in ARCH:
        if os.path.isfile(a):
            try:
                for name, (size, off) in fpk.read_index(a).items():
                    idx[name] = (a, size, off)
            except Exception as e:  # noqa: BLE001
                print('skip archive', a, e)
    for key, sub in WANT.items():
        d = os.path.join(OUT, key)
        os.makedirs(d, exist_ok=True)
        n = 0
        for name, (a, size, off) in sorted(idx.items()):
            # only the folder itself, not sub folders (lighthouse has regional variants)
            if name.startswith(sub) and '/' not in name[len(sub):]:
                with open(a, 'rb') as f:
                    f.seek(off)
                    data = f.read(size)
                open(os.path.join(d, os.path.basename(name)), 'wb').write(data)
                n += 1
        for root in LOOSE:
            p = os.path.join(root, *sub.strip('/').split('/'))
            # case-insensitive walk to the folder
            cur = root
            ok = True
            for part in sub.strip('/').split('/'):
                if not os.path.isdir(cur):
                    ok = False
                    break
                m = [x for x in os.listdir(cur) if x.lower() == part]
                if not m:
                    ok = False
                    break
                cur = os.path.join(cur, m[0])
            if ok and os.path.isdir(cur):
                for fn in os.listdir(cur):
                    fp = os.path.join(cur, fn)
                    if os.path.isfile(fp) and fn.lower().endswith(('.nif', '.dds')):
                        shutil.copyfile(fp, os.path.join(d, fn))
                        n += 1
        print(key, n, 'files ->', d)
    src = os.path.join(ART3D, 'out', 'hz_r8_live', 'condenser')
    d = os.path.join(OUT, 'condenser')
    os.makedirs(d, exist_ok=True)
    for fn in os.listdir(src):
        shutil.copyfile(os.path.join(src, fn), os.path.join(d, fn))
    print('condenser copied from hz_r8_live')


if __name__ == '__main__':
    main()
