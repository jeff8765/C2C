"""Work-in-progress renderer for icons_h2.py: renders a private snapshot of the scene file so the
file can keep being edited while a render is running. Sheets go to out/h2w_*.png.

    python h2_run.py [scene ids...]            (PAINT_MODE=splash / event as usual)
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

if __name__ == '__main__':
    snap = 'h2_snap_%d' % os.getpid()
    path = os.path.join(HERE, snap + '.py')
    shutil.copyfile(os.path.join(HERE, 'icons_h2.py'), path)
    try:
        from sheet import run
        run(snap, 'h2w', procs=6)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
