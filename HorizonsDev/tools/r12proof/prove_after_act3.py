# -*- coding: ascii -*-
"""Round 12 proof on a sandbox that mirrors the REAL game with Act III INSTALLED (r12-tools, 2026-12-02).

    python prove_after_act3.py <work dir> [--rc rebuilt15-rc2] [--from <step>]

  sbx/            tools/proofs_r12/sbx12.py make (the game as it is: rounds 1-11 + JK installed; backups_r11_state)
  final_23/       HZ_MOD_ROOT=sbx HZ_FINAL_ROOT=final_23 assemble.py --no-pack-models --dll rebuilt14 --r12-acts=II,III
  final_all/      ... --dll <rc> --r12-acts=I,II,III
Steps: 1. assemble II,III (the round-7 re-home step must pass with HzHistoryData.py installed); its file list against
the round-11 final = 5 History files + 17 models (34 files, Lalibela held) + the building art define + QG; its check
against the sandbox: new 34, CHANGE 1 (the art define). 2. install Act II from final_23 on the sandbox, check --deep,
second install 0 files, JK's files and blocks untouched; remove VK VL -> fingerprint 0 / 0 / 0, JK still installed.
3. assemble I,II,III with <rc>. 4. the bench's Stage D test stage on the sandbox: KA KB KT KS KE KP KX VK VL --dll <rc>
(JK installed, NOT staged): KP's blocks beside JK's in init.xml, JK's four blocks in CvMainInterface.py stay; status;
remove -> 0 / 0 / 0, JK's blocks still in. The re-home model (tools/rehome_model.py) reads the REAL game's Python
(survey/c2c_model.MOD) - read only; the game holds Act III, so step 1 exercises the fix exactly.
"""
import glob, hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
ARGS = sys.argv[1:]


def opt(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        v = ARGS[i + 1]
        del ARGS[i:i + 2]
        return v
    return default


RC = opt('--rc', 'rebuilt15-rc2')
FROM = int(opt('--from', '0'))
WORK = os.path.abspath(ARGS[0])
SBX = os.path.join(WORK, 'sbx')
F23, FALL = os.path.join(WORK, 'final_23'), os.path.join(WORK, 'final_all')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
TS = os.path.join(TOOLS, 'test_stage.py')
R11FINAL = sorted(glob.glob(os.path.join(S, 'backups', 'final_r11_*')), key=os.path.getmtime)[-1]
R11FP = os.path.join(TOOLS, 'fingerprint_before_install_r12.json')
fails = []
os.makedirs(FP, exist_ok=True)


def env(final=None, **kw):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=R11FP, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R10_DLL', 'HZ_R12_DEFINES', 'HZ_FINAL_ROOT'):
        e.pop(k, None)
    if final:
        e['HZ_FINAL_ROOT'] = final
    e.update(kw)
    return e


def run(args, e, show=0, label=None):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=e, cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'log.txt'), 'a', encoding='utf-8') as f:
        f.write('\n\n##### %s (exit %d)\n%s\n' % (label or ' '.join(args), r.returncode, out))
    if show:
        print('\n'.join('    | ' + l for l in out.splitlines()[-show:]))
    sys.stdout.flush()
    return r.returncode, out


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)
    return ok


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], env(), label='fp ' + name)
    return p


def fpdiff(a, b):
    rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', a, b], env(), label='diff')
    lines = out.splitlines()
    for l in [x for x in lines[:-1] if not x.startswith('  t ')][:8]:
        print('      ' + l)
    print('    fingerprint: ' + lines[-1])
    return lines[-1].startswith('added 0, removed 0, changed 0,')


def tree(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root).replace('\\', '/')] = p
    return out


def compare(a, b):
    A, B = tree(os.path.join(a, 'Assets')), tree(os.path.join(b, 'Assets'))
    return (sorted(set(B) - set(A)), sorted(set(A) - set(B)),
            sorted(k for k in set(A) & set(B) if os.path.getsize(A[k]) != os.path.getsize(B[k]) or sha(A[k]) != sha(B[k])))


PY = os.path.join(SBX, 'Assets', 'Python')
MAINUI = os.path.join(PY, 'Screens', 'CvMainInterface.py')
INIT = os.path.join(SBX, 'Assets', 'Config', 'init.xml')
EVI = os.path.join(PY, 'EntryPoints', 'CvRandomEventInterface.py')
JKPY = [os.path.join(PY, 'Contrib', n) for n in ('HzHistory.py', 'HzHistoryData.py', 'HzHistoryText.py')]


def jk_state():
    return (open(MAINUI, 'rb').read().count(b'# horizons-history begin'), open(INIT, 'rb').read().count(b'<!-- horizons-history begin'),
            tuple(sha(p) for p in JKPY))


def models_held():
    held = os.path.join(S, 'staging', 'VL', '_work', 'models_VL_held.tsv')
    return [l.split('\t')[0] for l in open(held).read().splitlines()[1:] if l.strip()] if os.path.isfile(held) else []


# ---------------------------------------------------------------------------------------------- 0. the sandbox
if os.path.isfile(os.path.join(TOOLS, 'test_stage_manifest.json')):
    raise SystemExit('a test stage is in the game - the sandbox would copy it; wait')
if not os.path.isdir(SBX):
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], dict(os.environ), show=8, label='sbx12 make')
    check('sandbox made', rc == 0)
_d14 = os.path.join(S, 'engine', 'dll', 'rebuilt14', 'CvGameCoreDLL.dll')
if not check('the sandbox\'s DLL is rebuilt14 (the round-10 record; a copy made while the bench ran another DLL is useless)',
             sha(os.path.join(SBX, 'Assets', 'CvGameCoreDLL.dll')) == sha(_d14)):
    raise SystemExit('remake the sandbox when the game is back on rebuilt14')
J0 = jk_state()
check('the sandbox holds Act III as installed in the game (4 + 1 JK blocks, 3 History modules)',
      J0[0] == 4 and J0[1] == 1 and all(J0[2]) and all(sha(p) == sha(os.path.join(S, 'staging', 'JK', 'Assets', 'Python', 'Contrib', os.path.basename(p))) for p in JKPY))
check('the sandbox has the round-11 state archive (backups_r11_state)', os.path.isfile(os.path.join(SBX, 'backups_r11_state', 'state.json')))
rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(I.r12_installed()))' % TOOLS], env(), label='installed')
check('integrate on the sandbox: round-12 installed = JK', out.strip().splitlines()[-1].split() == ['JK'])
f0 = fp('start')
print('    round-11 final: %s; held models: %s' % (R11FINAL, models_held()))

# ---------------------------------------------------------------------------------------------- 1. assemble II,III
if FROM <= 1:
    rc, out = run([os.path.join(TOOLS, 'assemble.py'), '--no-pack-models', '--dll', 'rebuilt14', '--r12-acts=II,III'], env(F23),
                  label='assemble II,III')
    open(os.path.join(WORK, 'assemble_23.log'), 'w', encoding='utf-8').write(out)
    for l in out.splitlines():
        if 'round 7 re-homes' in l or l.startswith('files:') or l.startswith('=== staging put back') or 'FORBIDDEN' in l:
            print('    ' + l[:200])
    check('[1] assemble --r12-acts=II,III exit 0 ("assembly complete", the round-7 re-home step passes)',
          rc == 0 and 'assembly complete' in out)
    added, removed, changed = compare(R11FINAL, F23)
    models = [a for a in added if a.startswith('art/Terrain/Horizons/hz_wm_')]
    hist = ['Modules/Horizons/Horizons_JK_CIV4ArtDefines_Interface.xml', 'Python/Contrib/HzHistory.py', 'Python/Contrib/HzHistoryData.py',
            'Python/Contrib/HzHistoryText.py', 'art/Interface/Buttons/Horizons/hz_history_button.dds']
    print('    against the round-11 final: added %d (models %d), removed %d, changed %s' % (len(added), len(models), len(removed), changed))
    check('[1] = the 2a list for II,III minus Lalibela: 5 History files + 34 model files, changed = art define + QG',
          sorted(set(added) - set(models)) == sorted(hist) and len(models) == 34 and not any('lalibela' in m for m in models)
          and removed == [] and changed == ['Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml',
                                             'XML/GameText/Modules/Horizons/Horizons_QG_CIV4GameText.xml'])
    with open(os.path.join(WORK, 'list_23.txt'), 'w') as f:
        f.write('\n'.join(['added   ' + a for a in added] + ['changed ' + c for c in changed]) + '\n')
    fl = [l for l in out.splitlines() if l.startswith('files:')]
    check('[1] its check against the sandbox (Act III in): "files: ... CHANGE 1, new 34"',
          bool(fl) and "'CHANGE': 1" in fl[-1] and "'new': 34" in fl[-1])

# ---------------------------------------------------------------------------------------------- 2. Act II in / out
if FROM <= 2:
    rc, out = run([INT, 'install'], env(F23), show=6, label='install II')
    check('[2] install Act II (final carries VK VL JK) exit 0', rc == 0)
    rc, out = run([INT, 'check', '--deep'], env(F23), label='check deep II')
    for l in [l for l in out.splitlines() if l.startswith('round 12') or '!!!' in l][:6]:
        print('      ' + l)
    check('[2] check --deep: exit 0, no "!!!", Act II installed VK VL, Act III installed JK',
          rc == 0 and '!!!' not in out and 'installed VK VL' in out and 'carries JK; installed JK' in out)
    rc, out = run([INT, 'install'], env(F23), label='install II again')
    check('[2] a second install: installed 0 files', rc == 0 and 'installed 0 files' in out)
    check('[2] JK untouched by the Act II install (blocks, modules)', jk_state() == J0)
    rc, out = run([INT, 'remove', 'VK', 'VL'], env(F23), show=6, label='remove VK VL')
    check('[2] remove VK VL exit 0', rc == 0)
    check('[2] JK untouched by the Act II removal', jk_state() == J0)
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; print(" ".join(I.r12_installed()))' % TOOLS], env(), label='installed')
    check('[2] round-12 installed afterwards = JK', out.strip().splitlines()[-1].split() == ['JK'])
    check('[2] fingerprint 0 / 0 / 0 against the start (Act III game)', fpdiff(f0, fp('after_II')))

# ---------------------------------------------------------------------------------------------- 3. assemble I,II,III
if FROM <= 3:
    rc, out = run([os.path.join(TOOLS, 'assemble.py'), '--no-pack-models', '--dll', RC, '--r12-acts=I,II,III'], env(FALL),
                  label='assemble I,II,III')
    open(os.path.join(WORK, 'assemble_all.log'), 'w', encoding='utf-8').write(out)
    for l in out.splitlines():
        if l.startswith('files:') or l.startswith('=== staging put back') or l.startswith('round 12 Act'):
            print('    ' + l[:200])
    check('[3] assemble --r12-acts=I,II,III --dll %s exit 0' % RC, rc == 0 and 'assembly complete' in out)

# ---------------------------------------------------------------------------------------------- 4. Stage D on the Act III game
if FROM <= 4:
    st = ['KA', 'KB', 'KT', 'KS', 'KE', 'KP', 'KX', 'VK', 'VL']
    rc, out = run([TS, 'install'] + st + ['--dll', RC], env(), show=8, label='stage D install')
    open(os.path.join(WORK, 'stage_D_install.txt'), 'w', encoding='utf-8').write(out)
    check('[4] test_stage install %s --dll %s (JK installed, not staged) exit 0' % (' '.join(st), RC), rc == 0)
    ini = open(INIT, 'rb').read()
    check('[4] init.xml: JK\'s line and KP\'s line both in; JK\'s 4 CvMainInterface blocks stay; KP wrapper in',
          ini.count(b'<!-- horizons-history begin') == 1 and b'horizons-worldwright' in ini
          and open(MAINUI, 'rb').read().count(b'# horizons-history begin') == 4 and b'hzWorldwrightStoryTurn' in open(EVI, 'rb').read())
    rc, out = run([TS, 'status'], env(), label='stage D status')
    check('[4] status lists the nine batches', rc == 0 and all(b in out for b in st))
    rc, out = run([TS, 'remove'], env(), show=4, label='stage D remove')
    check('[4] remove exit 0', rc == 0)
    check('[4] JK\'s blocks and modules as installed', jk_state() == J0)
    check('[4] fingerprint 0 / 0 / 0 against the start', fpdiff(f0, fp('after_D')))

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
