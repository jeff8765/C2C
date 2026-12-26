# -*- coding: utf-8 -*-
"""roads_test - the ground covers that carry their roads (Venus, Mars, Moon), in the real game BEFORE they are installed.

    python roads_test.py put      LIVE folder only: models and pictures of out_v2/hz_ft_*, the art define file of staging/KS (215 varieties),
                                  HzWorldwright.py and its tables of staging/KP. Refuses while the game runs or when a live file is not the recorded one
    python roads_test.py back     everything comes back from final/, new files go; every file compared
    python roads_test.py read     after a run: which of the models did the game read? (needs last access times: fsutil behavior query disablelastaccess = 0;
                                  look BEFORE anything else reads the files)
Always:   python roads_test.py put && bash ../bench/art_look.sh RUN venus|worlds; python roads_test.py read; python roads_test.py back
"""
import filecmp
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DEV = os.path.dirname(HERE)
MOD = os.path.dirname(DEV)
FINAL = os.path.join(DEV, 'final')
NAMES = ('hz_ft_venus', 'hz_ft_mars', 'hz_ft_moon')
ART = os.path.join('Assets', 'art', 'Terrain', 'Horizons')
FILES = [(os.path.join('Assets', 'Modules', 'Horizons', 'Horizons_KS_CIV4ArtDefines_Feature.xml'),
          os.path.join(DEV, 'staging', 'KS', 'Modules', 'Horizons', 'Horizons_KS_CIV4ArtDefines_Feature.xml')),
         (os.path.join('Assets', 'Python', 'Contrib', 'HzWorldwright.py'), os.path.join(DEV, 'staging', 'KP', 'Python', 'Contrib', 'HzWorldwright.py')),
         (os.path.join('Assets', 'Python', 'Contrib', 'HzWorldwrightData.py'), os.path.join(DEV, 'staging', 'KP', 'Python', 'Contrib', 'HzWorldwrightData.py'))]
NEW = os.path.join(HERE, 'out_v2')
STAMP = os.path.join(HERE, 'roads_test.stamp')


def models(d):
    return sorted(f for f in os.listdir(d) if f.endswith(('.nif', '.dds')))


def same(a, b):
    return os.path.isfile(b) and filecmp.cmp(a, b, shallow=False)


def named(xml, name):
    """the models of one folder that an art define file names"""
    return set(re.findall(name + r'/([\w.]+\.nif)', open(xml, encoding='ascii').read()))


def copy(a, b):
    shutil.copyfile(a, b + '.tmp')
    os.replace(b + '.tmp', b)
    assert filecmp.cmp(a, b, shallow=False), b


def recorded():
    for name in NAMES:
        a, b = os.path.join(MOD, ART, name), os.path.join(FINAL, ART, name)
        if models(a) != models(b) or not all(same(os.path.join(a, f), os.path.join(b, f)) for f in models(a)):
            return False
    return all(filecmp.cmp(os.path.join(MOD, rel), os.path.join(FINAL, rel), shallow=False) for rel, _ in FILES)


def running():
    import install_v2
    if install_v2.running():
        sys.exit('Civ4BeyondSword.exe is running: nothing was changed')


def put():
    running()
    if not recorded():
        sys.exit('a live file is not the recorded one (final/): nothing was changed')
    for name in NAMES:
        want, have = named(FILES[0][1], name), {f for f in models(os.path.join(NEW, name)) if f.endswith('.nif')}
        assert want == have, ('the XML and the models differ', name, sorted(want ^ have)[:5])
    n = 0
    for name in NAMES:
        for f in models(os.path.join(NEW, name)):
            a, q = os.path.join(NEW, name, f), os.path.join(MOD, ART, name, f)
            if not same(a, q):
                copy(a, q)
                n += 1
            # Windows writes a new last access time to disk only when it is more than an hour later than the old one: make them all old
            os.utime(q, (time.time() - 864000, os.stat(q).st_mtime))
    for rel, src in FILES:
        copy(src, os.path.join(MOD, rel))
    time.sleep(2)
    with open(STAMP, 'w') as f:
        f.write(repr(time.time()))
    print('%d models and pictures and 3 files put into the live folder. back: python roads_test.py back' % n)


def back():
    running()
    n = 0
    for name in NAMES:
        a, b = os.path.join(MOD, ART, name), os.path.join(FINAL, ART, name)
        for f in models(b):
            if not same(os.path.join(b, f), os.path.join(a, f)):
                copy(os.path.join(b, f), os.path.join(a, f))
        for f in set(models(a)) - set(models(b)):
            os.remove(os.path.join(a, f))
            n += 1
    for rel, _ in FILES:
        copy(os.path.join(FINAL, rel), os.path.join(MOD, rel))
    assert recorded()
    print('the live folder is as recorded again, %d test files gone' % n)


def read():
    t0 = float(open(STAMP).read())
    for folder in NAMES:
        d = os.path.join(MOD, ART, folder)
        q = [(os.stat(os.path.join(d, f)).st_atime, f) for f in models(d) if f.endswith('.nif')]
        r = [f for t, f in q if t > t0]
        print('%-12s %3d models, %3d read since the start of the test  %s' % (folder, len(q), len(r), ' '.join(sorted(r)[:12])))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c in ('put', 'back', 'read'):
        dict(put=put, back=back, read=read)[c]()
    else:
        print(__doc__)
