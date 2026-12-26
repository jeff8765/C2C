# -*- coding: ascii -*-
"""Round 13 sandbox proof of the engine change (r13 tools, 2026-12-05): integrate.py check / install / remove / engine use
with rebuilt15b OR a rebuilt16 variant in use, and dllswap's AUTOMATE_PERFORM check read from the DLL's own strings.

    python tools/r13proof/prove_engine_r13.py <work dir> [<rebuilt16 variant>]     (default variant: rebuilt16-rc1)

The game is never touched: sbx/ = tools/proofs_r12/sbx12.py make (a copy of the game as it is: round 12 installed,
rebuilt15b in use, the Act I record before = rebuilt14). Every integrate.py call runs with HZ_MOD_ROOT=sbx.
  E0 check exit 0 with rebuilt15b (start)
  E1 engine use <v16>: copied from content/r13/engine/dll, in use, both records name it, before stays rebuilt14, no warning
  E2 check exit 0 with <v16>; install (no --dll) keeps <v16>; install --dll rebuilt15b and back --dll <v16>
  E3 refusals stay: engine use rebuilt14 / install --dll rebuilt14 with Act I installed
  E4 a rebuilt16-named DLL WITHOUT the AUTOMATE_PERFORM string (rebuilt5's bytes) still warns
  E5 remove Act I with <v16> in use -> rebuilt14 back, record gone; install Act I --dll <v16> from there; remove again
  E6 install Act I --dll rebuilt15b -> the start's fingerprint again
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
V16 = sys.argv[2] if len(sys.argv) > 2 else 'rebuilt16-rc1'
SBX = os.path.join(WORK, 'sbx')
FP = os.path.join(WORK, 'fp')
INT = os.path.join(TOOLS, 'integrate.py')
HOME = os.path.join(SBX, 'HorizonsDev', 'engine', 'dll')
DLL = os.path.join(SBX, 'Assets', 'CvGameCoreDLL.dll')
REC10 = os.path.join(SBX, 'backups_r10_engine.json')
REC12 = os.path.join(SBX, 'backups_r12_engine.json')
fails = []
NCHECK = 0


def env(**extra):
    e = dict(os.environ, HZ_MOD_ROOT=SBX, HZ_R11_FP=os.path.join(FP, 'r11.json'), PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_TEST_KILL_AT', 'HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R13_ACTS', 'HZ_NO_R13', 'HZ_R10_DLL', 'HZ_FINAL_ROOT'):
        e.pop(k, None)
    e.update(extra)
    return e


def run(args, show=12, label=None):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, env=env(), cwd=S, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).rstrip()
    with open(os.path.join(WORK, 'log.txt'), 'a', encoding='utf-8') as f:
        f.write('\n\n##### %s (exit %d)\n%s\n' % (label or ' '.join(args), r.returncode, out))
    if show:
        print('\n'.join('    | ' + l[:170] for l in out.splitlines()[-show:]))
    sys.stdout.flush()
    return r.returncode, out


def check(name, ok):
    global NCHECK
    NCHECK += 1
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)
    return ok


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


def rec(p):
    return json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else {}


def fp(name):
    p = os.path.join(FP, name + '.json')
    run([os.path.join(TOOLS, 'fingerprint.py'), 'take', p, '--art'], show=0, label='fp ' + name)
    return p


def act1():
    rc, out = run(['-c', 'import sys; sys.path.insert(0, %r); import integrate as I; '
                         'print(" ".join(b for b in I.r12_installed() if b in I.R12_ACT1))' % TOOLS], show=0, label='act1')
    return out.strip().splitlines()[-1].split() if out.strip() else []


def vsha(name):
    for d in (os.path.join(S, 'content', 'r13', 'engine', 'dll'), os.path.join(S, 'engine', 'dll')):
        if os.path.isfile(os.path.join(d, name, 'CvGameCoreDLL.dll')):
            return sha1(os.path.join(d, name, 'CvGameCoreDLL.dll'))


def engine_problem(out):
    return [l for l in out.splitlines() if ('not a' in l and 'variant' in l) or 'record says' in l]


os.makedirs(FP, exist_ok=True)
S16, S15, S14 = vsha(V16), vsha('rebuilt15b'), vsha('rebuilt14')
check('%s exists in content/r13/engine/dll or engine/dll; rebuilt15b and rebuilt14 in engine/dll' % V16, bool(S16 and S15 and S14))
if not os.path.isdir(SBX):
    rc, out = run([os.path.join(TOOLS, 'proofs_r12', 'sbx12.py'), 'make', SBX], show=3, label='sbx12 make')
    check('sandbox made', rc == 0)
# the real variants home holds rebuilt14 (the DLL before Act I); the sandbox's gets a copy, as the game has it
if not os.path.isfile(os.path.join(HOME, 'rebuilt14', 'CvGameCoreDLL.dll')):
    shutil.copytree(os.path.join(S, 'engine', 'dll', 'rebuilt14'), os.path.join(HOME, 'rebuilt14'))
if os.path.isdir(os.path.join(HOME, V16)):
    shutil.rmtree(os.path.join(HOME, V16))          # E1 must copy it from its source
A1 = act1()
check('start: round 12 Act I installed (%s), rebuilt15b in use, Act I record before = rebuilt14'
      % ' '.join(A1), bool(A1) and sha1(DLL) == S15 and rec(REC12).get('before') == 'rebuilt14' and rec(REC12).get('dll') == 'rebuilt15b')
run([os.path.join(TOOLS, 'fingerprint.py'), 'take', os.path.join(FP, 'r11.json'), '--art'], show=0, label='fp r11 stand-in')
F0 = fp('start')

# E0
rc, out = run([INT, 'check'], show=4, label='E0 check rebuilt15b')
check('E0 check exit 0 with rebuilt15b, no engine problem', rc == 0 and not engine_problem(out))

# E1
rc, out = run([INT, 'engine', 'use', V16], show=8, label='E1 engine use ' + V16)
check('E1 engine use %s exit 0 (was REFUSED: "needs a rebuilt15 DLL")' % V16, rc == 0)
check('E1 %s copied from content/r13/engine/dll into the variants home and in use' % V16,
      sha1(os.path.join(HOME, V16, 'CvGameCoreDLL.dll')) == S16 and sha1(DLL) == S16 and 'copied from' in out)
check('E1 round-10 record dll = %s; Act I record dll = %s, before still rebuilt14' % (V16, V16),
      rec(REC10).get('dll') == V16 and rec(REC12).get('dll') == V16 and rec(REC12).get('before') == 'rebuilt14')
check('E1 no AUTOMATE_PERFORM warning (the DLL carries the name)', 'WARNING' not in out)

# E2
rc, out = run([INT, 'check'], show=4, label='E2 check ' + V16)
check('E2 check exit 0 with %s, no engine problem, names it as Act I\'s engine' % V16,
      rc == 0 and not engine_problem(out) and ('Act I uses %s' % V16) in out)
rc, out = run([INT, 'install'], show=4, label='E2 install (no --dll)')
check('E2 install without --dll: exit 0 and %s stays in use' % V16, rc == 0 and sha1(DLL) == S16)
rc, out = run([INT, 'install', '--dll', 'rebuilt15b'], show=4, label='E2 install --dll rebuilt15b')
check('E2 install --dll rebuilt15b: exit 0, rebuilt15b in use, records follow', rc == 0 and sha1(DLL) == S15
      and rec(REC12).get('dll') == 'rebuilt15b' and rec(REC10).get('dll') == 'rebuilt15b')
rc, out = run([INT, 'install', '--dll', V16], show=4, label='E2 install --dll ' + V16)
check('E2 install --dll %s: exit 0, in use, records follow, before still rebuilt14' % V16, rc == 0 and sha1(DLL) == S16
      and rec(REC12).get('dll') == V16 and rec(REC10).get('dll') == V16 and rec(REC12).get('before') == 'rebuilt14')

# E3
rc, out = run([INT, 'engine', 'use', 'rebuilt14'], show=2, label='E3 engine use rebuilt14')
check('E3 engine use rebuilt14 with Act I installed: REFUSED, nothing changed', rc != 0 and 'REFUSED' in out and sha1(DLL) == S16)
rc, out = run([INT, 'install', '--dll', 'rebuilt14'], show=2, label='E3 install --dll rebuilt14')
check('E3 install --dll rebuilt14: REFUSED naming "rebuilt15 / rebuilt16", nothing changed',
      rc != 0 and 'rebuilt15 / rebuilt16' in out and sha1(DLL) == S16)

# E4
fake = os.path.join(HOME, 'rebuilt16-noauto')
os.makedirs(fake, exist_ok=True)
shutil.copy2(os.path.join(S, 'engine', 'dll', 'rebuilt5', 'CvGameCoreDLL.dll'), os.path.join(fake, 'CvGameCoreDLL.dll'))
rc, out = run([INT, 'engine', 'use', 'rebuilt16-noauto'], show=3, label='E4 engine use rebuilt16-noauto')
check('E4 a rebuilt16-named DLL without the AUTOMATE_PERFORM string still WARNS', rc == 0 and 'does not know AUTOMATE_PERFORM' in out)
rc, out = run([INT, 'engine', 'use', V16], show=2, label='E4 back to ' + V16)
check('E4 back to %s: no warning' % V16, rc == 0 and sha1(DLL) == S16 and 'WARNING' not in out)
shutil.rmtree(fake)

# E5
rc, out = run([INT, 'remove'] + A1, show=8, label='E5 remove Act I with ' + V16)
check('E5 remove Act I with %s in use: exit 0, rebuilt14 back (sha1 of the record), Act I record gone' % V16,
      rc == 0 and sha1(DLL) == S14 and not os.path.isfile(REC12) and not act1())
rc, out = run([INT, 'check'], show=3, label='E5 check after remove')
check('E5 check after the removal: no engine problem', not engine_problem(out))
rc, out = run([INT, 'install', '--dll', V16], show=6, label='E5 install Act I --dll ' + V16)
check('E5 install Act I --dll %s from rebuilt14: exit 0, in use, record before = rebuilt14, dll = %s' % (V16, V16),
      rc == 0 and sha1(DLL) == S16 and rec(REC12).get('before') == 'rebuilt14' and rec(REC12).get('dll') == V16 and act1() == A1)
rc, out = run([INT, 'check'], show=3, label='E5 check ' + V16)
check('E5 check exit 0', rc == 0 and not engine_problem(out))
rc, out = run([INT, 'remove'] + A1, show=4, label='E5 remove Act I again')
check('E5 remove again: rebuilt14 back, record gone', rc == 0 and sha1(DLL) == S14 and not os.path.isfile(REC12))

# E6
rc, out = run([INT, 'install', '--dll', 'rebuilt15b'], show=4, label='E6 install --dll rebuilt15b')
check('E6 install Act I --dll rebuilt15b: exit 0, rebuilt15b in use', rc == 0 and sha1(DLL) == S15 and act1() == A1)
F1 = fp('end')
rc, out = run([os.path.join(TOOLS, 'fingerprint.py'), 'diff', F0, F1], show=0, label='diff start end')
last = out.splitlines()[-1] if out else ''
body = [l for l in out.splitlines()[:-1] if l.strip() and not l.startswith('  t ')]
for l in body[:10]:
    print('      ' + l[:160])
print('    fingerprint: ' + last)
check('E6 the game copy is the start again (fingerprint: added 0, removed 0, changed 0 outside Assets/Config)',
      last.startswith('added 0, removed 0,') and not [l for l in body if not l.strip().startswith('? ')])

print('\n%d checks, %s' % (NCHECK, 'ALL PASS' if not fails else '%d FAILED: %s' % (len(fails), '; '.join(fails))))
sys.exit(1 if fails else 0)
