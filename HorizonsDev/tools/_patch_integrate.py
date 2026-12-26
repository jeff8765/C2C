# one-off: extend integrate.py (scaling fix for both megastructures, map install, uninstall)
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, 'integrate.py')
shutil.copy2(os.path.join(HERE, 'integrate.py.bak1'), p)
t = open(p, encoding='utf-8').read()
a = t.index("def coordinator_fix(apply=False):")
b = t.index("if __name__ == '__main__':")
new_block = r'''SCALING_FIXES = [
    # (building, comment) - empire-wide megastructure counts that must not grow with world size
    ('BUILDING_DYSON_SWARM_COORDINATOR', 'horizons: five cylinders at every world size'),
    ('BUILDING_SOLAR_DYSON_SPHERE', 'horizons: three cylinders at every world size'),
]


def coordinator_fix(apply=False):
    """The megastructure ladder's empire-wide requirements must not scale with world size.

    The Dyson Swarm Coordinator asks for 5 McKendree Cylinders and the Solar Dyson Sphere for 3. Neither entry carries
    <bForceNoPrereqScaling>1</bForceNoPrereqScaling> (the Ascension Gate the Coordinator was modelled on does), so on larger
    maps the DLL silently asks for up to 13 and 7 cylinders - one developed deep-space city each.
    """
    path = os.path.join(ASSETS, 'Modules', 'Pepper2000', 'P2K_CIV4BuildingInfos.xml')
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    nl = '\r\n' if '\r\n' in text else '\n'
    new = text
    done = []
    for btype, comment in SCALING_FIXES:
        m = re.search(r'<Type>%s</Type>' % btype, new)
        assert m, btype + ' not found'
        end = new.index('</BuildingInfo>', m.end())
        entry = new[m.start():end]
        if 'bForceNoPrereqScaling' in entry:
            print('%s: already fixed' % btype)
            continue
        pm = re.search(r'([ \t]*)<PrereqAmountBuildings>', entry)
        assert pm, 'no PrereqAmountBuildings in ' + btype
        ins = '%s<bForceNoPrereqScaling>1</bForceNoPrereqScaling><!-- %s -->%s' % (pm.group(1), comment, nl)
        pos = m.start() + pm.start()
        before = new
        new = new[:pos] + ins + new[pos:]
        assert new.count('<bForceNoPrereqScaling>') == before.count('<bForceNoPrereqScaling>') + 1
        assert len(new) == len(before) + len(ins)
        done.append((btype, comment))
    if not done:
        return False
    if apply:
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        open(path, 'wb').write(new.encode('utf-8'))
        print('prerequisite scaling disabled for %s (backup %s)' % (', '.join(b for b, c in done), os.path.basename(path + BAK)))
    else:
        for btype, comment in done:
            i = new.index(comment)
            print(new[i - 300:i + 260])
            print('-' * 60)
    return True


MAP_SRC = os.path.join(S, 'final', 'PrivateMaps', 'C2C_Sol.py')
MAP_DST = os.path.join(MOD, 'PrivateMaps', 'C2C_Sol.py')


def map_status():
    if not os.path.exists(MAP_SRC):
        return 'none'
    if not os.path.exists(MAP_DST):
        return 'new'
    return 'same' if filecmp.cmp(MAP_SRC, MAP_DST, shallow=False) else 'CHANGE'


def install_map():
    st = map_status()
    if st == 'none':
        print('map script: nothing staged in final/PrivateMaps (left as it is)')
        return
    if st == 'same':
        print('map script: already installed')
        return
    if st == 'CHANGE' and not os.path.exists(MAP_DST + BAK):
        shutil.copy2(MAP_DST, MAP_DST + BAK)
    shutil.copy2(MAP_SRC, MAP_DST)
    print('map script: C2C_Sol.py installed (%s%s)' % (st, ', backup ' + os.path.basename(MAP_DST + BAK) if st == 'CHANGE' else ''))


def install():
    coordinator_fix(apply=True)
    pl = planned()
    for rel, src, dst, st in pl:
        if st == 'same':
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if st == 'CHANGE':
            bak = dst + BAK
            if not os.path.exists(bak):
                shutil.copy2(dst, bak)
        shutil.copy2(src, dst)
    print('installed %d files (%d replaced with backup)' % (sum(1 for p in pl if p[3] != 'same'), sum(1 for p in pl if p[3] == 'CHANGE')))
    mlf = os.path.join(ASSETS, 'Modules', 'MLF_CIV4ModularLoadingControls.xml')
    raw = open(mlf, 'rb').read()
    text = raw.decode('iso-8859-1')
    new, changed = mlf_text_with_module(text)
    if changed:
        if not os.path.exists(mlf + BAK):
            shutil.copy2(mlf, mlf + BAK)
        open(mlf, 'wb').write(new.encode('iso-8859-1'))
        print('MLF: Horizons module registered (backup %s)' % os.path.basename(mlf + BAK))
    else:
        print('MLF: already registered')
    install_map()


def uninstall():
    """Remove the Horizons pack again: restore every *.pre-horizons.bak, delete the module's own folders."""
    restored = 0
    for root in (ASSETS, os.path.join(MOD, 'PrivateMaps')):
        for base, dirs, files in os.walk(root):
            for f in files:
                if f.endswith(BAK):
                    bak = os.path.join(base, f)
                    orig = bak[:-len(BAK)]
                    shutil.copy2(bak, orig)
                    os.remove(bak)
                    restored += 1
                    print('  restored %s' % os.path.relpath(orig, MOD))
    removed = 0
    for d in (os.path.join(ASSETS, 'Modules', MODULE),
              os.path.join(ASSETS, 'XML', 'GameText', 'Modules', MODULE),
              os.path.join(ASSETS, 'art', 'Interface', 'Buttons', MODULE),
              os.path.join(ASSETS, 'art', 'Movies', MODULE),
              os.path.join(ASSETS, 'art', 'Event_Images', MODULE)):
        if os.path.isdir(d):
            shutil.rmtree(d)
            removed += 1
            print('  removed %s' % os.path.relpath(d, MOD))
    print('uninstall: %d files restored, %d folders removed (the HorizonsDev folder is left alone)' % (restored, removed))


'''
t = t[:a] + new_block + t[b:]
old = """    elif cmd == 'install':
        install()
"""
assert old in t
t = t.replace(old, old + """    elif cmd == 'uninstall':
        uninstall()
""")
old = """    python integrate.py install           copy final/Assets into the mod, register the module in the MLF (backups *.pre-horizons.bak)
"""
assert old in t
t = t.replace(old, """    python integrate.py install           copy final/Assets into the mod, register the module in the MLF, install the staged
                                          Sol map script (final/PrivateMaps), apply the megastructure scaling fix
                                          (backups *.pre-horizons.bak)
    python integrate.py uninstall         restore every *.pre-horizons.bak and delete the Horizons folders
""")
old = """    print('files: %d  %s' % (len(pl), cnt))
"""
assert old in t
t = t.replace(old, old + """    print('map script: %s' % map_status())
""")
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('patched')
