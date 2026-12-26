# -*- coding: utf-8 -*-
"""Round 10 proofs (r10-tools): a sandbox copy of the ROUND-9 game for integrate.py / test_stage.py with round 10.

    python tools/proofs_r10/sbx10.py make <dir>      copy the live files (tools/proofs_r7/sbx.py make) + every core file
                                                     round 10 changes (strata_unit.CORE_FILES), the DLL, its symbols and
                                                     dllswap's backups; then bring <dir> to the round-9 state of
                                                     tools/fingerprint_after_install_r9.json (see below) and give it
                                                     <dir>/HorizonsDev/engine/dll/rebuilt7g (the variants home of a
                                                     sandbox, tools/strata_unit.variants_home)
    python tools/proofs_r10/sbx10.py snap <dir> <out.json>       sha256 of every file (tools/proofs_r7/sbx.py snap)
    python tools/proofs_r10/sbx10.py check <dir>     every file of <dir> against the round-9 fingerprint

Read-only for the game. Why the round-9 state has to be MADE: while round 10 is being tested the live game can carry a
bench test (another DLL, core1's option entry, a test text file); the sandbox must be the round-9 game as installed
(2026-11-16 15:01). Each file is compared with its sha256 in the round-9 fingerprint (size for the DLL / .pdb, which
the fingerprint does not hash); a file that differs is repaired by the known undo of the known test changes only:
  * CIV4GameOptionInfos.xml: core1's test entry (content/r10/engine/core1/make_core1_xml.py) taken out;
  * the Python files of strata_py_patch.py: its marked lines put back;
  * the DLL / .pdb: engine/dll/rebuilt7g's (the round-9 game's DLL, 10,326,016 bytes);
  * a file the round-9 game did not have (e.g. a test text file): deleted.
Anything else that differs stops the maker (exit 1) - a sandbox that is not the round-9 state proves nothing.
"""
import hashlib, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
HZ = os.path.dirname(TOOLS)
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(TOOLS, 'proofs_r7'))
sys.path.insert(0, TOOLS)
import sbx                  # noqa: E402
import strata_unit as SU    # noqa: E402

FP = os.path.join(TOOLS, 'fingerprint_after_install_r9.json')
R7G = os.path.join(HZ, 'engine', 'dll', 'rebuilt7g')
EXTRA = [rel for rel, why in SU.CORE_FILES] + list(SU.ENGINE_FILES) + \
    [r + '.pre-horizons-perf.bak' for r in SU.ENGINE_FILES]
CORE1_COMMENT = '\t\t<!-- Horizons round 10 "Strata" (DLL rebuilt8): must stay the LAST GameOptionInfo (enum order, CvEnums.h) -->\n'
CORE1_ENTRY = ('\t\t<GameOptionInfo>\n\t\t\t<Type>GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Type>\n'
               '\t\t\t<Description>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Description>\n'
               '\t\t\t<Help>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS_HELP</Help>\n'
               '\t\t\t<bDefault>1</bDefault>\n\t\t\t<bVisible>1</bVisible>\n\t\t</GameOptionInfo>\n')
# the folders sbx.py copies whole (a file of the round-9 game in them that the sandbox lacks is a problem)
SCOPE = tuple('/'.join(p) + '/' for p in sbx.DIRS)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def fp():
    with open(FP, encoding='utf-8') as f:
        return json.load(f)


def repair(root, rel, want):
    """Bring one file to the round-9 bytes by the known undo of a known test change. -> how, or None."""
    p = os.path.join(root, *rel.split('/'))
    if rel == SU.OPTION_REL:
        raw = open(p, 'rb').read().decode('utf-8')
        nl = '\r\n' if '\r\n' in raw else '\n'
        t = raw.replace('\r\n', '\n').replace(CORE1_COMMENT + CORE1_ENTRY, '', 1)
        data = t.replace('\n', nl).encode('utf-8')
        if hashlib.sha256(data).hexdigest() == want:
            open(p, 'wb').write(data)
            return "core1's test entry taken out"
        return None
    if rel in [e[0] for e in SU.py_patch_module().EDITS]:
        r = subprocess.run([sys.executable, SU.PY_PATCH, 'revert', '--root', root], capture_output=True, text=True)
        if r.returncode == 0 and sha(p) == want:
            return "strata_py_patch.py's lines put back"
        return None
    return None


def make(dst):
    sbx.make(dst)
    n = 0
    for rel in EXTRA:
        src = os.path.join(MOD, *rel.split('/'))
        for q in (src, src + SU.BAK):
            if os.path.isfile(q):
                d = os.path.join(dst, os.path.relpath(q, MOD))
                if os.path.isfile(d):
                    continue
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(q, d)
                n += 1
    print('  + %d round-10 core / engine files' % n)
    # the variants home of a sandbox: rebuilt7g only (the round-10 variant is copied in by the tools themselves)
    vh = os.path.join(dst, 'HorizonsDev', 'engine', 'dll', 'rebuilt7g')
    os.makedirs(vh, exist_ok=True)
    for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
        shutil.copy2(os.path.join(R7G, f), os.path.join(vh, f))
    # the round-9 game's DLL and symbols
    for f in ('CvGameCoreDLL.dll', 'CvGameCoreDLL.pdb'):
        d = os.path.join(dst, 'Assets', f)
        if not os.path.isfile(d) or sha(d) != sha(os.path.join(R7G, f)):
            shutil.copy2(os.path.join(R7G, f), d)
            print('  Assets/%s = engine/dll/rebuilt7g\'s (the round-9 game\'s engine)' % f)
    return to_r9(dst)


def to_r9(root, fix=True):
    F = dict((k.lower(), v) for k, v in fp().items())     # the game's folder names differ in case (Art / art)
    snap = sbx.snap(root)
    have = set(k.lower() for k in snap)
    bad = []
    for rel, h in sorted(snap.items()):
        if rel.startswith('HorizonsDev/'):
            continue
        rec = F.get(rel.lower())
        if rec is None:
            if rel.lower().startswith('assets/') and not fix:
                bad.append('%s: the round-9 game did not have it' % rel)
            elif rel.lower().startswith('assets/'):
                os.remove(os.path.join(root, *rel.split('/')))
                print('  deleted %s (the round-9 game did not have it)' % rel)
            continue
        if len(rec) > 2:
            if rec[2] == h:
                continue
            how = repair(root, rel, rec[2]) if fix else None
            if how:
                print('  %s: %s - now the round-9 bytes' % (rel, how))
            else:
                bad.append('%s differs from the round-9 fingerprint' % rel)
        elif os.path.getsize(os.path.join(root, *rel.split('/'))) != rec[0]:
            bad.append('%s: %d bytes, the round-9 game had %d' % (rel, os.path.getsize(os.path.join(root, *rel.split('/'))), rec[0]))
    for rel in F:
        if rel.startswith(tuple(x.lower() for x in SCOPE)) and rel not in have and not rel.endswith('test_stage_manifest.json'):
            bad.append('%s is missing (the round-9 game had it)' % rel)
    for b in bad:
        print('  !!! ' + b)
    print('sandbox %s: %s' % (root, 'the round-9 state (every file checked against %s)' % os.path.basename(FP) if not bad
                              else '%d files NOT as in the round-9 game' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'make':
        sys.exit(make(a[1]))
    elif len(a) == 2 and a[0] == 'check':
        sys.exit(to_r9(a[1], fix=False))
    elif len(a) == 3 and a[0] == 'snap':
        s = sbx.snap(a[1])
        json.dump(s, open(a[2], 'w'))
        print('%d files' % len(s))
    else:
        raise SystemExit(__doc__)
