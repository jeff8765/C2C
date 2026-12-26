# -*- coding: utf-8 -*-
"""The accepted re-homes applied to a COPY of the staging folder: what changes, and what the validator says before
and after.  The real staging folder and content\\r7 are not touched.

    python tools\\rehome_dryrun.py [work folder] [--keep] [--jobs N]

1. copies HorizonsDev\\staging and the plan files (with content\\r7\\rehome_accepted.tsv) into the work folder
   (default %TEMP%\\hz_rehome_dryrun; about 150 MB; deleted at the end unless --keep);
2. validates every batch the re-homes can reach - the thread batches (their rehome tables), TX, and every earlier
   batch that holds a Type of the pack named in the table;
3. `rehome_apply.py apply` on the copy: the merge files, the marked lines, the ledger;
4. validates the same batches again: no batch may gain an ERROR; the only new warnings allowed are "re-homed ...
   keeps its iCost" (one per building of the pack that moved);
5. `apply` again: 0 changes;  6. `revert`: every file byte-identical to the copy taken in step 1.

Prints one line per step and per batch that changed; exit code 1 if anything is not as described.
"""
import collections
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import hz_r7  # noqa: E402

APPLY = os.path.join(HERE, 'rehome_apply.py')
VALIDATE = os.path.join(HERE, 'hz_validate.py')
PLAN_FILES = ('TECH_PLAN_R7.tsv', 'TECH_PLAN_R7_draft.tsv', 'TECH_RENAMES_R7.tsv', 'tech_graph.tsv', 'cost_columns.tsv',
              'CIVICS_PLAN_R7.tsv', 'names_existing_r7.tsv', 'rehome_accepted.tsv')
KEEPS_COST = re.compile(r're-homed by tools/rehome_apply.py from \S+ to \S+: the building keeps its iCost')


def tree(root):
    out = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(base, f)
            out[os.path.relpath(p, root)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    jobs = 3
    if '--jobs' in argv:
        jobs = int(argv[argv.index('--jobs') + 1])
        args = [a for a in args if a != argv[argv.index('--jobs') + 1]]
    work = os.path.abspath(args[0]) if args else os.path.join(tempfile.gettempdir(), 'hz_rehome_dryrun')
    stg, r7 = os.path.join(work, 'staging'), os.path.join(work, 'r7')
    if not os.path.exists(hz_r7.REHOME_ACCEPTED):
        print('content\\r7\\rehome_accepted.tsv does not exist (python tools\\build_rehome_accepted.py)')
        return 1
    if os.path.isdir(work):
        shutil.rmtree(work)
    shutil.copytree(os.path.join(HZ, 'staging'), stg)
    os.makedirs(os.path.join(r7, 'weave'))
    for f in PLAN_FILES:
        if os.path.exists(os.path.join(hz_r7.R7, f)):
            shutil.copy(os.path.join(hz_r7.R7, f), os.path.join(r7, f))
    shutil.copy(hz_r7.COLUMNS, os.path.join(r7, 'weave', 'columns.tsv'))
    # a copy of staging that already holds an applied state is taken back first, so that "before" is the plain state
    env = dict(os.environ)
    env['HZ_STAGING'] = stg
    env['HZ_R7_DIR'] = r7

    def run(tool, *a):
        for attempt in range(6):
            p = subprocess.run([sys.executable, tool] + list(a), cwd=HZ, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding='utf-8', errors='replace')
            if 'MemoryError' not in p.stdout:
                break
            time.sleep(15)
        return p.returncode, p.stdout

    rc, out = run(APPLY, 'revert')
    already = [l for l in out.splitlines() if l.startswith(('restored', 'deleted'))]
    if already:
        print('note: the staging folder already held applied re-homes (%d lines / files); the copy was reverted first' % len(already))
    before = tree(stg)
    bad = 0
    # ---- which batches: the threads, TX, and the earlier batches that hold a Type of the pack named in the table
    head, rows = hz_r7.read_tsv(os.path.join(r7, 'rehome_accepted.tsv'))
    rc, out = run(APPLY, 'check')
    own_batches = sorted(set(re.findall(r'\[staging\\([A-Z][A-Z])\\', out)))
    count_line = [l for l in out.splitlines() if re.match(r'\d+ rows: ', l)]
    together = [l for l in out.splitlines() if l.startswith('TOGETHER')]
    refused = [l for l in out.splitlines() if l.startswith('REFUSED')]
    print('check:   %s' % (count_line[0] if count_line else '(no count line)'))
    for l in together:
        print('         %s' % l[:230])
    for l in refused:
        print('         %s' % l[:230])
        bad += 1
    targets = [b for b in hz_r7.THREADS if os.path.isdir(os.path.join(stg, b))] + [hz_r7.WEAVE_BATCH] + own_batches

    def validate(b):
        rc, out = run(VALIDATE, os.path.join(stg, b), '--no-weave')
        m = re.search(r'ERRORS: (\d+)\s+WARNINGS: (\d+)', out)
        lines = collections.Counter(l.strip() for l in out.splitlines() if l.startswith(('  ERROR', '  WARN')))
        return (int(m.group(1)), int(m.group(2))) if m else (None, None), lines

    def validate_all():
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            return dict(zip(targets, pool.map(validate, targets)))

    v0 = validate_all()
    print('before:  %d batches validated (%d threads, TX, %d earlier batches with a Type of the pack in the table: %s); errors %d, warnings %d'
          % (len(targets), len(targets) - 1 - len(own_batches), len(own_batches), ' '.join(own_batches),
             sum(v[0][0] or 0 for v in v0.values()), sum(v[0][1] or 0 for v in v0.values())))
    # ---- apply
    rc, out = run(APPLY, 'apply')
    after = tree(stg)
    changed = sorted(k for k in after if after[k] != before.get(k))
    wrote = [l for l in out.splitlines() if l.startswith(('wrote', 'edited', 'restored', 'deleted', 'STOPPED'))]
    print('apply:   exit %d; %d files changed: %d written, %d lines edited in the pack\'s own XML'
          % (rc, len(changed), sum(1 for l in wrote if l.startswith('wrote')), sum(1 for l in wrote if l.startswith('edited'))))
    for l in wrote:
        if l.startswith(('wrote', 'STOPPED')):
            print('         %s' % l[:200])
    if rc != 0:
        bad += 1
    v1 = validate_all()
    new_err = new_warn = cost_warn = 0
    for b in targets:
        (e0, w0), l0 = v0[b]
        (e1, w1), l1 = v1[b]
        gained = l1 - l0
        lost = l0 - l1
        ge = [l for l in gained.elements() if l.startswith('ERROR')]
        gw = [l for l in gained.elements() if l.startswith('WARN')]
        ok_w = [l for l in gw if KEEPS_COST.search(l)]
        other_w = [l for l in gw if not KEEPS_COST.search(l)]
        new_err += len(ge)
        new_warn += len(other_w)
        cost_warn += len(ok_w)
        if e1 is None or ge or other_w or lost or (e0, w0) != (e1, w1):
            print('         %s: errors %s -> %s, warnings %s -> %s%s' % (b, e0, e1, w0, w1, '   NO SUMMARY' if e1 is None else ''))
            for l in ge + other_w:
                print('            + %s' % l[:260])
            for l in list(lost.elements())[:6]:
                print('            - %s' % l[:260])
        if e1 is None:
            bad += 1
    print('after:   new errors %d; new warnings %d of the kind "keeps its iCost", %d others; errors %d, warnings %d in all'
          % (new_err, cost_warn, new_warn, sum(v[0][0] or 0 for v in v1.values()), sum(v[0][1] or 0 for v in v1.values())))
    bad += new_err + new_warn
    # ---- apply again, revert
    rc, out = run(APPLY, 'apply')
    again = re.search(r'apply: (\d+) file change', out)
    same = tree(stg) == after
    print('again:   %s; the tree is %s' % (again.group(0) if again else 'no apply line', 'identical' if same else 'DIFFERENT'))
    if not again or again.group(1) != '0' or not same:
        bad += 1
    rc, out = run(APPLY, 'revert')
    end = tree(stg)
    left = sorted(k for k in end if k not in before)
    diff = sorted(k for k in before if before[k] != end.get(k))
    print('revert:  exit %d; %d files, %d differ from the copy taken before, %d left behind%s'
          % (rc, len(end), len(diff), len(left), (' (%s)' % ', '.join((diff + left)[:5])) if diff or left else ''))
    if rc != 0 or diff or left:
        bad += 1
    print('dry run of %d accepted rows: %s' % (len(rows), 'as described, nothing unexpected' if not bad else '%d thing(s) NOT as described' % bad))
    if '--keep' not in argv:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
