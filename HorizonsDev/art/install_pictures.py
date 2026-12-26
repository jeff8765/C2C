# -*- coding: utf-8 -*-
"""install_pictures - put repainted pictures (prod/<mode>/<id>.png) in the place of the older ones, without a new pack.

    python install_pictures.py scan                  which master and which conversion made every installed .dds
    python install_pictures.py status                what is installed (first / new version), what is ready
    python install_pictures.py install [id ...]      without ids: every picture whose new master is ready
    python install_pictures.py revert  [id ...]      without ids: everything back to the first version

    --new DIR   the new masters (default: prod)          --store DIR   first version: masters and .dds files
                                                         (default: C:/Users/jeffr/HorizonsStore/art_v1)

build_art.py pack names the files by rules that grew over seventeen rounds (suffixes, aliases, greyed twins, crops). This
tool does not repeat these rules: `scan` converts every OLD master in every way pack knows and compares the result with the
installed files byte for byte. The table (picture_map.json in the store) then says for each .dds: mode, id, conversion.
`install` runs the same conversion on the new master. A file no old master explains is never touched; scan lists it.

The pictures live in two places that must agree: the game (Assets/art/...) and HorizonsDev/final (tools/integrate.py
compares them). The first version of every replaced .dds is kept in <store>/dds. Refuses while the game runs and stops when
it is started on the way.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.environ.get('HZ_DEV') or os.path.dirname(HERE)
MOD = os.path.dirname(DEV)
PLACES = {'live': os.path.join(MOD, 'Assets', 'art'), 'final': os.path.join(DEV, 'final', 'Assets', 'art')}
FOLDERS = ['Interface/Buttons/Horizons', 'Movies/Horizons', 'Event_Images/Horizons', 'LeaderHeads/Horizons',
           'Interface/TeamColor/Horizons', 'Interface/Screens/Horizons']      # Buttons/FutureBuildings: tools/fb_icons.py
WAYS = {'icon': ('argb', 'grey'), 'splash': ('movie', 'square', 'flat'), 'event': ('flat',), 'portrait': ('flat', 'head'),
        'plate': ('flat',), 'flag': ('flag',)}
MODES = ('icon', 'event', 'portrait', 'splash', 'plate')                 # what is painted; flags stay as they are


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


STORE = opt('--store', 'C:/Users/jeffr/HorizonsStore/art_v1')
MAP, STATE = os.path.join(STORE, 'picture_map.json'), os.path.join(STORE, 'installed.json')


def running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'], capture_output=True, text=True, timeout=60).stdout
    return 'civ4beyondsword.exe' in out.lower()


def crops():
    """picture id -> head-and-shoulders square of the leader buttons (PORTRAIT_BUTTON_CROP of the scene modules)"""
    import ast
    import re
    out, art = {}, os.path.join(DEV, 'art')
    for f in sorted(os.listdir(art)):
        if f.startswith('icons_') and f.endswith('.py'):
            s = open(os.path.join(art, f), encoding='utf-8').read()
            m = re.search(r'^PORTRAIT_BUTTON_CROP = (\{.*?^\})', s, re.M | re.S)
            if m:
                out.update(ast.literal_eval(m.group(1)))
    return out


def convert(png, way, k, crop, old=False):
    """The bytes of the .dds that `way` makes of a master picture."""
    from PIL import Image
    import ddsio
    import dxt
    im = Image.open(png)
    fd, tmp = tempfile.mkstemp('.dds')
    os.close(fd)
    try:
        if way in ('argb', 'grey', 'head', 'flag'):
            if way == 'head':
                x0, y0, s = crop.get(k, (36, 18, 280))
                im = im.convert('RGB').crop((x0, y0, x0 + s, y0 + s)).resize((64, 64), Image.LANCZOS)
            im = im.convert('RGBA')
            if way == 'grey':                         # the button of a religion that is not founded yet
                g = im.convert('L').point(lambda v: int(v * 0.6))
                im = Image.merge('RGBA', (g, g, g, im.getchannel('A')))
            ddsio.save_a8r8g8b8(im, tmp)
        else:
            im = im.convert('RGB')
            if way == 'square':                       # the centred square of a splash as an event picture
                w, h = im.size
                s = min(w, h)
                im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((256, 256), Image.LANCZOS)
            dxt.save_dxt1(im, tmp, splash_header=way == 'movie', encoder=dxt.encode_dxt1_v1 if old else None)
        return open(tmp, 'rb').read(), im
    finally:
        os.remove(tmp)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def init():
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)          # below normal
    sys.path[:0] = [HERE, os.path.join(DEV, 'art')]


def _scan(job):
    mode, k, png, crop = job
    out = []
    for way in WAYS[mode]:
        try:
            out.append((sha(convert(png, way, k, crop, old=True)[0]), mode, k, way))
        except Exception as e:
            out.append((None, mode, k, '%s: %r' % (way, e)))
    return out


def installed(place):
    """relative path -> full path of every .dds of the pack"""
    out = {}
    for f in FOLDERS:
        d = os.path.join(PLACES[place], *f.split('/'))
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if n.lower().endswith('.dds'):
                out[f + '/' + n] = os.path.join(d, n)
    return out


def cmd_scan():
    old = opt('--old', os.path.join(STORE, 'prod'))
    jobs = [(m, f[:-4], os.path.join(old, m, f)) for m in WAYS for f in sorted(os.listdir(os.path.join(old, m))) if f.endswith('.png')]
    cr = crops()
    t = time.time()
    table, bad = {}, []
    with Pool(int(opt('--procs', '3')), init) as p:
        for r in p.imap_unordered(_scan, [j + (cr,) for j in jobs], 16):
            for h, mode, k, way in r:
                if h is None:
                    bad.append((mode, k, way))
                else:
                    table.setdefault(h, []).append((mode, k, way))
    print('%d masters converted in %.0f s, %d failures %s' % (len(jobs), time.time() - t, len(bad), bad[:5]))
    out, lost, n = {}, [], {}
    for place in PLACES:
        for rel, path in installed(place).items():
            n[place] = n.get(place, 0) + 1
            c = table.get(sha(open(path, 'rb').read()))
            b = os.path.basename(rel)[:-8]
            if not c and rel.startswith('LeaderHeads/') and rel.endswith('_btn.dds') and os.path.exists(os.path.join(old, 'portrait', b + '.png')):
                out[rel] = ['portrait', b, 'head']                    # the first ones were cut with an older, wider crop table
                continue
            if not c:
                lost.append((place, rel))
                continue
            stem = os.path.basename(rel)[:-4].lower()                 # equal pictures: the one whose name fits best
            c = sorted(c, key=lambda q: (q[1].lower() != stem, not stem.startswith(q[1].lower()), q))[0]
            if rel in out and tuple(out[rel]) != tuple(c):
                lost.append((place, rel + ' (live and final differ)'))
            out[rel] = list(c)
    os.makedirs(STORE, exist_ok=True)
    json.dump(out, open(MAP, 'w'), indent=0, sort_keys=True)
    ways = {}
    for m, k, w in out.values():
        ways[(m, w)] = ways.get((m, w), 0) + 1
    print('installed files', n, '- explained:', len(out), sorted(ways.items()))
    used = set((m, k) for m, k, w in out.values())
    print('masters in no installed file:', [m + ':' + k for m, k, _ in jobs if (m, k) not in used and m != 'flag'][:60])
    print('files without a master: %d' % len(lost))
    for q in lost[:80]:
        print('   ', *q)


def _check(b, im):
    """decodes what is going to be installed and compares it with the picture"""
    import numpy as np
    import ddsio
    import dxt
    hd = ddsio.read_header(b)
    a = np.asarray(im.convert('RGBA'), np.float32)
    if hd['pf_flags'] & 4:
        assert hd['fourcc'] == b'DXT1' and len(b) == 128 + hd['w'] * hd['h'] // 2, (hd, len(b))
        d = np.asarray(dxt.decode_dxt1(b[128:], hd['w'], hd['h']), np.float32)[..., :3]
        a = a[..., :3]
    else:
        assert len(b) == 128 + hd['w'] * hd['h'] * 4
        d = np.asarray(ddsio.load(b)[0], np.float32)
    assert d.shape == a.shape, (d.shape, a.shape)
    e = float(np.mean((d - a) ** 2))
    return 99.0 if e < 1e-9 else 10 * float(np.log10(255.0 ** 2 / e))


def _make(job):
    rel, mode, k, way, png, crop = job
    try:
        b, im = convert(png, way, k, crop)
        q = _check(b, im)
        assert q > (24 if way in ('movie', 'square', 'flat') else 60), 'only %.1f dB' % q
        return rel, b, q, None
    except Exception as e:
        return rel, None, 0, repr(e)[:200]


def put(path, b):
    with open(path + '.tmp', 'wb') as f:
        f.write(b)
    os.replace(path + '.tmp', path)
    assert open(path, 'rb').read() == b, path


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def ids():
    out, skip = [], False
    for a in sys.argv[2:]:
        if skip or a.startswith('--'):
            skip = a.startswith('--') and not skip and '=' not in a
            continue
        out.append(a)
    return set(out)


def cmd_install():
    if running():
        sys.exit('Civ4 is running: nothing done')
    new = opt('--new', os.path.join(HERE, 'prod'))
    old = os.path.join(STORE, 'prod')
    table, want, st, cr = json.load(open(MAP)), ids(), state(), crops()
    jobs, wait = [], []
    for rel, (mode, k, way) in sorted(table.items()):
        if mode not in MODES or (want and k not in want):
            continue
        png = os.path.join(new, mode, k + '.png')
        if not os.path.exists(png):
            wait.append(mode + ':' + k)
            continue
        h = sha(open(png, 'rb').read())
        if h == sha(open(os.path.join(old, mode, k + '.png'), 'rb').read()):
            wait.append(mode + ':' + k + ' (unchanged)')
            continue
        if st.get(rel) != h or want:
            jobs.append(((rel, mode, k, way, png, cr), h))
    print('%d files to write, %d have no new master %s' % (len(jobs), len(wait), wait[:12]))
    if '--dry' in sys.argv or not jobs:
        return
    t, n, bad, low = time.time(), 0, [], 99.0
    hs = dict((j[0], h) for j, h in jobs)
    with Pool(int(opt('--procs', '3')), init) as p:
        for rel, b, q, err in p.imap_unordered(_make, [j for j, h in jobs], 8):
            if err:
                bad.append((rel, err))
                continue
            if n % 100 == 0 and running():
                json.dump(st, open(STATE, 'w'), indent=0, sort_keys=True)
                p.terminate()
                sys.exit('Civ4 was started: stopped after %d files. Every file is whole; run install again to finish.' % n)
            for place, root in PLACES.items():
                path = os.path.join(root, *rel.split('/'))
                if not os.path.exists(path):
                    if place == 'live':
                        bad.append((rel, 'not in the game'))
                    continue
                keep = os.path.join(STORE, 'dds', *rel.split('/'))
                if not os.path.exists(keep):
                    os.makedirs(os.path.dirname(keep), exist_ok=True)
                    first = open(path, 'rb').read()
                    assert rel not in st, 'the first version of %s is lost' % rel
                    put(keep, first)
                put(path, b)
            st[rel] = hs[rel]
            low = min(low, q)
            n += 1
            if n % 500 == 0:
                json.dump(st, open(STATE, 'w'), indent=0, sort_keys=True)
                print('  %d files, %.0f s' % (n, time.time() - t), flush=True)
    json.dump(st, open(STATE, 'w'), indent=0, sort_keys=True)
    print('%d files written in %.0f s; weakest DXT copy %.1f dB; %d problems %s' % (n, time.time() - t, low, len(bad), bad[:10]))


def cmd_revert():
    if running():
        sys.exit('Civ4 is running: nothing done')
    table, want, st, n = json.load(open(MAP)), ids(), state(), 0
    for rel in sorted(st):
        if want and table[rel][1] not in want:
            continue
        b = open(os.path.join(STORE, 'dds', *rel.split('/')), 'rb').read()
        for root in PLACES.values():
            path = os.path.join(root, *rel.split('/'))
            if os.path.exists(path):
                put(path, b)
        del st[rel]
        n += 1
    json.dump(st, open(STATE, 'w'), indent=0, sort_keys=True)
    print('%d files are the first version again' % n)


def cmd_status():
    table, st = json.load(open(MAP)), state()
    by = {}
    for rel, (mode, k, way) in table.items():
        by.setdefault(mode, [0, 0])[0] += 1
        by[mode][1] += rel in st
    for m, (a, b) in sorted(by.items()):
        print('%-9s %5d files, %5d of the new version' % (m, a, b))
    a, b = installed('live'), installed('final')
    diff = [r for r in b if r in a and open(a[r], 'rb').read() != open(b[r], 'rb').read()]
    print('live and final differ in %d files %s; only live: %d, only final: %d' % (len(diff), diff[:5], len(set(a) - set(b)), len(set(b) - set(a))))


if __name__ == '__main__':
    sys.path[:0] = [HERE, os.path.join(DEV, 'art')]
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    f = {'scan': cmd_scan, 'status': cmd_status, 'install': cmd_install, 'revert': cmd_revert}.get(c)
    if f is None:
        sys.exit(__doc__)
    f()
