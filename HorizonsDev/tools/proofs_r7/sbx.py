# -*- coding: utf-8 -*-
"""Round 7 proofs: sandbox copies of the files the pack touches, and byte-exact snapshots of them.

    python tools/proofs_r7/sbx.py make <dir>                 copy the live files into <dir> (a mod root for HZ_MOD_ROOT)
    python tools/proofs_r7/sbx.py snap <dir> <out.json>      sha256 of every file below <dir>
    python tools/proofs_r7/sbx.py diff <a.json> <b.json>     added / removed / changed; exit 1 if anything differs
    python tools/proofs_r7/sbx.py same <dir> <snap.json>     snap + diff in one step

Read-only for the game: `make` only reads <mod>\\Assets and <mod>\\PrivateMaps. The sandbox holds everything install,
uninstall, remove and test_stage can touch: the pack's own folders, the mod's Python, the module load file, the P2K and
FutureBuildings building files, the Sol map script, and (round 7) the core tech folder and the game fonts - each with
the backups that exist beside it.
"""
import hashlib, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DIRS = [
    ('Assets', 'Modules', 'Horizons'),
    ('Assets', 'Modules', 'FutureBuildings'),
    ('Assets', 'XML', 'GameText', 'Modules', 'Horizons'),
    ('Assets', 'XML', 'Technologies'),
    ('Assets', 'Python'),
    ('Assets', 'res', 'Fonts'),
    ('Assets', 'art', 'Interface', 'Buttons', 'Horizons'),
    ('Assets', 'art', 'Movies', 'Horizons'),
    ('Assets', 'art', 'Event_Images', 'Horizons'),
    ('Assets', 'art', 'LeaderHeads', 'Horizons'),
    ('Assets', 'art', 'Interface', 'TeamColor', 'Horizons'),
    ('Assets', 'art', 'Terrain', 'Horizons'),
    ('Assets', 'art', 'Units', 'Horizons'),         # round 8: batch WA's animal re-skins
]
FILES = [
    ('Assets', 'Modules', 'MLF_CIV4ModularLoadingControls.xml'),
    ('Assets', 'Modules', 'Pepper2000', 'P2K_CIV4BuildingInfos.xml'),
    ('PrivateMaps', 'C2C_Sol.py'),
]
SKIP = ('test_stage_manifest.json',)


def make(dst):
    if os.path.exists(dst) and os.listdir(dst):
        raise SystemExit('%s exists and is not empty' % dst)
    n = 0
    for parts in DIRS:
        src = os.path.join(MOD, *parts)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, *parts), ignore=shutil.ignore_patterns('__pycache__'))
            n += sum(len(f) for _, _, f in os.walk(os.path.join(dst, *parts)))
    for parts in FILES:
        src = os.path.join(MOD, *parts)
        for p in (src, src + '.pre-horizons.bak'):
            if os.path.isfile(p):
                d = os.path.join(dst, os.path.relpath(p, MOD))
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(p, d)
                n += 1
    print('sandbox %s: %d files' % (dst, n))


def snap(root):
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != 'test_stage_manifest.files' and not d.startswith('pruned_')]
        for f in files:
            if f in SKIP:
                continue
            p = os.path.join(base, f)
            out[os.path.relpath(p, root).replace(os.sep, '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out


def diff(a, b, limit=40):
    add = sorted(set(b) - set(a))
    rem = sorted(set(a) - set(b))
    ch = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    for sign, ks in (('+', add), ('-', rem), ('~', ch)):
        for k in ks[:limit]:
            print('  %s %s' % (sign, k))
        if len(ks) > limit:
            print('  %s ... %d more' % (sign, len(ks) - limit))
    print('added %d, removed %d, changed %d, identical %d' % (len(add), len(rem), len(ch), len(set(a) & set(b)) - len(ch)))
    return 1 if (add or rem or ch) else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'make':
        make(a[1])
    elif len(a) == 3 and a[0] == 'snap':
        s = snap(a[1])
        json.dump(s, open(a[2], 'w'))
        print('%d files' % len(s))
    elif len(a) == 3 and a[0] == 'diff':
        sys.exit(diff(json.load(open(a[1])), json.load(open(a[2]))))
    elif len(a) == 3 and a[0] == 'same':
        sys.exit(diff(json.load(open(a[2])), snap(a[1])))
    else:
        raise SystemExit(__doc__)
