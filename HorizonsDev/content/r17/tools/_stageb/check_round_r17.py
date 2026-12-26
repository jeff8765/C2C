"""Round 17 Stage B (r17-tools, 2026-12-19): the whole-round check of content\\r17\\staging, all batches in view. Read only
for the staging; writes its logs to _stageb\\check\\.

    python -B check_round_r17.py

  1 gen_fg.py --check            the guide FG lists what the batches hold now
  2 validate_r17.py, the 12 batches together (the eleven + FG)           ERRORS 0
  3 names_r17.py --batch <B> --exact for each infill batch              exit 0
  4 value_r17.py, the eleven together (DOMINATED / NEAR-DUPLICATE across batches)
  5 cost_r17.py check <B> for each                                       PRICE / WEAK lines
  6 art_r17.py xref                                                       every ArtDefineTag / MovieDefineTag has its row
  7 art_r17.py masters                                                    the painted masters (missing ids listed)
  8 sync_staging_r17.py check                                             the mirror HZ\\staging is current
exit 0 when 1-3 and 6 are clean (4, 5, 7, 8 are reported).
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(HERE)
R17 = os.path.dirname(T)
OUT = os.path.join(HERE, 'check')
CODES = ['FP', 'FQ', 'FH', 'FL', 'FM', 'FR', 'FI', 'FT', 'FU', 'FO', 'FS']
os.makedirs(OUT, exist_ok=True)


def run(name, args):
    p = subprocess.run([sys.executable, '-B'] + args, cwd=R17, capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    out = p.stdout + p.stderr
    with open(os.path.join(OUT, name + '.txt'), 'w', encoding='utf-8') as f:
        f.write(out)
    return p.returncode, out


def last(out, pat):
    m = [l for l in out.splitlines() if re.search(pat, l)]
    return m[-1].strip() if m else '?'


def main():
    bad = []
    st = [os.path.join('staging', b) for b in CODES]
    rc, out = run('gen_fg_check', [os.path.join(T, 'gen_fg.py'), '--check'])
    print('1 guide FG: %s' % last(out, 'gen_fg --check'))
    if rc:
        bad.append('FG stale')
    rc, out = run('validate_all', [os.path.join(T, 'validate_r17.py')] + st + [os.path.join('staging', 'FG')])
    print('2 validate (12 batches): %s' % last(out, r'^ERRORS: \d+'))
    if rc or not re.search(r'^ERRORS: 0\b', out, re.M):
        bad.append('validator')
    nb = []
    for b in CODES:
        rc, out = run('names_' + b, [os.path.join(T, 'names_r17.py'), '--batch', b, '--exact'])
        if rc:
            nb.append(b)
    print('3 names: %s' % ('clean (11 batches)' if not nb else 'PROBLEMS in ' + ' '.join(nb)))
    if nb:
        bad.append('names')
    rc, out = run('value_all', [os.path.join(T, 'value_r17.py'), '--tsv', os.path.join('tools', '_stageb', 'check', 'value_all.tsv')] + st)
    flagged = [l for l in out.splitlines() if l.startswith('BUILDING_') and not l.rstrip().endswith(' ok') and
               not re.search(r'\sok\s+\[unmodelled', l)]
    print('4 value: %s' % last(out, '^VALUE:'))
    for l in flagged:
        print('    ' + re.sub(r'\s+', ' ', l)[:200])
    weak = []
    for b in CODES:
        rc, out = run('cost_' + b, [os.path.join(T, 'cost_r17.py'), 'check', os.path.join('staging', b)])
        weak += sorted(set(re.sub(r'\s+', ' ', l)[:160] for l in out.splitlines() if ('PRICE' in l or 'WEAK' in l) and
                           l.startswith(('ok', 'PRICE', 'WEAK', 'BAD'))))
    print('5 cost: %d PRICE / WEAK line(s)%s' % (len(weak), ''.join('\n    ' + w for w in weak)))
    rc, out = run('art_xref', [os.path.join(HERE, 'art_r17.py'), 'xref'])
    print('6 art xref: %s' % last(out, '^XREF'))
    if rc:
        bad.append('art xref')
    rc, out = run('art_masters', [os.path.join(HERE, 'art_r17.py'), 'masters'])
    print('7 art masters: %s' % last(out, '^MASTERS'))
    rc, out = run('mirror', [os.path.join(HERE, 'sync_staging_r17.py'), 'check'])
    print('8 mirror: %s' % last(out, '^check '))
    print('WHOLE ROUND: %s' % ('CLEAN' if not bad else 'PROBLEMS: ' + ', '.join(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
