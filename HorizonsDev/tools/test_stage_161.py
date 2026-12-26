# -*- coding: utf-8 -*-
"""Test stage of patch 16.1 "Sun Room" for the bench (r16-census, Stage B 16.1, 2026-12-08; content/r16/grow/INSTALL_161.md).

    python -B tools/test_stage_161.py install     put the ASSEMBLED 16.1 files (final/) into the game: the 9 files it
                                                  replaces (originals kept first), the 4 it adds, the init.xml fence
    python -B tools/test_stage_161.py status      what the stage holds
    python -B tools/test_stage_161.py remove      take out exactly what install put in, verified byte for byte

The engine is NOT part of the stage: the bench switches it by hand AFTER install and BEFORE remove
(`python engine/dllswap.py use rebuilt19b` ... `use rebuilt18`); both commands here refuse while a grow engine
(rebuilt19*) is in use, because it + the define converts an old save at its next load (the engine is the last step in,
the first out). remove gives back every file's bytes AND time stamp (init.xml included; Stage B 16.1b, decision 36.7).
Refused unless: the game is closed; no other test stage (tools/test_stage_manifest.json) and no 16.1 install is in
place; the whole round 16 is installed; final/ carries SL and SM. The manifest (tools/test_stage_161.json; a sandbox:
<HZ_MOD_ROOT>/test_stage_161.json) is written BEFORE the first file changes, so remove also cleans up after a killed
install. integrate.py install refuses while it exists.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hz_p161 as P  # noqa: E402

MOD_LIVE = os.path.dirname(S)
MOD = os.environ.get('HZ_MOD_ROOT') or MOD_LIVE
FINAL_ROOT = os.environ.get('HZ_FINAL_ROOT') or os.path.join(S, 'final')
MANIFEST = os.path.join(MOD, 'test_stage_161.json') if os.environ.get('HZ_MOD_ROOT') else os.path.join(HERE, 'test_stage_161.json')
KEEP = MANIFEST[:-5] + '.files'
SL_PATCH = os.path.join(HERE, 'apply_core_patch_sl.py')
TMP = '.hz-tmp'


def sha1(p):
    return P.sha1(p)


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'], capture_output=True,
                             text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def refuse_running(what):
    r = game_running()
    if r is not False:
        raise SystemExit('%s REFUSED: %s. Nothing was changed.' % (what, 'Civ4BeyondSword.exe is running' if r else
                                                                   'cannot tell whether the game is running'))


def dll_in_use():
    import strata_unit as SU
    return SU.dll_in_use(MOD)


def engine_guard(what):
    cur, h = dll_in_use()
    if cur.startswith(P.GROW_PREFIX):
        raise SystemExit('%s REFUSED: the DLL in use is %s - put %s back first (python engine/dllswap.py use %s): a grow '
                         'engine with the define converts an old save at its next load. Nothing was changed.'
                         % (what, cur, P.ENGINE_BEFORE, P.ENGINE_BEFORE))


def final_src(rel):
    return os.path.join(FINAL_ROOT, *rel.split('/'))


def save(m):
    with open(MANIFEST + TMP, 'w', encoding='utf-8') as f:
        json.dump(m, f, indent=1, sort_keys=True)
    os.replace(MANIFEST + TMP, MANIFEST)


def run_sl(mode):
    r = subprocess.run([sys.executable, '-B', SL_PATCH, mode, '--root', MOD, '--payload',
                        os.path.join(FINAL_ROOT, 'patches', 'SL')], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def install():
    refuse_running('install')
    if os.path.exists(MANIFEST):
        raise SystemExit('install REFUSED: a 16.1 test stage is in place (%s) - remove it first. Nothing was changed.' % MANIFEST)
    other = os.path.join(MOD, 'test_stage_manifest.json') if os.environ.get('HZ_MOD_ROOT') else os.path.join(HERE, 'test_stage_manifest.json')
    if os.path.exists(other):
        raise SystemExit('install REFUSED: another test stage is in place (%s). Nothing was changed.' % other)
    sys.argv = [sys.argv[0]]
    import integrate as I
    here = I.installed_batches()
    if [b for b in P.CODES if b in here] or P.state(MOD):
        raise SystemExit('install REFUSED: 16.1 is installed (or its kept files are recorded) - a test stage goes onto the '
                         'round-16 game without 16.1. Nothing was changed.')
    lack = [b for b in I.R16_UNIT if b not in here]
    if lack:
        raise SystemExit('install REFUSED: round 16 is not installed whole (missing %s). Nothing was changed.' % ' '.join(lack))
    lackf = [b for b in P.CODES if not I.in_final(b)]
    if lackf:
        raise SystemExit('install REFUSED: final/ does not carry %s - assemble first. Nothing was changed.' % ' '.join(lackf))
    engine_guard('install')
    miss = [r for r in P.REPLACES + P.ADDS if not os.path.isfile(final_src(r))]
    if miss:
        raise SystemExit('install REFUSED: final/ lacks %s. Nothing was changed.' % ', '.join(miss))
    there = [r for r in P.ADDS if os.path.exists(os.path.join(MOD, *r.split('/')))]
    if there:
        raise SystemExit('install REFUSED: %s exist in the game already. Nothing was changed.' % ', '.join(there))
    rc, out = run_sl('check')
    if rc != 0:
        raise SystemExit('install REFUSED: apply_core_patch_sl.py check exit %d:\n%s\nNothing was changed.' % (rc, out))
    # 16.1b (decision 36.7): init.xml's time stamp comes back with its bytes; so does the DLL's after the bench's
    # dllswap round trip (hz_p161.TOUCHED)
    m = {'v': 2, 'files': {}, 'added': list(P.ADDS), 'fence': False, 'done': False,
         'stamps': P.stamp_record(MOD, P.STAMPED), 'touched': P.stamp_record(MOD, P.TOUCHED)}
    for rel in P.REPLACES:
        live = os.path.join(MOD, *rel.split('/'))
        dst = os.path.join(KEEP, *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(live, dst)
        if sha1(dst) != sha1(live):
            shutil.rmtree(KEEP, ignore_errors=True)
            raise SystemExit('install STOPPED: the copy of %s is not byte-identical. Nothing was changed.' % rel)
        m['files'][rel] = {'before': sha1(live), 'staged': sha1(final_src(rel))}
    save(m)                                     # before the first change
    for rel in P.REPLACES + P.ADDS:
        live = os.path.join(MOD, *rel.split('/'))
        os.makedirs(os.path.dirname(live), exist_ok=True)
        shutil.copy2(final_src(rel), live + TMP)
        os.replace(live + TMP, live)
    rc, out = run_sl('apply')
    print(out)
    if rc != 0:
        raise SystemExit('install: the init.xml fence FAILED (exit %d) - run "test_stage_161.py remove"' % rc)
    m['fence'] = True
    m['done'] = True
    save(m)
    bad = [r for r in P.REPLACES + P.ADDS if sha1(os.path.join(MOD, *r.split('/'))) != sha1(final_src(r))]
    print('16.1 test stage: %d files replaced (originals kept in %s), %d added, the horizons-sunroom fence applied; %s'
          % (len(P.REPLACES), KEEP, len(P.ADDS), 'every file = final/' if not bad else 'DIFFERS: ' + ', '.join(bad)))
    print('NEXT (bench): python engine/dllswap.py use %s  ...  python engine/dllswap.py use %s  BEFORE "remove"'
          % (P.ENGINE, P.ENGINE_BEFORE))
    return 1 if bad else 0


def remove():
    refuse_running('remove')
    if not os.path.exists(MANIFEST):
        print('no 16.1 test stage in place')
        return 0
    engine_guard('remove')
    with open(MANIFEST, encoding='utf-8') as f:
        m = json.load(f)
    rc, out = run_sl('revert')
    print(out)
    bad = []
    if rc != 0:
        bad.append('the init.xml fence revert exit %d' % rc)
    for rel in m.get('added', []):
        live = os.path.join(MOD, *rel.split('/'))
        for q in (live, live + 'c', live + 'o') if live.endswith('.py') else (live,):
            if os.path.isfile(q):
                os.remove(q)
    for rel, v in sorted(m.get('files', {}).items()):
        kept = os.path.join(KEEP, *rel.split('/'))
        live = os.path.join(MOD, *rel.split('/'))
        if sha1(kept) != v['before']:
            bad.append('the kept copy of %s is missing or damaged' % rel)
            continue
        if sha1(live) != v['before']:
            shutil.copy2(kept, live + TMP)
            os.replace(live + TMP, live)
        else:
            shutil.copystat(kept, live)
        for q in (live + 'c', live + 'o') if live.endswith('.py') else ():
            if os.path.isfile(q):
                os.remove(q)
        if sha1(live) != v['before']:
            bad.append('%s is not as before the stage' % rel)
        elif int(os.path.getmtime(live)) != int(os.path.getmtime(kept)):
            bad.append('%s has its bytes back but not its time stamp' % rel)
    for rel, s in sorted(m.get('stamps', {}).items()):
        live = os.path.join(MOD, *rel.split('/'))
        if sha1(live) != s['sha1']:
            bad.append('%s is not byte-identical to before the stage' % rel)
            continue
        os.utime(live, ns=(s['atime_ns'], s['mtime_ns']))
        print('%s: byte-identical to before the stage, time stamp put back' % rel)
    for line in P.touched_back(MOD, m.get('touched', {}), 'test stage'):
        print(line)
    if bad:
        for b in bad:
            print('!!! ' + b)
        print('the manifest %s and the kept files are LEFT for a second try' % MANIFEST)
        return 1
    shutil.rmtree(KEEP, ignore_errors=True)
    os.remove(MANIFEST)
    print('16.1 test stage removed: %d files back (each verified byte for byte), %d added files deleted, the fence out'
          % (len(m.get('files', {})), len(m.get('added', []))))
    return 0


def status():
    if not os.path.exists(MANIFEST):
        print('no 16.1 test stage in place')
        return 0
    with open(MANIFEST, encoding='utf-8') as f:
        m = json.load(f)
    staged = sum(1 for rel, v in m['files'].items() if sha1(os.path.join(MOD, *rel.split('/'))) == v['staged'])
    print('16.1 test stage IN PLACE (%s): %s; %d of %d replaced files hold the staged bytes; %d added; fence %s; DLL in use %s'
          % (MANIFEST, 'complete' if m.get('done') else 'INCOMPLETE (run remove)', staged, len(m['files']),
             sum(1 for r in m['added'] if os.path.isfile(os.path.join(MOD, *r.split('/')))), 'applied' if m.get('fence') else 'no',
             dll_in_use()[0]))
    return 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    sys.exit({'install': install, 'remove': remove, 'status': status}.get(cmd, lambda: print(__doc__) or 2)())
