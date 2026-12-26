"""Civ4 FPK archive index reader / extractor.

Format (reverse-engineered): u32 version(4) + b"FPK_" + u8 + u32 count; then per entry:
u32 nameLen, name bytes (each byte stored +1), 0-3 padding bytes, u64 FILETIME, u32 size, u32 offset.
The padding length varies, so each entry is located by trying paddings and checking that the
FILETIME high bytes look like a plausible Windows timestamp.
"""
import os, struct, sys, json


def read_index(path):
    out = {}
    with open(path, 'rb') as f:
        head = f.read(13)
        ver, magic, flag, count = struct.unpack('<I4sBI', head)
        assert magic == b'FPK_', magic
        # read a generous chunk for the index
        blob = f.read(64 * 1024 * 1024)
    pos = 0
    for i in range(count):
        (nlen,) = struct.unpack_from('<I', blob, pos)
        pos += 4
        raw = blob[pos:pos + nlen]
        name = bytes((b - 1) & 0xFF for b in raw).decode('latin-1')
        pos += nlen
        found = False
        for pad in range(0, 5):
            ft = blob[pos + pad:pos + pad + 8]
            if len(ft) < 8:
                break
            if ft[7] == 0x01 and 0xC0 <= ft[6] <= 0xE8:
                size, off = struct.unpack_from('<II', blob, pos + pad + 8)
                pos = pos + pad + 16
                out[name.replace('\\', '/').lower()] = (size, off)
                found = True
                break
        if not found:
            raise ValueError('index parse failed at entry %d (%r) in %s' % (i, name, path))
    return out


def extract(path, entry, dest=None):
    size, off = entry
    with open(path, 'rb') as f:
        f.seek(off)
        data = f.read(size)
    if dest:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, 'wb').write(data)
    return data


def build_catalog(assets_dir, cache):
    """Index every FPK under assets_dir; cache as json {name: [fpk, size, off]}."""
    if os.path.exists(cache):
        return json.load(open(cache, encoding='utf-8'))
    cat = {}
    for fn in sorted(os.listdir(assets_dir)):
        if fn.lower().endswith('.fpk'):
            p = os.path.join(assets_dir, fn)
            idx = read_index(p)
            for k, (s, o) in idx.items():
                cat[k] = [p, s, o]          # later FPKs (patch) override earlier ones
            print(fn, len(idx), 'entries', file=sys.stderr)
    json.dump(cat, open(cache, 'w', encoding='utf-8'))
    return cat


if __name__ == '__main__':
    mod_assets = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
    here = os.path.dirname(os.path.abspath(__file__))
    cat = build_catalog(mod_assets, os.path.join(here, 'fpk_catalog.json'))
    print(len(cat), 'files indexed')
    import collections
    c = collections.Counter(k.split('/')[1] if k.count('/') > 1 else k for k in cat)
    for k, v in c.most_common(25):
        print(v, k)
    ev = sorted(k for k in cat if 'event_images' in k)
    print(len(ev), 'event images; e.g.', ev[:8])
    mv = sorted(k for k in cat if '/movies/' in k)
    c2 = collections.Counter(os.path.splitext(k)[1] for k in mv)
    print('movies by ext', c2)
