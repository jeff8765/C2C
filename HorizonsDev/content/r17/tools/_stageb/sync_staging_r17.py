"""Round 17 staging mirror (r17-tools, Stage B 2026-12-19; round 16's sync_staging_r16.py for the round-17 unit).

    python -B sync_staging_r17.py check  [--dst <staging root>]   exit 1 when <dst>\\<B> differs from content\\r17\\staging\\<B>
    python -B sync_staging_r17.py sync   [--dst <staging root>]   make every <dst>\\<B> an exact copy (+ MIRROR_R17.txt)

<dst> defaults to HZ\\staging (Stage B proper ONLY, with --stage-b); a sandbox passes its own staging root. The unit =
the twelve codes of BATCHES_R17.tsv (FP FQ FH FL FM FR FI FT FU FO FS + the generated guide FG). Before anything, FG
must be current (content\\r17\\tools\\gen_fg.py --check: the guide lists what the batches hold now) - sync and check
refuse otherwise. The authors' tree content\\r17\\staging stays THE source; edit there, then sync. `_work` is
mirrored too, __pycache__ / *.pyc are not.
"""
import filecmp
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = os.path.dirname(os.path.dirname(R17))
SRC = os.path.join(R17, 'staging')
DST = os.path.join(HZ, 'staging')
NOTE = 'MIRROR_R17.txt'
SKIP = {'__pycache__'}
import csv  # noqa: E402
import subprocess  # noqa: E402

NOTE_TEXT = ('This folder is a MIRROR of content\\r17\\staging\\%s, made by content\\r17\\tools\\_stageb\\sync_staging_r17.py sync.\r\n'
             'Never edit or run a generator here: edit in content\\r17\\staging\\%s, run its generator there, then sync.\r\n')


def unit():
    with open(os.path.join(R17, 'BATCHES_R17.tsv'), encoding='utf-8-sig', newline='') as f:
        return [r['code'].strip() for r in csv.DictReader(f, delimiter='\t')
                if r['group'].strip() in ('infill', 'guide') and r['code'].strip() != 'ZZ']


def guide_current():
    p = subprocess.run([sys.executable, '-B', os.path.join(R17, 'tools', 'gen_fg.py'), '--check'], capture_output=True,
                       text=True)
    return p.returncode == 0, (p.stdout + p.stderr).strip().splitlines()[-1:]


def files(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP]
        for f in fns:
            if f.endswith('.pyc'):
                continue
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = p
    return out


def diff(b, dst):
    s, d = files(os.path.join(SRC, b)), files(os.path.join(dst, b))
    d.pop(NOTE, None)
    ch = [k for k in s if k in d and not filecmp.cmp(s[k], d[k], shallow=False)]
    return ch, [k for k in s if k not in d], [k for k in d if k not in s]


def main(argv):
    cmd = argv[0] if argv and not argv[0].startswith('--') else 'check'
    dst = os.path.abspath(argv[argv.index('--dst') + 1]) if '--dst' in argv else DST
    if cmd == 'sync' and os.path.normcase(dst) == os.path.normcase(DST) and '--stage-b' not in argv:
        print('REFUSED: sync into HZ\\staging is Stage B proper - pass --stage-b when the coordinator says the content is '
              'frozen and the tools are round 17\'s (or --dst <sandbox>). Nothing was changed.')
        return 2
    codes = unit()
    bad = 0
    ok, last = guide_current()
    if not ok:
        print('REFUSED: the guide FG is stale (%s) - run python -B content\\r17\\tools\\gen_fg.py first. Nothing was '
              'changed.' % ' '.join(last))
        return 1
    for b in codes:
        if not os.path.isdir(os.path.join(SRC, b)):
            print('%s: NOT STAGED in content\\r17\\staging' % b)
            bad += 1
            continue
        if cmd == 'sync':
            ch, new, gone = diff(b, dst) if os.path.isdir(os.path.join(dst, b)) else ([], list(files(os.path.join(SRC, b))), [])
            for k in gone:
                os.remove(os.path.join(dst, b, k))
            for k in ch + new:
                t = os.path.join(dst, b, k)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copy2(os.path.join(SRC, b, k), t)
            with open(os.path.join(dst, b, NOTE), 'w', newline='') as f:
                f.write(NOTE_TEXT % (b, b))
            if ch or new or gone:
                print('%s: %d changed, %d new, %d removed' % (b, len(ch), len(new), len(gone)))
        if not os.path.isfile(os.path.join(dst, b, NOTE)):
            bad += 1
            print('%s: no mirror at %s' % (b, os.path.join(dst, b)))
            continue
        ch, new, gone = diff(b, dst)
        if ch or new or gone:
            bad += 1
            print('%s: MIRROR DIFFERS - %d changed, %d missing, %d extra (%s)' % (
                b, len(ch), len(new), len(gone), ', '.join((ch + new + gone)[:4])))
    print('%s %s: %d batches (%s), %d differ' % (cmd, dst, len(codes), ' '.join(codes), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
