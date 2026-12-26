"""Make content\\r14\\weave - the tech weave, GENERATION R14 (r14-tools, Stage B proper, 2026-12-06).

    python -B make_weave_r14.py          (re)create the folder from content\\r12\\weave (refuses when weave\\out exists
                                         unless --force; never touches content\\r12)

A copy of content\\r12\\weave (the installed generation r12; NOT the planner's copy) with:
  * r12_frozen\\  = THE freeze of round 14: content\\r12\\TECH_PLAN_R12.tsv as installed (sha256 = the plan_sha256 of
                   content\\r12\\weave\\out\\core_patch_techs.json, the live patch) and content\\r12\\weave\\columns.tsv
                   (rounds 7 + 8 + 11 columns; round 12 inserted none) + the live patch data for the record;
  * weave_conf.py: a GENERATION R14 block appended (frozen rounds 7, 8, 11, 12; current round 14; cut-off 39; the
                   seven era-end columns allowed; arrow limit 3; plan content\\r14\\TECH_PLAN_R14.tsv; round-14 thread
                   codes are text batches; module header);
  * weave_build.py: the planner's one change (an int slot is a column of the INSTALLED layout, COLS_INSTALLED);
  * weave_src_r12.py: the module name build imports; its rows are now round 14's 112 (r14_rows.py = a copy of
                   content\\r14\\plan\\_work\\r14_rows.py, the plan source), round 12's KT rows come from the freeze.
"""
import hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(HERE)
C = os.path.dirname(R14)
SRC = os.path.join(C, 'r12', 'weave')
DST = os.path.join(R14, 'weave')
PLANNER = os.path.join(R14, 'plan', '_work', 'wv', 'r14', 'weave')
SKIP = {'out', '_regress_r11', '__pycache__', 'bak_r12', '_verify', 'pics'}
SKIP_FILES = ('.bak_r12', '_last.txt', 'verify_stdout.txt', 'diff_installed_r12.py', 'regress_r11.py',
              'deviations_r12.tsv', 'pruned_ands_r12.tsv', 'amendments_r12.tsv', 'changes_existing.tsv',
              'grid_after.tsv', 'columns.tsv', 'WEAVE_R12.md')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


CONF_BLOCK = r'''

# ==== GENERATION R14 (r14-tools, Stage B proper, 2026-12-06; content\r14\weave, made by
#      content\r14\tools\make_weave_r14.py from content\r12\weave) =====================================================
# THE freeze of round 14 = the installed generation r12: content\r12\TECH_PLAN_R12.tsv (rounds 7 + 8 + 11 + 12, sha256
# below = plan_sha256 of the live content\r12\weave\out\core_patch_techs.json) and its columns (rounds 7 + 8 + 11;
# round 12 inserted none). Round 14's 112 rows come from weave_src_r12.py (module name kept: build imports it), which
# reads r14_rows.py. Round 12's rows (KT) are FROZEN now: only x_new may move (and an AND list may gain a round-14
# Type - an amendment, as in round 12). New columns: the seven era-end columns of CONTENT_PLAN_R14 (DECISIONS_R14).
# The names *_R12 below are the carried code's names for "the current round".
R14 = os.path.dirname(HERE)                                       # HorizonsDev\content\r14
R12_DIR = os.path.join(os.path.dirname(R14), 'r12')
R12_FROZEN = os.path.join(HERE, 'r12_frozen')
PREV_PLAN_FROZEN = os.path.join(R12_FROZEN, 'TECH_PLAN_R12.tsv')
PREV_COLUMNS_FROZEN = os.path.join(R12_FROZEN, 'columns_R12.tsv')
PREV_PLAN_SHA256 = '%(plan_sha)s'
PREV_COLUMNS_SHA256 = '%(cols_sha)s'
R8_PLAN_FROZEN = PREV_PLAN_FROZEN
R8_COLUMNS_FROZEN = PREV_COLUMNS_FROZEN
ROUNDS = (7, 8, 11, 12, 14)
FROZEN_ROUNDS = (7, 8, 11, 12)
CURRENT_ROUND = 14
CUTOFF_COL = 39                      # DECISIONS_R14 7: nothing of round 14 before column 40
MAX_ARROW_R12 = 3                    # the CURRENT round's arrow limit (round 7's 3 columns; round 12's rows keep 3)
R12_NEW_COLUMNS = True               # the current round (14) inserts the seven era-end columns of its plan
R11_COLUMNS_AT_ERA_ENDS = True
INSTALLED_ICONS_SIDE_EFFECT = True
PLAN = os.path.join(R14, 'TECH_PLAN_R14.tsv')
PLAN_NAME = os.path.basename(PLAN)
REPORT = os.path.join(WORK, 'TECH_WEAVE_REPORT_R14.md')
DEVIATIONS_R12 = os.path.join(WORK, 'deviations_r14.tsv')
PRUNED_R12 = os.path.join(WORK, 'pruned_ands_r14.tsv')
AMENDMENTS_R12 = os.path.join(WORK, 'amendments_r14.tsv')
BATCHES_R14 = os.path.join(R14, 'BATCHES_R14.tsv')
R14_THREADS = read_r11_threads(BATCHES_R14)
R14_TEXT_BATCHES = R14_THREADS


def is_text_batch(name):
    if len(name) == 2 and name.startswith('T'):
        return True
    return name in R8_TEXT_BATCHES or name in R11_TEXT_BATCHES or name in R12_TEXT_BATCHES or name in R14_TEXT_BATCHES


MODULE_HEADER = ('<!-- Horizons module, batch TX (round 7 Tapestry + round 8 Crescendo + round 11 Grandeur + round 12 '
                 'Worldwright + round 14 Cavalcade): the %%d '
                 'technologies of the tech weave. Grid cell, era, cost and prerequisites come from '
                 'HorizonsDev/content/r14/TECH_PLAN_R14.tsv; advisor, flavours and effect from the threads\' '
                 'techs_<thread>.tsv. The changes to existing techs are NOT here: they are made by '
                 'apply_core_patch_techs.py, and the two belong together (install and remove them in one step). '
                 'COST_FACTOR %%s. Generated by HorizonsDev/content/r14/weave/techweave.py emit; do not edit by hand. -->')
PATCH_ABOUT = ('Round 7 + round 8 + round 11 + round 12 + round 14 tech weave: old and new iGridX / OrPreReqs / AndPreReqs '
               'of every existing ENABLED tech that changes. Written by techweave.py emit; read by apply_core_patch_techs.py '
               'beside it.')
'''

SRC_R14 = r'''# -*- coding: utf-8 -*-
"""weave_src_r12.py - GENERATION R14 (content\\r14\\weave): the module `techweave.py build` imports for "the current
round". Round 12's KT rows are no longer here: they are FROZEN in r12_frozen\\TECH_PLAN_R12.tsv. The current round's
rows are round 14's 112 technologies and seven era-end columns, read from r14_rows.py (a byte copy of
content\\r14\\plan\\_work\\r14_rows.py, the source of content\\r14\\plan\\techs_r14.tsv).

N(type, x, row, or_, and_=(), to=(), ...): as round 12's (weave_src_r12.py of content\\r12\\weave); x may also be a
string '<after old column>+<k>' = the k-th inserted column of that gap (a new round-14 column).
"""
import os as _os
import sys as _sys

COLUMNS = []
PRUNE_IMPLIED_ANDS = True
NEW = []


def N(type_, x, row, or_, and_=(), to=(), name=None, era=None, note='', thread='KT', dev=None, leaf=False):
    NEW.append({'type': type_, 'slot': (x if isinstance(x, str) else int(x)), 'y': row,
                'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import r14_rows as _r14     # noqa: E402
_r14.add(N, COLUMNS)
'''


def main(argv):
    if os.path.isdir(os.path.join(DST, 'out')) and '--force' not in argv:
        raise SystemExit('content\\r14\\weave\\out exists - --force to make the folder again')
    plan12 = os.path.join(C, 'r12', 'TECH_PLAN_R12.tsv')
    import json
    live = json.load(open(os.path.join(SRC, 'out', 'core_patch_techs.json'), encoding='utf-8'))
    if live.get('plan_sha256') != sha(plan12):
        raise SystemExit('content\\r12\\TECH_PLAN_R12.tsv is not the plan of the live patch - no freeze possible')
    os.makedirs(DST, exist_ok=True)
    for dp, dns, fns in os.walk(SRC):
        dns[:] = [d for d in dns if d not in SKIP]
        rel = os.path.relpath(dp, SRC)
        for f in fns:
            if rel == '.' and (f.endswith(SKIP_FILES) or f in SKIP_FILES):
                continue
            t = os.path.join(DST, rel, f)
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(os.path.join(dp, f), t)
    fz = os.path.join(DST, 'r12_frozen')
    os.makedirs(fz, exist_ok=True)
    shutil.copy2(plan12, os.path.join(fz, 'TECH_PLAN_R12.tsv'))
    shutil.copy2(os.path.join(SRC, 'columns.tsv'), os.path.join(fz, 'columns_R12.tsv'))
    shutil.copy2(os.path.join(SRC, 'out', 'core_patch_techs.json'), os.path.join(fz, 'core_patch_techs_R12.json'))
    for f in ('pruned_ands_r12.tsv', 'deviations_r12.tsv', 'amendments_r12.tsv'):
        shutil.copy2(os.path.join(SRC, f), os.path.join(fz, f))
    shutil.copy2(os.path.join(PLANNER, 'weave_build.py'), os.path.join(DST, 'weave_build.py'))
    shutil.copy2(os.path.join(R14, 'plan', '_work', 'r14_rows.py'), os.path.join(DST, 'r14_rows.py'))
    with open(os.path.join(DST, 'weave_src_r12.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(SRC_R14)
    conf = open(os.path.join(SRC, 'weave_conf.py'), encoding='utf-8').read()
    conf = conf.replace('"""weave_conf.py - every path and constant of the ROUND-12 tech weave',
                        '"""weave_conf.py - GENERATION R14 (content\\\\r14\\\\weave; see the block at the END, which overrides the '
                        'round-12 values below).\nCarried text: every path and constant of the ROUND-12 tech weave', 1)
    conf += CONF_BLOCK % {'plan_sha': sha(os.path.join(fz, 'TECH_PLAN_R12.tsv')),
                          'cols_sha': sha(os.path.join(fz, 'columns_R12.tsv'))}
    with open(os.path.join(DST, 'weave_conf.py'), 'w', encoding='utf-8', newline='') as f:
        f.write(conf)
    print('made %s (freeze: plan %s, columns %s)' % (DST, sha(os.path.join(fz, 'TECH_PLAN_R12.tsv'))[:16],
                                                      sha(os.path.join(fz, 'columns_R12.tsv'))[:16]))


if __name__ == '__main__':
    main(sys.argv[1:])
