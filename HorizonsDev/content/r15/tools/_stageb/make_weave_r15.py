"""Make the tech weave GENERATION R15 (r14-tools, round 15 Stage B preparation, 2026-12-06).

    python -B make_weave_r15.py [--real]

Default (DRY RUN): writes content\\r15\\weave_out\\wv\\ (weave\\ + the two registries the carried conf reads by its
own position: r11\\BATCHES_R11.tsv, BATCHES_R14.tsv) and the staging view wv\\_staging_view (author tables + text
batches' GameText of HZ\\staging, rounds 7-14, + content\\r15\\staging\\LT). The module header says DRY-RUN CANDIDATE.
--real (Stage B proper, after "CONTENT FROZEN" and with the tools round 15's): writes content\\r15\\weave\\ (the
generation of record, as round 14's content\\r14\\weave), header without the dry-run mark. Refuses when the target's
out\\ exists. Never touches content\\r14 or anything outside content\\r15.

The copy is content\\r14\\weave (the INSTALLED generation r14) with:
  * r14_frozen\\ = THE freeze of round 15: content\\r14\\TECH_PLAN_R14.tsv as installed (sha256 = plan_sha256 of
    content\\r14\\weave\\out\\core_patch_techs.json, the live patch; the live TX module = content\\r14\\weave\\out) and
    content\\r14\\weave\\columns.tsv (rounds 7 + 8 + 11 + 14), + the live patch / amendments / pruned for the record;
  * weave_src_r12.py (the module name build imports) reading r15_rows.py: the planner's rows
    (content\\r15\\plan\\_work\\wv\\r14x\\weave\\r15_rows.py) with slot = the LIVE column (planner: live - 7);
  * a GENERATION R15 block at the end of weave_conf.py: rounds 7, 8, 11, 12, 14 frozen, current 15, cut-off 170
    (nothing before live column 171), NO new column, arrow limit 3, amendments by round 15 accepted (R7_AMEND_ROUNDS
    gains 15), LT a text batch.
"""
import hashlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.normpath(os.path.join(HERE, '..', '..'))
C = os.path.dirname(R15)
HZ = os.path.dirname(C)
R14 = os.path.join(C, 'r14')
SRC = os.path.join(R14, 'weave')
REAL = '--real' in sys.argv
BASE = R15 if REAL else os.path.join(R15, 'weave_out', 'wv')
DST = os.path.join(BASE, 'weave')
PLANNER_ROWS = os.path.join(R15, 'plan', '_work', 'wv', 'r14x', 'weave', 'r15_rows.py')
SKIP = {'out', '__pycache__', '_verify', 'pics', '_regress_r11'}
SKIP_FILES = ('_last.txt', 'verify_stdout.txt', 'deviations_r14.tsv', 'pruned_ands_r14.tsv', 'amendments_r14.tsv',
              'changes_existing.tsv', 'grid_after.tsv', 'columns.tsv', 'r14_rows.py')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


CONF_BLOCK = r'''

# ==== GENERATION R15 (r14-tools, round 15 "The Long Voyages", 2026-12-06; made by
#      content\r15\tools\_stageb\make_weave_r15.py from content\r14\weave) ============================================
# THE freeze of round 15 = the installed generation r14: content\r14\TECH_PLAN_R14.tsv (rounds 7 + 8 + 11 + 12 + 14;
# sha256 below = plan_sha256 of the live content\r14\weave\out\core_patch_techs.json) and its columns
# (content\r14\weave\columns.tsv). Round 15's nine rows come from weave_src_r12.py, which reads r15_rows.py. Round 14's
# rows are FROZEN now: only x_new may move (it does not: round 15 inserts no column) and an AND list may gain a round-15
# Type (an amendment). The names *_R12 below are the carried code's names for "the current round".
R15 = os.path.normpath(os.path.join(HERE, %(up)s))                      # HorizonsDev\content\r15
MOD = os.path.normpath(os.path.join(R15, '..', '..', '..'))
R14_DIR = os.path.join(os.path.dirname(R15), 'r14')
R14_FROZEN = os.path.join(HERE, 'r14_frozen')
PREV_PLAN_FROZEN = os.path.join(R14_FROZEN, 'TECH_PLAN_R14.tsv')
PREV_COLUMNS_FROZEN = os.path.join(R14_FROZEN, 'columns_R14.tsv')
PREV_PLAN_SHA256 = '%(plan_sha)s'
PREV_COLUMNS_SHA256 = '%(cols_sha)s'
R8_PLAN_FROZEN = PREV_PLAN_FROZEN
R8_COLUMNS_FROZEN = PREV_COLUMNS_FROZEN
ROUNDS = (7, 8, 11, 12, 14, 15)
FROZEN_ROUNDS = (7, 8, 11, 12, 14)
R7_AMEND_ROUNDS = (12, 14, 15)      # round-7 rows: AND Types appended by rounds 12 / 14 (installed) or 15 are amendments
CURRENT_ROUND = 15
CUTOFF_COL = 170                     # DECISIONS_R15 4: nothing of round 15 before live column 171
MAX_ARROW_R12 = 3                    # the CURRENT round's arrow limit (rounds 12 and 14 kept 3 too)
R12_NEW_COLUMNS = False              # round 15 inserts NO column: every technology takes a free cell of the live grid
R11_COLUMNS_AT_ERA_ENDS = True
INSTALLED_ICONS_SIDE_EFFECT = True
PLAN = os.path.join(%(plan_dir)s, 'TECH_PLAN_R15.tsv')
PLAN_NAME = os.path.basename(PLAN)
REPORT = os.path.join(WORK, 'TECH_WEAVE_REPORT_R15.md')
DEVIATIONS_R12 = os.path.join(WORK, 'deviations_r15.tsv')
PRUNED_R12 = os.path.join(WORK, 'pruned_ands_r15.tsv')
AMENDMENTS_R12 = os.path.join(WORK, 'amendments_r15.tsv')
STAGING_VIEW = os.path.join(os.path.dirname(HERE), '_staging_view')
R15_THREADS = ('LT',)
R15_TEXT_BATCHES = R15_THREADS


def is_text_batch(name):
    if len(name) == 2 and name.startswith('T'):
        return True
    return (name in R8_TEXT_BATCHES or name in R11_TEXT_BATCHES or name in R12_TEXT_BATCHES or name in R14_TEXT_BATCHES
            or name in R15_TEXT_BATCHES)


MODULE_HEADER = ('<!-- %(mark)sHorizons module, batch TX (round 7 Tapestry + round 8 Crescendo + round 11 Grandeur + '
                 'round 12 Worldwright + round 14 Cavalcade + round 15 The Long Voyages): the %%d '
                 'technologies of the tech weave. Grid cell, era, cost and prerequisites come from '
                 'HorizonsDev/content/r15/TECH_PLAN_R15.tsv; advisor, flavours and effect from the threads\' '
                 'techs_<thread>.tsv. The changes to existing techs are NOT here: they are made by '
                 'apply_core_patch_techs.py, and the two belong together (install and remove them in one step). '
                 'COST_FACTOR %%s. Generated by HorizonsDev/content/r15/weave/techweave.py emit; do not edit by hand. -->')
PATCH_ABOUT = ('Round 7 + round 8 + round 11 + round 12 + round 14 + round 15 tech weave: old and new iGridX / OrPreReqs / '
               'AndPreReqs of every existing ENABLED tech that changes. Written by techweave.py emit; read by '
               'apply_core_patch_techs.py beside it.')
'''

SRC_R15 = r'''# -*- coding: utf-8 -*-
"""weave_src_r12.py - GENERATION R15: the module `techweave.py build` imports for "the current round". Round 14's
rows are FROZEN in r14_frozen\\TECH_PLAN_R14.tsv. The current round's rows are round 15's nine technologies (no new
column), read from r15_rows.py (the planner's rows, slot = the LIVE column of generation r14)."""
import os as _os
import sys as _sys

COLUMNS = []
PRUNE_IMPLIED_ANDS = True
NEW = []


def N(type_, x, row, or_, and_=(), to=(), name=None, era=None, note='', thread='LT', dev=None, leaf=False):
    NEW.append({'type': type_, 'slot': (x if isinstance(x, str) else int(x)), 'y': row,
                'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import r15_rows as _r15     # noqa: E402
_r15.add(N, COLUMNS)
'''


def rows_live():
    """The planner's r15_rows.py with every slot + 7 (its slots are generation-r12 columns: live 171-188 = 164-181),
    checked against plan\\techs_r15.tsv col_live."""
    s = open(PLANNER_ROWS, encoding='utf-8').read()
    plan = {}
    for ln in open(os.path.join(R15, 'plan', 'techs_r15.tsv'), encoding='utf-8').read().splitlines()[1:]:
        f = ln.split('\t')
        if len(f) > 9 and f[1].startswith('TECH_'):
            plan[f[2]] = int(f[8])
    out, n = [], 0
    for ln in s.splitlines():
        m = re.match(r'^(LT\|[^|]+\|[A-Z]+\|)(\d+)(\|.*)$', ln)
        if m:
            name = m.group(1).split('|')[1]
            x = int(m.group(2)) + 7
            if plan.get(name) != x:
                raise SystemExit('r15_rows: %s slot %d + 7 = %d, plan col_live %s' % (name, int(m.group(2)), x, plan.get(name)))
            ln = '%s%d%s' % (m.group(1), x, m.group(3))
            n += 1
        out.append(ln)
    if n != len(plan) or n != 9:
        raise SystemExit('r15_rows: %d rows, plan %d' % (n, len(plan)))
    s = '\n'.join(out) + '\n'
    s = s.replace('slot = a column of the layout this generation is built on (generation r12): live column (generation r14) '
                  'minus 7 for\nlive columns 171-188.', 'slot = the LIVE column (generation r14; round 15 inserts no column) - '
                  'made from the planner\'s\ncopy (live minus 7) by content\\r15\\tools\\_stageb\\make_weave_r15.py.')
    return s


def view():
    """The read-only staging view emit / verify read (--staging=): author tables + text batches' GameText."""
    sys.path.insert(0, DST)
    import weave_conf as conf
    v = conf.STAGING_VIEW
    if os.path.isdir(v):
        shutil.rmtree(v)
    os.makedirs(v)
    seen, n_tab, n_txt = {}, 0, 0
    for src in (os.path.join(HZ, 'staging'), os.path.join(R15, 'staging')):
        for b in sorted(os.listdir(src)):
            if not re.match(r'^[A-Z]{2}$', b) or not os.path.isdir(os.path.join(src, b)):
                continue
            if b in seen:
                raise SystemExit('batch %s in both %s and %s' % (b, seen[b], src))
            seen[b] = src
            tab = os.path.join(src, b, 'techs_%s.tsv' % b)
            if os.path.isfile(tab):
                os.makedirs(os.path.join(v, b), exist_ok=True)
                shutil.copyfile(tab, os.path.join(v, b, 'techs_%s.tsv' % b))
                n_tab += 1
            gt = os.path.join(src, b, 'XML', 'GameText')
            if conf.is_text_batch(b) and os.path.isdir(gt):
                shutil.copytree(gt, os.path.join(v, b, 'XML', 'GameText'))
                n_txt += 1
    print('view %s: %d author tables, %d GameText trees from %d batches' % (v, n_tab, n_txt, len(seen)))


def main():
    if os.path.isdir(os.path.join(DST, 'out')):
        raise SystemExit('%s\\out exists - remove the folder first (nothing changed)' % DST)
    plan14 = os.path.join(R14, 'TECH_PLAN_R14.tsv')
    live = json.load(open(os.path.join(SRC, 'out', 'core_patch_techs.json'), encoding='utf-8'))
    if live.get('plan_sha256') != sha(plan14):
        raise SystemExit('content\\r14\\TECH_PLAN_R14.tsv is not the plan of content\\r14\\weave\\out - no freeze possible')
    tx_live = os.path.join(os.path.dirname(HZ), 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
    if sha(tx_live) != sha(os.path.join(SRC, 'out', 'Horizons_TX_CIV4TechInfos.xml')):
        raise SystemExit('the installed TX module is not content\\r14\\weave\\out - the game is not generation r14')
    if os.path.isdir(DST):
        shutil.rmtree(DST)
    for dp, dns, fns in os.walk(SRC):
        dns[:] = [d for d in dns if d not in SKIP]
        rel = os.path.relpath(dp, SRC)
        for f in fns:
            if rel == '.' and (f.endswith(SKIP_FILES) or f in SKIP_FILES):
                continue
            t = os.path.join(DST, rel, f)
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(os.path.join(dp, f), t)
    fz = os.path.join(DST, 'r14_frozen')
    os.makedirs(fz, exist_ok=True)
    shutil.copy2(plan14, os.path.join(fz, 'TECH_PLAN_R14.tsv'))
    shutil.copy2(os.path.join(SRC, 'columns.tsv'), os.path.join(fz, 'columns_R14.tsv'))
    shutil.copy2(os.path.join(SRC, 'out', 'core_patch_techs.json'), os.path.join(fz, 'core_patch_techs_R14.json'))
    for f in ('pruned_ands_r14.tsv', 'deviations_r14.tsv', 'amendments_r14.tsv', 'grid_after.tsv', 'changes_existing.tsv'):
        shutil.copy2(os.path.join(SRC, f), os.path.join(fz, f.replace('.tsv', '_R14.tsv') if not f.endswith('_r14.tsv') else f))
    with open(os.path.join(DST, 'r15_rows.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(rows_live())
    with open(os.path.join(DST, 'weave_src_r12.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(SRC_R15)
    conf = open(os.path.join(SRC, 'weave_conf.py'), encoding='utf-8').read()
    # the carried conf finds the older registries by its own position (R11 = <dirname(HERE)>\..\r11, R14 =
    # dirname(HERE)): pointed at content\r11 and content\r14 themselves (read only)
    content = "os.path.normpath(os.path.join(HERE, %s))" % ("'..', '..'" if REAL else "'..', '..', '..', '..'")
    for old, new in (("R11 = os.path.join(os.path.dirname(R12), 'r11')", "R11 = os.path.join(%s, 'r11')" % content),
                     ("R14 = os.path.dirname(HERE)", "R14 = os.path.join(%s, 'r14')" % content)):
        if conf.count(old) != 1:
            raise SystemExit('weave_conf.py: %r found %d times' % (old, conf.count(old)))
        conf = conf.replace(old, new)
    conf = conf.replace('"""weave_conf.py - GENERATION R14', '"""weave_conf.py - GENERATION R15 (block at the END; then the '
                        'R14 block before it).\nCarried text: GENERATION R14', 1)
    conf += CONF_BLOCK % {'plan_sha': sha(os.path.join(fz, 'TECH_PLAN_R14.tsv')),
                          'cols_sha': sha(os.path.join(fz, 'columns_R14.tsv')),
                          'up': "'..'" if REAL else "'..', '..', '..'",
                          'plan_dir': 'R15' if REAL else 'os.path.dirname(HERE)',
                          'mark': '' if REAL else 'DRY-RUN CANDIDATE (content\\\\r15\\\\weave_out) - '}
    with open(os.path.join(DST, 'weave_conf.py'), 'w', encoding='utf-8', newline='') as f:
        f.write(conf)
    print('made %s (freeze: plan %s, columns %s)' % (DST, sha(os.path.join(fz, 'TECH_PLAN_R14.tsv'))[:16],
                                                      sha(os.path.join(fz, 'columns_R14.tsv'))[:16]))
    if REAL:
        # Stage B proper: HZ\staging is the round-15 mirror by now (sync_staging_r15.py sync --stage-b first), so emit and
        # verify read it as assemble runs them (no --staging); no view (sandbox rehearsal 2026-12-06: a view would see
        # every round-15 batch twice)
        print('no staging view (--real): emit / verify read HZ\\staging, the mirror')
    else:
        view()


if __name__ == '__main__':
    main()
