# -*- coding: utf-8 -*-
"""Round 7 engine research: pull the art folder of a bonus / improvement model out of the game's archives.

    python extract_models.py <out dir> <art folder> [<art folder> ...]
        e.g.  python extract_models.py models art/terrain/resources/wheat art/terrain/resources/corn
    python extract_models.py --list <substring>

Resolution order per file (first hit wins, like the game): mod loose Assets\\art, mod FPKs (C2CPatch0, C2C3..0),
Beyond the Sword loose Assets\\Art, Warlords loose, vanilla loose, vanilla Art0.FPK.
Each folder goes to <out dir>\\<folder with / replaced by __>\\<file name>.   Read-only for the game.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BTS = os.path.dirname(os.path.dirname(MOD))                   # ...\Beyond the Sword
ROOT = os.path.dirname(BTS)                                   # ...\Sid Meier's Civilization IV Beyond the Sword
sys.path.insert(0, os.path.join(MOD, "HorizonsDev", "art"))
import fpk  # noqa: E402

_cache = None


def sources():
    """list of (label, kind, index) ; index: {lower art path: locator}"""
    global _cache
    if _cache is not None:
        return _cache
    out = []

    def loose(label, base):
        idx = {}
        if os.path.isdir(base):
            for dp, dn, fn in os.walk(base):
                for f in fn:
                    full = os.path.join(dp, f)
                    rel = os.path.relpath(full, base).replace("\\", "/").lower()
                    idx["art/" + rel] = full
        out.append((label, "loose", idx))

    def arch(label, path):
        idx = {}
        if os.path.isfile(path):
            for name, (size, off) in fpk.read_index(path).items():
                idx[name] = (path, size, off)
        out.append((label, "fpk", idx))

    loose("mod loose", os.path.join(MOD, "Assets", "art"))
    for n in ("C2CPatch0.FPK", "C2C3.FPK", "C2C2.FPK", "C2C1.FPK", "C2C0.FPK"):
        arch("mod " + n, os.path.join(MOD, "Assets", n))
    loose("BtS loose", os.path.join(BTS, "Assets", "Art"))
    for n in sorted(os.listdir(os.path.join(BTS, "Assets"))):
        if n.lower().endswith(".fpk"):
            arch("BtS " + n, os.path.join(BTS, "Assets", n))
    loose("Warlords loose", os.path.join(ROOT, "Warlords", "Assets", "Art"))
    loose("vanilla loose", os.path.join(ROOT, "Assets", "Art"))
    arch("vanilla Art0.FPK", os.path.join(ROOT, "Assets", "Art0.FPK"))
    _cache = out
    return out


def resolve(path):
    """-> (label, bytes) or None"""
    key = path.replace("\\", "/").lower()
    for label, kind, idx in sources():
        if key in idx:
            loc = idx[key]
            if kind == "loose":
                with open(loc, "rb") as f:
                    return label, f.read()
            a, size, off = loc
            with open(a, "rb") as f:
                f.seek(off)
                return label, f.read(size)
    return None


def folder_files(folder):
    """{file name lower: (label)} for the union of all sources, first hit wins"""
    pre = folder.replace("\\", "/").lower().rstrip("/") + "/"
    seen = {}
    for label, kind, idx in sources():
        for name in idx:
            if name.startswith(pre) and "/" not in name[len(pre):]:
                seen.setdefault(name, label)
    return seen


def extract_folder(out, folder):
    files = folder_files(folder)
    d = os.path.join(out, folder.replace("\\", "/").lower().strip("/").replace("/", "__"))
    os.makedirs(d, exist_ok=True)
    rows = []
    for name in sorted(files):
        label, data = resolve(name)
        p = os.path.join(d, name.split("/")[-1])
        with open(p, "wb") as f:
            f.write(data)
        rows.append((name, len(data), label))
    return d, rows


def main():
    if sys.argv[1] == "--list":
        sub = sys.argv[2].lower().replace("\\", "/")
        seen = {}
        for label, kind, idx in sources():
            for name in idx:
                if sub in name:
                    seen.setdefault(name, label)
        for name in sorted(seen):
            print("%-90s [%s]" % (name, seen[name]))
        print(len(seen), "files")
        return
    out = sys.argv[1]
    for folder in sys.argv[2:]:
        d, rows = extract_folder(out, folder)
        print(folder, "->", d, "(%d files)" % len(rows))
        for name, size, label in rows:
            print("   %9d  %-40s [%s]" % (size, name.split("/")[-1], label))


if __name__ == "__main__":
    main()
