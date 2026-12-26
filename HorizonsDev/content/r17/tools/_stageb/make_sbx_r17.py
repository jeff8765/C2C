"""The round-17 Stage B sandbox (r17-tools, 2026-12-19; round 16's make_sbx_r16.py, leaner for 10 GB of free disk).
Reads the live trees, writes only below content\\r17\\tools\\_stageb\\sbx.

    python -B make_sbx_r17.py game    sbx\\game: tools\\proofs_r12\\sbx12.py make (a copy of the game as it is: rounds 1-16
                                      + 16.1, unit r15, DLL rebuilt21; the live sbx12.py reads the game, writes the copy),
                                      then the core files sbx12 leaves out (Assets\\XML, Python, Modules, res: missing files
                                      only), the civic buttons of patch 15.1 and the screen plates (as round 16)
    python -B make_sbx_r17.py hz      sbx\\game\\HorizonsDev: the parts of HorizonsDev the tools read - tools (UNPATCHED: the
                                      proof patches them with patch_all_r17.py apply --root), staging (with the round-17
                                      mirror), content (as round 16 skips; content\\r17\\research kept: the plan), art
                                      build; NO final\\ (the proof assembles its own)
    python -B make_sbx_r17.py refresh the round-17 staging (authors' tree + mirror) and the painters' masters again
    python -B make_sbx_r17.py size    the sandbox's size on disk (hard links counted once)
    python -B make_sbx_r17.py drop    delete the sandbox

Disk: files the tools only READ are HARD LINKS to the live files, not copies (no space): art\\prod (except
manifest.json and prod_standin, which pack writes: real copies), art3d, mapfix, engine\\c2c\\Sources, the DLL variant
rebuilt21. A tool that writes a file IN PLACE would write through a link - none of those does in an assembly / install /
test stage (pack writes new .packcache entries by rename, the DLL is copied FROM the variant); prove_stageb_r17.py
checks the linked live files' sha1 before and after. Refuses when the target exists.
"""
import fnmatch
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = os.path.dirname(os.path.dirname(R17))
MOD = os.path.dirname(HZ)
SBX = os.path.join(HERE, 'sbx')
GAME = os.path.join(SBX, 'game')
DST = os.path.join(GAME, 'HorizonsDev')
DLL = 'rebuilt21'
CONTENT_SKIP = {'engine', 'bench', 'catalog', 'catalog_wip', 'research', 'pictures', 'reference', 'review', 'look',
                '_stageb', '_round', '__pycache__', 'pics', '_verify', 'weave_out', 'models', '_proof', 'sbx',
                'saves', 'dumps', 'dumps161'}   # round 17: + content\r16\grow's saves and dumps (no tool reads them)
LINKED = []         # (live path, sandbox path) of every hard link made


def copytree(src, dst, skip_dirs=(), skip_files=(), only_files=None, merge=False, link=False):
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
            if link:
                os.link(s, t)
                LINKED.append((s, t))
            else:
                shutil.copy2(s, t)
                b += os.path.getsize(s)
            n += 1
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
    k2, _ = copytree(os.path.join(MOD, 'Assets', 'art', 'Interface', 'Screens', 'Horizons'),
                     os.path.join(GAME, 'Assets', 'art', 'Interface', 'Screens', 'Horizons'), merge=True)
    # round 17 (proof run 1, 2026-12-19): sbx12 predates patch 16.1 - its keep record (HZ/backups/p161 ->
    # <sandbox>/backups_p161, tools/hz_p161.keep_dir) belongs to the game of today, else check says "!!! patch 16.1"
    k3, _ = copytree(os.path.join(HZ, 'backups', 'p161'), os.path.join(GAME, 'backups_p161'))
    print('sandbox game made in %.0f s: %s (+ %d core files, + %d civic buttons of patch 15.1, + %d screen plates, + %d '
          'files of the 16.1 keep record)' % (time.time() - t0, GAME, n, k, k2, k3))


def hz():
    if not os.path.isdir(GAME):
        raise SystemExit('make the game first (python -B make_sbx_r17.py game)')
    if os.path.isdir(os.path.join(DST, 'tools')):
        raise SystemExit('%s\\tools exists - delete the sandbox first (nothing changed)' % DST)
    t0 = time.time()
    rep = []
    rep.append(('tools', copytree(os.path.join(HZ, 'tools'), os.path.join(DST, 'tools'), skip_files=('*.tmp', '*.bak_r17'))))
    rep.append(('staging', copytree(os.path.join(HZ, 'staging'), os.path.join(DST, 'staging'))))
    for r in sorted(os.listdir(os.path.join(HZ, 'content'))):
        p = os.path.join(HZ, 'content', r)
        if os.path.isfile(p):
            os.makedirs(os.path.join(DST, 'content'), exist_ok=True)
            shutil.copy2(p, os.path.join(DST, 'content', r))
        else:
            rep.append(('content/' + r, copytree(p, os.path.join(DST, 'content', r), skip_dirs=CONTENT_SKIP)))
    rep.append(('content/r17/research', copytree(os.path.join(R17, 'research'), os.path.join(DST, 'content', 'r17', 'research'),
                                                 skip_dirs=('_work',))))
    art = os.path.join(HZ, 'art')
    for f in os.listdir(art):
        if os.path.isfile(os.path.join(art, f)) and not f.endswith('.bak_r17'):
            os.makedirs(os.path.join(DST, 'art'), exist_ok=True)
            shutil.copy2(os.path.join(art, f), os.path.join(DST, 'art', f))
    rep.append(('art/prod (links)', copytree(os.path.join(art, 'prod'), os.path.join(DST, 'art', 'prod'),
                                             skip_files=('manifest.json',), link=True)))
    shutil.copy2(os.path.join(art, 'prod', 'manifest.json'), os.path.join(DST, 'art', 'prod', 'manifest.json'))
    rep.append(('art/prod_standin', copytree(os.path.join(art, 'prod_standin'), os.path.join(DST, 'art', 'prod_standin'))))
    for d in sorted(os.listdir(os.path.join(art, 'out'))):
        if d.startswith('r17_'):
            rep.append(('art/out/' + d + ' (links)', copytree(os.path.join(art, 'out', d), os.path.join(DST, 'art', 'out', d),
                                                              link=True)))
    rep.append(('mapfix (links)', copytree(os.path.join(HZ, 'mapfix'), os.path.join(DST, 'mapfix'), link=True)))
    a3 = os.path.join(HZ, 'art3d')
    for f in os.listdir(a3):
        if f.endswith('.py'):
            os.makedirs(os.path.join(DST, 'art3d'), exist_ok=True)
            shutil.copy2(os.path.join(a3, f), os.path.join(DST, 'art3d', f))
    for d in ('scenes', 'templates', 'vendor', 'ref', 'terrain') + tuple(
            os.path.join('out', x) for x in sorted(os.listdir(os.path.join(a3, 'out'))) if x.startswith('hz_r8_wa_')):
        rep.append(('art3d/' + d + ' (links)', copytree(os.path.join(a3, d), os.path.join(DST, 'art3d', d), link=True)))
    rep.append(('art3d/out manifests', copytree(os.path.join(a3, 'out'), os.path.join(DST, 'art3d', 'out'),
                                                only_files=('manifest.json',), merge=True)))   # (the linked ones stay)
    en = os.path.join(HZ, 'engine')
    for f in os.listdir(en):
        if os.path.isfile(os.path.join(en, f)) and f.endswith(('.py', '.json', '.md')):
            os.makedirs(os.path.join(DST, 'engine'), exist_ok=True)
            shutil.copy2(os.path.join(en, f), os.path.join(DST, 'engine', f))
    rep.append(('engine/dll/' + DLL + ' (links)', copytree(os.path.join(en, 'dll', DLL), os.path.join(DST, 'engine', 'dll', DLL),
                                                          merge=True, link=True)))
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
    rep.append(('engine/c2c/Sources (links)', copytree(os.path.join(HZ, 'engine', 'c2c', 'Sources'),
                                                       os.path.join(DST, 'engine', 'c2c', 'Sources'), link=True)))
    with open(os.path.join(SBX, 'LINKED.txt'), 'w', encoding='utf-8') as f:
        f.write(''.join('%s\t%s\n' % st for st in LINKED))
    for k, (n, b) in rep:
        print('  %-36s %6d files %8.1f MB' % (k, n, b / 1e6))
    print('sandbox HZ made in %.0f s: %s (%d hard links, listed in sbx\\LINKED.txt)' % (time.time() - t0, DST, len(LINKED)))


def refresh():
    """The round-17 parts that change while the sandbox stands: content/r17/staging, the mirror HZ/staging/<B> of the
    twelve batches (real copies, replaced whole) and the painters' art/out/r17_* (links, made again)."""
    codes = ['FP', 'FQ', 'FH', 'FL', 'FM', 'FR', 'FI', 'FT', 'FU', 'FO', 'FS', 'FG']
    rep = []
    d = os.path.join(DST, 'content', 'r17', 'staging')
    shutil.rmtree(d)
    rep.append(('content/r17/staging', copytree(os.path.join(R17, 'staging'), d)))
    for b in codes:
        d = os.path.join(DST, 'staging', b)
        if os.path.isdir(d):
            shutil.rmtree(d)
        rep.append(('staging/' + b, copytree(os.path.join(HZ, 'staging', b), d)))
    for x in sorted(os.listdir(os.path.join(HZ, 'art', 'out'))):
        if x.startswith('r17_'):
            d = os.path.join(DST, 'art', 'out', x)
            if os.path.isdir(d):
                shutil.rmtree(d)
            rep.append(('art/out/' + x + ' (links)', copytree(os.path.join(HZ, 'art', 'out', x), d, link=True)))
    with open(os.path.join(SBX, 'LINKED.txt'), 'a', encoding='utf-8') as f:
        f.write(''.join('%s\t%s\n' % st for st in LINKED))
    for k, (n, b) in rep:
        print('  %-36s %6d files %8.1f MB' % (k, n, b / 1e6))


def size():
    seen, n = set(), 0
    for dp, dns, fns in os.walk(SBX):
        for f in fns:
            st = os.stat(os.path.join(dp, f))
            if (st.st_dev, st.st_ino) not in seen:
                seen.add((st.st_dev, st.st_ino))
                if st.st_nlink == 1:
                    n += st.st_size
    print('sandbox: %.2f GB of its own (hard links to live files not counted)' % (n / 1e9))


def drop():
    if os.path.isdir(SBX):
        t0 = time.time()
        shutil.rmtree(SBX)          # removing a hard link never touches the live file
        print('sandbox deleted in %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    a = sys.argv[1:]
    {'game': game, 'hz': hz, 'refresh': refresh, 'size': size, 'drop': drop}.get(a[0] if a else '', lambda: print(__doc__))()
