# -*- coding: utf-8 -*-
"""Validate every staged round-8 batch and write the one-page table VALIDATE_ALL_R8.md.

    python validate_all_r8.py [--from <folder of saved outputs <B>.txt>]

Each batch runs as its own `validate_r8.py staging\\<B>` process (about 20-40 s each); --from reuses outputs saved
earlier. Every remaining ERROR is classed: "batch" (the batch's own content), "waits for <B>" (a Type, hook or station
another batch has not staged yet), "plan" (a name or Type fixed by the plan / coordinator).
"""
import collections
import io
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r8  # noqa: E402

OUT = os.path.join(hz_r8.R8, 'tools_wip', 'VALIDATE_ALL_R8.md')


def classify(msg):
    if 'hzCrescendo' in msg or 'hzFilter' in msg:
        return 'waits for DA (Python hook)'
    m = re.search(r'none of the stations of batch ([A-Z]{2})', msg)
    if m:
        return 'waits for %s (stations)' % m.group(1)
    if 'is already used in the mod by' in msg and 'CIVIC_' in msg:
        return 'plan (civics plan name)'
    m = re.search(r'unknown (?:identifier|building|tech) (\w+)', msg)
    if m:
        return 'unknown Type %s: batch, or a batch not staged yet' % m.group(1)
    return 'batch'


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    src = argv[argv.index('--from') + 1] if '--from' in argv else None
    batches = [b for b in hz_r8.R8_BATCHES if os.path.isdir(os.path.join(hz_r8.STAGING, b))]
    rows = []
    for b in batches:
        if src and os.path.exists(os.path.join(src, b + '.txt')):
            raw = open(os.path.join(src, b + '.txt'), 'rb').read()
            enc = 'utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8'   # PowerShell '>' writes UTF-16
            out = raw.decode(enc, errors='replace')
        else:
            p = subprocess.run([sys.executable, os.path.join(HERE, 'validate_r8.py'), os.path.join(hz_r8.STAGING, b)],
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
            out = p.stdout + p.stderr
        m = re.search(r'ERRORS: (\d+)\s+WARNINGS: (\d+)', out)
        crash = 'Traceback' in out
        e, w = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        files = re.search(r'^files: (\d+)', out, re.M)
        errs = [l.strip() for l in out.splitlines() if re.match(r'^\s+ERROR ', l)]
        classes = collections.Counter(classify(x) for x in errs)
        rows.append((b, files.group(1) if files else '0', e, w, crash, classes, errs))
        print('%s errors %s warnings %s%s' % (b, e, w, ' CRASH' if crash else ''))
    with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# validate_r8 over every staged round-8 batch\n\n')
        f.write('Written by `tools\\validate_all_r8.py` on %s. Tool errors (crashes): %d. '
                'Rule list: `VALIDATOR_R8.md`.\n\n' % (time.strftime('%Y-%m-%d %H:%M'), sum(1 for r in rows if r[4])))
        f.write('| batch | files | errors | warnings | remaining errors: whose fault |\n|---|---|---|---|---|\n')
        for b, nf, e, w, crash, classes, errs in rows:
            why = '; '.join('%d %s' % (n, c) for c, n in classes.most_common()) if errs else ''
            f.write('| %s | %s | %s | %s | %s |\n' % (b, nf, 'CRASH' if crash else e, w, why))
        f.write('\nErrors in full (first 3 per batch):\n\n')
        for b, nf, e, w, crash, classes, errs in rows:
            for x in errs[:3]:
                f.write('* %s: %s\n' % (b, x[:300].replace('|', '/')))
    print('wrote %s' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
