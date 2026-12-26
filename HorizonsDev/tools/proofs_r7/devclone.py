# -*- coding: utf-8 -*-
"""Round 7 proofs: a working COPY of HorizonsDev, so that the whole pipeline (assemble, install, remove, uninstall,
test_stage) can be played with stand-in round-7 content without touching the real staging\\ or final\\.

    python tools/proofs_r7/devclone.py <parent folder> [--refresh-tools]

Creates <parent>\\HorizonsDev with tools, staging, content, art (without art\\out), art3d (without art3d\\out), mapfix
and survey. Round 11 (tools-B 2026-11-29): + of art\\out the round-11 painters' masters (art\\out\\r11_*\\icon, splash,
event), of art3d\\out round 8's re-skin folders (hz_r8_*), engine\\c2c\\Sources, and the font textures. Every tool finds its folders from its own location, so the copies under <parent>\\HorizonsDev\\tools work on
the clone's staging and write the clone's final\\. Run them with HZ_MOD_ROOT=<a sandbox made by sbx.py>: without it
integrate.py would address the real game. Keep the sandbox OUTSIDE <parent> (the patch scripts take any folder below
their own "mod root" - here <parent> - for the live mod and then refuse while the game runs).

--refresh-tools   copy only tools\\*.py, tools\\proofs_r7, art\\build_art.py and art\\make_r7_ids.py again (after an edit)
--refresh-mod     copy the live Assets/XML, Assets/Python and Assets/Modules into <parent>/Assets again
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
PARTS = ('tools', 'staging', 'content', 'art', 'art3d', 'mapfix', 'survey')


def ignore(base, names):
    out = [n for n in names if n == '__pycache__' or n.endswith('.cache.json') or n.endswith('.pyc')]
    rel = os.path.relpath(base, HZ).replace(os.sep, '/')
    if rel in ('art', 'art3d') and 'out' in names:
        out.append('out')
    # round 11 (tools-B 2026-11-29): of art\out only the round-11 painters' masters (r11_<painter>\icon, splash,
    # event - `art/build_art.py promote` copies them into art\prod), of art3d\out only round 8's re-skin folders
    # (hz_r8_*: the gather checks their manifests)
    if rel == 'art/out':
        out += [n for n in names if not n.lower().startswith('r11_') or n.lower().startswith('r11_sample')]
    if rel.startswith('art/out/r11_') and rel.count('/') == 2:
        out += [n for n in names if n not in ('icon', 'splash', 'event')]
    if rel == 'art3d/out':
        out += [n for n in names if not n.lower().startswith('hz_r8_')]
    if rel == 'tools':
        out += [n for n in names if n.startswith('test_stage_manifest') or n.startswith('test_stage_conflict')]
    return out


def core_file(dst, full=False):
    """Several tools find the game from their own location (<HorizonsDev>/.. = the mod root): the guide generators
    read live names and Python, the validator's round-7 part reads live civics, the weave tool reads the ORIGINAL core
    tech file. The clone's "mod root" therefore gets a read-only COPY of Assets/XML, Assets/Python and Assets/Modules
    (full=True; about 140 MB) - never a link to the game: a tool run in the clone without HZ_MOD_ROOT then writes into
    this copy and not into the game. The core tech file there is always the original (the backup, once the pack has
    patched the live one)."""
    mod = os.path.dirname(HZ)
    root = os.path.dirname(dst)
    if full:
        for part in ('XML', 'Python', 'Modules'):
            d = os.path.join(root, 'Assets', part)
            if os.path.isdir(d):
                shutil.rmtree(d)
            shutil.copytree(os.path.join(mod, 'Assets', part), d, ignore=shutil.ignore_patterns('__pycache__'))
            print('  Assets/%s (a copy of the live folder, for the tools that read the game from their own location)' % part)
        # round 11 (tools-B 2026-11-29): the font textures and their originals (validate_r11.py's R11-FONT reads the
        # ORIGINAL textures from the mod root, as the font unit does)
        fd = os.path.join(root, 'Assets', 'res', 'Fonts')
        os.makedirs(fd, exist_ok=True)
        for f in os.listdir(os.path.join(mod, 'Assets', 'res', 'Fonts')):
            if f.lower().startswith('gamefont'):
                shutil.copy2(os.path.join(mod, 'Assets', 'res', 'Fonts', f), os.path.join(fd, f))
        print('  Assets/res/Fonts (GameFont textures and their backups)')
    src = os.path.join(mod, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
    if os.path.isfile(src + '.pre-horizons.bak'):
        src += '.pre-horizons.bak'
    d = os.path.join(root, 'Assets', 'XML', 'Technologies')
    os.makedirs(d, exist_ok=True)
    shutil.copy2(src, os.path.join(d, 'CIV4TechInfos.xml'))
    if os.path.isfile(os.path.join(d, 'CIV4TechInfos.xml.pre-horizons.bak')):
        os.remove(os.path.join(d, 'CIV4TechInfos.xml.pre-horizons.bak'))
    print('  Assets/XML/Technologies/CIV4TechInfos.xml = the original core tech file (for the weave tool)')


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 1:
        raise SystemExit(__doc__)
    dst = os.path.join(os.path.abspath(args[0]), 'HorizonsDev')
    if os.path.normcase(dst) == os.path.normcase(HZ):
        raise SystemExit('that is the real HorizonsDev')
    if '--refresh-content' in argv:
        # the batches, plans and masters as they are in the real folder right now (the clone's final/ is then stale)
        for part in ('staging', 'content', 'tools', 'art'):
            d = os.path.join(dst, part)
            if os.path.isdir(d):
                shutil.rmtree(d)
            shutil.copytree(os.path.join(HZ, part), d, ignore=ignore)
            print('  %s' % part)
        print('content of %s refreshed from the real folder' % dst)
        return
    if '--refresh-mod' in argv:
        core_file(dst, full=True)
        return
    if '--refresh-tools' in argv:
        n = 0
        for f in os.listdir(os.path.join(HZ, 'tools')):
            if f.endswith('.py'):
                shutil.copy2(os.path.join(HZ, 'tools', f), os.path.join(dst, 'tools', f))
                n += 1
        pr = os.path.join(dst, 'tools', 'proofs_r7')
        os.makedirs(pr, exist_ok=True)
        for f in os.listdir(HERE):
            if f.endswith('.py'):
                shutil.copy2(os.path.join(HERE, f), os.path.join(pr, f))
                n += 1
        for f in ('build_art.py', 'make_r7_ids.py'):
            if os.path.exists(os.path.join(HZ, 'art', f)):
                shutil.copy2(os.path.join(HZ, 'art', f), os.path.join(dst, 'art', f))
                n += 1
        core_file(dst)
        print('refreshed %d tool files in %s' % (n, dst))
        return
    if os.path.exists(dst):
        raise SystemExit('%s exists already (delete it, or use --refresh-tools)' % dst)
    for part in PARTS:
        shutil.copytree(os.path.join(HZ, part), os.path.join(dst, part), ignore=ignore)
        print('  %s' % part)
    # round 11 (tools-B 2026-11-29): the painted round-11 masters and round 8's re-skin folders (see ignore), the
    # engine sources (the merge-entry and font tools read engine\c2c\Sources)
    for part, sub in ((('art', 'out'), None), (('art3d', 'out'), None), (('engine', 'c2c', 'Sources'), None)):
        src = os.path.join(HZ, *part)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, *part), ignore=ignore)
            print('  %s' % '/'.join(part))
    core_file(dst, full=True)
    print('clone ready: %s' % dst)


if __name__ == '__main__':
    main(sys.argv[1:])
