# -*- coding: utf-8 -*-
"""Runs every offline test of batch AY and writes py_check/test_output_ay.txt.   python run_tests_ay.py [--no24]

 A. apply_core_patch_ay.py on COPIES of the two live mod files (scratch folder): apply, apply again (idempotent),
    revert (byte-identical, backup and HzAtlas.py removed), a CRLF copy, a pre-existing backup, a hand-edited block
 B. stub_test_ay.py under Python 3 and inside the game's python24.dll (32-bit PowerShell host through QP's
    run_py24.ps1; the game is not started) with HzAtlas.py, the patched files and the originals; results compared
Nothing under Assets is written: the live files are only read.
"""
import io, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
AY = os.path.dirname(WORK)
HZ = os.path.dirname(os.path.dirname(AY))
MOD = os.path.dirname(HZ)
SCRATCH = os.environ.get('AY_SCRATCH', r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d'
                                       r'\cf6f62c0-b554-4fa7-a2ec-3cef63cd7a64\scratchpad\AY')
PATCH = os.path.join(WORK, 'apply_core_patch_ay.py')
ATLAS = os.path.join(AY, 'Python', 'Contrib', 'HzAtlas.py')
NW = 'Assets/Python/Platyping/NaturalWonders.py'
REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'
DST_ATLAS = 'Assets/Python/Contrib/HzAtlas.py'
BAK = '.pre-horizons.bak'
OUT = os.path.join(HERE, 'test_output_ay.txt')
LOG = []
BAD = []


def say(s=''):
    LOG.append(s)
    print(s)


def check(cond, what):
    say(('  ok    ' if cond else '  FAIL  ') + what)
    if not cond:
        BAD.append(what)


def p(root, rel):
    return os.path.join(root, rel.replace('/', os.sep))


def rb(path):
    return open(path, 'rb').read()


def run_patch(mode, root):
    r = subprocess.run([sys.executable, PATCH, mode, '--root', root], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def original(rel):
    """The mod's own, unpatched file: the live backup once AY (or another Horizons patch) is installed, else the live
    file. section_a checks that the live file minus every AY block is exactly this."""
    live = p(MOD, rel)
    if os.path.exists(live + BAK):
        return rb(live + BAK)
    return rb(live)


def fresh_root(name, crlf=False):
    root = os.path.join(SCRATCH, name)
    if os.path.isdir(root):
        shutil.rmtree(root)
    for rel in (NW, REI):
        os.makedirs(os.path.dirname(p(root, rel)), exist_ok=True)
        data = original(rel)
        if crlf:
            data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        open(p(root, rel), 'wb').write(data)
    return root


def section_a():
    say('== A. apply_core_patch_ay.py on copies of the live files (%s)' % SCRATCH)
    import importlib.util
    spec = importlib.util.spec_from_file_location('acp', PATCH)
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    check(P.is_live(MOD) and P.is_live(os.path.join(MOD, 'Assets')) and not P.is_live(SCRATCH),
          'the running-game refusal covers the mod folder and nothing outside it (copies here: game state %s)'
          % {True: 'RUNNING', False: 'not running', None: 'unknown'}[P.game_running()])
    root = fresh_root('copy_lf')
    orig = dict((rel, rb(p(root, rel))) for rel in (NW, REI))
    rc, out = run_patch('apply', root)
    check(rc == 0, 'apply: exit 0')
    for line in out.strip().split('\n'):
        say('        | ' + line)
    for rel in (NW, REI):
        new = rb(p(root, rel))
        check(rb(p(root, rel) + BAK) == orig[rel], '%s: backup is the original, byte for byte' % rel)
        check(b'\r' not in new and new.count(b'# horizons-atlas begin') == new.count(b'# horizons-atlas end') > 0,
              '%s: LF kept, fences balanced (%d blocks)' % (rel, new.count(b'# horizons-atlas begin')))
        added = [l for l in new.split(b'\n') if l not in orig[rel].split(b'\n')]
        check(all(l == l.lstrip(b' ') for l in added), '%s: no added line is indented with spaces (%d lines added)'
              % (rel, len(added)))
        # the original text must survive as a subsequence of lines, untouched
        ol, nl, j = orig[rel].split(b'\n'), new.split(b'\n'), 0
        for l in nl:
            if j < len(ol) and l == ol[j]:
                j += 1
        check(j == len(ol), '%s: every original line still there, in order (pure insertion)' % rel)
    check(rb(p(root, DST_ATLAS)) == rb(ATLAS), 'HzAtlas.py installed into Assets/Python/Contrib')
    patched = dict((rel, rb(p(root, rel))) for rel in (NW, REI))
    rc, out = run_patch('apply', root)
    check(rc == 0 and 'already applied' in out and all(rb(p(root, rel)) == patched[rel] for rel in (NW, REI)),
          'apply a second time: "already applied", nothing changed')
    rc, out = run_patch('check', root)
    check(rc == 0 and 'pending' not in out and out.count('applied') >= 4, 'check on the patched copy: every block "applied"')
    rc, out = run_patch('revert', root)
    for line in out.strip().split('\n'):
        say('        | ' + line)
    check(rc == 0 and all(rb(p(root, rel)) == orig[rel] for rel in (NW, REI)), 'revert: both files byte-identical to the originals')
    check(not os.path.exists(p(root, NW) + BAK) and not os.path.exists(p(root, REI) + BAK), 'revert: backups removed (identical)')
    check(not os.path.exists(p(root, DST_ATLAS)), 'revert: HzAtlas.py removed')
    rc, out = run_patch('revert', root)
    check(rc == 0 and out.count('nothing to revert') == 2, 'revert a second time: nothing to revert')

    # the live mod: what is installed there now, and the upgrade from version 1 (installed 2026-11-13 morning)
    v1 = {}
    for rel in (NW, REI):
        t = orig[rel].decode('latin-1')
        for prel, label, anchor, where, text in P.OLD_PATCHES:
            if prel == rel:
                t, st = P.insert_one(t, anchor, where, text)
        v1[rel] = t.encode('latin-1')
        live = rb(p(MOD, rel))
        state = {True: 'version 1', False: None}[live == v1[rel]] or \
            {True: 'current version', False: None}[live == patched[rel]] or \
            {True: 'unpatched', False: 'SOMETHING ELSE'}[live == orig[rel]]
        stripped, old = P.strip_ours(live.decode('latin-1'), rel)
        check(state != 'SOMETHING ELSE' and stripped.encode('latin-1') == orig[rel],
              'live %s: %s; minus every AY block it is exactly its backup (the original)' % (os.path.basename(rel), state))
    root = fresh_root('copy_v1')
    for rel in (NW, REI):
        open(p(root, rel), 'wb').write(v1[rel])
        open(p(root, rel) + BAK, 'wb').write(orig[rel])
    rc, out = run_patch('check', root)
    check(rc == 0 and out.count('upgrade (') == 2, 'version 1 installed: check reports the upgrade for both files')
    rc, out = run_patch('apply', root)
    check(rc == 0 and all(rb(p(root, rel)) == patched[rel] for rel in (NW, REI)) and 'older version replaced' in out,
          'apply over version 1: byte-identical to applying on the original')
    check(all(rb(p(root, rel) + BAK) == orig[rel] for rel in (NW, REI)), 'the version-1 backups (originals) are kept')
    for rel in (NW, REI):
        open(p(root, rel), 'wb').write(v1[rel])
    rc, out = run_patch('revert', root)
    check(rc == 0 and all(rb(p(root, rel)) == orig[rel] for rel in (NW, REI)) and
          not os.path.exists(p(root, NW) + BAK), 'revert of version 1: byte-identical originals, backups removed')

    root = fresh_root('copy_crlf', crlf=True)
    orig = dict((rel, rb(p(root, rel))) for rel in (NW, REI))
    rc, out = run_patch('apply', root)
    ok = rc == 0
    for rel in (NW, REI):
        new = rb(p(root, rel))
        ok = ok and new.count(b'\n') == new.count(b'\r\n') and new != orig[rel]
    check(ok, 'CRLF copies: patched with CRLF throughout')
    run_patch('revert', root)
    check(all(rb(p(root, rel)) == orig[rel] for rel in (NW, REI)), 'CRLF copies: revert byte-identical')

    root = fresh_root('copy_bak')
    for rel in (NW, REI):
        open(p(root, rel) + BAK, 'wb').write(b'an older backup\n')
    run_patch('apply', root)
    check(all(rb(p(root, rel) + BAK) == b'an older backup\n' for rel in (NW, REI)), 'an existing backup is never overwritten')
    rc, out = run_patch('revert', root)
    check(all(os.path.exists(p(root, rel) + BAK) for rel in (NW, REI)) and 'backup kept' in out,
          'revert keeps a backup that differs from the reverted file')

    root = fresh_root('copy_edit')
    run_patch('apply', root)
    t = rb(p(root, REI)).replace(b'\t\t\treturn False\n\treturn HzAtlas.canDoSurvey', b'\t\treturn 0\n\treturn HzAtlas.canDoSurvey')
    t = rb(p(root, REI)).replace(b'return HzAtlas.canDoSurvey(argsList)', b'return HzAtlas.canDoSurvey(argsList) # edited')
    open(p(root, REI), 'wb').write(t)
    rc, out = run_patch('check', root)
    check(rc == 1 and 'MARKERS PRESENT' in out, 'a hand-edited block: check reports it (exit 1)')
    rc, out = run_patch('apply', root)
    check(rc == 1 and rb(p(root, REI)) == t, 'a hand-edited block: apply refuses and changes nothing')
    rc, out = run_patch('revert', root)
    check(rc == 1 and 'NOT REVERTED' in out, 'a hand-edited block: revert refuses that file')

    # the files for the interpreter tests
    root = fresh_root('copy_for_py')
    run_patch('apply', root)
    d = os.path.join(SCRATCH, 'py')
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    shutil.copy2(ATLAS, os.path.join(d, 'HzAtlas.py'))
    shutil.copy2(p(root, NW), os.path.join(d, 'NaturalWonders.py'))
    shutil.copy2(p(root, REI), os.path.join(d, 'CvRandomEventInterface.py'))
    open(os.path.join(d, 'NaturalWonders.orig.py'), 'wb').write(original(NW))
    open(os.path.join(d, 'CvRandomEventInterface.orig.py'), 'wb').write(original(REI))
    open(os.path.join(d, 'NaturalWonders.v1.py'), 'wb').write(v1[NW])      # the first version, for comparison
    # HzAtlas as it was before choice 3 (2026-11-13, version 3): choice 1 must place exactly the same
    shutil.copy2(os.path.join(HERE, 'HzAtlas_v3_ref.py'), os.path.join(d, 'HzAtlas_v3_ref.py'))
    # the real terrain lists and flatland flags of the wonders, where batches AN / AS are staged
    rows = []
    for b in ('AN', 'AS'):
        f = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4FeatureInfos.xml' % b)
        if not os.path.exists(f):
            continue
        from lxml import etree
        for fi in etree.parse(f).getroot().iter('{*}FeatureInfo'):
            t = fi.find('{*}Type').text
            ts = [e.text[len('TERRAIN_'):] for e in fi.iter('{*}TerrainType')]

            def flag(tag):
                e = fi.find('{*}' + tag)
                return e is not None and e.text == '1' and '1' or '0'
            # flatlands, then the flags the stub's canHaveFeature models (the DLL reads them; Python cannot)
            rows.append('\t'.join([t[len('FEATURE_PLATY_HZ_NW_'):], ' '.join(ts), flag('bRequiresFlatlands'),
                                   flag('bNoCoast'), flag('bCoastalOnly'), flag('bNoRiver'), flag('bRequiresRiver')]))
    open(os.path.join(d, 'hz_terrains.txt'), 'w', newline='\n').write('\n'.join(rows) + '\n')
    say('  (stub test uses the staged terrain lists of %d wonders)' % len(rows))
    return d


def section_b(d):
    say('')
    say('== B. stub_test_ay.py')
    stub = os.path.join(HERE, 'stub_test_ay.py')
    out3 = os.path.join(SCRATCH, 'stub_out_py3.txt')
    out24 = os.path.join(SCRATCH, 'stub_out_py24.txt')
    for f in (out3, out24):
        if os.path.exists(f):
            os.remove(f)
    r = subprocess.run([sys.executable, stub, d, out3], capture_output=True, text=True)
    t3 = io.open(out3, encoding='ascii').read() if os.path.exists(out3) else ''
    check(r.returncode == 0 and 'RESULT: all' in t3,
          'Python 3 run: ' + (t3.strip().split('\n')[-1] if t3 else 'no output ' + r.stderr[-1500:]))
    t24 = ''
    if '--no24' not in sys.argv:
        ps32 = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'SysWOW64', 'WindowsPowerShell', 'v1.0', 'powershell.exe')
        r = subprocess.run([ps32, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(HZ, 'staging', 'QP', 'py_check', 'run_py24.ps1'),
                            '-Script', stub, '-Dir', d, '-Out', out24], capture_output=True, text=True)
        for line in (r.stdout or '').strip().split('\n'):
            say('  host: ' + line.strip())
        if r.stderr.strip():
            say('  host stderr: ' + r.stderr.strip()[-3000:])
        t24 = io.open(out24, encoding='ascii').read() if os.path.exists(out24) else ''
        check('RESULT: all' in t24, 'python24.dll run: ' + (t24.strip().split('\n')[-1] if t24 else 'no output'))
    say('')
    say('---- python24 result ----' if t24 else '---- Python 3 result ----')
    for line in (t24 or t3).rstrip().split('\n'):
        say(line)
    if t24 and t3:
        lines24 = set(t24.split('\n'))
        a = [l for l in t3.split('\n')[1:] if 'use Python 2 syntax' not in l and '[time]' not in l]
        missing = [l for l in a if l not in lines24]
        say('')
        check(not missing, 'every result line of the Python 3 run (%d) is identical in the python24 run' % len(a))
        for l in missing:
            say('        differs: ' + l)


def main():
    os.makedirs(SCRATCH, exist_ok=True)
    d = section_a()
    section_b(d)
    say('')
    say('RUN RESULT: %s' % ('all passed' if not BAD else '%d FAILED: %s' % (len(BAD), BAD)))
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(LOG) + '\n')
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
