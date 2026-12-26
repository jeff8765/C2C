# -*- coding: utf-8 -*-
"""roads_install - the ground covers that carry their roads (scenes_v2/hz_ft_venus_roads.py, hz_ft_soft_roads.py), installed or taken back as ONE unit.

    python roads_install.py status      what is installed, does everything fit together (changes nothing)
    python roads_install.py install     staging and out_v2/hz_ft_venus, _mars, _moon -> final and the game
    python roads_install.py back        everything as it was before the first install (2026-12-24, 22 h), the generators in staging too: covers that hide
                                        roads, looks = plot index mod 3. Saves do not mind (the engine takes the last look for a number too high)
    python roads_install.py back worlds only Mars and the Moon as they were before 2026-12-25; the covers of Venus keep their roads

One unit, because the script picks varieties by number, the art defines name a model for each number, and a model that is missing
ends the game: 1,514 models and their pictures (four places, install_v2.py), Horizons_KS_CIV4ArtDefines_Feature.xml, HzWorldwright.py,
HzWorldwrightData.py, two lists of the WorldBuilder (tools/apply_core_patch_vr.py, known to tools/hz_r12.py).
Before an install: tried in the real game (roads_test.py), a backup taken. Refuses while the game runs."""
import filecmp
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import install_v2 as V          # noqa: E402
import roads_test as R          # noqa: E402

DEV, MOD = R.DEV, R.MOD
WORLDS = ('hz_ft_mars', 'hz_ft_moon')                    # joined on 2026-12-25
KEEP = r'C:\Users\jeffr\HorizonsStore\art_v1'
STORE = os.path.join(KEEP, 'before_venus_roads')         # files/<path in the mod>, models/<place>: as before the first install
STEP = os.path.join(KEEP, 'before_soft_roads')           # files/<path in the mod>, models/<name>/<place>: Venus with roads, Mars and Moon without
TABLE = os.path.join('HorizonsDev', 'staging', 'KS', '_work', 'venus_roads.tsv')
TOOL = os.path.join(DEV, 'tools', 'hz_r12.py')
PATCH = 'apply_core_patch_vr.py'
BEFORE = "                'KP': ('apply_core_patch_kp.py',)}     # Act I: the story-pacer wrapper + the init.xml line (INSTALL_KP.md)"
LINE = "                'KS': ('apply_core_patch_vr.py',),     # 2026-12-24: the WorldBuilder shows three looks of a cover of Venus, not 215"
# files of staging that go back with the rest, relative to the mod folder
SOURCES = [os.path.join('HorizonsDev', 'staging', *p) for p in (('KS', '_work', 'gen_ks.py'), ('KP', '_work', 'gen_kp.py'), ('KP', '_work', 'test_worldwright.py'))]


def kept():
    """[path relative to the mod folder] of all single files that an install changes or that belong to it"""
    out = []
    for rel, src in R.FILES:
        out += [rel, os.path.relpath(os.path.join(R.FINAL, rel), MOD), os.path.relpath(src, MOD)]
    return out + SOURCES + [os.path.relpath(TOOL, MOD)]


def patch(mode):
    r = subprocess.run([sys.executable, PATCH, mode], cwd=os.path.join(DEV, 'tools'), capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def fits():
    """the models that the art defines of staging name = the models in out_v2; the scripts are Python"""
    n = 0
    for name in R.NAMES:
        want = R.named(R.FILES[0][1], name)
        have = {f for f in R.models(os.path.join(R.NEW, name)) if f.endswith('.nif')}
        assert want == have, ('art defines and models differ', name, sorted(want ^ have)[:5])
        n += len(have)
    for rel, src in R.FILES:
        if rel.endswith('.py'):
            compile(open(src, encoding='ascii').read(), rel, 'exec')
    return n


def keep():
    """STORE and STEP were filled before anything of each was installed"""
    lost = [rel for rel in kept() if not os.path.isfile(os.path.join(STORE, 'files', rel))]
    lost += [rel for rel in kept() + [TABLE] if not os.path.isfile(os.path.join(STEP, 'files', rel))]
    lost += [d for n in R.NAMES for d in before(n).values() if not R.models(d)]
    assert not lost, ('the stores are not complete, there would be no way back', lost)


def before(name):
    """{place: folder in a store} of the models of a world before they carried roads"""
    root = os.path.join(STEP, 'models', name) if name in WORLDS else os.path.join(STORE, 'models')
    return {place: os.path.join(root, place) for place, _ in V.places(name)}


def register(on):
    s = open(TOOL, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    if on == (LINE + nl in s):
        return
    if on:
        assert s.count(BEFORE + nl) == 1, 'tools/hz_r12.py is not as expected'
        s = s.replace(BEFORE + nl, LINE + nl + BEFORE + nl)
    else:
        s = s.replace(LINE + nl, '')
    compile(s, TOOL, 'exec')
    with open(TOOL + '.tmp', 'w', encoding='utf-8', newline='') as f:
        f.write(s)
    os.replace(TOOL + '.tmp', TOOL)


def status():
    n = fits()
    bad = 0
    print('staging: %d models, art defines and scripts fit together' % n)
    for name in R.NAMES:
        new = os.path.join(R.NEW, name)
        for place, d in V.places(name):
            a = R.models(new)
            q = sum(1 for f in a if R.same(os.path.join(new, f), os.path.join(d, f)))
            print('   %-12s %-12s %d of %d files are those of out_v2' % (name, place, q, len(a)))
            bad += q != len(a)
    for rel, src in R.FILES:
        for root, word in ((MOD, 'game'), (R.FINAL, 'final')):
            q = filecmp.cmp(src, os.path.join(root, rel), shallow=False)
            print('   %-12s %-60s %s' % (word, os.path.basename(rel), 'as in staging' if q else 'DIFFERENT from staging'))
            bad += not q
    print(patch('check')[1])
    print('known to tools/hz_r12.py:', LINE in open(TOOL, encoding='utf-8').read())
    print('INSTALLED' if not bad else 'NOT installed, or not completely (%d places differ)' % bad)
    return bad


def install():
    n = fits()
    if V.running():
        sys.exit('the game is running: nothing was changed')
    if not R.recorded():
        sys.exit('the game folder is not the recorded one (test files left?): nothing was changed')
    code, text = patch('check')
    if code:
        sys.exit('WorldBuilder files are not as expected: nothing was changed\n' + text)
    keep()
    V.install([n for n in R.NAMES if not all(V.same(os.path.join(R.NEW, n), d) for p, d in V.places(n) if p != 'out')])      # verifies every file before it copies the first one
    for rel, src in R.FILES:                            # only now that every model is there
        for root in (R.FINAL, MOD):
            R.copy(src, os.path.join(root, rel))
        print('installed', rel)
    assert R.recorded()
    code, text = patch('apply')
    print(text)
    if code:
        sys.exit('WorldBuilder lists: not changed (nothing else depends on them)')
    register(True)
    assert status() == 0
    print('%d models. back: python roads_install.py back' % n)


def back(what=''):
    if what not in ('', 'worlds'):
        sys.exit(__doc__)
    if V.running():
        sys.exit('the game is running: nothing was changed')
    keep()
    store, names, more = (STORE, R.NAMES, []) if not what else (STEP, WORLDS, [TABLE])
    if not what:
        code, text = patch('revert')                     # first: it needs its own line in place
        print(text)
    for rel in kept() + more:                            # the art defines before the models: no number may name a model that is gone
        R.copy(os.path.join(store, 'files', rel), os.path.join(MOD, rel))
    for name in names:
        old = before(name)
        for place, d in V.places(name):
            V.put(old[place], d, keep_extra=False)
        V.put(old['live'], os.path.join(R.NEW, name), keep_extra=False)                 # else install_v2.py would bring the new ones in again
    assert R.recorded()
    print('covers, art defines, scripts and the generators are as %s' % ('before the first install, the WorldBuilder too' if not what else
                                                                         'on the evening of 2026-12-24: only the covers of Venus carry roads'))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c in ('status', 'install', 'back'):
        dict(status=status, install=install, back=back)[c](*sys.argv[2:3])
    else:
        print(__doc__)
