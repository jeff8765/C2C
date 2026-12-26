"""The round-16 Stage B rehearsal sandbox (r16-census, 2026-12-08; round 15's make_sbx_r15.py + sbx_merge.py +
sbx_fill_core.py in one). Reads the live trees, writes only below content\\r16\\tools\\_stageb\\sbx.

    python -B make_sbx_r16.py game    sbx\\game: tools\\proofs_r12\\sbx12.py make (a copy of the game as it is: rounds 1-15 +
                                      patches 15.1 / 15.2, unit r15; the live sbx12.py reads the game, writes the copy),
                                      then the core files sbx12 leaves out (Assets\\XML, Python, Modules, res: missing
                                      files only) and the eight civic buttons of patch 15.1 (loose files)
    python -B make_sbx_r16.py hz      sbx\\game\\HorizonsDev: the parts of HorizonsDev the install tools read (the live,
                                      PATCHED tools; staging incl. the round-16 mirror; content without engine / bench /
                                      look / research / pictures / _stageb; art build + prod; engine records) AND a byte
                                      copy of the live final\\ (assembled by Stage B S6: the rehearsal installs exactly
                                      what the live install will install; no second assembly)

Refuses when the target exists. HorizonsDev stays hidden from the game (the sandbox lies inside it).
"""
import fnmatch
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R16 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = os.path.dirname(os.path.dirname(R16))
MOD = os.path.dirname(HZ)
SBX = os.path.join(HERE, 'sbx')
GAME = os.path.join(SBX, 'game')
DST = os.path.join(GAME, 'HorizonsDev')
CONTENT_SKIP = {'engine', 'bench', 'catalog', 'catalog_wip', 'research', 'pictures', 'reference', 'review', 'look',
                '_stageb', '_round', '__pycache__', 'pics', '_verify', 'weave_out', 'models'}


def copytree(src, dst, skip_dirs=(), skip_files=(), only_files=None, merge=False):
    n = b = 0
    for dp, dns, fns in os.walk(src):
        dns[:] = [d for d in dns if d not in skip_dirs and d != '__pycache__']
        rel = os.path.relpath(dp, src)
        for f in fns:
            if any(fnmatch.fnmatch(f, p) for p in skip_files) or f.endswith('.pyc'):
                continue
            if only_files is not None and not any(fnmatch.fnmatch(f, p) for p in only_files):
                continue
            s = os.path.join(dp, f)
            t = os.path.normpath(os.path.join(dst, rel, f))
            if merge and os.path.exists(t):
                continue
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(s, t)
            n += 1
            b += os.path.getsize(s)
    return n, b


def game():
    if os.path.exists(GAME):
        raise SystemExit('%s exists - delete it first (nothing changed)' % GAME)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-B', os.path.join(HZ, 'tools', 'proofs_r12', 'sbx12.py'), 'make', GAME])
    if rc:
        raise SystemExit('sbx12.py make exit %d' % rc)
    n = 0
    for top in ('XML', 'Python', 'Modules', 'res'):
        k, _ = copytree(os.path.join(MOD, 'Assets', top), os.path.join(GAME, 'Assets', top), merge=True)
        n += k
    k, _ = copytree(os.path.join(MOD, 'Assets', 'art', 'Interface', 'buttons', 'civics', 'sparth'),
                    os.path.join(GAME, 'Assets', 'art', 'Interface', 'buttons', 'civics', 'sparth'), merge=True)
    # rehearsal run 1 (2026-12-08): sbx12 predates round 15's pack folder art\Interface\Screens\Horizons (LO's plate) -
    # without it the copy is not the game, and install + remove "added" the plate
    k2, _ = copytree(os.path.join(MOD, 'Assets', 'art', 'Interface', 'Screens', 'Horizons'),
                     os.path.join(GAME, 'Assets', 'art', 'Interface', 'Screens', 'Horizons'), merge=True)
    print('sandbox game made in %.0f s: %s (+ %d core files, + %d civic buttons of patch 15.1, + %d screen plates)'
          % (time.time() - t0, GAME, n, k, k2))


def hz():
    if not os.path.isdir(GAME):
        raise SystemExit('make the game first (python -B make_sbx_r16.py game)')
    if os.path.isdir(os.path.join(DST, 'tools')):
        raise SystemExit('%s\\tools exists - delete the sandbox first (nothing changed)' % DST)
    t0 = time.time()
    rep = []
    rep.append(('tools', copytree(os.path.join(HZ, 'tools'), os.path.join(DST, 'tools'), skip_files=('*.tmp',))))
    rep.append(('staging', copytree(os.path.join(HZ, 'staging'), os.path.join(DST, 'staging'))))
    for r in sorted(os.listdir(os.path.join(HZ, 'content'))):
        p = os.path.join(HZ, 'content', r)
        if os.path.isfile(p):
            os.makedirs(os.path.join(DST, 'content'), exist_ok=True)
            shutil.copy2(p, os.path.join(DST, 'content', r))
        else:
            rep.append(('content/' + r, copytree(p, os.path.join(DST, 'content', r), skip_dirs=CONTENT_SKIP)))
    art = os.path.join(HZ, 'art')
    for f in os.listdir(art):
        if os.path.isfile(os.path.join(art, f)):
            os.makedirs(os.path.join(DST, 'art'), exist_ok=True)
            shutil.copy2(os.path.join(art, f), os.path.join(DST, 'art', f))
    for d in ('prod', 'prod_standin'):
        rep.append(('art/' + d, copytree(os.path.join(art, d), os.path.join(DST, 'art', d))))
    for d in sorted(os.listdir(os.path.join(art, 'out'))):
        if d.startswith('r16_'):
            rep.append(('art/out/' + d, copytree(os.path.join(art, 'out', d), os.path.join(DST, 'art', 'out', d))))
    rep.append(('mapfix', copytree(os.path.join(HZ, 'mapfix'), os.path.join(DST, 'mapfix'))))
    a3 = os.path.join(HZ, 'art3d')
    for f in os.listdir(a3):
        if f.endswith('.py'):
            os.makedirs(os.path.join(DST, 'art3d'), exist_ok=True)
            shutil.copy2(os.path.join(a3, f), os.path.join(DST, 'art3d', f))
    for d in ('scenes', 'templates', 'vendor', 'ref', 'terrain') + tuple(
            os.path.join('out', x) for x in sorted(os.listdir(os.path.join(a3, 'out'))) if x.startswith('hz_r8_wa_')):
        rep.append(('art3d/' + d, copytree(os.path.join(a3, d), os.path.join(DST, 'art3d', d))))
    rep.append(('art3d/out manifests', copytree(os.path.join(a3, 'out'), os.path.join(DST, 'art3d', 'out'),
                                                only_files=('manifest.json',))))
    en = os.path.join(HZ, 'engine')
    for f in os.listdir(en):
        if os.path.isfile(os.path.join(en, f)) and f.endswith(('.py', '.json', '.md')):
            os.makedirs(os.path.join(DST, 'engine'), exist_ok=True)
            shutil.copy2(os.path.join(en, f), os.path.join(DST, 'engine', f))
    # the engine home of the variant in use (sbx12 copies it; merged, never overwritten)
    rep.append(('engine/dll/rebuilt18', copytree(os.path.join(en, 'dll', 'rebuilt18'),
                                                 os.path.join(DST, 'engine', 'dll', 'rebuilt18'), merge=True)))
    os.makedirs(os.path.join(DST, 'backups'), exist_ok=True)
    for f in ('r12_engine.json', 'r10_engine.json'):
        if os.path.isfile(os.path.join(HZ, 'backups', f)):
            shutil.copy2(os.path.join(HZ, 'backups', f), os.path.join(DST, 'backups', f))
    rep.append(('governor', copytree(os.path.join(HZ, 'governor'), os.path.join(DST, 'governor'), merge=True)))
    rep.append(('survey', copytree(os.path.join(HZ, 'survey'), os.path.join(DST, 'survey'))))
    for r in ('r8', 'r9'):
        rep.append(('content/%s/research/coordinator' % r, copytree(
            os.path.join(HZ, 'content', r, 'research', 'coordinator'),
            os.path.join(DST, 'content', r, 'research', 'coordinator'))))
    e10 = os.path.join(HZ, 'content', 'r10', 'engine')
    for d in sorted(os.listdir(e10)):
        if d in ('dll', 'probe', 'rc3run', 'core1', '__pycache__'):
            continue
        if os.path.isdir(os.path.join(e10, d)):
            rep.append(('content/r10/engine/' + d, copytree(os.path.join(e10, d), os.path.join(DST, 'content', 'r10', 'engine', d))))
        else:
            os.makedirs(os.path.join(DST, 'content', 'r10', 'engine'), exist_ok=True)
            shutil.copy2(os.path.join(e10, d), os.path.join(DST, 'content', 'r10', 'engine', d))
    rep.append(('engine/c2c/Sources', copytree(os.path.join(HZ, 'engine', 'c2c', 'Sources'),
                                               os.path.join(DST, 'engine', 'c2c', 'Sources'))))
    rep.append(('final (live, after S6)', copytree(os.path.join(HZ, 'final'), os.path.join(DST, 'final'))))
    for k, (n, b) in rep:
        print('  %-28s %6d files %8.1f MB' % (k, n, b / 1e6))
    print('sandbox HZ made in %.0f s: %s' % (time.time() - t0, DST))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['game']:
        game()
    elif a == ['hz']:
        hz()
    else:
        print(__doc__)
