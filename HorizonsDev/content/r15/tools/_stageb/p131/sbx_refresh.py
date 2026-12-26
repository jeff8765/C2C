"""Patch 13.1 dry run (r14-tools, 2026-12-06): make the sandbox tools tree (sbx\\game\\HorizonsDev) equal to the live
HorizonsDev where the assembly reads it. Reads live, writes only the sandbox.
  exact mirrors (extra files deleted): staging, tools, mapfix, governor, survey
  update-only (live files that differ or are new; the copy's exclusions kept): content (no r15), art (*.py, prod,
  prod_standin, fpk_catalog.json), art3d (*.py, scenes, templates), engine (top files)
    python -B sbx_refresh.py [--check]   (--check: report only)"""
import filecmp
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SH = os.path.normpath(os.path.join(HERE, '..', 'sbx', 'game', 'HorizonsDev'))
CHECK = '--check' in sys.argv
SKIP = {'__pycache__', 'engine', 'bench', 'catalog', 'catalog_wip', 'research', 'pictures', 'reference', 'review',
        '_stageb', '_round', 'pics', '_verify', 'weave_out', 'r15'}
n = {'copied': 0, 'deleted': 0}


def put(s, d, why):
    n['copied'] += 1
    if len(sys.argv) and n['copied'] <= 60:
        print('  %s %s' % (why, os.path.relpath(d, SH)))
    if not CHECK:
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(s, d)


def walk(src, dst, exact, skip=('__pycache__',), only_top=None):
    seen = set()
    for b, ds, fs in os.walk(src):
        ds[:] = [x for x in ds if x not in skip]
        rel = os.path.relpath(b, src)
        if only_top is not None and rel == '.':
            ds[:] = [x for x in ds if x in only_top]
        for f in fs:
            if f.endswith('.pyc') or f.endswith('.tmp'):
                continue
            s = os.path.join(b, f)
            d = os.path.normpath(os.path.join(dst, rel, f))
            seen.add(os.path.normcase(d))
            if not os.path.exists(d):
                put(s, d, 'new    ')
            elif not filecmp.cmp(s, d, shallow=False):
                put(s, d, 'differs')
    if exact and os.path.isdir(dst):
        for b, ds, fs in os.walk(dst):
            ds[:] = [x for x in ds if x not in skip]
            for f in fs:
                if f.endswith('.pyc'):
                    continue
                d = os.path.join(b, f)
                if os.path.normcase(d) not in seen:
                    n['deleted'] += 1
                    if n['deleted'] <= 60:
                        print('  extra   %s' % os.path.relpath(d, SH))
                    if not CHECK:
                        os.remove(d)


for top in ('staging', 'tools', 'mapfix', 'governor', 'survey'):
    walk(os.path.join(HZ, top), os.path.join(SH, top), exact=True)
walk(os.path.join(HZ, 'content'), os.path.join(SH, 'content'), exact=False, skip=SKIP)
walk(os.path.join(HZ, 'art'), os.path.join(SH, 'art'), exact=False, only_top={'prod', 'prod_standin'})
walk(os.path.join(HZ, 'art3d'), os.path.join(SH, 'art3d'), exact=False, only_top={'scenes', 'templates'})
for f in os.listdir(os.path.join(HZ, 'engine')):
    s = os.path.join(HZ, 'engine', f)
    if os.path.isfile(s) and f.endswith(('.py', '.json', '.md')):
        d = os.path.join(SH, 'engine', f)
        if not os.path.exists(d) or not filecmp.cmp(s, d, shallow=False):
            put(s, d, 'differs')
print('%s: %d files copied, %d extra files deleted' % ('check' if CHECK else 'refresh', n['copied'], n['deleted']))
