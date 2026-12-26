# -*- coding: utf-8 -*-
"""fbrun - paints the icons of the FutureBuildings module (December 2026).

    python fbrun.py K [id ...] [--procs=2]     K = a .. h, s: the scenes of icons_fb_K.py;  w: the 26 wonders, painted from the splash
                                               scenes they already had (their list: wonders.txt)
    python fbrun.py sheet K                    only the contact sheets of what is there

masters/<id>.png = the 64 x 64 button (tools/fb_icons.py turns it into the .dds), big/<id>.png = the same scene at 256 px, to check
the drawing;  sheet_K.png and big_K.png = contact sheets.  The scenes use the painter in the folder above (PAINTER_V2.md, API_V2.txt).
After a change:  python ../../tools/fb_icons.py apply ../../../Assets/Modules ../../final/Assets/Modules
"""
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.dont_write_bytecode = True


def load(k):
    import importlib.util
    n = 'icons_fb_' + k
    if n not in sys.modules:
        s = importlib.util.spec_from_file_location(n, os.path.join(HERE, n + '.py'))
        m = importlib.util.module_from_spec(s)
        sys.modules[n] = m
        s.loader.exec_module(m)
    return sys.modules[n]


def init():
    os.environ['PAINT_MODE'] = 'icon'
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)          # below normal: other programs first
    sys.path.insert(0, ART)


def job(a):
    k, i, mod = a
    t = time.time()
    try:
        if k == 'w':
            import importlib
            cv = importlib.import_module(mod).ICONS[i]()
        else:
            cv = load(k).ICONS[i]()
        cv.render().save(os.path.join(HERE, 'masters', i + '.png'))
        cv.render_big(256).save(os.path.join(HERE, 'big', i + '.png'))
        return i, time.time() - t, None
    except Exception:
        return i, time.time() - t, traceback.format_exc()


def sheet(ids, src, cell, cols, out):
    from PIL import Image, ImageDraw
    ids = [i for i in ids if os.path.exists(os.path.join(HERE, src, i + '.png'))]
    if not ids:
        return
    rows = (len(ids) + cols - 1) // cols
    S = Image.new('RGB', (cols * (cell + 8), rows * (cell + 20)), (20, 21, 25))
    d = ImageDraw.Draw(S)
    for n, i in enumerate(ids):
        x, y = n % cols * (cell + 8) + 4, n // cols * (cell + 20) + 2
        S.paste(Image.open(os.path.join(HERE, src, i + '.png')).convert('RGB').resize((cell, cell), Image.LANCZOS), (x, y))
        d.text((x, y + cell + 2), i[:cell // 6], fill=(235, 225, 165))
    S.save(out)
    print(out, S.size, len(ids), 'icons')


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    opt = dict((a[2:].split('=', 1) + ['1'])[:2] for a in sys.argv[1:] if a.startswith('--'))
    if not arg:
        sys.exit(__doc__)
    only = arg[0] == 'sheet'
    k, ids = (arg[1], []) if only else (arg[0], arg[1:])
    for f in ('masters', 'big'):
        os.makedirs(os.path.join(HERE, f), exist_ok=True)
    init()
    if k == 'w':                                     # "id module" lines
        mods = dict(x.split() for x in open(os.path.join(HERE, 'wonders.txt'), encoding='utf-8').read().split('\n') if x.strip())
    else:
        mods = dict.fromkeys(load(k).ICONS)
    bad = [i for i in ids if i not in mods]
    if bad:
        print('no scene of this name:', bad)
    todo = [i for i in ids if i in mods] or list(mods)
    if not only:
        t0 = time.time()
        with ProcessPoolExecutor(max_workers=min(int(opt.get('procs', 2)), len(todo)), initializer=init) as ex:
            res = list(ex.map(job, [(k, i, mods[i]) for i in todo]))
        for i, t, e in res:
            if e:
                print('ERROR', i, e[-1200:])
        print('%d scenes in %.0f s, %d errors' % (len(res), time.time() - t0, sum(bool(e) for _, _, e in res)))
    sheet(list(mods), 'masters', 128, 12, os.path.join(HERE, 'sheet_%s.png' % k))
    sheet(todo, 'big', 256, 6, os.path.join(HERE, 'big_%s.png' % k))
