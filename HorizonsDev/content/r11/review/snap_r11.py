"""Snapshot the text files of every round-11 staged batch (xml, tsv, py, md, json, txt), or diff a snapshot
against the staging tree now.

    python content\\r11\\review\\snap_r11.py take <name>
    python content\\r11\\review\\snap_r11.py diff <name> [B ...]     -> changed / new / gone files per batch
"""
import hashlib
import os
import shutil
import sys

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
SNAP = os.path.join(R11, 'review', '_snap')
EXT = ('.xml', '.tsv', '.py', '.md', '.json', '.txt')


def batches():
    out = []
    with open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            c = line.rstrip('\n').split('\t')
            if c and c[0].strip() and not (len(c) > 3 and c[3].startswith('dropped')):
                out.append(c[0].strip())
    return out


def files(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('__pycache__', 'pre_review') and not x.startswith('_snap')]
        for f in fs:
            if f.lower().endswith(EXT):
                p = os.path.join(d, f)
                yield os.path.relpath(p, root)


def h(p):
    with open(p, 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()


def main(argv):
    cmd, name = argv[0], argv[1]
    want = argv[2:] or batches()
    dst = os.path.join(SNAP, name)
    if cmd == 'take':
        n = 0
        for b in want:
            src = os.path.join(HZ, 'staging', b)
            for rel in files(src):
                t = os.path.join(dst, b, rel)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copy2(os.path.join(src, rel), t)
                n += 1
        print('snapshot %s: %d files of %d batches' % (name, n, len(want)))
    else:
        tot = 0
        for b in want:
            a, s = os.path.join(dst, b), os.path.join(HZ, 'staging', b)
            fa = set(files(a)) if os.path.isdir(a) else set()
            fs = set(files(s))
            ch = sorted(r for r in fa & fs if h(os.path.join(a, r)) != h(os.path.join(s, r)))
            new, gone = sorted(fs - fa), sorted(fa - fs)
            if ch or new or gone:
                tot += 1
                print('%s: changed %d %s%s%s' % (b, len(ch), ' '.join(ch)[:400],
                                                  ('  NEW ' + ' '.join(new)[:200]) if new else '',
                                                  ('  GONE ' + ' '.join(gone)[:200]) if gone else ''))
        print('batches with differences: %d' % tot)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
