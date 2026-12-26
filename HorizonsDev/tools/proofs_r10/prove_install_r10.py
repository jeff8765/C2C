# -*- coding: utf-8 -*-
"""Round 10 proofs (r10-tools) of integrate.py and test_stage.py on a sandbox copy of the ROUND-9 game
(tools/proofs_r10/sbx10.py make). Nothing of the game is written: every tool call carries HZ_MOD_ROOT=<sandbox>, the
tools are run from a clone of HorizonsDev (tools/proofs_r7/devclone.py) whose final/ was assembled WITH round 10.

    python tools/proofs_r10/prove_install_r10.py <clone>\\HorizonsDev <work folder> [A D B U T G] --sandbox DIR
            --pristine DIR --dll <variant>

<work folder>  logs (step_NNN_*.log) and RESULTS.md
--sandbox      the sandbox the groups A D B U G run on (reset from --pristine between groups when needed)
--pristine     an untouched copy of a sandbox made by sbx10.py (copied for T and for resets)
--dll          the round-10 DLL variant (e.g. rebuilt8-rc1: content/r10/engine/dll/<name>)

Every "= round-9 state" is a sha256 comparison of every file of the sandbox (except HorizonsDev/, the variants home of a
sandbox - the tool side, as HZ\\engine\\dll is for the game) with the snapshot of the pristine sandbox.

  A  install round 10 -> check --deep -> the core files -> install again (0 files, core files unchanged) -> what changed
     against round 9 -> remove round 10 = the round-9 state (archive back, DLL back, record gone)
  D  installed: remove BR (round 9) refused; remove GL alone refused; engine use rebuilt7g refused; state unchanged;
     remove GK alone (only GK goes); the rest = round-9 state
  B  install killed right after the DLL switch -> check -> remove <round 10> = round-9 state; install killed after 10
     files -> install again completes; removal killed after 3 files -> remove again = round-9 state; removal killed
     just before the DLL goes back -> remove again = round-9 state
  U  install -> uninstall: every original back, no pack file / backup / archive / record left, DLL = rebuilt7g
  G  refusals: install --dll rebuilt7g; gather without GW (in the clone's staging, put back after)
  T  test stage on a fresh sandbox: install GX GW GS GL GO GE GU GK --dll <v> -> status -> remove = round-9 state, with
     the fingerprint proof (fingerprint.py take --art before / after, diff); and a stage killed after 10 files -> remove
     = round-9 state
"""
import hashlib, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'proofs_r7'))
import sbx     # noqa: E402

RESULTS = []
CORE = ('Assets/XML/Schema/C2C_CIV4TerrainSchema.xml', 'Assets/XML/GameInfo/CIV4GameOptionInfos.xml',
        'Assets/XML/Buildings/CIV4PlotLSystem.xml', 'Assets/XML/GameText/Global_CIV4GameText.xml',
        'Assets/XML/GameText/Improvements_CIV4GameText.xml', 'Assets/XML/GameText/Build_CIV4GameText.xml',
        'Assets/Python/CvGameUtils.py', 'Assets/Python/EntryPoints/CvRandomEventInterface.py',
        'Assets/Python/Contrib/HzAtlas.py', 'Assets/CvGameCoreDLL.dll', 'Assets/CvGameCoreDLL.pdb')


def log(msg):
    print('[%s] %s' % (time.strftime('%H:%M:%S'), msg))
    sys.stdout.flush()


def result(name, ok, detail):
    RESULTS.append((name, bool(ok), detail))
    log('%s  %s - %s' % ('PASS' if ok else 'FAIL', name, detail))


def game_view(s):
    return dict((k, v) for k, v in s.items() if not k.startswith('HorizonsDev/'))


def diff(a, b):
    a, b = game_view(a), game_view(b)
    add = sorted(set(b) - set(a))
    rem = sorted(set(a) - set(b))
    ch = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    return add, rem, ch


def same(a, b):
    add, rem, ch = diff(a, b)
    ok = not (add or rem or ch)
    d = '%d of %d files identical' % (len(set(game_view(a)) & set(game_view(b))) - len(ch), len(game_view(a)))
    if not ok:
        d += '; added %d %s, removed %d %s, changed %d %s' % (len(add), add[:4], len(rem), rem[:4], len(ch), ch[:6])
    return ok, d


class Run(object):
    def __init__(self, clone, work, sandbox, pristine, dll):
        self.clone, self.work, self.s, self.pristine, self.dll = clone, work, sandbox, pristine, dll
        os.makedirs(work, exist_ok=True)
        self.s0 = sbx.snap(pristine)
        self.n = 0
        self.r10 = ['GX', 'GW', 'GS', 'GL', 'GO', 'GE', 'GU', 'GK']
        fin = os.path.join(clone, 'final', 'Assets')
        self.r10 = [b for b in self.r10 if any(re.match(r'(zDepend_)?Horizons_%s_' % b, f) for d in
                                               (os.path.join(fin, 'Modules', 'Horizons'), os.path.join(fin, 'XML', 'GameText', 'Modules', 'Horizons'))
                                               if os.path.isdir(d) for f in os.listdir(d))]
        log('sandbox %s, pristine %s (%d files); final/ carries round 10: %s; DLL %s' % (
            sandbox, pristine, len(self.s0), ' '.join(self.r10), dll))

    def reset(self, why):
        if os.path.isdir(self.s):
            shutil.rmtree(self.s)
        shutil.copytree(self.pristine, self.s)
        ok, d = self.at_r9()
        log('    sandbox reset from the pristine copy (%s): %s' % (why, d))
        return ok

    def tool(self, args, env=None, name='integrate.py', root=None):
        e = dict(os.environ)
        e['HZ_MOD_ROOT'] = root or self.s
        e['HZ_DLLSWAP'] = os.environ['HZ_DLLSWAP']
        e.pop('HZ_TEST_KILL_AT', None)
        e.pop('HZ_STRATA_DIR', None)
        e.update(env or {})
        t = time.time()
        r = subprocess.run([sys.executable, os.path.join(self.clone, 'tools', name)] + list(args), cwd=self.clone,
                           env=e, capture_output=True, text=True, encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
        self.n += 1
        with open(os.path.join(self.work, 'step_%03d_%s_%s.log' % (self.n, name.split('.')[0], '_'.join(
                a.replace('=', '-') for a in args[:2] if len(a) < 20))), 'w', encoding='utf-8') as f:
            f.write('> %s %s   (HZ_MOD_ROOT=%s%s)\n%s\n[exit %d, %.0f s]\n' % (name, ' '.join(args), root or self.s,
                    (' ' + repr(env)) if env else '', out, r.returncode, time.time() - t))
        log('    step %d: %s %s%s -> exit %d (%.0f s)' % (self.n, name, ' '.join(args)[:70],
                                                       (' ' + repr(env)) if env else '', r.returncode, time.time() - t))
        return r.returncode, out

    def snap(self, root=None):
        return sbx.snap(root or self.s)

    def at_r9(self, root=None):
        return same(self.s0, self.snap(root))

    def install(self, env=None):
        return self.tool(['install', '--dll', self.dll], env)

    def remove_r10(self, env=None, which=None):
        return self.tool(['remove'] + (which or self.r10), env)

    def dll_now(self, root=None):
        rc, out = self.tool(['engine', 'status'], root=root)
        m = re.search(r'in use (\S+)', out)
        return m.group(1) if m else '?'


def core_state(R, root=None):
    """What round 10 left in the core files: counts of its blocks / lines."""
    root = root or R.s

    def rd(rel):
        p = os.path.join(root, *rel.split('/'))
        return open(p, 'rb').read().decode('latin-1') if os.path.isfile(p) else ''
    opt = rd(CORE[1])
    entries = re.findall(r'<Type>(GAMEOPTION_[A-Z0-9_]+)</Type>', re.sub(r'<!--.*?-->', '', opt, flags=re.S))
    st = {
        'schema_blocks': rd(CORE[0]).count('horizons-strata begin'),
        'option_count': opt.count('GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Type>'),
        'option_last': bool(entries) and entries[-1] == 'GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS',
        'option_index': entries.index('GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS') if 'GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS' in entries else None,
        'lsystem_generated': 'Horizons round 10 "Strata"' in rd(CORE[2]),
        'gu_blocks': sum(rd(c).count('horizons-strata begin') for c in CORE[3:6]),
        'py_lines': sum(rd(c).count('# Horizons r10 Strata (was: ') for c in CORE[6:9]),
    }
    # decision 40: the art-define override file (module, batch GX's name): entries, and how many carry a KFM
    ov = rd('Assets/Modules/Horizons/Horizons_GX_ArtOverrides_CIV4ArtDefines_Improvement.xml')
    st['overrides'] = ov.count('<ImprovementArtInfo>')
    st['override_kfm'] = len(re.findall(r'<KFM>[^<]+</KFM>', ov))
    st['sig'] = tuple(hashlib.sha256(rd(c).encode('latin-1')).hexdigest()[:12] for c in CORE[:9])
    return st


PS32 = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'


def py24(R):
    """The installed Python files compiled by the game's own python24.dll (staging/QP/py_check/run_py24.ps1)."""
    hz = os.path.dirname(os.path.dirname(HERE))
    ps1 = os.path.join(hz, 'staging', 'QP', 'py_check', 'run_py24.ps1')
    out = os.path.join(R.work, 'py24_installed.txt')
    if os.path.isfile(out):
        os.remove(out)
    r = subprocess.run([PS32, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1, '-Script',
                        os.path.join(HERE, 'py24_installed.py'), '-Dir', R.s, '-Out', out],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    lines = open(out).read().splitlines() if os.path.isfile(out) else []
    ok = r.returncode == 0 and lines and all(l.startswith('OK') for l in lines)
    return {'ok': ok, 'detail': '; '.join(l.split('/')[-1] for l in lines) or ('no result (exit %d): %s' % (
        r.returncode, ((r.stdout or '') + (r.stderr or '')).strip()[-200:]))}


def group_a(R):
    log('== A: install round 10 on the round-9 state, check, install again, remove = round-9 state')
    rc, out = R.install()
    m = re.search(r'installed (\d+) files', out)
    arc = re.search(r'round-9 state: (\d+) files', out)
    result('A1 install round 10', rc == 0 and 'verified: all' in out,
           'exit %d; %s; round-9 files archived first: %s; DLL now %s' % (rc, m.group(0) if m else 'no count',
                                                                       arc.group(1) if arc else 0, R.dll_now()))
    rc, out = R.tool(['check', '--deep'])
    m = re.search(r'files: (\d+)\s+(\{[^}]*\})', out)
    r10 = re.search(r'round 10: final/ carries[^\n]*', out)
    eng = re.search(r'engine unit: in use[^\n]*', out)
    result('A2 check --deep', rc == 0 and '!!!' not in out and r10 is not None,
           'exit %d; %s; %s; %s' % (rc, m.group(0) if m else '?', r10.group(0)[:150] if r10 else '?', eng.group(0)[:150] if eng else '?'))
    c1 = core_state(R)
    ok = (c1['schema_blocks'] == 2 and c1['option_count'] == 1 and c1['option_last'] and c1['option_index'] == 95 and
          c1['lsystem_generated'] and c1['gu_blocks'] == 3 and c1['py_lines'] == 11 and c1['overrides'] == 5 and
          c1['override_kfm'] == 0)
    result('A2b the core files, each change once', ok,
           'schema blocks %(schema_blocks)d; option x%(option_count)d, last %(option_last)s, index %(option_index)s; '
           'plot-art file generated %(lsystem_generated)s; GU text blocks %(gu_blocks)d; Python lines %(py_lines)d; '
           'art-define overrides %(overrides)d (with a KFM: %(override_kfm)d)' % c1)
    py = py24(R)
    result('A2c Python 2.4.1 (the game\'s python24.dll) compiles the installed Python files', py['ok'], py['detail'])
    rc, out = R.install()
    m = re.search(r'installed (\d+) files', out)
    c2 = core_state(R)
    result('A3 install again', rc == 0 and m and m.group(1) == '0' and c2['sig'] == c1['sig'],
           'exit %d; %s; core files after the second install %s' % (rc, m.group(0) if m else 'no count',
                                                                   'byte-identical to the first' if c2['sig'] == c1['sig'] else 'DIFFER'))
    s1 = R.snap()
    add, rem, ch = diff(R.s0, s1)
    with open(os.path.join(R.work, 'A4_changed_against_r9.txt'), 'w', encoding='utf-8') as f:
        f.write('added %d\n' % len(add) + ''.join('+ %s\n' % k for k in add) + 'removed %d\n' % len(rem) +
                ''.join('- %s\n' % k for k in rem) + 'changed %d\n' % len(ch) + ''.join('~ %s\n' % k for k in ch))
    result('A4 what changed against round 9', not rem, 'added %d, removed %d, changed %d: %s' % (
        len(add), len(rem), len(ch), ', '.join(k.split('/')[-1] for k in ch)))
    rc, out = R.remove_r10()
    ok, d = R.at_r9()
    back = len(re.findall(r'back as round 9 had it|already as round 9 had it', out))
    result('A5 remove round 10 = round-9 state', rc == 0 and ok and 'round-10' in out,
           'exit %d; %s; %d archived round-9 files put back; DLL now %s; save note %s' % (
               rc, d, back, R.dll_now(), 'printed' if 'round-10' in out else 'MISSING'))


def group_d(R):
    log('== D: refusals and partial removals on the installed round-10 state')
    rc, out = R.install()
    if rc != 0:
        result('D0 install', False, 'exit %d' % rc)
        return
    before = R.snap()
    for name, args in (('D1 remove round-9 batch BR while round 10 is installed', ['remove', 'BR']),
                       ('D1b remove GL alone (round 10 content goes as a whole)', ['remove', 'GL']),
                       ('D1c engine use rebuilt7g while round 10 is installed', ['engine', 'use', 'rebuilt7g'])):
        rc, out = R.tool(args)
        result(name, rc != 0 and 'REFUSED' in out, 'exit %d; %s' % (
            rc, next((l.strip() for l in out.splitlines() if 'REFUSED' in l), 'no REFUSED line')[:160]))
    ok, d = same(before, R.snap())
    result('D2 state unchanged after the refusals', ok, d)
    rc, out = R.tool(['remove', 'GK'])
    s2 = R.snap()
    add, rem, ch = diff(before, s2)
    gk_only = all('_GK_' in k for k in rem) and not ch and not add
    result('D3 remove GK alone: only GK\'s files go', rc == 0 and gk_only and rem,
           'exit %d; removed %d (%s), changed %d, added %d' % (rc, len(rem), ', '.join(k.split('/')[-1] for k in rem), len(ch), len(add)))
    rc, out = R.remove_r10(which=[b for b in R.r10 if b != 'GK'])
    ok, d = R.at_r9()
    result('D4 then the rest of round 10 = round-9 state', rc == 0 and ok, 'exit %d; %s; DLL now %s' % (rc, d, R.dll_now()))
    if not ok:
        R.reset('after D')


def group_b(R):
    log('== B: interruptions')
    rc, out = R.install({'HZ_TEST_KILL_AT': 'engine'})
    dll = R.dll_now()
    rc2, out2 = R.tool(['check'])
    rc3, out3 = R.remove_r10()
    ok, d = R.at_r9()
    result('B1 install killed right after the DLL switch; remove round 10 = round-9 state', rc == 9 and rc3 == 0 and ok,
           'kill exit %d (DLL then %s); check exit %d; remove exit %d; %s; DLL now %s' % (rc, dll, rc2, rc3, d, R.dll_now()))
    if not ok:
        R.reset('after B1')
    rc, out = R.install({'HZ_TEST_KILL_AT': 'copy'})
    rc2, out2 = R.tool(['check'])
    rc3, out3 = R.install()
    result('B2 install killed after 10 files; install again completes', rc == 9 and rc3 == 0 and 'verified: all' in out3,
           'kill exit %d; check exit %d; install again exit %d' % (rc, rc2, rc3))
    rc, out = R.remove_r10({'HZ_TEST_KILL_AT': 'removing'})
    rc2, out2 = R.tool(['check'])
    rc3, out3 = R.remove_r10()
    ok, d = R.at_r9()
    result('B3 removal killed after 3 files; remove again = round-9 state', rc == 9 and rc3 == 0 and ok,
           'kill exit %d; check exit %d; remove again exit %d; %s' % (rc, rc2, rc3, d))
    if not ok:
        R.reset('after B3')
    rc, out = R.install()
    rc, out = R.remove_r10({'HZ_TEST_KILL_AT': 'engine_off'})
    dll = R.dll_now()
    rc3, out3 = R.remove_r10()
    ok, d = R.at_r9()
    result('B4 removal killed just before the DLL goes back; remove again = round-9 state', rc == 9 and rc3 == 0 and ok,
           'kill exit %d (DLL then %s); remove again exit %d; %s; DLL now %s' % (rc, dll, rc3, d, R.dll_now()))
    if not ok:
        R.reset('after B4')


def group_u(R):
    log('== U: install, uninstall')
    rc, out = R.install()
    rc, out = R.tool(['uninstall'])
    s = R.snap()
    pristine = dict((k, v) for k, v in R.s0.items() if k.endswith('.pre-horizons.bak'))
    bad = [k[:-len('.pre-horizons.bak')] for k, v in pristine.items() if s.get(k[:-len('.pre-horizons.bak')]) != v]
    left = [k for k in s if not k.startswith('HorizonsDev/') and (k.endswith('.pre-horizons.bak') or '/Horizons/' in k or
            k.startswith('backups_r') or k.endswith(('HzCrescendo.py', 'HzCrescendoData.py', 'HzTapestry.py', 'HzFirmament.py', 'HzAtlas.py')))]
    dll_ok = s.get('Assets/CvGameCoreDLL.dll') == R.s0.get('Assets/CvGameCoreDLL.dll')
    result('U1 uninstall from round 10', rc == 0 and not bad and not left and dll_ok and 'round-10' in out,
           'exit %d; %d originals restored differently %s; %d pack files / backups / archives left %s; DLL %s; save note %s'
           % (rc, len(bad), bad[:3], len(left), left[:3], '= rebuilt7g (the round-9 DLL)' if dll_ok else 'NOT the round-9 DLL',
              'printed' if 'round-10' in out else 'MISSING'))
    R.reset('after U')


def group_g(R):
    log('== G: refusals before anything changes')
    before = R.snap()
    rc, out = R.tool(['install', '--dll', 'rebuilt7g'])
    ok, d = same(before, R.snap())
    result('G1 install --dll rebuilt7g', rc != 0 and 'REFUSED' in out and ok, 'exit %d; %s; %s' % (
        rc, next((l.strip() for l in out.splitlines() if 'REFUSED' in l), 'no REFUSED line')[:140], d))
    gw = os.path.join(R.clone, 'staging', 'GW')
    hid = gw + '.hidden_for_G2'
    os.rename(gw, hid)
    try:
        fin = os.path.join(R.clone, 'final')
        keep = fin + '.kept_for_G2'
        shutil.copytree(fin, keep)
        rc, out = R.tool(['gather'])
    finally:
        os.rename(hid, gw)
        shutil.rmtree(fin, ignore_errors=True)
        os.rename(keep, fin)
    result('G2 gather with GX but without GW', rc != 0 and 'ship' in out and 'GW' in out,
           'exit %d; %s' % (rc, next((l.strip() for l in out.splitlines() if 'gather: round 10' in l), out.strip()[-160:])[:200]))


def group_t(R):
    log('== T: the test stage for the bench, on a fresh sandbox')
    t = R.s + '_T'
    if os.path.isdir(t):
        shutil.rmtree(t)
    shutil.copytree(R.pristine, t)
    stage = ['install'] + R.r10 + ['--dll', R.dll]
    rc, out = R.tool(['take', os.path.join(R.work, 'fp_before_T.json'), '--art'], name='fingerprint.py', root=t)
    rc, out = R.tool(stage, name='test_stage.py', root=t)
    m = re.search(r'test install: (\d+) files', out)
    result('T1 test_stage install round 10 --dll %s' % R.dll, rc == 0 and m is not None,
           'exit %d; %s; DLL now %s; %s' % (rc, m.group(0) if m else 'no count', R.dll_now(t),
                                          next((l.strip() for l in out.splitlines() if 'plot-art file generated' in l), '')[:120]))
    c = core_state(R, t)
    result('T1b the core files during the stage', c['schema_blocks'] == 2 and c['option_last'] and c['lsystem_generated'] and
           c['gu_blocks'] == 3 and c['py_lines'] == 11 and c['overrides'] == 5 and c['override_kfm'] == 0,
           'schema %(schema_blocks)d, option last %(option_last)s, plot-art generated %(lsystem_generated)s, GU %(gu_blocks)d, '
           'Python lines %(py_lines)d, art-define overrides %(overrides)d (with a KFM: %(override_kfm)d)' % c)
    rc, out = R.tool(['status'], name='test_stage.py', root=t)
    rc2, out2 = R.tool(['install', '--dll', R.dll], root=t)
    result('T2 status; integrate.py install refused while a stage is in place', rc == 0 and rc2 != 0 and 'test stage' in out2,
           'status exit %d (%s); install exit %d' % (rc, next((l for l in out.splitlines() if l.startswith('engine unit')), '')[:100], rc2))
    rc, out = R.tool(['remove'], name='test_stage.py', root=t)
    ok, d = R.at_r9(t)
    rcf, outf = R.tool(['take', os.path.join(R.work, 'fp_after_T.json'), '--art'], name='fingerprint.py', root=t)
    rcd, outd = R.tool(['diff', os.path.join(R.work, 'fp_before_T.json'), os.path.join(R.work, 'fp_after_T.json')],
                       name='fingerprint.py', root=t)
    last = outd.strip().splitlines()[-1] if outd.strip() else '?'
    result('T3 test_stage remove = round-9 state; fingerprint diff', rc == 0 and ok and last.startswith('added 0, removed 0, changed 0'),
           'exit %d; %s; fingerprint: %s; DLL now %s' % (rc, d, last, R.dll_now(t)))
    rc, out = R.tool(stage, env={'HZ_TEST_KILL_AT': 'copy'}, name='test_stage.py', root=t)
    rc2, out2 = R.tool(['remove'], name='test_stage.py', root=t)
    ok, d = R.at_r9(t)
    result('T4 stage killed after 10 files; remove = round-9 state', rc == 9 and rc2 == 0 and ok,
           'kill exit %d; remove exit %d; %s' % (rc, rc2, d))
    rc, out = R.tool(stage, env={'HZ_TEST_KILL_AT': 'engine'}, name='test_stage.py', root=t)
    rc2, out2 = R.tool(['remove'], name='test_stage.py', root=t)
    ok, d = R.at_r9(t)
    result('T5 stage killed right after the DLL switch; remove = round-9 state', rc == 9 and rc2 == 0 and ok,
           'kill exit %d; remove exit %d; %s; DLL now %s' % (rc, rc2, d, R.dll_now(t)))
    shutil.rmtree(t, ignore_errors=True)


def main(argv):
    def opt(k):
        return argv[argv.index(k) + 1]
    sandbox, pristine, dll = opt('--sandbox'), opt('--pristine'), opt('--dll')
    vals = set([sandbox, pristine, dll])
    args = [a for a in argv if not a.startswith('--') and a not in vals]
    clone, work = args[0], args[1]
    groups = args[2:] or ['A', 'D', 'B', 'U', 'G', 'T']
    if not os.environ.get('HZ_DLLSWAP'):
        raise SystemExit('set HZ_DLLSWAP to the real engine/dllswap.py (imported only; a clone has no engine folder)')
    R = Run(clone, work, sandbox, pristine, dll)
    if not os.path.isdir(sandbox):
        R.reset('start')
    ok, d = R.at_r9()
    result('S0 the sandbox is the round-9 state', ok, d)
    if not ok:
        return 1
    for g in groups:
        {'A': group_a, 'D': group_d, 'B': group_b, 'U': group_u, 'G': group_g, 'T': group_t}[g](R)
    lines = ['| proof | result | detail |', '|---|---|---|']
    lines += ['| %s | %s | %s |' % (n, 'PASS' if ok else 'FAIL', d.replace('|', '/')) for n, ok, d in RESULTS]
    with open(os.path.join(work, 'RESULTS.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    nf = sum(1 for r in RESULTS if not r[1])
    log('%d proofs, %d failed, %d tool runs' % (len(RESULTS), nf, R.n))
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
