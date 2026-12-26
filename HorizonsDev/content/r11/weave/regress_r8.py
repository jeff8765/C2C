# -*- coding: utf-8 -*-
"""regress_r8.py - proof that this round-11 copy of the weave tool, with an EMPTY round-11 block, reproduces round 8.

    python regress_r8.py            log in weave\\regress_r8_last.txt; prints REGRESS R8 OK, exit 0 - or exit 1

Runs `techweave.py build / layout / check / emit / verify` with HZ_WEAVE_R11_EMPTY=1: profile r11 with no round-11
entries, every file (plan included) written into weave\\_regress_r8 - the real plan content\\r11\\TECH_PLAN_R11.tsv and
weave\\out are never touched, whatever the architect has written meanwhile.  Then compares

  A. with round 8's files (content\\r8\\TECH_PLAN_R8.tsv, content\\r8\\weave\\*.tsv, content\\r8\\weave\\out\\*,
     check_last.txt, verify_last.txt):
       plan, columns.tsv, grid_after.tsv, changes_existing.tsv      byte-identical
       out\\apply_core_patch_techs.py, out\\..._placeholder_...      byte-identical
       out\\Horizons_TX_CIV4TechInfos.xml   line 2 only (the header comment: the profile label "+ round 11 Grandeur"
                                           and the r11 paths); every other line identical
       out\\core_patch_techs.json           the line "about" only (the label); "plan_sha256" and every tech identical
       out\\emit_summary.json               "generated" (the time) and the two file hashes of the lines above only
       check output                         = content\\r8\\weave\\check_last.txt, byte for byte
       verify                               every ok / FAIL line equal but the plan file name (TECH_PLAN_R11.tsv)
  B. with the INSTALLED game (read only):
       Assets\\Modules\\Horizons\\Horizons_TX_CIV4TechInfos.xml = round 8's out file byte for byte, and = ours with line 2
         put back
       Assets\\XML\\Technologies\\CIV4TechInfos.xml = OUR emitted patch applied (on a scratch copy) to the pristine
         CIV4TechInfos.xml.pre-horizons.bak, byte for byte; the patch's own `check` on the game says "patched and current"
"""
from __future__ import print_function
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
R11 = os.path.dirname(HERE)
R8 = os.path.join(os.path.dirname(R11), 'r8')
R8W = os.path.join(R8, 'weave')
MOD = os.path.normpath(os.path.join(R11, '..', '..', '..'))
WORK = os.path.join(HERE, '_regress_r8')
LOG = os.path.join(HERE, 'regress_r8_last.txt')
MODULE = 'Horizons_TX_CIV4TechInfos.xml'
LIVE_MODULE = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', MODULE)
LIVE_CORE = os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
BAK = LIVE_CORE + '.pre-horizons.bak'
lines, bad = [], []


def say(s=''):
    lines.append(s)
    print(s)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def run(*cmd, script='techweave.py'):
    env = dict(os.environ)
    env['HZ_WEAVE_PROFILE'] = 'r11'
    env['HZ_WEAVE_R11_EMPTY'] = '1'
    p = subprocess.run([sys.executable, os.path.join(HERE, script)] + list(cmd), cwd=HERE, env=env,
                       capture_output=True, text=True, timeout=1800)
    return p.returncode, (p.stdout or '') + (('\n[stderr]\n' + p.stderr) if p.stderr.strip() else '')


def same(what, a, b):
    ok = os.path.isfile(a) and os.path.isfile(b) and open(a, 'rb').read() == open(b, 'rb').read()
    say('%s  %-62s %s' % ('SAME ' if ok else 'DIFF ', what, sha(a)[:16] if os.path.isfile(a) else 'missing'))
    if not ok:
        bad.append(what)
    return ok


def differing_lines(a, b):
    la, lb = open(a, 'rb').read().split(b'\n'), open(b, 'rb').read().split(b'\n')
    return len(la) == len(lb), [i for i in range(max(len(la), len(lb)))
                                if (la[i] if i < len(la) else None) != (lb[i] if i < len(lb) else None)], la, lb


def main():
    if not os.path.isdir(WORK):
        os.makedirs(WORK)
    say('regress_r8 - profile r11, round-11 block EMPTY (HZ_WEAVE_R11_EMPTY=1), work folder weave\\_regress_r8')
    res = {}
    for cmd in ('build', 'layout', 'check', 'emit', 'verify'):
        rc, out = run(cmd)
        res[cmd] = (rc, out)
        with open(os.path.join(WORK, 'log_%s.txt' % cmd), 'w', encoding='utf-8', newline='\n') as f:
            f.write(out)
        last = [l for l in out.splitlines() if l.strip()][-1:] or ['(no output)']
        say('  %-7s exit %d   %s' % (cmd, rc, last[0][:140]))
        if rc != 0:
            bad.append('%s exit %d' % (cmd, rc))
    out = os.path.join(WORK, 'out')
    r8o = os.path.join(R8W, 'out')
    say('')
    say('A. against round 8 (content\\r8)')
    same('plan = content\\r8\\TECH_PLAN_R8.tsv', os.path.join(WORK, 'TECH_PLAN_R11.tsv'), os.path.join(R8, 'TECH_PLAN_R8.tsv'))
    for f in ('columns.tsv', 'grid_after.tsv', 'changes_existing.tsv'):
        same(f, os.path.join(WORK, f), os.path.join(R8W, f))
    for f in ('apply_core_patch_techs.py', 'Horizons_TX_placeholder_CIV4GameText.xml'):
        same('out\\' + f, os.path.join(out, f), os.path.join(r8o, f))
    n_same, dl, la, lb = differing_lines(os.path.join(out, MODULE), os.path.join(r8o, MODULE))
    okm = n_same and dl == [1]
    say('%s  %-62s lines differing: %s of %d' % ('SAME*' if okm else 'DIFF ', 'out\\' + MODULE, [i + 1 for i in dl[:8]], len(lb)))
    if okm:
        say('         r8  line 2: %s' % lb[1].decode('ascii')[:150])
        say('         r11 line 2: %s' % la[1].decode('ascii')[:150])
    else:
        bad.append('module file')
    n_same, dj, ja, jb = differing_lines(os.path.join(out, 'core_patch_techs.json'), os.path.join(r8o, 'core_patch_techs.json'))
    keys = [ja[i].split(b':', 1)[0].strip().decode('ascii') for i in dj if i < len(ja)]
    d11, d8 = json.loads(b'\n'.join(ja)), json.loads(b'\n'.join(jb))
    okj = n_same and keys == ['"about"'] and all(d11[k] == d8[k] for k in d8 if k != 'about') and set(d11) == set(d8)
    say('%s  %-62s differing keys %s; plan_sha256 + "techs" identical: %s' % ('SAME*' if okj else 'DIFF ', 'out\\core_patch_techs.json',
        keys, d11.get('plan_sha256') == d8.get('plan_sha256') and d11.get('techs') == d8.get('techs')))
    if not okj:
        bad.append('core_patch_techs.json')
    s11 = json.load(open(os.path.join(out, 'emit_summary.json'), encoding='utf-8'))
    s8 = json.load(open(os.path.join(r8o, 'emit_summary.json'), encoding='utf-8'))
    dk = sorted(k for k in set(s11) | set(s8) if s11.get(k) != s8.get(k))
    sub = []
    for k in dk:
        if isinstance(s11.get(k), dict) and isinstance(s8.get(k), dict):
            sub += ['%s.%s' % (k, kk) for kk in sorted(set(s11[k]) | set(s8[k])) if s11[k].get(kk) != s8[k].get(kk)]
        else:
            sub.append(k)
    exp = ['generated']
    for k in dk:
        if k != 'generated':
            exp += ['%s.%s' % (k, f) for f in (MODULE, 'core_patch_techs.json')]
    oks = sorted(sub) == sorted(exp) and len(dk) <= 2
    say('%s  %-62s differing: %s' % ('SAME*' if oks else 'DIFF ', 'out\\emit_summary.json', sub))
    if not oks:
        bad.append('emit_summary.json')
    ck = res['check'][1].replace('\r\n', '\n')
    okc = ck == open(os.path.join(R8W, 'check_last.txt'), encoding='utf-8').read().replace('\r\n', '\n')
    say('%s  %-62s' % ('SAME ' if okc else 'DIFF ', 'check output = content\\r8\\weave\\check_last.txt'))
    if not okc:
        bad.append('check output')
    vr = [l for l in res['verify'][1].splitlines() if l.startswith(('ok ', 'FAIL'))]
    v8 = [l.replace('TECH_PLAN_R8.tsv', 'TECH_PLAN_R11.tsv') for l in
          open(os.path.join(R8W, 'verify_last.txt'), encoding='utf-8').read().splitlines() if l.startswith(('ok ', 'FAIL'))]
    okv = vr == v8 and not any(l.startswith('FAIL') for l in vr)
    say('%s  %-62s %d checks' % ('SAME*' if okv else 'DIFF ', 'verify: every check line (plan file name aside)', len(vr)))
    if not okv:
        bad.append('verify lines')
        for a, b in zip(vr, v8):
            if a != b:
                say('       r11: %s' % a)
                say('       r8 : %s' % b)

    say('')
    say('B. against the INSTALLED game (read only)')
    same('installed module file = content\\r8\\weave\\out', LIVE_MODULE, os.path.join(r8o, MODULE))
    ours = open(os.path.join(out, MODULE), 'rb').read().split(b'\n')
    inst = open(LIVE_MODULE, 'rb').read().split(b'\n')
    okmi = len(ours) == len(inst) and ours[:1] + ours[2:] == inst[:1] + inst[2:]
    say('%s  %-62s' % ('SAME*' if okmi else 'DIFF ', 'installed module file = ours with line 2 put back'))
    if not okmi:
        bad.append('installed module vs ours')
    tmp = tempfile.mkdtemp(prefix='hz_regress_r8_')
    try:
        tcore = os.path.join(tmp, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')
        tmod = os.path.join(tmp, 'Assets', 'Modules', 'Horizons', MODULE)
        os.makedirs(os.path.dirname(tcore))
        os.makedirs(os.path.dirname(tmod))
        shutil.copyfile(BAK, tcore)
        shutil.copyfile(os.path.join(out, MODULE), tmod)
        p = subprocess.run([sys.executable, os.path.join(out, 'apply_core_patch_techs.py'), 'apply', '--root', tmp],
                           capture_output=True, text=True, timeout=600)
        okp = p.returncode == 0 and open(tcore, 'rb').read() == open(LIVE_CORE, 'rb').read()
        say('%s  %-62s %s' % ('SAME ' if okp else 'DIFF ', 'installed core file = our patch applied to the pre-horizons backup',
                              sha(tcore)[:16]))
        if not okp:
            bad.append('installed core file vs our patch')
            say('       apply exit %d: %s' % (p.returncode, (p.stdout + p.stderr).strip()[-300:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    p = subprocess.run([sys.executable, os.path.join(out, 'apply_core_patch_techs.py'), 'check', '--root', MOD],
                       capture_output=True, text=True, timeout=600)
    st = (p.stdout or '').strip().splitlines()[:1]
    okl = p.returncode == 0 and st and 'patched and current' in st[0]
    say('%s  %-62s %s' % ('ok   ' if okl else 'FAIL ', 'our patch, check on the live game (read only)', st[0][:90] if st else p.stderr[-200:]))
    if not okl:
        bad.append('live check')
    say('')
    say('SAME = byte-identical; SAME* = identical but for the differences named in this script\'s docstring')
    say('REGRESS R8 OK' if not bad else 'REGRESS R8 FAILED: %s' % '; '.join(bad))
    with open(LOG, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
