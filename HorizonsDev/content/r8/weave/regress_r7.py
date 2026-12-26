# -*- coding: utf-8 -*-
"""regress_r7.py - Stage 1 proof: this copy of the weave tool, with NO round-8 entries, reproduces round 7.

    python regress_r7.py            both profiles; log in weave\\regress_r7_last.txt; exit 1 on any unexplained difference

Part A, profile r7 (HZ_WEAVE_PROFILE=r7, everything in weave\\_regress_r7): build, layout, check, emit, verify; every
         output is compared BYTE FOR BYTE with round 7's (content\\r7\\TECH_PLAN_R7.tsv, content\\r7\\weave\\*.tsv,
         content\\r7\\weave\\out\\*, check_last.txt).
Part B, profile r8 (the real one, plan content\\r8\\TECH_PLAN_R8.tsv): the same steps; the outputs must equal round 7's
         except the differences the extension makes on purpose, each named here down to the byte:
           plan / columns.tsv   one more column, `round` (all 7) - with it cut off, byte-identical
           module tech file     line 2 only, the header comment (rounds 7 + 8, the r8 paths)
           core_patch_techs.json  the lines "about" (rounds 7 + 8) and "plan_sha256" (the hash of the plan FILE, which
                                now has the round column) - every tech line identical
Reads round 7's files, never writes outside content\\r8\\weave (and content\\r8\\TECH_PLAN_R8.tsv).
"""
from __future__ import print_function
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.dirname(HERE)
R7 = os.path.join(os.path.dirname(R8), 'r7')
R7W = os.path.join(R7, 'weave')
LOG = os.path.join(HERE, 'regress_r7_last.txt')
lines = []
bad = []


def say(s=''):
    lines.append(s)
    print(s)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def run(profile, *cmd):
    env = dict(os.environ)
    env['HZ_WEAVE_PROFILE'] = profile
    env['HZ_WEAVE_R8_EMPTY'] = '1'          # NO round-8 entries (TECH_DRAFT_R8.tsv may already exist)
    p = subprocess.run([sys.executable, os.path.join(HERE, 'techweave.py')] + list(cmd), cwd=HERE, env=env,
                       capture_output=True, text=True, timeout=1800)
    out = (p.stdout or '') + (('\n[stderr]\n' + p.stderr) if p.stderr.strip() else '')
    return p.returncode, out


def same(what, a, b):
    ok = os.path.isfile(a) and os.path.isfile(b) and open(a, 'rb').read() == open(b, 'rb').read()
    say('%s  %-58s %s' % ('SAME ' if ok else 'DIFF ', what, sha(a)[:16] if os.path.isfile(a) else 'missing'))
    if not ok:
        bad.append(what)
    return ok


def steps(profile, work):
    res = {}
    for cmd in ('build', 'layout', 'check', 'emit', 'verify'):
        rc, out = run(profile, cmd)
        res[cmd] = (rc, out)
        with open(os.path.join(work, 'log_%s.txt' % cmd), 'w', encoding='utf-8', newline='\n') as f:
            f.write(out)
        last = [l for l in out.splitlines() if l.strip()][-1:] or ['(no output)']
        say('  %-7s exit %d   %s' % (cmd, rc, last[0][:150]))
        if rc != 0:
            bad.append('%s %s exit %d' % (profile, cmd, rc))
    return res


def check_text(out):
    """check's stdout without its first line ("plan: N new techs ...") - what check_last.txt holds."""
    return out


def main():
    # ------------------------------------------------------------------ part A
    say('PART A - profile r7 (weave\\_regress_r7): round 7 alone, written as round 7 wrote it')
    wa = os.path.join(HERE, '_regress_r7')
    if not os.path.isdir(wa):
        os.makedirs(wa)
    ra = steps('r7', wa)
    same('plan TECH_PLAN_R7.tsv', os.path.join(wa, 'TECH_PLAN_R7.tsv'), os.path.join(R7, 'TECH_PLAN_R7.tsv'))
    for f in ('columns.tsv', 'deviations.tsv', 'pruned_ands.tsv', 'grid_after.tsv', 'changes_existing.tsv'):
        same(f, os.path.join(wa, f), os.path.join(R7W, f))
    for f in ('Horizons_TX_CIV4TechInfos.xml', 'core_patch_techs.json', 'apply_core_patch_techs.py',
              'Horizons_TX_placeholder_CIV4GameText.xml'):
        same('out\\' + f, os.path.join(wa, 'out', f), os.path.join(R7W, 'out', f))
    ck = ra['check'][1].replace('\r\n', '\n')
    ck_r7 = open(os.path.join(R7W, 'check_last.txt'), encoding='utf-8').read().replace('\r\n', '\n')
    okc = ck == ck_r7
    say('%s  %-58s' % ('SAME ' if okc else 'DIFF ', 'check output = content\\r7\\weave\\check_last.txt'))
    if not okc:
        bad.append('check output (profile r7)')
    # verify: the same checks with the same verdicts (the log differs in its time stamp and the scratch path only)
    vr = [l for l in ra['verify'][1].splitlines() if l.startswith(('ok ', 'FAIL'))]
    v7 = [l for l in open(os.path.join(R7W, 'verify_last.txt'), encoding='utf-8').read().splitlines()
          if l.startswith(('ok ', 'FAIL'))]
    okv = vr == v7
    say('%s  %-58s %d checks' % ('SAME ' if okv else 'DIFF ', 'verify: every check line = content\\r7\\weave\\verify_last.txt', len(vr)))
    if not okv:
        bad.append('verify lines (profile r7)')
        for a, b in zip(vr, v7):
            if a != b:
                say('       here: %s' % a)
                say('       r7  : %s' % b)

    # ------------------------------------------------------------------ part B
    say('')
    say('PART B - profile r8 (the real tool, NO round-8 entries): plan content\\r8\\TECH_PLAN_R8.tsv, work files in weave\\')
    wb = HERE
    logs8 = os.path.join(HERE, '_logs_r8')
    if not os.path.isdir(logs8):
        os.makedirs(logs8)
    rb = steps('r8', logs8)
    plan8 = os.path.join(R8, 'TECH_PLAN_R8.tsv')
    raw8 = open(plan8, 'rb').read().decode('utf-8').split('\n')
    head = raw8[0].split('\t')
    cut = '\n'.join('\t'.join(l.split('\t')[:12]) if l else l for l in raw8)
    rounds = set(l.split('\t')[12] for l in raw8[1:] if l)
    okp = head[12:] == ['round', 'leaf'] and rounds == {'7'} and cut.encode('utf-8') == open(os.path.join(R7, 'TECH_PLAN_R7.tsv'), 'rb').read()
    say('%s  %-58s %d rows, round values %s' % ('SAME*' if okp else 'DIFF ', 'TECH_PLAN_R8.tsv without its columns `round` `leaf`',
                                                 len([l for l in raw8[1:] if l]), sorted(rounds)))
    if not okp:
        bad.append('TECH_PLAN_R8.tsv minus round')
    rawc = open(os.path.join(wb, 'columns.tsv'), 'rb').read().decode('utf-8').split('\n')
    cutc = '\n'.join('\t'.join(l.split('\t')[:-1]) if l else l for l in rawc)
    okcol = rawc[0].split('\t')[-1] == 'round' and cutc.encode('utf-8') == open(os.path.join(R7W, 'columns.tsv'), 'rb').read()
    say('%s  %-58s' % ('SAME*' if okcol else 'DIFF ', 'columns.tsv without its last column `round`'))
    if not okcol:
        bad.append('columns.tsv minus round')
    for f in ('deviations.tsv', 'pruned_ands.tsv', 'grid_after.tsv', 'changes_existing.tsv'):
        same(f, os.path.join(wb, f), os.path.join(R7W, f))
    for f in ('apply_core_patch_techs.py', 'Horizons_TX_placeholder_CIV4GameText.xml'):
        same('out\\' + f, os.path.join(wb, 'out', f), os.path.join(R7W, 'out', f))
    # module file: line 2 only
    m8 = open(os.path.join(wb, 'out', 'Horizons_TX_CIV4TechInfos.xml'), 'rb').read().split(b'\n')
    m7 = open(os.path.join(R7W, 'out', 'Horizons_TX_CIV4TechInfos.xml'), 'rb').read().split(b'\n')
    dl = [i + 1 for i in range(max(len(m7), len(m8))) if (m7[i] if i < len(m7) else None) != (m8[i] if i < len(m8) else None)]
    okm = len(m7) == len(m8) and dl == [2]
    say('%s  %-58s lines differing: %s of %d' % ('SAME*' if okm else 'DIFF ', 'out\\Horizons_TX_CIV4TechInfos.xml', dl[:8], len(m7)))
    if okm:
        say('         r7 line 2: %s' % m7[1].decode('ascii'))
        say('         r8 line 2: %s' % m8[1].decode('ascii'))
    else:
        bad.append('module file')
    # patch data
    j8 = open(os.path.join(wb, 'out', 'core_patch_techs.json'), 'rb').read().split(b'\n')
    j7 = open(os.path.join(R7W, 'out', 'core_patch_techs.json'), 'rb').read().split(b'\n')
    dj = [i for i in range(max(len(j7), len(j8))) if (j7[i] if i < len(j7) else None) != (j8[i] if i < len(j8) else None)]
    keys = [j8[i].split(b':', 1)[0].strip().decode('ascii') for i in dj if i < len(j8)]
    okj = len(j7) == len(j8) and keys == ['"about"', '"plan_sha256"']
    d7, d8 = json.loads(b'\n'.join(j7)), json.loads(b'\n'.join(j8))
    okt = d7['techs'] == d8['techs'] and all(d7[k] == d8[k] for k in d7 if k not in ('about', 'plan_sha256'))
    say('%s  %-58s differing keys %s; "techs" identical: %s' % ('SAME*' if okj and okt else 'DIFF ', 'out\\core_patch_techs.json',
                                                                keys, okt))
    if okj:
        say('         plan_sha256 r7 %s = sha256 of content\\r7\\TECH_PLAN_R7.tsv: %s'
            % (d7['plan_sha256'][:16], d7['plan_sha256'] == sha(os.path.join(R7, 'TECH_PLAN_R7.tsv'))))
        say('         plan_sha256 r8 %s = sha256 of content\\r8\\TECH_PLAN_R8.tsv: %s'
            % (d8['plan_sha256'][:16], d8['plan_sha256'] == sha(plan8)))
    if not (okj and okt):
        bad.append('core_patch_techs.json')
    ck8 = rb['check'][1].replace('\r\n', '\n')
    okc8 = ck8 == ck_r7
    say('%s  %-58s' % ('SAME ' if okc8 else 'DIFF ', 'check output = content\\r7\\weave\\check_last.txt'))
    if not okc8:
        bad.append('check output (profile r8)')
    vr8 = [l for l in rb['verify'][1].splitlines() if l.startswith(('ok ', 'FAIL'))]
    exp8 = [l.replace('TECH_PLAN_R7.tsv', 'TECH_PLAN_R8.tsv') for l in v7]
    okv8 = vr8 == exp8
    say('%s  %-58s %d checks' % ('SAME*' if okv8 else 'DIFF ', 'verify: every check line (plan file name aside)', len(vr8)))
    if not okv8:
        bad.append('verify lines (profile r8)')
        for a, b in zip(vr8, exp8):
            if a != b:
                say('       here: %s' % a)
                say('       r7  : %s' % b)
    say('')
    say('SAME = byte-identical; SAME* = identical but for the differences named in this script\'s docstring')
    say('regress_r7: %s' % ('PASS - the copy reproduces round 7' if not bad else 'FAIL: %s' % '; '.join(bad)))
    with open(LOG, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
