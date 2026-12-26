# -*- coding: utf-8 -*-
"""Assemble and install the Horizons module.

    python integrate.py gather            staging/<batch>/... -> final/Assets/...   (module xml + text only)
    python integrate.py retrofit          write final copies of the FutureBuildings files with MovieDefineTag lines added
    python integrate.py check             list what would be installed and any conflict with existing mod files
    python integrate.py install           copy final/Assets into the mod, register the module in the MLF, install the staged
                                          Sol map script (final/PrivateMaps), apply the megastructure scaling fix
                                          (backups *.pre-horizons.bak)
    python integrate.py uninstall         restore every *.pre-horizons.bak and delete the Horizons folders

Nothing outside the scratch folder is touched by gather / retrofit / check.
"""
import os, re, shutil, sys, csv, filecmp

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, 'Assets')
FINAL = os.path.join(S, 'final', 'Assets')
BATCHES = ['HP', 'HA', 'HC', 'HR', 'HI', 'HT', 'HN', 'HL', 'IG', 'RS', 'EV', 'PD', 'UN', 'XX']
MODULE = 'Horizons'
BAK = '.pre-horizons.bak'


def gather():
    mdir = os.path.join(FINAL, 'Modules', MODULE)
    tdir = os.path.join(FINAL, 'XML', 'GameText', 'Modules', MODULE)
    os.makedirs(mdir, exist_ok=True)
    os.makedirs(tdir, exist_ok=True)
    n = 0
    for b in BATCHES:
        for sub, dst in ((os.path.join('Modules', MODULE), mdir), (os.path.join('XML', 'GameText', 'Modules', MODULE), tdir)):
            src = os.path.join(S, 'staging', b, sub)
            if not os.path.isdir(src):
                continue
            for f in sorted(os.listdir(src)):
                if f.lower().endswith('.xml'):
                    shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
                    n += 1
                    print('  %s/%s' % (b, f))
    print('gathered %d files into %s' % (n, FINAL))


def retrofit():
    """Add <MovieDefineTag> to the FutureBuildings wonders that have no splash (edited copies go to final/)."""
    rows = list(csv.DictReader(open(os.path.join(S, 'content', 'fb_wonders_no_splash.tsv'), encoding='utf-8'), delimiter='\t'))
    by_file = {}
    skipped = []
    for r in rows:
        sid = r['type'].lower().replace('building_', '', 1)
        if not os.path.exists(os.path.join(S, 'art', 'prod', 'splash', sid + '.png')):
            skipped.append(r['type'])      # no painted splash yet: leave that wonder untouched
            continue
        by_file.setdefault(r['source_file'], []).append(r['type'])
    if skipped:
        print('  no splash rendered for %d wonders (left without a movie tag): %s' % (len(skipped), ', '.join(skipped)))
    # start from a clean slate so files without any retrofit are not left over from an earlier run
    od = os.path.join(FINAL, 'Modules', 'FutureBuildings')
    if os.path.isdir(od):
        shutil.rmtree(od)
    out_dir = os.path.join(FINAL, 'Modules', 'FutureBuildings')
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for fn, types in sorted(by_file.items()):
        path = os.path.join(ASSETS, 'Modules', 'FutureBuildings', fn)
        if os.path.exists(path + BAK):
            path = path + BAK      # the pack is already installed: start again from the pristine copy
        raw = open(path, 'rb').read()
        nl = b'\r\n' if b'\r\n' in raw else b'\n'
        text = raw.decode('utf-8')
        for t in types:
            # locate this building's entry (outside comments: these files have none inside entries)
            m = re.search(r'<Type>%s</Type>' % re.escape(t), text)
            assert m, (fn, t)
            end = text.index('</BuildingInfo>', m.end())
            entry = text[m.start():end]
            assert '<MovieDefineTag>' not in entry, (fn, t, 'already has a movie tag')
            am = re.search(r'([ \t]*)<ArtDefineTag>[^<]*</ArtDefineTag>', entry)
            assert am, (fn, t, 'no ArtDefineTag')
            suffix = t[len('BUILDING_'):]
            ins = '%s%s<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>' % (nl.decode(), am.group(1), suffix)
            pos = m.start() + am.end()
            text = text[:pos] + ins + text[pos:]
            total += 1
        open(os.path.join(out_dir, fn), 'wb').write(text.encode('utf-8'))
        print('  %s: %d movie tags added' % (fn, len(types)))
    print('retrofit: %d tags in %d files' % (total, len(by_file)))


def planned():
    """(relative path, source, destination, status) for every file under final/Assets."""
    out = []
    for base, dirs, files in os.walk(FINAL):
        for f in files:
            src = os.path.join(base, f)
            rel = os.path.relpath(src, FINAL)
            dst = os.path.join(ASSETS, rel)
            if not os.path.exists(dst):
                st = 'new'
            elif filecmp.cmp(src, dst, shallow=False):
                st = 'same'
            else:
                st = 'CHANGE'
            out.append((rel, src, dst, st))
    return sorted(out)


def check():
    pl = planned()
    cnt = {}
    for rel, src, dst, st in pl:
        cnt[st] = cnt.get(st, 0) + 1
        if st == 'CHANGE':
            print('  will replace (backup first): %s' % rel)
    top = {}
    for rel, src, dst, st in pl:
        key = os.sep.join(rel.split(os.sep)[:3])
        top[key] = top.get(key, 0) + 1
    for k in sorted(top):
        print('  %5d  %s' % (top[k], k))
    print('files: %d  %s' % (len(pl), cnt))
    print('map script: %s' % map_status())


def artcheck():
    """After build_art.py pack: every art define referenced exists, and every generated art path has its file."""
    from lxml import etree
    problems = 0
    defs, refs_needed, paths = set(), [], []
    roots = [os.path.join(FINAL, 'Modules', MODULE), os.path.join(FINAL, 'Modules', 'FutureBuildings')]
    for root in roots:
        if not os.path.isdir(root):
            continue
        for f in sorted(os.listdir(root)):
            if not f.lower().endswith('.xml'):
                continue
            doc = etree.parse(os.path.join(root, f), etree.XMLParser(remove_comments=True)).getroot()
            for el in doc.iter():
                if not isinstance(el.tag, str):
                    continue
                tag = el.tag.rsplit('}', 1)[-1]
                v = (el.text or '').strip()
                if not v or len(el):
                    continue
                if tag == 'Type' and v.startswith('ART_DEF_'):
                    defs.add(v)
                elif tag in ('ArtDefineTag', 'MovieDefineTag', 'EarlyArtDefineTag', 'LateArtDefineTag', 'MiddleArtDefineTag') and '_HZ_' in v:
                    refs_needed.append((f, v))
                if tag in ('Button', 'Path', 'EventArt') and '/horizons/' in v.lower().replace('\\', '/'):
                    paths.append((f, v))
    for f, v in refs_needed:
        if v not in defs:
            problems += 1
            print('  MISSING art define %s (referenced in %s)' % (v, f))
    have = set()
    for base, dirs, files in os.walk(os.path.join(FINAL, 'art')):
        for fn in files:
            have.add(os.path.relpath(os.path.join(base, fn), FINAL).replace(os.sep, '/').lower())
    for f, v in paths:
        if v.replace('\\', '/').lower() not in have:
            problems += 1
            print('  MISSING art file %s (referenced in %s)' % (v, f))
    used = set(v.replace('\\', '/').lower() for f, v in paths)
    extra = sorted(h for h in have if h not in used)
    print('art defines %d, references %d, art paths %d, files %d, unreferenced files %d, problems %d'
          % (len(defs), len(refs_needed), len(paths), len(have), len(extra), problems))
    if extra[:10]:
        print('  unreferenced (first 10): ' + ', '.join(extra[:10]))
    return problems


def mlf_text_with_module(text):
    if '<Directory>%s</Directory>' % MODULE in text:
        return text, False
    anchor = re.search(r'([ \t]*)<Module>[^\n]*\n[ \t]*<Directory>FutureBuildings</Directory>\s*<bLoad>1</bLoad>\s*</Module>', text)
    assert anchor, 'FutureBuildings entry not found in MLF'
    ind = anchor.group(1)
    nl = '\r\n' if '\r\n' in text else '\n'
    block = (nl + ind + '<Module> <!-- Horizons: wonders of the ages, ice giants, Sol trade goods, events, units, guide -->' + nl +
             ind + '\t<Directory>%s</Directory>' % MODULE + nl + ind + '\t<bLoad>1</bLoad>' + nl + ind + '</Module>')
    return text[:anchor.end()] + block + text[anchor.end():], True


SCALING_FIXES = [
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


def owned(rel):
    """True for paths inside the folders that belong to the pack alone."""
    parts = rel.replace(os.sep, '/').lower().split('/')
    return MODULE.lower() in parts[:-1]


def install():
    coordinator_fix(apply=True)
    pl = planned()
    for rel, src, dst, st in pl:
        if st == 'same':
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if st == 'CHANGE' and not owned(rel):
            # a file of the mod itself is being replaced: keep the original (files in the pack's own folders need no backup)
            bak = dst + BAK
            if not os.path.exists(bak):
                shutil.copy2(dst, bak)
        shutil.copy2(src, dst)
    print('installed %d files (%d mod files replaced with backup, %d pack files refreshed)' % (
        sum(1 for p in pl if p[3] != 'same'),
        sum(1 for p in pl if p[3] == 'CHANGE' and not owned(p[0])),
        sum(1 for p in pl if p[3] == 'CHANGE' and owned(p[0]))))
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


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'gather':
        gather()
    elif cmd == 'retrofit':
        retrofit()
    elif cmd == 'check':
        check()
    elif cmd == 'install':
        install()
    elif cmd == 'uninstall':
        uninstall()
    elif cmd == 'artcheck':
        sys.exit(1 if artcheck() else 0)
    elif cmd == 'coordtest':
        coordinator_fix(apply=False)
    elif cmd == 'mlftest':
        t = open(os.path.join(ASSETS, 'Modules', 'MLF_CIV4ModularLoadingControls.xml'), 'rb').read().decode('iso-8859-1')
        new, ch = mlf_text_with_module(t)
        print(ch)
        i = new.index('Horizons')
        print(new[i - 400:i + 200])
    else:
        print(__doc__)
