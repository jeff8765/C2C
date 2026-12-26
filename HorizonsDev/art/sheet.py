"""Render a module's scene functions in parallel and build contact sheets.

A scene module defines  ICONS = {scene_id: zero-arg function returning a finished Canvas}  and ends with

    if __name__ == '__main__':
        from sheet import run
        run('icons_xyz', 'xyz')

Run it as            python icons_xyz.py                 -> 64 px icons     (out/png, out/big, out/xyz_sheet.png, out/xyz_big.png)
or                   PAINT_MODE=splash python icons_xyz.py -> 720x480 splash (out/splash, out/xyz_splash_N.png)
or                   PAINT_MODE=event  python icons_xyz.py -> 256 px event art (out/event, out/xyz_event.png)

Optional command-line arguments are scene ids: only those are rendered (the sheet then shows only them).
"""
import os, sys, math, traceback
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))


def _work(args):
    modname, key, outdir = args
    try:
        sys.path.insert(0, HERE)
        import paint
        mod = __import__(modname)
        cv = mod.ICONS[key]()
        im = cv.render()
        if paint.MODE == 'splash':
            os.makedirs(os.path.join(outdir, 'splash'), exist_ok=True)
            im.convert('RGB').save(os.path.join(outdir, 'splash', key + '.png'))
        elif paint.MODE == 'event':
            os.makedirs(os.path.join(outdir, 'event'), exist_ok=True)
            im.convert('RGB').save(os.path.join(outdir, 'event', key + '.png'))
        else:
            os.makedirs(os.path.join(outdir, 'png'), exist_ok=True)
            os.makedirs(os.path.join(outdir, 'big'), exist_ok=True)
            im.save(os.path.join(outdir, 'png', key + '.png'))
            cv.render_big(192).save(os.path.join(outdir, 'big', key + '.png'))
        return key, None
    except Exception:
        return key, traceback.format_exc()


def run(modname, prefix, outdir=None, keys=None, procs=12, cols=10):
    from PIL import Image, ImageDraw
    import paint
    outdir = outdir or os.path.join(HERE, 'out')
    mod = __import__(modname)
    if keys is None and len(sys.argv) > 1:
        keys = [k for k in sys.argv[1:] if k in mod.ICONS]
    keys = keys or list(mod.ICONS.keys())
    with Pool(min(procs, max(1, len(keys)))) as p:
        res = p.map(_work, [(modname, k, outdir) for k in keys], chunksize=1)
    errs = [(k, e) for k, e in res if e]
    for k, e in errs:
        print('ERROR in', k, '\n', e)
    ok = [k for k, e in res if not e]
    outs = []
    if paint.MODE == 'splash':
        per = 6                                  # 2 x 3 thumbnails of 480x320 per sheet
        for si in range(0, len(ok), per):
            chunk = ok[si:si + per]
            sh = Image.new('RGB', (2 * 488 + 8, 3 * 340 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS)
                x, y = 8 + (i % 2) * 488, 8 + (i // 2) * 340
                sh.paste(im, (x, y))
                d.text((x, y + 322), k[:60], fill=(220, 220, 220))
            p1 = os.path.join(outdir, '%s_splash_%d.png' % (prefix, si // per + 1))
            sh.save(p1)
            outs.append(p1)
    elif paint.MODE == 'event':
        c = 4
        rows = math.ceil(len(ok) / c)
        sh = Image.new('RGB', (c * 264 + 8, rows * 280 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ok):
            im = Image.open(os.path.join(outdir, 'event', k + '.png')).convert('RGB')
            x, y = 8 + (i % c) * 264, 8 + (i // c) * 280
            sh.paste(im, (x, y))
            d.text((x, y + 260), k[:40], fill=(220, 220, 220))
        p1 = os.path.join(outdir, prefix + '_event.png')
        sh.save(p1)
        outs.append(p1)
    else:
        cell_w, cell_h = 150, 150
        rows = math.ceil(len(ok) / cols)
        sh = Image.new('RGB', (cols * cell_w + 8, rows * cell_h + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(ok):
            im = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
            x, y = 8 + (i % cols) * cell_w, 8 + (i // cols) * cell_h
            sh.paste(im.resize((128, 128), Image.NEAREST), (x, y))
            d.text((x, y + 130), k[:24], fill=(220, 220, 220))
        p1 = os.path.join(outdir, prefix + '_sheet.png')
        sh.save(p1)
        bc = min(cols, 6)
        rows = math.ceil(len(ok) / bc)
        sb = Image.new('RGB', (bc * 200 + 8, rows * 214 + 8), (40, 40, 44))
        d = ImageDraw.Draw(sb)
        for i, k in enumerate(ok):
            im = Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB')
            x, y = 8 + (i % bc) * 200, 8 + (i // bc) * 214
            sb.paste(im, (x, y))
            d.text((x, y + 194), k[:30], fill=(220, 220, 220))
        p2 = os.path.join(outdir, prefix + '_big.png')
        sb.save(p2)
        outs += [p1, p2]
    print('mode %s: ok %d, errors %d' % (paint.MODE, len(ok), len(errs)))
    for o in outs:
        print(o)
    return errs
