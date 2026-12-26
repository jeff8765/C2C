# Fingerprint of the live mod folders the pack can touch (read-only): size + mtime of every file under Assets and
# PrivateMaps, sha256 of every file under Assets\Python, Assets\Modules, Assets\XML, PrivateMaps and (round 7: the
# game fonts) Assets\res.
#   python fingerprint.py take <out.json>      python fingerprint.py diff <a.json> <b.json>
# Round 7 (2026-11-14):
#   * Assets\res is hashed too. An older fingerprint has only size + time for those files; diff then compares what
#     both have.
#   * diff tells a CHANGED file (other size or other bytes: "~") from a TOUCHED one (same size and same hash, only the
#     time differs: "t") - a file that a patch script wrote back byte for byte is touched, not changed. A file without
#     a hash on either side that differs only in its time is listed as "?" (cannot tell). The last line counts each.
#   * HZ_MOD_ROOT=<folder> fingerprints a copy of the mod (sandbox proofs).
# Round 9 (2026-11-16; lesson of round 8's second update: a replaced texture of the same size showed only as "?"):
#   * take <out.json> --art also hashes every file under Assetsrt whose path has a Horizons folder (the pack's
#     pictures, models and textures - about 3,000 files, a minute); diff then compares those by their bytes too.
import hashlib, json, os, sys
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
MOD = os.environ.get('HZ_MOD_ROOT') or MOD
DEEP = ('assets/python/', 'assets/modules/', 'assets/xml/', 'privatemaps/', 'assets/res/')


def take(art=False):
    out = {}
    for top in ('Assets', 'PrivateMaps'):
        for base, dirs, files in os.walk(os.path.join(MOD, top)):
            for f in files:
                p = os.path.join(base, f)
                rel = os.path.relpath(p, MOD).replace(os.sep, '/')
                st = os.stat(p)
                rec = [st.st_size, int(st.st_mtime)]
                low = rel.lower()
                if low.startswith(DEEP) or (art and low.startswith('assets/art/') and '/horizons/' in low):
                    rec.append(hashlib.sha256(open(p, 'rb').read()).hexdigest())
                out[rel] = rec
    return out


def compare(ra, rb):
    """'same' | 'changed' | 'touched' (same bytes, other time) | 'unknown' (no hash on one side, only the time differs)."""
    if ra[0] != rb[0]:
        return 'changed'
    if len(ra) > 2 and len(rb) > 2:
        return 'changed' if ra[2] != rb[2] else ('same' if ra[1] == rb[1] else 'touched')
    return 'same' if ra[1] == rb[1] else 'unknown'


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'take':
        t = take(art='--art' in sys.argv)
        json.dump(t, open(sys.argv[2], 'w'))
        print('%d files fingerprinted' % len(t))
    elif len(sys.argv) > 3 and sys.argv[1] == 'diff':
        a, b = json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
        add = sorted(set(b) - set(a))
        rem = sorted(set(a) - set(b))
        st = dict((k, compare(a[k], b[k])) for k in set(a) & set(b))
        ch = sorted(k for k, v in st.items() if v == 'changed')
        to = sorted(k for k, v in st.items() if v == 'touched')
        un = sorted(k for k, v in st.items() if v == 'unknown')
        for k in add: print('  + ' + k)
        for k in rem: print('  - ' + k)
        for k in ch: print('  ~ %s %s -> %s' % (k, a[k][:2], b[k][:2]))
        for k in to: print('  t %s (same bytes, time %s -> %s)' % (k, a[k][1], b[k][1]))
        for k in un: print('  ? %s (same size, time %s -> %s, not hashed on both sides)' % (k, a[k][1], b[k][1]))
        print('added %d, removed %d, changed %d, unchanged %d%s%s' % (
            len(add), len(rem), len(ch), len(st) - len(ch) - len(to) - len(un),
            (', touched (same bytes, other time) %d' % len(to)) if to else '',
            (', time differs without a hash %d' % len(un)) if un else ''))
    else:
        raise SystemExit('python fingerprint.py take <out.json> [--art] | diff <a.json> <b.json>')
