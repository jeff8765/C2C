# -*- coding: utf-8 -*-
"""serve_v2 - a small pool of warm workers for sculpted scenes (start-up of the kit costs 15 s and more on a busy PC).

    python serve_v2.py serve [N=3]                 start the pool; ends by itself after 60 idle minutes, or with `stop`
    python serve_v2.py run SHEET.png name[@terrain[+terrain]] ... [--draft] [--save] [--cmp] [--cols=3] [--cell=760x540]
                                                   [--zoom=1] [--wait=105]
    python serve_v2.py stop
A scene's own helper modules must be called k_<something>.py (in this folder): they are read afresh for every job.
Jobs are small json files in <temp>/hz_serve. Workers reload sculpt.py, extras.py and trees_v2.py when they changed;
sculpt_nb.py and photos.py (compiled) need a restart of the pool. Every worker uses 2 threads: the PC is shared.
A worker that dies is started again; one that has grown beyond 1.5 GB ends after its job and is replaced by a fresh one.
"""
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.join(tempfile.gettempdir(), 'hz_serve')
SOFT = ['sculpt', 'extras', 'trees_v2', 'patch', 'glview']
MAX_MB = 1500


def megabytes():
    """Private memory of this process."""
    import ctypes
    from ctypes import wintypes as w

    class PMC(ctypes.Structure):
        _fields_ = [('cb', w.DWORD), ('faults', w.DWORD)] + [(n, ctypes.c_size_t) for n in ('peak_ws', 'ws', 'qpp', 'qp', 'qpnp', 'qnp', 'pagefile', 'peak_pagefile', 'private')]
    try:
        k = ctypes.WinDLL('kernel32')
        k.GetCurrentProcess.restype = w.HANDLE
        c = PMC()
        c.cb = ctypes.sizeof(c)
        k.K32GetProcessMemoryInfo.argtypes = [w.HANDLE, ctypes.POINTER(PMC), w.DWORD]
        return c.private / 1e6 if k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb) else 0.0
    except Exception:
        return 0.0


def patient(fn, secs=8.0):
    """fn(), tried again while another program (virus scanner, the other side's rename) holds the file."""
    t = time.time()
    while True:
        try:
            return fn()
        except PermissionError:
            if time.time() - t > secs:
                raise
            time.sleep(0.15)


def claim(job):
    """True for exactly one worker. A plain rename does not decide it: two workers can hold the same .job open, the first
    renames it, and the second one's rename to the very same name counts as success too - both then write the same model
    (unreadable files, found 2026-12-22). Creating a file exclusively is decided by the file system."""
    try:
        os.close(os.open(job[:-4] + '.lck', os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except OSError:
        return False


def worker(k):
    sys.path.insert(0, HERE)
    import importlib
    import importlib.util
    import traceback
    import sculpt      # noqa: F401
    import glview
    mt = {}

    def fresh():
        ch = False
        for m in SOFT:
            p = os.path.join(HERE, m + '.py')
            if not os.path.exists(p):
                continue
            t = os.path.getmtime(p)
            if m not in sys.modules:
                importlib.import_module(m)
            elif mt.get(m, t) != t or (ch and m != 'glview'):
                importlib.reload(sys.modules[m])
                ch = True
            mt[m] = t
        return ch
    fresh()
    view = glview.View()
    last = time.time()
    print('worker %d ready' % k, flush=True)
    while time.time() - last < 3600 and not os.path.exists(os.path.join(Q, 'stop')):
        job = None
        for f in sorted(os.listdir(Q)):
            if f.endswith('.job'):
                a, b = os.path.join(Q, f), os.path.join(Q, f[:-4] + '.run')
                if not claim(a):
                    continue
                try:
                    patient(lambda: os.rename(a, b))
                except OSError:                               # taken back by its client
                    continue
                job = b
                break
        if job is None:
            time.sleep(0.25)
            continue
        last = time.time()
        try:
            j = patient(lambda: json.load(open(job)))
            if fresh():
                view = sys.modules['glview'].View()
            for k_ in [q for q in sys.modules if q.startswith('k_')]:      # helper modules of the scenes: always fresh
                del sys.modules[k_]
            t0 = time.time()
            sp = importlib.util.spec_from_file_location(j['name'], os.path.join(HERE, 'scenes_v2', j['name'] + '.py'))
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            parts, tex = m.build(j['n'])
            t1 = time.time()
            sc = sys.modules['sculpt']
            line = ''
            if j['save']:
                sc.save(j['name'], parts, tex)
                line = open(os.path.join(sc.OUT2, j['name'], 'report.txt')).read().strip()
            old = [os.path.join(HERE, 'v1_art', j['name'], 'out', j['name'] + '.nif'), os.path.join(sc.OUT, j['name'], j['name'] + '.nif')]
            cmp_ = ([p for p in old if os.path.exists(p)] + [None])[0] if j['cmp'] else None
            sys.modules['glview'].quick(parts, tex, j['terrains'] or [m.TERRAINS[0]], j['pic'], cell=tuple(j['cell']),
                                        zoom=j['zoom'] * getattr(m, 'ZOOM', 1.0), compare=cmp_, label=j['name'], view=view)
            msg = '%s: %.0f + %.0f s %s' % (j['name'], t1 - t0, time.time() - t1, line)
        except Exception:
            msg = 'FAILED %s\n%s' % (os.path.basename(job), '\n'.join(traceback.format_exc().splitlines()[-8:]))
            try:
                msg = msg.replace(os.path.basename(job), j['name'], 1)
            except Exception:
                pass
        try:
            with open(job[:-4] + '.tmp', 'w') as f:
                f.write(msg)
            patient(lambda: os.replace(job[:-4] + '.tmp', job[:-4] + '.done'))
            patient(lambda: os.remove(job))
        except OSError as e:
            print('worker %d: %r' % (k, e), flush=True)
        m = parts = tex = None
        if megabytes() > MAX_MB:
            print('worker %d: %.0f MB, making room for a fresh one' % (k, megabytes()), flush=True)
            sys.exit(3)
    print('worker %d ends' % k, flush=True)


def serve(n):
    import subprocess
    os.makedirs(Q, exist_ok=True)
    for f in os.listdir(Q):                                  # keep the jobs that wait since a moment ago
        p = os.path.join(Q, f)
        try:
            if not f.endswith('.job') or time.time() - os.path.getmtime(p) > 300:
                os.remove(p)
        except OSError:
            pass
    env = dict(os.environ, NUMBA_NUM_THREADS='2', OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', HZ_THREADS='2')
    def start(k):
        return subprocess.Popen([sys.executable, os.path.abspath(__file__), 'worker', str(k)], env=env, cwd=HERE)
    ps, died = {}, []
    for k in range(n):
        ps[k] = start(k)
        time.sleep(1.0)
    while ps:                                                # the watchman: ends when every worker ended in peace
        time.sleep(1.0)
        for k, p in list(ps.items()):
            c = p.poll()
            if c is None:
                continue
            if c == 0 or os.path.exists(os.path.join(Q, 'stop')):
                del ps[k]
                continue
            if c != 3:
                died = [t for t in died if time.time() - t < 600] + [time.time()]
                print('worker %d died with code %s' % (k, c), flush=True)
                if len(died) > 6:
                    print('too many deaths in ten minutes, giving up on worker %d' % k, flush=True)
                    del ps[k]
                    continue
            ps[k] = start(k)


def run(args):
    a = [x for x in args if not x.startswith('--')]
    fl = [x for x in args if x.startswith('--')]
    o = dict(x[2:].split('=', 1) for x in fl if '=' in x)
    out, names = a[0], a[1:]
    t0, ids = time.time(), []
    os.makedirs(Q, exist_ok=True)
    for i, nm in enumerate(names):
        s, _, t = nm.partition('@')
        jid = '%d_%d_%03d' % (int(t0 * 1000), os.getpid(), i)      # two clients can start within one tick of the clock
        j = dict(name=s, terrains=t.split('+') if t else None, n=512 if '--draft' in fl else 768, save='--save' in fl, cmp='--cmp' in fl,
                 cell=[int(v) for v in o.get('cell', '760x540').split('x')], zoom=float(o.get('zoom', 1)), pic=os.path.join(Q, jid + '.png'))
        with open(os.path.join(Q, jid + '.tmp'), 'w') as f:
            json.dump(j, f)
        os.replace(os.path.join(Q, jid + '.tmp'), os.path.join(Q, jid + '.job'))
        ids.append(jid)
    left = list(ids)
    while left and time.time() - t0 < float(o.get('wait', 105)):
        for jid in list(left):
            p = os.path.join(Q, jid + '.done')
            try:
                with open(p) as f:
                    print(f.read(), flush=True)
                left.remove(jid)
            except OSError:              # not there yet, or still held by the rename or a virus scanner
                continue
        time.sleep(0.25)
    if left:
        n = 0
        for jid in left:                                     # what no worker has begun is taken back, so that nothing is built twice
            try:
                os.remove(os.path.join(Q, jid + '.job'))
                n += 1
            except OSError:
                pass
        print('still running: %d, not begun and taken back: %d - the pool is busy, run the same command again' % (len(left) - n, n))
    from PIL import Image
    ims = []
    for i in ids:
        p = os.path.join(Q, i + '.png')
        if i in left or not os.path.exists(p):
            continue
        for t in range(6):
            try:
                ims.append(Image.open(p).convert('RGB'))
                break
            except OSError as e:
                if t == 5:
                    print('picture of job %s unreadable: %s' % (i, e))
                time.sleep(0.5)
    if ims:
        cols = min(int(o.get('cols', 3)), len(ims))
        W, H = max(i.width for i in ims), max(i.height for i in ims)
        S = Image.new('RGB', (W * cols, H * ((len(ims) + cols - 1) // cols)), (20, 22, 26))
        for k, i in enumerate(ims):
            S.paste(i, ((k % cols) * W, (k // cols) * H))
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        S.save(out)
        print('%d of %d scenes, %.0f s -> %s (%dx%d)' % (len(ims), len(names), time.time() - t0, out, S.width, S.height))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'serve':
        serve(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    elif c == 'worker':
        worker(int(sys.argv[2]))
    elif c == 'run':
        run(sys.argv[2:])
    elif c == 'stop':
        open(os.path.join(Q, 'stop'), 'w').close()
    else:
        print(__doc__)
