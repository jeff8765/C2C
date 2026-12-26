"""Round 11 integration: re-run every batch of the registry on the final plan.

For every batch of content\\r11\\BATCHES_R11.tsv, IN REGISTRY ORDER:
  1. its generator            staging\\<B>\\_work\\gen_<b>.py   (KZ: tools\\gen_kz.py)
  2. tools\\names_r11.py --batch <B>
  3. tools\\validate_r11.py staging\\<B>
  4. its own verifier          staging\\<B>\\_work\\verify_<b>.py (LG: review_tests_lg.py + test_gen_lg.py)
  5. its role scan, where it has one (staging\\<B>\\_work\\role_scan_<b>.py)

Generators run strictly one after the other in registry order (a later generator may read an earlier batch's
output: civics -> thread batches, LG -> stories, KZ -> everything).  The read-only checks (steps 2-5) of the
batches whose generator has run are then done by a small pool of workers.  Every step has a timeout.

One row per batch goes to content\\r11\\review\\INTEGRATION_STATE_R11.tsv (exit codes, last lines, PROVISIONAL /
FALLBACK / LOUD lines); the whole output of each step to content\\r11\\review\\_runs\\<B>.<step>.log.

Long runs are cut into commands of a few minutes (the tool rules): a run is STARTED with --start (new run id), then
the same command without --start CONTINUES it until every batch has a row of the current run.  --budget S stops
taking new work after S seconds (default 480).  Batch codes on the command line restrict the run to them.

    python content\\r11\\review\\run_all_r11.py --start [--budget 480] [B ...]
    python content\\r11\\review\\run_all_r11.py            (continue)
    python content\\r11\\review\\run_all_r11.py --status
"""
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
REVIEW = os.path.join(R11, 'review')
RUNS = os.path.join(REVIEW, '_runs')
STATE = os.path.join(REVIEW, 'INTEGRATION_STATE_R11.tsv')
RUNID = os.path.join(RUNS, '_run_id.txt')
PY = sys.executable
TIMEOUT = {'gen': 300, 'names': 300, 'validate': 900, 'verify': 300, 'role': 300}
WORKERS = 3
COLS = ['batch', 'run', 'gen_rc', 'gen_last', 'names_rc', 'names_last', 'val_rc', 'val_last', 'verify_rc',
        'verify_last', 'role_rc', 'role_last', 'marks', 'seconds']


def registry():
    out = []
    with open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            cells = line.rstrip('\n').split('\t')
            if not cells or not cells[0].strip():
                continue
            status = cells[3] if len(cells) > 3 else ''
            if status.startswith('dropped'):
                continue
            out.append(cells[0].strip())
    return out


def steps_of(b):
    lb = b.lower()
    work = os.path.join(HZ, 'staging', b, '_work')
    gen = os.path.join(HZ, 'tools', 'gen_kz.py') if b == 'KZ' else os.path.join(work, 'gen_%s.py' % lb)
    verify = []
    if b == 'LG':
        verify = [[os.path.join(work, 'review_tests_lg.py'), HZ, os.path.join(RUNS, 'LG.review_tests_py3.txt')],
                  [os.path.join(work, 'test_gen_lg.py'), os.path.join(RUNS, 'lg_gen_scratch')]]
    elif os.path.exists(os.path.join(work, 'verify_%s.py' % lb)):
        verify = [[os.path.join(work, 'verify_%s.py' % lb)]]
    role = os.path.join(work, 'role_scan_%s.py' % lb)
    return {
        'gen': [[PY, gen]] if os.path.exists(gen) else [],
        'names': [[PY, os.path.join(HZ, 'tools', 'names_r11.py'), '--batch', b]],
        'validate': [[PY, os.path.join(HZ, 'tools', 'validate_r11.py'), os.path.join(HZ, 'staging', b)]],
        'verify': [[PY] + v for v in verify],
        'role': [[PY, role]] if os.path.exists(role) else [],
    }


MARK = re.compile(r'PROVISIONAL|FALLBACK|LOUD|REFUSED|Traceback', re.I)


def run(cmds, step, b):
    """Run the commands of one step; return (rc, last line, marks, text)."""
    if not cmds:
        return '-', '(none)', [], ''
    rcs, lasts, marks, texts = [], [], [], []
    for cmd in cmds:
        t0 = time.time()
        try:
            p = subprocess.run(cmd, cwd=os.path.dirname(cmd[1]) if step in ('gen', 'verify', 'role') else HZ,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT[step],
                               env=dict(os.environ, PYTHONIOENCODING='utf-8'))
            text = p.stdout.decode('utf-8', 'replace')
            rc = str(p.returncode)
        except subprocess.TimeoutExpired as e:
            text = (e.stdout or b'').decode('utf-8', 'replace') + '\nTIMEOUT after %d s' % TIMEOUT[step]
            rc = 'TIMEOUT'
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        last = lines[-1] if lines else '(no output)'
        rcs.append(rc)
        lasts.append(last[:300])
        for l in lines:
            if MARK.search(l) and not re.search(r'no PROVISIONAL|PROVISIONAL: 0|0 PROVISIONAL|LOUD: 0', l, re.I):
                marks.append('%s: %s' % (step, l[:200]))
        texts.append('$ %s\n(cwd rule %s, %.1f s, rc %s)\n%s\n' % (' '.join(cmd), step, time.time() - t0, rc, text))
    with open(os.path.join(RUNS, '%s.%s.log' % (b, step)), 'w', encoding='utf-8') as f:
        f.write('\n'.join(texts))
    return '/'.join(rcs), ' | '.join(lasts), marks, '\n'.join(texts)


def read_state():
    rows = {}
    if os.path.exists(STATE):
        with open(STATE, encoding='utf-8') as f:
            head = next(f).rstrip('\n').split('\t')
            for line in f:
                cells = line.rstrip('\n').split('\t')
                rows[cells[0]] = dict(zip(head, cells))
    return rows


def write_state(rows, order):
    with open(STATE + '.tmp', 'w', encoding='utf-8') as f:
        f.write('\t'.join(COLS) + '\n')
        for b in order:
            if b in rows:
                f.write('\t'.join(str(rows[b].get(c, '')).replace('\t', ' ') for c in COLS) + '\n')
    os.replace(STATE + '.tmp', STATE)


def checks(b):
    t0 = time.time()
    st = steps_of(b)
    row = {}
    marks = []
    for step, key in (('names', 'names'), ('validate', 'val'), ('role', 'role'), ('verify', 'verify')):   # role scan first: unit verifiers check its age
        rc, last, m, _ = run(st[step], step, b)
        row[key + '_rc'], row[key + '_last'] = rc, last
        marks += m
    return row, marks, time.time() - t0


def main(argv):
    os.makedirs(RUNS, exist_ok=True)
    order = registry()
    if '--status' in argv:
        rows = read_state()
        rid = open(RUNID).read().strip() if os.path.exists(RUNID) else '?'
        done = [b for b in order if rows.get(b, {}).get('run') == rid]
        print('run %s: %d of %d batches done; left: %s' % (rid, len(done), len(order),
                                                            ' '.join(b for b in order if b not in done)))
        return 0
    budget = 480.0
    if '--budget' in argv:
        budget = float(argv[argv.index('--budget') + 1])
    want = [a for a in argv if re.fullmatch(r'[A-Z]{2}', a)]
    if '--start' in argv or not os.path.exists(RUNID):
        rid = time.strftime('%Y%m%d-%H%M%S')
        with open(RUNID, 'w') as f:
            f.write(rid + '\n')
        with open(os.path.join(RUNS, '_scope.txt'), 'w') as f:
            f.write(' '.join(want) + '\n')
    rid = open(RUNID).read().strip()
    scope = open(os.path.join(RUNS, '_scope.txt')).read().split() if os.path.exists(os.path.join(RUNS, '_scope.txt')) else []
    todo_all = [b for b in order if (not scope or b in scope)]
    rows = read_state()
    if '--redo-timeouts' in argv:      # checks that timed out are done again (their generator ran in this run)
        for b, r in rows.items():
            if r.get('run') == rid and 'TIMEOUT' in ''.join(r.get(c, '') for c in COLS if c.endswith('_rc')):
                r['run'] = rid + '-gen'
    gen_done_file = os.path.join(RUNS, '_gen_done_%s.txt' % rid)
    gen_done = set(open(gen_done_file).read().split()) if os.path.exists(gen_done_file) else set()
    t_start = time.time()
    pool = ThreadPoolExecutor(max_workers=WORKERS)
    futures = {}
    pending_gen = {}
    # batches whose generator ran in an earlier command of this run but whose checks did not finish
    for b in todo_all:
        if b in gen_done and rows.get(b, {}).get('run') != rid:
            pending_gen[b] = rows.get(b, {}) if rows.get(b, {}).get('run') == rid + '-gen' else None
    # 1. generators, in order, one at a time; checks start as soon as a batch's generator is done
    for b in todo_all:
        if b in gen_done:
            continue
        if time.time() - t_start > budget:
            break
        rc, last, marks, _ = run(steps_of(b)['gen'], 'gen', b)
        rows[b] = {'batch': b, 'run': rid + '-gen', 'gen_rc': rc, 'gen_last': last, 'marks': ' ; '.join(marks)}
        gen_done.add(b)
        with open(gen_done_file, 'w') as f:
            f.write(' '.join(sorted(gen_done)))
        write_state(rows, order)
        print('gen %s rc %s: %s' % (b, rc, last[:120]), flush=True)
    # 2. checks of every batch whose generator ran in this run and that has no finished row; a rolling pool that
    #    takes no new batch once the budget is spent (a started batch always finishes: at most one step timeout more)
    queue = [b for b in todo_all if b in gen_done and rows.get(b, {}).get('run') != rid]
    running = {}
    finished = []
    while queue or running:
        while queue and len(running) < WORKERS and time.time() - t_start < budget:
            b = queue.pop(0)
            running[b] = pool.submit(checks, b)
        if not running:
            break
        time.sleep(1)
        for b in [x for x in running if running[x].done()]:
            futures[b] = running.pop(b)
            finished.append(b)
            row, marks, secs = futures[b].result()
            base = rows.get(b, {'batch': b})
            old_marks = [m for m in base.get('marks', '').split(' ; ') if m.startswith('gen:')]
            base.update(row)
            base['run'] = rid
            base['marks'] = ' ; '.join(old_marks + marks)[:2000]
            base['seconds'] = '%.0f' % secs
            rows[b] = base
            write_state(rows, order)
            print('chk %s names %s val %s | %s | verify %s | role %s  (%.0f s)' % (
                b, row['names_rc'], row['val_rc'], row['val_last'][:60], row['verify_rc'], row['role_rc'], secs),
                flush=True)
    pool.shutdown()
    left = [b for b in todo_all if rows.get(b, {}).get('run') != rid]
    print('run %s: %d left%s' % (rid, len(left), (': ' + ' '.join(left)) if left else ' - DONE'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
