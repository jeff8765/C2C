"""Round 15 staging mirror (r14-tools, 2026-12-06; round 14's sync_staging_r14.py for the round-15 unit).

    python -B sync_staging_r15.py check  [--dst <staging root>]   exit 1 when <dst>\\<B> differs from content\\r15\\staging\\<B>
    python -B sync_staging_r15.py sync   [--dst <staging root>]   make every <dst>\\<B> an exact copy (+ MIRROR_R15.txt)

<dst> defaults to HZ\\staging (Stage B proper ONLY - never before "CONTENT FROZEN" and the coordinator's go); the Stage B
preparation passes its sandbox (--dst content\\r15\\tools\\_stageb\\sbx\\HZ\\staging). The unit = the eight codes of
BATCHES_R15.tsv that stage game files (LV LO LT LH LW LK LS LP); LI (pictures) stages none and has no mirror.
The authors' tree content\\r15\\staging stays THE source (generators find the round's tools by their own position);
the shared tools read the mirror as for every earlier round. Edit there, then sync. `_work` is mirrored too (LV's
blocks_LV.md, the core-patch payload, sits there), __pycache__ / *.pyc are not.
"""
import filecmp
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R15))
SRC = os.path.join(R15, 'staging')
DST = os.path.join(HZ, 'staging')
NOTE = 'MIRROR_R15.txt'
SKIP = {'__pycache__'}
NOT_STAGED_GROUPS = ('pictures', 'probe')
sys.path.insert(0, HERE)
import hz_r15  # noqa: E402

NOTE_TEXT = ('This folder is a MIRROR of content\\r15\\staging\\%s, made by content\\r15\\tools\\sync_staging_r15.py sync.\r\n'
             'Never edit or run a generator here: edit in content\\r15\\staging\\%s, run its generator there, then sync.\r\n')


def unit():
    reg = hz_r15.load_registry()[0]
    return [c for c, v in reg.items() if c != hz_r15.PROBE_CODE and v['group'] not in NOT_STAGED_GROUPS]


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
              'frozen and the tools are round 15\'s (or --dst <sandbox>). Nothing was changed.')
        return 2
    codes = unit()
    bad = 0
    for b in codes:
        if not os.path.isdir(os.path.join(SRC, b)):
            print('%s: NOT STAGED in content\\r15\\staging' % b)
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
