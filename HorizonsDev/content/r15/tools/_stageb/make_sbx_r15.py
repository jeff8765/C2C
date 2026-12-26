"""The round-15 Stage B preparation sandbox (r14-tools, 2026-12-06). Reads the live trees, writes only below
content\\r15\\tools\\_stageb\\sbx (refuses when that folder exists).

    python -B make_sbx_r15.py hz      sbx\\HZ: a copy of the parts of HorizonsDev the install tools read
    python -B make_sbx_r15.py game    sbx\\game: tools\\proofs_r12\\sbx12.py make (a copy of the game as it is: rounds 1-14
                                      installed, unit r14 - the live sbx12.py is run, it reads the game and writes the copy)

sbx\\HZ holds: tools (no *.tmp, no __pycache__), staging, content (no engine / bench / catalog / research / pictures /
reference / review / tools_wip folders, no _stageb / _round logs; content\\r15 only the registry, plan, staging and tools
without _stageb), art (build_art.py and its modules, prod, prod_standin, fpk_catalog.json; out\\ only r15_*), mapfix,
art3d (*.py, scenes, templates, every out\\**\\manifest.json), engine (*.py / *.json / *.md at the top), backups (the two
engine records), governor. NOT final (gather builds the sandbox's own final\\).
"""
import fnmatch
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = os.path.dirname(os.path.dirname(R15))
SBX = os.path.join(HERE, 'sbx')
DST = os.path.join(SBX, 'HZ')
CONTENT_SKIP = {'engine', 'bench', 'catalog', 'catalog_wip', 'research', 'pictures', 'reference', 'review',
                '_stageb', '_round', '__pycache__', 'pics', '_verify', 'weave_out'}


def copytree(src, dst, skip_dirs=(), skip_files=(), only_files=None):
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
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(s, t)
            n += 1
            b += os.path.getsize(s)
    return n, b


def hz():
    if os.path.exists(DST):
        raise SystemExit('%s exists - delete it first (nothing changed)' % DST)
    t0 = time.time()
    rep = []
    rep.append(('tools', copytree(os.path.join(HZ, 'tools'), os.path.join(DST, 'tools'), skip_files=('*.tmp',))))
    rep.append(('staging', copytree(os.path.join(HZ, 'staging'), os.path.join(DST, 'staging'))))
    for r in sorted(os.listdir(os.path.join(HZ, 'content'))):
        p = os.path.join(HZ, 'content', r)
        if os.path.isfile(p):
            os.makedirs(os.path.join(DST, 'content'), exist_ok=True)
            shutil.copy2(p, os.path.join(DST, 'content', r))
        elif r == 'r15':
            for sub in ('plan', 'staging', 'tools'):
                rep.append(('content/r15/' + sub, copytree(os.path.join(p, sub), os.path.join(DST, 'content', 'r15', sub),
                                                           skip_dirs=CONTENT_SKIP)))
            for f in os.listdir(p):
                if os.path.isfile(os.path.join(p, f)):
                    shutil.copy2(os.path.join(p, f), os.path.join(DST, 'content', 'r15', f))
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
        if d.startswith('r15_'):
            rep.append(('art/out/' + d, copytree(os.path.join(art, 'out', d), os.path.join(DST, 'art', 'out', d))))
    rep.append(('mapfix', copytree(os.path.join(HZ, 'mapfix'), os.path.join(DST, 'mapfix'))))
    a3 = os.path.join(HZ, 'art3d')
    for f in os.listdir(a3):
        if f.endswith('.py'):
            os.makedirs(os.path.join(DST, 'art3d'), exist_ok=True)
            shutil.copy2(os.path.join(a3, f), os.path.join(DST, 'art3d', f))
    for d in ('scenes', 'templates', 'vendor', 'ref', 'terrain') + tuple(
            os.path.join('out', x) for x in sorted(os.listdir(os.path.join(a3, 'out'))) if x.startswith('hz_r8_wa_')):
        # vendor = pyffi (gather imports it); out\hz_r8_wa_* = the WA re-skins and donors (gather's reskin_check, 38 MB)
        rep.append(('art3d/' + d, copytree(os.path.join(a3, d), os.path.join(DST, 'art3d', d))))
    rep.append(('art3d/out manifests', copytree(os.path.join(a3, 'out'), os.path.join(DST, 'art3d', 'out'),
                                                only_files=('manifest.json',))))
    en = os.path.join(HZ, 'engine')
    for f in os.listdir(en):
        if os.path.isfile(os.path.join(en, f)) and f.endswith(('.py', '.json', '.md')):
            os.makedirs(os.path.join(DST, 'engine'), exist_ok=True)
            shutil.copy2(os.path.join(en, f), os.path.join(DST, 'engine', f))
    os.makedirs(os.path.join(DST, 'backups'), exist_ok=True)
    for f in ('r12_engine.json', 'r10_engine.json'):
        if os.path.isfile(os.path.join(HZ, 'backups', f)):
            shutil.copy2(os.path.join(HZ, 'backups', f), os.path.join(DST, 'backups', f))
    rep.append(('governor', copytree(os.path.join(HZ, 'governor'), os.path.join(DST, 'governor'))))
    # rehearsal lesson 2026-12-06: assemble's round-7 re-homes import survey\c2c_model.py (tools/rehome_model.py)
    rep.append(('survey', copytree(os.path.join(HZ, 'survey'), os.path.join(DST, 'survey'))))
    # validate_r14 / hz_validate_r8 import names_r8 / names_r9 from content\r8|r9\research\coordinator
    for r in ('r8', 'r9'):
        rep.append(('content/%s/research/coordinator' % r, copytree(
            os.path.join(HZ, 'content', r, 'research', 'coordinator'),
            os.path.join(DST, 'content', r, 'research', 'coordinator'))))
    # gather's engine unit reads content\r10\engine\python\strata_py_patch.py (+ gfx, core2): content\r10\engine without
    # its DLL builds (dll, probe, rc3run, core1); the variant in use comes from sbx12's engine\dll home
    e10 = os.path.join(HZ, 'content', 'r10', 'engine')
    for d in sorted(os.listdir(e10)):
        if d in ('dll', 'probe', 'rc3run', 'core1', '__pycache__'):
            continue
        if os.path.isdir(os.path.join(e10, d)):
            rep.append(('content/r10/engine/' + d, copytree(os.path.join(e10, d), os.path.join(DST, 'content', 'r10', 'engine', d))))
        else:
            os.makedirs(os.path.join(DST, 'content', 'r10', 'engine'), exist_ok=True)
            shutil.copy2(os.path.join(e10, d), os.path.join(DST, 'content', 'r10', 'engine', d))
    # validate_r8's loader roots / AI facts read engine\c2c\Sources (hz_validate_r8.loader_roots)
    rep.append(('engine/c2c/Sources', copytree(os.path.join(HZ, 'engine', 'c2c', 'Sources'),
                                               os.path.join(DST, 'engine', 'c2c', 'Sources'))))
    # then: sbx_merge.py moves sbx\HZ to sbx\game\HorizonsDev (the live layout: the weave's MOD\HorizonsDev\staging),
    # and the game copy gets the core files sbx12.py leaves out (Assets\XML, Python, Modules, res: missing files only,
    # the generators read core XML through HZ_MOD_ROOT) - see STAGE_B_PREP.md section 4
    for k, (n, b) in rep:
        print('  %-28s %6d files %8.1f MB' % (k, n, b / 1e6))
    print('sandbox HZ made in %.0f s: %s' % (time.time() - t0, DST))


def game():
    g = os.path.join(SBX, 'game')
    if os.path.exists(g):
        raise SystemExit('%s exists - delete it first (nothing changed)' % g)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-B', os.path.join(HZ, 'tools', 'proofs_r12', 'sbx12.py'), 'make', g])
    print('sandbox game made in %.0f s (exit %d): %s' % (time.time() - t0, rc, g))
    return rc


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['hz']:
        hz()
    elif a == ['game']:
        sys.exit(game())
    else:
        print(__doc__)
