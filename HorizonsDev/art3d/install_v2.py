# -*- coding: utf-8 -*-
"""install_v2 - put the re-sculpted models (out_v2/<name>/) in the place of the older ones, everywhere at once.

    python install_v2.py status                     what is installed (v1 / v2 / mixed), what is ready in out_v2
    python install_v2.py install [name ...]         without names: everything in out_v2 that is not installed yet
    python install_v2.py revert  [name ...]         without names: everything back to the first version

A model lives in four places that must agree: the game (Assets/art/Terrain/Horizons/<name>/), HorizonsDev/final and
HorizonsDev/staging/<batch> (tools/integrate.py compares and rebuilds from them) and art3d/out (pack_models.py fills
staging from it). The folders of MANY hold several models (ground covers, swarm). The animals of round 8 (names hz_an_<key>) live in Assets/art/Units/Horizons/Animals/<key>/ and in
art3d/out/hz_r8_wa_<key>/ instead. The first install of a model keeps the older files of every place in art3d/v1_art/<name>/<place>/.
Every new file is verified (nifkit.verify, texkit.verify_dds) BEFORE anything is copied, because a broken .nif ends the
game without a message; copies go through a temporary name and are compared byte for byte afterwards.
Refuses while the game runs.
Improvements that are a picture of the whole tile (table content/r10/engine/gfx/ground_fields.tsv) have two more files, <name>_top.nif and
<name>_field.nif: the plot layout file of the game names them. They are made anew from <name>.nif here (fields.py), at install and at revert.
"""
import filecmp
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
MOD = os.path.dirname(DEV)
sys.path.insert(0, HERE)
REL = os.path.join('Assets', 'art', 'Terrain', 'Horizons')
ANIMALS = os.path.join('Assets', 'art', 'Units', 'Horizons', 'Animals')
NEW, OLD = os.path.join(HERE, 'out_v2'), os.path.join(HERE, 'v1_art')
STATE = os.path.join(OLD, 'installed.json')
EXT = ('.nif', '.dds')
MANY = ('hz_ft_mars', 'hz_ft_moon', 'hz_ft_venus', 'hz_sw')      # folders with several models: ground covers of the terraformed worlds, Dyson swarm


def running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'], capture_output=True, text=True, timeout=60).stdout
    return 'civ4beyondsword.exe' in out.lower()


def places(name):
    """[(place, folder)] - only folders that exist already: this tool replaces models, it never adds one."""
    if name.startswith('hz_an_'):                                                                                      # animals of round 8
        rel, out = os.path.join(ANIMALS, name[6:]), os.path.join(HERE, 'out', 'hz_r8_wa_' + name[6:])
    else:
        rel = os.path.join(REL, name)
        out = os.path.join(HERE, 'out', 'r12', name) if name.startswith(('hz_wm', 'hz_ft_')) else os.path.join(HERE, 'out', name)  # city wonders and ground covers of round 12
        if name == 'hz_sw':
            out = os.path.join(DEV, 'content', 'r16', 'look', 'models', 'out', name)
    c = [('live', os.path.join(MOD, rel)), ('final', os.path.join(DEV, 'final', rel)), ('out', out)]
    st = os.path.join(DEV, 'staging')
    c += [('staging_' + b, os.path.join(st, b, rel)) for b in sorted(os.listdir(st))]
    return [(p, d) for p, d in c if os.path.isdir(d)]


def files(d):
    return sorted(f for f in os.listdir(d) if f.lower().endswith(EXT)) if os.path.isdir(d) else []


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def put_state(s):
    os.makedirs(OLD, exist_ok=True)
    with open(STATE + '.tmp', 'w') as f:
        json.dump(s, f, indent=1, sort_keys=True)
    os.replace(STATE + '.tmp', STATE)


def same(a, b):
    return files(a) == files(b) and all(filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False) for f in files(a))


def put(src, dst, keep_extra):
    """dst gets exactly the model files of src (extra .nif / .dds go, unless keep_extra)."""
    for f in files(src):
        t = os.path.join(dst, f + '.tmp')
        shutil.copy2(os.path.join(src, f), t)
        os.replace(t, os.path.join(dst, f))
    if not keep_extra:
        for f in set(files(dst)) - set(files(src)):
            os.remove(os.path.join(dst, f))
    bad = [f for f in files(src) if not filecmp.cmp(os.path.join(src, f), os.path.join(dst, f), shallow=False)]
    if bad:
        raise SystemExit('COPY FAILED in %s: %s' % (dst, bad))


def mark(name, d, on):
    """The manifest of a re-skinned animal (out/hz_r8_wa_<key>) says whether the files are copies of the donor or a second version:
    the checks of tools/integrate.py (check_reskin of scenes/_r8_gfx_animals_common.py) go by it."""
    p = os.path.join(d, 'manifest.json')
    if not (name.startswith('hz_an_') and os.path.exists(p)):
        return
    man = json.load(open(p, encoding='utf-8'))
    man.pop('second', None)
    if on:
        scene = 'hz_an_talesof' if name.startswith('hz_an_talesof_') else name
        man['second'] = dict(scene='scenes_v2/%s.py' % scene, files=files(os.path.join(NEW, name)))
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(man, f, indent=1)
    os.replace(p + '.tmp', p)


def pieces(name, d):
    """the two pieces of a field improvement, made from the <name>.nif in folder d (the game draws these, see fields.py)"""
    import fields
    if name in fields.names():
        fields.make(d, name)


def check_new(name):
    import nifkit
    import texkit
    d = os.path.join(NEW, name)
    fs = files(d)
    if name.startswith('hz_an_'):                       # skinned models of the game: read again, textures compared with their masters
        import animal_v2
        if not any(f.endswith('.nif') for f in fs):
            raise AssertionError('no model in out_v2')
        return animal_v2.check(d)
    if name in MANY:                                    # every model that the game asks for must be there
        live = os.path.join(MOD, REL, name)
        lost = [f for f in files(live) if f.endswith('.nif') and f not in fs]
        if lost:
            raise AssertionError('models of the game are missing in out_v2: %s' % ', '.join(lost))
    elif name + '.nif' not in fs:
        raise AssertionError('no %s.nif in out_v2' % name)
    nif = [os.path.join(d, f) for f in fs if f.endswith('.nif')]
    if len(nif) > 40:                                   # hundreds of models (covers that carry roads): four at a time, each one is read by itself
        import multiprocessing
        with multiprocessing.Pool(4) as pool:
            seen = dict(zip(nif, pool.map(nifkit.verify, nif, chunksize=8)))
    else:
        seen = {p: nifkit.verify(p) for p in nif}
    tris, r = 0, None
    for f in fs:
        p = os.path.join(d, f)
        if f.endswith('.nif'):
            q = seen[p]
            r = q if f == name + '.nif' or name in MANY else r           # the whole model, not one of its pieces
            tris += q.get('tris') or 0
        else:
            texkit.verify_dds(p, min_rgb=26.0 if name.startswith('hz_impr') or name in MANY else 30.0)       # as in sculpt.save: painted ground has fine flowers
    return dict(r, tris=tris) if name in MANY else r


def install(names):
    st = state()
    if not names:
        names = [n for n in sorted(os.listdir(NEW)) if n.startswith('hz_') and files(os.path.join(NEW, n))]
        names = [n for n in names if not all(same(os.path.join(NEW, n), d) for p, d in places(n) if p != 'out')]
    todo = []
    for n in names:
        pl = places(n)
        if not any(p == 'live' for p, _ in pl):
            raise SystemExit('%s is not a model of the game (no live folder): nothing was changed' % n)
        try:
            pieces(n, os.path.join(NEW, n))
            r = check_new(n)
        except AssertionError as e:
            raise SystemExit('%s does not pass the check, nothing was changed: %s' % (n, e))
        todo.append((n, pl, r))
    if running():
        raise SystemExit('Civ4BeyondSword.exe is running: nothing was changed')
    for n, pl, r in todo:
        for p, d in pl:
            b = os.path.join(OLD, n, p)
            if not os.path.isdir(b):                    # first time: keep the older version of this place
                os.makedirs(b + '.tmp', exist_ok=True)
                for f in files(d):
                    shutil.copy2(os.path.join(d, f), os.path.join(b + '.tmp', f))
                if not same(d, b + '.tmp'):
                    raise SystemExit('BACKUP FAILED for %s' % d)
                os.rename(b + '.tmp', b)
        for p, d in pl:
            put(os.path.join(NEW, n), d, keep_extra=(p == 'out'))
            if p == 'out':
                mark(n, d, True)
        st[n] = dict(when=time.strftime('%Y-%m-%d %H:%M'), tris=r.get('tris'), places=[p for p, _ in pl])
        put_state(st)
        print('installed %-28s %s tris, %d places' % (n, r.get('tris'), len(pl)), flush=True)
    print('%d model(s) installed' % len(todo))


def carries_roads(name):
    """the installed art defines name models that the first version does not have (covers that carry roads, roads_install.py)"""
    import re
    x = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_KS_CIV4ArtDefines_Feature.xml')
    if name not in ('hz_ft_venus', 'hz_ft_mars', 'hz_ft_moon') or not os.path.isfile(x):
        return False
    with open(x, encoding='ascii') as f:
        want = set(re.findall(name + r'/([\w.]+\.nif)', f.read()))
    return bool(want - set(files(os.path.join(OLD, name, 'live'))))


def revert(names):
    if running():
        raise SystemExit('Civ4BeyondSword.exe is running: nothing was changed')
    st = state()
    for n in names or sorted(st):
        if carries_roads(n):
            print('NOT CHANGED: %s - its art defines need all its models; first: python roads_install.py back' % n)
            continue
        for p, d in places(n):
            b = os.path.join(OLD, n, p)
            if os.path.isdir(b):
                put(b, d, keep_extra=(p == 'out'))
                pieces(n, d)
                if p == 'out':
                    mark(n, d, False)
        st.pop(n, None)
        put_state(st)
        print('back to the first version: ' + n, flush=True)


def status():
    st = state()
    ready = [n for n in sorted(os.listdir(NEW)) if n.startswith('hz_') and files(os.path.join(NEW, n))] if os.path.isdir(NEW) else []
    for n in sorted(set(ready) | set(st)):
        q = {p: same(os.path.join(NEW, n), d) for p, d in places(n) if p != 'out'}
        w = 'v2' if q and all(q.values()) else ('v2 (older build)' if n in st and not any(q.values()) else ('MIXED ' + str(q) if any(q.values()) else 'v1'))
        print('%-28s %-18s %s' % (n, w, st.get(n, {}).get('when', '')))
    print('%d ready in out_v2, %d installed' % (len(ready), len(st)))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''
    if c == 'install':
        install(sys.argv[2:])
    elif c == 'revert':
        revert(sys.argv[2:])
    elif c == 'status':
        status()
    else:
        print(__doc__)
