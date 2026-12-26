"""Private dev helper for icons_h1 (not part of the deliverable): a render server that keeps numpy/scipy
loaded so that re-rendering a few scenes does not pay the one-minute import cost every time.

    PAINT_MODE=icon   python h1_dev.py      (one server per mode)
    python h1_req.py icon id1 id2 ...       (client: asks the server, waits, prints the result)
"""
import os, sys, time, math, importlib, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paint
import kit, kit_extra          # noqa: keep them loaded
from PIL import Image, ImageDraw

MODE = paint.MODE
REQ = os.path.join(HERE, 'h1_req_%s.txt' % MODE)
DONE = os.path.join(HERE, 'h1_done_%s.txt' % MODE)
OUT = os.path.join(HERE, 'out')
SUB = {'icon': 'png', 'splash': 'splash', 'event': 'event'}[MODE]
_mod = None
_mt = None


def _load(mt):
    """(Re)import the scene module inside a worker when the file changed."""
    global _mod, _mt
    if _mod is None:
        _mod = importlib.import_module('icons_h1')
    elif mt != _mt:
        _mod = importlib.reload(_mod)
    _mt = mt
    return _mod


def list_keys(mt):
    try:
        return list(_load(mt).ICONS.keys()), None
    except Exception:
        return None, traceback.format_exc()


def render(args):
    key, mt = args
    t = time.time()
    try:
        cv = _load(mt).ICONS[key]()
        im = cv.render()
        os.makedirs(os.path.join(OUT, SUB), exist_ok=True)
        if MODE == 'icon':
            os.makedirs(os.path.join(OUT, 'big'), exist_ok=True)
            im.save(os.path.join(OUT, 'png', key + '.png'))
            cv.render_big(192).save(os.path.join(OUT, 'big', key + '.png'))
        else:
            im.convert('RGB').save(os.path.join(OUT, SUB, key + '.png'))
        return key, None, time.time() - t
    except Exception:
        return key, traceback.format_exc(), time.time() - t


def sheets(ok):
    outs = []
    if MODE == 'splash':
        per = 6
        for si in range(0, len(ok), per):
            chunk = ok[si:si + per]
            sh = Image.new('RGB', (2 * 488 + 8, 3 * 340 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(OUT, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % 2) * 488, 8 + (i // 2) * 340
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[:60], fill=(220, 220, 220))
            p = os.path.join(OUT, 'h1dev_splash_%d.png' % (si // per + 1))
            sh.save(p); outs.append(p)
    elif MODE == 'event':
        c = 4
        rows = math.ceil(len(ok) / c)
        sh = Image.new('RGB', (c * 264 + 8, rows * 280 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ok):
            im = Image.open(os.path.join(OUT, 'event', k + '.png')).convert('RGB')
            x, y = 8 + (i % c) * 264, 8 + (i // c) * 280
            sh.paste(im, (x, y))
            d.text((x, y + 260), k[:40], fill=(220, 220, 220))
        p = os.path.join(OUT, 'h1dev_event.png')
        sh.save(p); outs.append(p)
    else:
        cols = 8
        rows = math.ceil(len(ok) / cols)
        sh = Image.new('RGB', (cols * 150 + 8, rows * 150 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ok):
            im = Image.open(os.path.join(OUT, 'png', k + '.png')).convert('RGB')
            x, y = 8 + (i % cols) * 150, 8 + (i // cols) * 150
            sh.paste(im.resize((128, 128), Image.NEAREST), (x, y))
            d.text((x, y + 130), k[3:24], fill=(220, 220, 220))
        p = os.path.join(OUT, 'h1dev_sheet.png')
        sh.save(p); outs.append(p)
        per, bc = 24, 6
        for si in range(0, len(ok), per):
            chunk = ok[si:si + per]
            rows = math.ceil(len(chunk) / bc)
            sb = Image.new('RGB', (bc * 200 + 8, rows * 214 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sb)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(OUT, 'big', k + '.png')).convert('RGB')
                x, y = 8 + (i % bc) * 200, 8 + (i // bc) * 214
                sb.paste(im, (x, y))
                d.text((x, y + 194), k[3:33], fill=(220, 220, 220))
            p = os.path.join(OUT, 'h1dev_big_%d.png' % (si // per + 1))
            sb.save(p); outs.append(p)
    return outs


def handle(pool, keys):
    lines = []
    mt = os.path.getmtime(os.path.join(HERE, 'icons_h1.py'))
    allkeys, err = pool.apply(list_keys, (mt,))
    if err:
        return 'IMPORT ERROR\n' + err
    if not keys or keys == ['all']:
        keys = allkeys
    bad = [k for k in keys if k not in allkeys]
    keys = [k for k in keys if k in allkeys]
    t0 = time.time()
    res = pool.map(render, [(k, mt) for k in keys], chunksize=1)
    ok = [k for k, e, _ in res if not e]
    for k, e, _ in res:
        if e:
            lines.append('ERROR in %s\n%s' % (k, e))
    if bad:
        lines.append('unknown ids: ' + ' '.join(bad))
    try:
        outs = sheets(ok) if ok else []
    except Exception:
        outs = []
        lines.append('SHEET ERROR\n' + traceback.format_exc())
    lines.append('mode %s: ok %d, errors %d, %.1fs' % (MODE, len(ok), len(res) - len(ok), time.time() - t0))
    lines.append('slowest: ' + ', '.join('%s %.1fs' % (k, t) for k, e, t in sorted(res, key=lambda r: -r[2])[:4]))
    lines += outs
    return '\n'.join(lines)


if __name__ == '__main__':
    from multiprocessing import Pool
    pool = Pool(6)
    pool.map(time.sleep, [0.01] * 12)          # make sure every worker has finished importing
    print('h1_dev server ready, mode', MODE, flush=True)
    while True:
        if os.path.exists(REQ):
            try:
                with open(REQ) as f:
                    keys = f.read().split()
                os.remove(REQ)
            except OSError:
                time.sleep(0.2)
                continue
            if keys == ['quit']:
                break
            try:
                msg = handle(pool, keys)
            except Exception:
                msg = 'SERVER ERROR\n' + traceback.format_exc()
            with open(DONE + '.tmp', 'w') as f:
                f.write(msg + '\n')
            os.replace(DONE + '.tmp', DONE)
            print(msg, flush=True)
        time.sleep(0.25)
