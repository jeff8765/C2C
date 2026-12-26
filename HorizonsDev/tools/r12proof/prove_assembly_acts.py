# -*- coding: ascii -*-
"""Round 12 proof: an assembly per act combination into SCRATCH finals, each compared with the round-11 final, and the
real staging byte-identical after each (r12-tools, 2026-12-01; the coordinator's blocker "Act III assembly ships an
Act I re-home in a guide page").

    python prove_assembly_acts.py <work dir> [combo ...]       combos: III  II,III  I,II,III   (default all three)

Per combo: stagefp before -> HZ_FINAL_ROOT=<work>/final_<combo> assemble.py --no-pack-models --dll <d> --r12-acts=<combo>
(d = rebuilt14 without Act I, rebuilt15-rc1 with it) -> stagefp after (must be equal) -> the file list of the final
against the round-11 final (newest backups/final_r11_*): added / removed / changed, written to <work>/list_<combo>.txt.
The real HZ/final and the game are never written.
"""
import glob, hashlib, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
S = os.path.dirname(TOOLS)
WORK = os.path.abspath(sys.argv[1])
COMBOS = sys.argv[2:] or ['III', 'II,III', 'I,II,III']
os.makedirs(WORK, exist_ok=True)
R11 = sorted(glob.glob(os.path.join(S, 'backups', 'final_r11_*')), key=os.path.getmtime)[-1]
fails = []


def check(name, ok):
    print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    sys.stdout.flush()
    if not ok:
        fails.append(name)


def tree(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root).replace('\\', '/')] = p
    return out


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def compare(a, b):
    A, B = tree(a), tree(b)
    added = sorted(set(B) - set(A))
    removed = sorted(set(A) - set(B))
    changed = sorted(k for k in set(A) & set(B) if os.path.getsize(A[k]) != os.path.getsize(B[k]) or sha(A[k]) != sha(B[k]))
    return added, removed, changed


print('    round-11 final: %s' % R11)
for combo in COMBOS:
    tag = combo.replace(',', '')
    fin = os.path.join(WORK, 'final_' + tag)
    dll = 'rebuilt15-rc1' if 'I' in combo.split(',') else 'rebuilt14'
    a = os.path.join(WORK, 'stg_before_%s.json' % tag)
    b = os.path.join(WORK, 'stg_after_%s.json' % tag)
    subprocess.run([sys.executable, os.path.join(HERE, 'stagefp.py'), 'take', a], cwd=S, capture_output=True)
    env = dict(os.environ, HZ_FINAL_ROOT=fin, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_R12_ACTS', 'HZ_NO_R12', 'HZ_R12_DEFINES', 'HZ_MOD_ROOT'):
        env.pop(k, None)
    args = [sys.executable, os.path.join(TOOLS, 'assemble.py'), '--no-pack-models', '--dll', dll, '--r12-acts=' + combo]
    print('== %s: %s' % (combo, ' '.join(os.path.relpath(x, S) if os.path.isabs(x) and x.startswith(S) else x for x in args[1:])))
    sys.stdout.flush()
    with open(os.path.join(WORK, 'assemble_%s.log' % tag), 'w', encoding='utf-8', errors='replace') as lf:
        r = subprocess.run(args, cwd=S, env=env, stdout=lf, stderr=subprocess.STDOUT)
    log = open(os.path.join(WORK, 'assemble_%s.log' % tag), encoding='utf-8', errors='replace').read()
    check('[%s] assemble exit 0, "assembly complete"' % combo, r.returncode == 0 and 'assembly complete' in log)
    for l in log.splitlines():
        if l.startswith('=== staging') or l.startswith('    list: backups') or 're-home marks left' in l:
            print('    ' + l)
    subprocess.run([sys.executable, os.path.join(HERE, 'stagefp.py'), 'take', b], cwd=S, capture_output=True)
    d = subprocess.run([sys.executable, os.path.join(HERE, 'stagefp.py'), 'diff', a, b], cwd=S, capture_output=True, text=True)
    print('\n'.join('    ' + l for l in d.stdout.splitlines()))
    check('[%s] the real staging byte-identical before / after' % combo, d.returncode == 0)
    added, removed, changed = compare(R11, fin)
    with open(os.path.join(WORK, 'list_%s.txt' % tag), 'w') as f:
        f.write('final --r12-acts=%s against %s\nadded %d, removed %d, changed %d\n' % (combo, R11, len(added), len(removed), len(changed)))
        for k in added:
            f.write('added   %s\n' % k)
        for k in removed:
            f.write('removed %s\n' % k)
        for k in changed:
            f.write('changed %s\n' % k)
    print('    against the round-11 final: added %d, removed %d, changed %d (list_%s.txt)' % (len(added), len(removed), len(changed), tag))
    for k in changed:
        print('      changed ' + k)
    kz = os.path.join(fin, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KZ_CIV4GameText.xml')
    raw = open(kz, 'rb').read() if os.path.isfile(kz) else b''
    n = raw.count(b'TECH_HZ_DIKES_AND_SLUICES')
    print('    KZ guide text: TECH_HZ_DIKES_AND_SLUICES named %d times' % n)
    if 'I' in combo.split(','):
        check('[%s] KZ names Dikes and Sluices as a text link' % combo, b'[LINK=TECH_HZ_DIKES_AND_SLUICES]' in raw)
    else:
        check('[%s] KZ does not name a round-12 technology (= the installed KZ)' % combo, n == 0 and 'Assets/XML/GameText/Modules/Horizons/Horizons_KZ_CIV4GameText.xml' not in changed)

print('\nALL PASS' if not fails else '\nFAILED: ' + '; '.join(fails))
sys.exit(1 if fails else 0)
