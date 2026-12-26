"""Round 14 staging mirror (r14-tools, Stage B proper, 2026-12-06).

    python -B sync_staging_r14.py check      exit 1 when HZ\\staging\\<B> differs from content\\r14\\staging\\<B> (any of the 41)
    python -B sync_staging_r14.py sync       make every HZ\\staging\\<B> an exact copy of content\\r14\\staging\\<B>

Why a mirror and not a move: every round-14 generator finds the round's tools by its own position
(`R14 = HERE\\..\\..\\..`), so the authors' tree content\\r14\\staging stays THE source (generators, reviewers run
there). The shared tools (integrate gather, test_stage, build_art) read HZ\\staging\\<B>, as for every earlier round;
that folder is a byte-exact copy made here (__pycache__ left out) plus one file MIRROR_R14.txt. assemble.py's round-14
block refuses to gather while `check` fails. Edit in content\\r14\\staging, then `sync`.
"""
import filecmp, os, shutil, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R14))
SRC = os.path.join(R14, 'staging')
DST = os.path.join(HZ, 'staging')
NOTE = 'MIRROR_R14.txt'
SKIP = {'__pycache__'}
sys.path.insert(0, HERE)
import hz_r14  # noqa: E402

NOTE_TEXT = ('This folder is a MIRROR of content\\r14\\staging\\%s, made by content\\r14\\tools\\sync_staging_r14.py sync.\r\n'
             'Never edit or run a generator here: edit in content\\r14\\staging\\%s, run its generator there, then sync.\r\n')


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


def diff(b):
    s, d = files(os.path.join(SRC, b)), files(os.path.join(DST, b))
    d.pop(NOTE, None)
    ch = [k for k in s if k in d and not filecmp.cmp(s[k], d[k], shallow=False)]
    return ch, [k for k in s if k not in d], [k for k in d if k not in s]


def main(cmd):
    codes = [c for c, v in hz_r14.load_registry()[0].items() if c != hz_r14.PROBE_CODE and v['status'] != 'reserved']
    bad = 0
    for b in codes:
        if not os.path.isdir(os.path.join(SRC, b)):
            print('%s: NOT STAGED in content\\r14\\staging' % b)
            bad += 1
            continue
        if cmd == 'sync':
            ch, new, gone = diff(b) if os.path.isdir(os.path.join(DST, b)) else ([], list(files(os.path.join(SRC, b))), [])
            for k in gone:
                os.remove(os.path.join(DST, b, k))
            for k in ch + new:
                t = os.path.join(DST, b, k)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copy2(os.path.join(SRC, b, k), t)
            with open(os.path.join(DST, b, NOTE), 'w', newline='') as f:
                f.write(NOTE_TEXT % (b, b))
            if ch or new or gone:
                print('%s: %d changed, %d new, %d removed' % (b, len(ch), len(new), len(gone)))
        ch, new, gone = diff(b)
        if ch or new or gone:
            bad += 1
            print('%s: MIRROR DIFFERS - %d changed, %d missing, %d extra (%s)' % (
                b, len(ch), len(new), len(gone), ', '.join((ch + new + gone)[:4])))
    print('%s: %d batches, %d differ' % (cmd, len(codes), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else 'check'))
