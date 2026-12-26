# Self-test of bench\scenarios\tapestry_offline.py before any staged game run: builds a fake run folder whose
# tech_dump.tsv is written from the weave's own output (module file + the core file patched on a SCRATCH copy by the
# weave's script), a fake reference set, and runs "t1" on it - the plan comparison must come out with 0 differences
# if this script reads TECH_PLAN_R7.tsv / grid_after.tsv / changes_existing.tsv the way the weave means them.
# Then one prerequisite, one cell and one cost are falsified: each must be reported.  Nothing in the game is touched.
import io, json, os, shutil, subprocess, sys
SP = os.path.dirname(os.path.abspath(__file__))
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(HZ, 'bench', 'scenarios'))
import tapestry_offline as TO

W = os.path.join(HZ, 'content', 'r7', 'weave')
scratch = os.path.join(SP, 'wtest')
if os.path.isdir(scratch):
    shutil.rmtree(scratch)
tdir = os.path.join(scratch, 'Assets', 'XML', 'Technologies')
os.makedirs(tdir)
os.makedirs(os.path.join(scratch, 'Assets', 'Modules', 'Horizons'))
shutil.copy2(TO.CORE, os.path.join(tdir, 'CIV4TechInfos.xml'))
shutil.copy2(os.path.join(W, 'out', 'Horizons_TX_CIV4TechInfos.xml'), os.path.join(scratch, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'))
r = subprocess.run([sys.executable, os.path.join(W, 'out', 'apply_core_patch_techs.py'), 'apply', '--root', scratch], capture_output=True, text=True)
print('weave patch on the scratch copy: exit %d: %s' % (r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1][:200]))
ref = os.path.join(SP, 'wtest_ref')
if os.path.isdir(ref):
    shutil.rmtree(ref)
os.makedirs(ref)
shutil.copy2(os.path.join(tdir, 'CIV4TechInfos.xml.pre-horizons.bak'), os.path.join(ref, 'core_original.xml'))
shutil.copy2(os.path.join(tdir, 'CIV4TechInfos.xml'), os.path.join(ref, 'core_patched.xml'))
shutil.copy2(os.path.join(W, 'out', 'Horizons_TX_CIV4TechInfos.xml'), os.path.join(ref, 'module_techs.xml'))
shutil.copy2(os.path.join(W, 'out', 'emit_summary.json'), os.path.join(ref, 'emit_summary.json'))
for f in ('TECH_PLAN_R7.tsv', 'CIVICS_PLAN_R7.tsv'):
    shutil.copy2(os.path.join(HZ, 'content', 'r7', f), os.path.join(ref, f))
for f in ('grid_after.tsv', 'changes_existing.tsv'):
    shutil.copy2(os.path.join(W, f), os.path.join(ref, f))
io.open(os.path.join(ref, 'README.txt'), 'w').write('self-test reference\nx\ny\nz\n')
techs = TO.techs_xml(os.path.join(ref, 'core_patched.xml')) + TO.techs_xml(os.path.join(ref, 'module_techs.xml'))
print('technologies in the two files: %d' % len(techs))


def write_dump(name, techs):
    d = os.path.join(TO.OUT, name)
    os.makedirs(d, exist_ok=True)
    lines = ['index\ttype\tnew\tdisabled\tera\tx\ty\tcost\tor\tand']
    for i, t in enumerate(techs):
        lines.append('%d\t%s\t%d\t%d\t%s\t%d\t%d\t%d\t%s\t%s' % (i, t['type'], int(t['type'].startswith('TECH_HZ_')), t['disable'], t['era'], t['x'], t['y'],
                                                                 t['cost'], ' '.join(t['or']), ' '.join(t['and'])))
    io.open(os.path.join(d, 'tech_dump.tsv'), 'w', newline='\n').write('\n'.join(lines) + '\n')
    return d


TO.REF = ref
print('--- 1. the weave output as the "engine": expect 0 differences')
d = write_dump('_selftest_t1', techs)
TO.N.update(ok=0, fail=0)
del TO.DETAIL[:]
TO.t1('_selftest_t1', False)
print('--- 2. three falsified technologies: expect the plan AND the installed-file comparison to fail with 3 differences')
import copy
bad = copy.deepcopy(techs)
by = dict((t['type'], t) for t in bad)
by['TECH_SAILING']['and'] = [x for x in by['TECH_SAILING']['and'] if not x.startswith('TECH_HZ_')]
by['TECH_HZ_SPINNING']['x'] += 1
by['TECH_MASONRY']['cost'] += 1
write_dump('_selftest_t1', bad)
TO.N.update(ok=0, fail=0)
del TO.DETAIL[:]
TO.t1('_selftest_t1', False)
print(io.open(os.path.join(d, 'offline_t1.txt')).read())
shutil.rmtree(d)
shutil.rmtree(scratch)
shutil.rmtree(ref)
