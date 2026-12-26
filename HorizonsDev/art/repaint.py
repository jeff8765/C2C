# -*- coding: utf-8 -*-
"""repaint - render, look at and compare many pictures of the pack (installing them is install_pictures.py's job).

    python repaint.py one MODE ID                 one picture in this process, with the full error text -> repaint_out/<mode>/<id>.png
    python repaint.py render MODE [--ids=FILE] [--match=REGEX] [--procs=3] [--force] [--out=DIR]
                                                  every master picture of the mode -> DIR/<mode>/<id>.png; finished ones are skipped,
                                                  so a stopped run can be started again; errors -> DIR/errors_<mode>.txt
    python repaint.py sheets MODE COLS ROWS CELL PREFIX [--dir=DIR] [--ids=FILE] [--match=REGEX]
                                                  numbered contact sheets with the scene names
    python repaint.py pairs MODE COLS CELL OUT.png ID ... [--old=DIR] [--new=DIR]
                                                  old picture left, new picture right
    python repaint.py compare MODE [--old=DIR] [--new=DIR] [--by=cell|dark|flat|edge] [--top=60] [--from=0] [--cols=6] [--cell=160]
                                                  ranks the pictures by how much they changed, draws the top ones as pairs:
                                                  cell = one large area, dark = whole brightness, flat = contrast lost, edge = forms lost
    python repaint.py stale MODE [--match=REGEX]  which masters in prod/<mode> were painted by other code than today's: every master has the
                                                  fingerprint of the code that made it (prod/sig_<mode>.json, see codesig.py)
                                                  -> list in repaint_out/stale_<mode>.txt, ready for  render --ids=
    python repaint.py sign MODE [--match=REGEX]   writes today's fingerprints for the masters WITHOUT painting them: only after an edit that you know
                                                  changes no picture (or when the masters were just painted by other means)
    python repaint.py adopt MODE [--ids=FILE]     takes the new pictures of repaint_out/<mode> into prod/<mode>, with their fingerprints
The usual round after a change of a scene or a kit:
    stale splash  ->  render splash --ids=repaint_out/stale_splash.txt  ->  sheets / pairs, look  ->  adopt splash  ->  install_pictures.py install
MODE = icon | event | portrait | splash.   Default DIR = repaint_out, old = C:/Users/jeffr/HorizonsStore/art_v1/prod (the first painter).

Speed (December 2026, 3 processes): icons 23 minutes for all 4,924, events and portraits about 25 minutes, splashes 2 to 3 hours. Three processes
at low priority leave the PC usable; about twenty at once have exhausted the page file before.
"""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = 'C:/Users/jeffr/HorizonsStore/art_v1/prod'
OUT = os.path.join(HERE, 'repaint_out')
sys.dont_write_bytecode = True


def registry():
    """scene id -> module, from the ICONS tables of all icons_*.py (kept in prod/.scenes.json, read again when a file changes)"""
    import glob
    import importlib
    cache = os.path.join(HERE, 'prod', '.scenes.json')
    have = json.load(open(cache)) if os.path.exists(cache) else {}
    now, new = {}, 0
    sys.path.insert(0, HERE)
    for p in sorted(glob.glob(os.path.join(HERE, 'icons_*.py'))):
        name, t = os.path.basename(p)[:-3], int(os.path.getmtime(p))
        if have.get(name, [0])[0] == t:
            now[name] = have[name]
            continue
        try:
            now[name] = [t, sorted(getattr(importlib.import_module(name), 'ICONS', {}))]
            new += 1
        except Exception:
            print('cannot import', name, traceback.format_exc()[-300:])
    if new or len(now) != len(have):
        json.dump(now, open(cache, 'w'))
    reg = {}
    for name in sorted(now):                         # the first module wins, as in build_art.scene_registry
        for k in now[name][1]:
            reg.setdefault(k, name)
    return reg


def init(mode):
    os.environ['PAINT_MODE'] = mode
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)          # below normal: other programs first
    sys.path.insert(0, HERE)


SIG = None


def fingerprint(mod, key):
    global SIG
    import codesig
    SIG = SIG or codesig.Sig()
    return codesig.total(SIG.scene(sys.modules[mod].ICONS[key]))


def job(a):
    mod, key, out = a
    t = time.time()
    try:
        import importlib
        im = importlib.import_module(mod).ICONS[key]().render()
        import paint
        im = im if paint.MODE == 'icon' else im.convert('RGB')
        im.save(out + '.tmp', 'PNG')
        os.replace(out + '.tmp', out)
        return key, time.time() - t, None, fingerprint(mod, key)
    except Exception:
        return key, time.time() - t, traceback.format_exc(), None


def sigs(d, mode, new=None):
    """the fingerprints kept beside the pictures of a folder; new = {id: fingerprint} is added"""
    p = os.path.join(d, 'sig_%s.json' % mode)
    have = json.load(open(p)) if os.path.exists(p) else {}
    if new:
        have.update(new)
        json.dump(have, open(p + '.new', 'w'), indent=0, sort_keys=True)
        os.replace(p + '.new', p)
    return have


def wanted(mode, opt, d):
    import re
    if 'ids' in opt:
        ids = open(opt['ids']).read().split()
    else:
        ids = sorted(f[:-4] for f in os.listdir(d) if f.endswith('.png'))
    return [i for i in ids if re.search(opt['match'], i)] if 'match' in opt else ids


def cmd_one(arg, opt):
    init(arg[0])
    os.makedirs(os.path.join(OUT, arg[0]), exist_ok=True)
    k, t, e, q = job((registry()[arg[1]], arg[1], os.path.join(OUT, arg[0], arg[1] + '.png')))
    if q:
        sigs(OUT, arg[0], {k: q})
    print(k, '%.1f s' % t, e or 'done')


def cmd_render(arg, opt):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    mode, root = arg[0], opt.get('out', OUT)
    reg, out = registry(), os.path.join(root, mode)
    os.makedirs(out, exist_ok=True)
    ids = wanted(mode, opt, os.path.join(HERE, 'prod', mode))
    none = [i for i in ids if i not in reg]
    todo = sorted((i for i in ids if i in reg and ('force' in opt or 'ids' in opt or not os.path.exists(os.path.join(out, i + '.png')))), key=lambda i: (reg[i], i))
    print('%s: %d pictures, %d without a scene %s, %d to do' % (mode, len(ids), len(none), none[:10], len(todo)), flush=True)
    t0, n, bad, new = time.time(), 0, [], {}
    with ProcessPoolExecutor(max_workers=int(opt.get('procs', 3)), initializer=init, initargs=(mode,)) as ex:
        fs = {ex.submit(job, (reg[i], i, os.path.join(out, i + '.png'))): i for i in todo}
        for f in as_completed(fs):
            n += 1
            try:
                k, t, e, q = f.result()
            except BaseException as x:
                k, e = fs[f], repr(x)
            if e:
                bad.append((k, e))
            else:
                new[k] = q
            if n % 50 == 0 or n == len(todo):
                sigs(root, mode, new)
            if n % 100 == 0 or n == len(todo):
                dt = time.time() - t0
                print('%5d of %d   %.0f min gone, %.0f min to go   %d errors' % (n, len(todo), dt / 60, dt / n * (len(todo) - n) / 60, len(bad)), flush=True)
    with open(os.path.join(root, 'errors_%s.txt' % mode), 'w', encoding='utf-8') as f:
        f.write(''.join('==== %s\n%s\n' % q for q in bad))
    for k, e in bad[:20]:
        print('ERROR', k, e.strip().split('\n')[-1][:200])


def cmd_stale(arg, opt, sign=False):
    import importlib
    mode = arg[0]
    init(mode)                                       # before registry(): a fingerprint counts only for the mode in which paint was imported
    reg = registry()
    have, out, gone, new = sigs(os.path.join(HERE, 'prod'), mode), [], [], {}
    for i in sorted(wanted(mode, opt, os.path.join(HERE, 'prod', mode)), key=lambda k: (reg.get(k, ''), k)):
        if i not in reg:
            gone.append(i)
            continue
        importlib.import_module(reg[i])
        new[i] = fingerprint(reg[i], i)
        if new[i] != have.get(i):
            out.append(i)
    if sign:
        sigs(os.path.join(HERE, 'prod'), mode, new)
        print('%s: %d fingerprints written, %d of them new or different; %d pictures without a scene' % (mode, len(new), len(out), len(gone)))
        return
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, 'stale_%s.txt' % mode)
    open(f, 'w').write('\n'.join(out))
    print('%s: %d masters out of date%s, %d without a scene -> %s' % (mode, len(out), (': ' + ' '.join(out[:12]) + (' ...' if len(out) > 12 else '')) if out else '', len(gone), f))


def cmd_sign(arg, opt):
    cmd_stale(arg, opt, sign=True)


def cmd_adopt(arg, opt):
    import shutil
    mode, prod = arg[0], os.path.join(HERE, 'prod')
    q, new = sigs(OUT, mode), {}
    for i in wanted(mode, opt, os.path.join(OUT, mode)):
        a, b = os.path.join(OUT, mode, i + '.png'), os.path.join(prod, mode, i + '.png')
        if i not in q:
            print('no fingerprint, left out:', i)
            continue
        shutil.copyfile(a, b + '.new')
        os.replace(b + '.new', b)
        os.remove(a)
        new[i] = q[i]
    sigs(prod, mode, new)
    print(mode, len(new), 'pictures taken into', os.path.join(prod, mode))


def _label(S, x, y, text):
    from PIL import ImageDraw
    ImageDraw.Draw(S).text((x, y), text, fill=(230, 220, 160))


def cmd_sheets(arg, opt):
    from PIL import Image
    mode, cols, rows, cw, pre = arg[0], int(arg[1]), int(arg[2]), int(arg[3]), arg[4]
    d = os.path.join(opt.get('dir', OUT), mode)
    ids = wanted(mode, opt, d)
    if 'ids' not in opt:
        reg = registry()
        ids.sort(key=lambda k: (reg.get(k, ''), k))
    for p in range(0, len(ids), cols * rows):
        part, S = ids[p:p + cols * rows], None
        for j, i in enumerate(part):
            im = Image.open(os.path.join(d, i + '.png')).convert('RGB')
            ch = int(cw * im.size[1] / im.size[0])
            if S is None:
                S = Image.new('RGB', (cols * (cw + 4), ((len(part) + cols - 1) // cols) * (ch + 15)), (18, 18, 20))
            x, y = (j % cols) * (cw + 4), (j // cols) * (ch + 15)
            S.paste(im.resize((cw, ch), Image.LANCZOS if cw < im.size[0] else Image.BICUBIC), (x, y))
            _label(S, x + 2, y + ch + 1, i.replace('hz_', '', 1)[:cw // 6])
        q = '%s_%02d.png' % (pre, p // (cols * rows))
        S.save(q)
        print(q, part[0], part[-1], S.size)


def _pairs(mode, ids, cols, cell, old, new, out, notes=None):
    from PIL import Image
    im = Image.open(os.path.join(new, mode, ids[0] + '.png'))
    ch = cell * im.size[1] // im.size[0]
    S = Image.new('RGB', (cols * (2 * cell + 8), (len(ids) + cols - 1) // cols * (ch + 16)), (24, 24, 28))
    for i, k in enumerate(ids):
        x, y = i % cols * (2 * cell + 8), i // cols * (ch + 16)
        for j, root in enumerate((old, new)):
            p = os.path.join(root, mode, k + '.png')
            if os.path.exists(p):
                S.paste(Image.open(p).convert('RGB').resize((cell, ch), Image.LANCZOS), (x + j * cell, y))
        _label(S, x + 2, y + ch + 2, '%s %s' % (k, (notes or {}).get(k, '')))
    S.save(out)
    print(out, S.size)


def cmd_pairs(arg, opt):
    _pairs(arg[0], arg[4:], int(arg[1]), int(arg[2]), opt.get('old', OLD), opt.get('new', OUT), arg[3])


def feats(a):
    import cv2
    import numpy as np
    a = a.astype(np.float32) / 255
    g = a @ np.float32([0.3, 0.59, 0.11])
    h, w = g.shape
    big = cv2.resize(cv2.GaussianBlur(a, (0, 0), w / 60.0), (24, 24 * h // w), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(g, (0, 0), w / 160.0)
    e = cv2.resize(np.abs(cv2.Sobel(s, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(s, cv2.CV_32F, 0, 1)), (12, 12 * h // w), interpolation=cv2.INTER_AREA)
    return big, float(g.mean()), float(g.std()), e


def cmd_compare(arg, opt):
    import numpy as np
    from PIL import Image
    mode, old, new, by = arg[0], opt.get('old', OLD), opt.get('new', OUT), opt.get('by', 'cell')
    rows = []
    for k in wanted(mode, opt, os.path.join(new, mode)):
        try:
            o, n = (np.asarray(Image.open(os.path.join(r, mode, k + '.png')).convert('RGB')) for r in (old, new))
        except OSError as x:
            print('cannot read', k, x)
            continue
        if o.shape != n.shape:
            print('SIZE', k, o.shape, n.shape)
            continue
        (b0, m0, s0, e0), (b1, m1, s1, e1) = feats(o), feats(n)
        q = np.abs(b1 - m1 - (b0 - m0)).mean(2)
        rows.append(dict(id=k, cell=float(np.sort(q.ravel())[-6:].mean()), dark=abs(m1 - m0), flat=(s0 - s1) / max(0.02, s0),
                         edge=float(np.sort(((e0 - e1) / (e0.mean() + 0.02)).ravel())[-4:].mean())))
    K = ('cell', 'dark', 'flat', 'edge')
    print(len(rows), 'pairs; medians', {k: round(float(np.median([r[k] for r in rows])), 3) for k in K}, '95 %', {k: round(float(np.percentile([r[k] for r in rows], 95)), 3) for k in K})
    json.dump(rows, open(os.path.join(new, 'compare_%s.json' % mode), 'w'), indent=0)
    first = int(opt.get('from', 0))
    rows = sorted(rows, key=lambda r: -r[by])[first:first + int(opt.get('top', 60))]
    _pairs(mode, [r['id'] for r in rows], int(opt.get('cols', 6)), int(opt.get('cell', 160)), old, new,
           os.path.join(new, 'cmp_%s_%s_%d.png' % (mode, by, first)), {r['id']: '%.2f' % r[by] for r in rows})


if __name__ == '__main__':
    args = [a for a in sys.argv[2:] if not a.startswith('--')]
    opts = dict((a[2:].split('=', 1) + ['1'])[:2] for a in sys.argv[2:] if a.startswith('--'))
    f = globals().get('cmd_' + (sys.argv[1] if len(sys.argv) > 1 else ''))
    if f is None:
        sys.exit(__doc__)
    f(args, opts)
