# -*- coding: utf-8 -*-
"""Round 10, model group A (r10-art-a): copy the LIVE stand-in models the solar previews stand beside (mine, modern
mine, town, vertical farm = condenser, the live solar soltown) with their textures into art3d/out/r10/_live/<key>/,
read only from the game's FPK archives and loose Assets (later wins). Run once: python scenes/_r10_solar_live.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
HZ = os.path.dirname(ART3D)
MOD = os.path.dirname(HZ)
BTS = os.path.dirname(os.path.dirname(MOD))
CIV = os.path.dirname(BTS)
sys.path.insert(0, ART3D)
sys.path.insert(0, os.path.join(HZ, 'art'))
import fpk  # noqa: E402
import nifkit  # noqa: E402

OUT = os.path.join(ART3D, 'out', 'r10', '_live')
ARCH = [os.path.join(CIV, 'Assets', 'Art0.FPK'), os.path.join(BTS, 'Assets', 'Art0.FPK')] + \
       [os.path.join(MOD, 'Assets', n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]
WANT = {      # key -> (nif path in the archives, lower case)
    'mine': 'art/structures/improvements/mine/mine.nif',
    'mine_modern': 'art/structures/improvements/mine/mine_modern.nif',
    'town': 'art/structures/improvements/town/town.nif',
    'condenser': 'art/structures/improvements/condenser/condenser.nif',
    'soltown': 'art/structures/improvements/solar/soltown.nif',
    'windmill_mod': 'art/structures/improvements/windmill/windmill_mod.nif',   # base game (BtS Art0.FPK): the live Wind Turbine
    'oilwell': 'art/structures/improvements/oilwell/oilwell.nif',              # the Groundwater Well's stand-in
    'fishing_boats': 'art/structures/improvements/waterworked/waterworked.nif',
}


def main():
    idx = {}
    for a in ARCH:
        if os.path.isfile(a):
            for name, (size, off) in fpk.read_index(a).items():
                idx[name.lower()] = (a, size, off)

    def get(name):
        a, size, off = idx[name]
        with open(a, 'rb') as f:
            f.seek(off)
            return f.read(size)

    for key, nif in WANT.items():
        d = os.path.join(OUT, key)
        os.makedirs(d, exist_ok=True)
        if nif not in idx:
            cands = [n for n in idx if n.endswith('/' + os.path.basename(nif))]
            print(key, 'not at', nif, 'candidates', cands[:6])
            if not cands:
                continue
            nif = cands[0]
        p = os.path.join(d, os.path.basename(nif))
        open(p, 'wb').write(get(nif))
        folder = os.path.dirname(nif) + '/'
        m = nifkit.load(p)
        texs = set()
        for s in m['shapes']:
            for slot, t in s['props']['textures'].items():
                if t and t[0]:
                    texs.add(os.path.basename(t[0].replace('\\', '/')).lower())
        got = []
        for t in sorted(texs):
            c = [n for n in idx if n == folder + t] or [n for n in idx if n.endswith('/' + t)]
            if c:
                open(os.path.join(d, t), 'wb').write(get(c[0]))
                got.append(t)
        print(key, nif, 'textures', sorted(texs), 'copied', got)


if __name__ == '__main__':
    main()
