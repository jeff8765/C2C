# -*- coding: utf-8 -*-
"""run_v2 - build several sculpted scenes and show them on one sheet.

    python run_v2.py SHEET.png name[@terrain[+terrain]] [name ...] [--draft] [--save] [--cmp] [--jobs=3] [--cols=2]
                     [--cell=900x640] [--zoom=1] [--profile]
--jobs worker processes share the list (each imports the kit once, uses 2 threads and runs below normal priority: the
PC is shared). A scene that fails prints its error; the sheet shows the others. --cmp puts the present model beside
each new one. --save writes and verifies out_v2/<name>/.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, 'scenes_v2', name + '.py'))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def worker(args):
    """--worker TMP K N flags names...: builds names[K::N]"""
    import traceback
    tmp, k, n = args[0], int(args[1]), int(args[2])
    fl = [x for x in args[3:] if x.startswith('--')]
    o = dict(x[2:].split('=', 1) for x in fl if '=' in x)
    names = [x for x in args[3:] if not x.startswith('--')]
    sys.path.insert(0, HERE)
    import sculpt
    import glview
    view = glview.View()
    cell = tuple(int(v) for v in o.get('cell', '900x640').split('x'))
    for i in range(k, len(names), n):
        nm, _, t = names[i].partition('@')
        t0 = time.time()
        try:
            m = load(nm)
            if '--profile' in fl:
                import cProfile
                import pstats
                p = cProfile.Profile()
                p.enable()
            parts, tex = m.build(512 if '--draft' in fl else 768)
            if '--profile' in fl:
                p.disable()
                pstats.Stats(p).sort_stats('cumulative').print_stats(28)
            t1 = time.time()
            if '--save' in fl:
                sculpt.save(nm, parts, tex)
            cmp_ = os.path.join(sculpt.OUT, nm, nm + '.nif') if '--cmp' in fl else None
            glview.quick(parts, tex, t.split('+') if t else [m.TERRAINS[0]], os.path.join(tmp, '%03d.png' % i), cell=cell,
                         zoom=float(o.get('zoom', 1)) * getattr(m, 'ZOOM', 1.0), compare=cmp_, label=nm, view=view)
            print('%s: %.0f s + %.0f s' % (nm, t1 - t0, time.time() - t1), flush=True)
        except Exception:
            print('FAILED %s\n%s' % (nm, '\n'.join(traceback.format_exc().splitlines()[-7:])), flush=True)


def main():
    if sys.argv[1] == '--worker':
        return worker(sys.argv[2:])
    from PIL import Image
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    fl = [x for x in sys.argv[1:] if x.startswith('--')]
    o = dict(x[2:].split('=', 1) for x in fl if '=' in x)
    out, names = a[0], a[1:]
    jobs, cols = min(int(o.get('jobs', 3)), len(names)), int(o.get('cols', 2))
    tmp, t0 = tempfile.mkdtemp(prefix='hzv2_'), time.time()
    env = dict(os.environ, NUMBA_NUM_THREADS='2', OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', HZ_THREADS='2', PYTHONFAULTHANDLER='1')
    run = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--worker', tmp, str(k), str(jobs)] + fl + names, env=env, cwd=HERE,
                            stderr=subprocess.STDOUT, creationflags=0x4000 if os.name == 'nt' else 0) for k in range(jobs)]
    try:
        for p in run:
            if p.wait() != 0:
                print('worker ended with code %d' % p.returncode)
    finally:
        for p in run:
            if p.poll() is None:
                p.kill()
    pics = [os.path.join(tmp, f) for f in sorted(os.listdir(tmp)) if f.endswith('.png')]
    ims = [Image.open(p).convert('RGB') for p in pics]
    if ims:
        W, H = max(i.width for i in ims), max(i.height for i in ims)
        S = Image.new('RGB', (W * min(cols, len(ims)), H * ((len(ims) + cols - 1) // cols)), (20, 22, 26))
        for k, i in enumerate(ims):
            S.paste(i, ((k % cols) * W, (k // cols) * H))
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        S.save(out)
        print('%d of %d scenes, %.0f s -> %s (%dx%d)' % (len(ims), len(names), time.time() - t0, out, S.width, S.height))


if __name__ == '__main__':
    main()
