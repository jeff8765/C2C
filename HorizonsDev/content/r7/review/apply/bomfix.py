# strip a UTF-8 BOM from the given files if the snapshot copy had none
import sys, os
BEFORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'before')
for p in sys.argv[1:]:
    b = open(p, 'rb').read()
    if b.startswith(b'\xef\xbb\xbf'):
        batch = p.replace('\\', '/').split('/staging/')[1].split('/')[0]
        snap = os.path.join(BEFORE, batch, os.path.basename(p))
        had = os.path.isfile(snap) and open(snap, 'rb').read().startswith(b'\xef\xbb\xbf')
        if not had:
            open(p, 'wb').write(b[3:])
            print('stripped BOM', p)
