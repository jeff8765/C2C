# -*- coding: utf-8 -*-
"""Round 11 proofs (tools-B, 2026-11-28): a sandbox copy of the ROUND-10 game AS IT IS NOW, for integrate.py /
test_stage.py with round 11 (HZ_MOD_ROOT=<dir>).

    python tools/proofs_r11/sbx11.py make <dir>     copy (read-only for the game): tools/proofs_r7/sbx.py make (the pack's
                                                    folders, the mod's Python, the MLF, P2K, the Sol map, the core tech
                                                    folder, the fonts) + every core file round 10 changes and the DLL /
                                                    PDB (tools/proofs_r10/sbx10.EXTRA) + the core civic file and its
                                                    language-ladder backup + the engine record (backups/r10_engine.json
                                                    -> <dir>/backups_r10_engine.json) + the DLL variant in use in the
                                                    sandbox's variants home (<dir>/HorizonsDev/engine/dll/<variant>) +
                                                    the state archives r7 / r8 / r9 (backups/rN_state -> <dir>/backups_rN_state)
    python tools/proofs_r11/sbx11.py snap <dir> <out.json>     sha256 of every file below <dir> (sbx.py snap)
    python tools/proofs_r11/sbx11.py diff <a.json> <b.json>    added / removed / changed (sbx.py diff)
Unlike sbx10.py nothing is "repaired": the sandbox IS the game of today (round 10 + XB + XR + rebalances + the
language ladder of decision 1 + the governor), which is the state a round-11 install starts from.
"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
HZ = os.path.dirname(TOOLS)
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(TOOLS, 'proofs_r7'))
sys.path.insert(0, os.path.join(TOOLS, 'proofs_r10'))
sys.path.insert(0, TOOLS)
import sbx                  # noqa: E402
import sbx10                # noqa: E402
import strata_unit as SU    # noqa: E402

CIVICS = 'Assets/XML/Civilizations/CIV4CivicInfos.xml'


def copy_rel(dst, rel):
    n = 0
    src = os.path.join(MOD, *rel.split('/'))
    for q in (src, src + SU.BAK, src + '.pre-language-ladder.bak'):
        if os.path.isfile(q):
            d = os.path.join(dst, os.path.relpath(q, MOD))
            if not os.path.isfile(d):
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(q, d)
                n += 1
    return n


def make(dst):
    sbx.make(dst)
    n = sum(copy_rel(dst, rel) for rel in sbx10.EXTRA + [CIVICS])
    print('  + %d round-10 core / engine / civic files' % n)
    rec = os.path.join(HZ, 'backups', 'r10_engine.json')
    est = json.load(open(rec, encoding='utf-8'))
    shutil.copy2(rec, os.path.join(dst, 'backups_r10_engine.json'))
    v = est['dll']
    vh = os.path.join(dst, 'HorizonsDev', 'engine', 'dll', v)
    os.makedirs(vh, exist_ok=True)
    for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
        shutil.copy2(os.path.join(HZ, 'engine', 'dll', v, f), os.path.join(vh, f))
    print('  engine record (%s in use) and its variant %s in the sandbox\'s variants home' % (v, v))
    for r in ('r7_state', 'r8_state', 'r9_state'):
        s = os.path.join(HZ, 'backups', r)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(dst, 'backups_' + r))
            print('  backups/%s -> backups_%s' % (r, r))
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'make':
        sys.exit(make(a[1]))
    elif len(a) == 3 and a[0] == 'snap':
        s = sbx.snap(a[1])
        json.dump(s, open(a[2], 'w'))
        print('%d files' % len(s))
    elif len(a) == 3 and a[0] == 'diff':
        sys.exit(sbx.main(['diff', a[1], a[2]]) if hasattr(sbx, 'main') else os.system('"%s" "%s" diff "%s" "%s"' % (
            sys.executable, os.path.join(TOOLS, 'proofs_r7', 'sbx.py'), a[1], a[2])))
    else:
        raise SystemExit(__doc__)
