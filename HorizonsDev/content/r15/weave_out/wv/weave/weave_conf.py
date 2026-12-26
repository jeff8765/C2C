# -*- coding: utf-8 -*-
"""weave_conf.py - GENERATION R15 (block at the END; then the R14 block before it).
Carried text: GENERATION R14 (content\\r14\\weave; see the block at the END, which overrides the round-12 values below).
Carried text: every path and constant of the ROUND-12 tech weave (generation r12 = the INSTALLED round-11 tree
plus the Earthworks thread KT).  Copied from content\\r11\\weave\\weave_conf.py on 2026-12-01 (agent r12-kt);
content\\r12\\weave\\WEAVE_R12.md lists every change against round 11's copy.

One profile, r12 (HZ_WEAVE_PROFILE may be unset or 'r12'):

  plan          HorizonsDev\\content\\r12\\TECH_PLAN_R12.tsv - the rows of rounds 7, 8 and 11 CARRIED from the freeze
                r11_frozen\\TECH_PLAN_R11.tsv (= content\\r11\\TECH_PLAN_R11.tsv as installed on 2026-11-29, sha256
                checked; every field unchanged but x_new and the AMENDED `and` lists, see below), then the round-12 rows
  sources       weave_src_r12.py (round 12's decisions: N(...) rows, no draft file, no new column)
  work files    this folder; emitted files in weave\\out (a scratch output: nothing here writes Assets or HZ\\final)

Round 12's one new idea, the AMENDMENT: a round-12 row may name an INSTALLED pack technology (round 7, 8 or 11) as a
dependent (`to` form c).  The pack technology's `and` list then gets the round-12 Type appended - the only change a
frozen row may undergo besides x_new.  check proves that every difference from the freeze is such an amendment, that
the amended technology stands right of the cut-off, and that the round-12 row declares it (form n).

HZ_WEAVE_R12_EMPTY=1 (regress_r11.py): the round-12 block is taken as EMPTY and EVERYTHING (plan included) is written
into weave\\_regress_r11\\ - the real plan and out\\ are never touched by the regression.

Read-only inputs outside this folder: the pristine core tech file (<mod>\\Assets\\XML\\Technologies\\
CIV4TechInfos.xml.pre-horizons.bak while the live file is patched), the authors' tables and staged texts under
HorizonsDev\\staging, content\\r11\\BATCHES_R11.tsv (which batches are round-11 threads).  Everything the tool writes
lands in this folder, except the plan file.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R12 = os.path.dirname(HERE)                                       # HorizonsDev\content\r12
R11 = os.path.join(os.path.normpath(os.path.join(HERE, '..', '..', '..', '..')), 'r11')                   # HorizonsDev\content\r11 (read only)
MOD = os.path.normpath(os.path.join(R12, '..', '..', '..'))

PROFILE = (os.environ.get('HZ_WEAVE_PROFILE') or 'r12').strip().lower()
if PROFILE != 'r12':
    raise SystemExit('this copy of the weave (content\\r12\\weave) has the one profile r12, not %r - round 11\'s tool is '
                     'content\\r11\\weave' % PROFILE)

# ---- inputs (copies made on 2026-12-01 from content\r11; never edited) ---------------------------------------------
INPUTS = os.path.join(HERE, 'inputs')
GRAPH = os.path.join(INPUTS, 'tech_graph.tsv')                    # the UNWOVEN core tree (944 techs), = r7's .. r11's
FROZEN = os.path.join(HERE, 'r7_frozen')
R7_PLAN_FROZEN = os.path.join(FROZEN, 'TECH_PLAN_R7.tsv')         # round 7 as installed: the first freeze (in force)
R7_DRAFT = os.path.join(FROZEN, 'TECH_PLAN_R7_draft.tsv')
R7_RENAMES = os.path.join(FROZEN, 'TECH_RENAMES_R7.tsv')
R8_FROZEN = os.path.join(HERE, 'r8_frozen')
R11_FROZEN = os.path.join(HERE, 'r11_frozen')
# THE freeze of round 12: rounds 7 + 8 + 11 as installed (content\r11\TECH_PLAN_R11.tsv, emitted 2026-11-28 08:07 and
# installed 2026-11-29: core_patch_techs.json plan_sha256 = this file's sha256; the installed module file
# Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos.xml = content\r11\weave\out byte for byte, checked 2026-12-01)
PREV_PLAN_FROZEN = os.path.join(R11_FROZEN, 'TECH_PLAN_R11.tsv')
PREV_COLUMNS_FROZEN = os.path.join(R11_FROZEN, 'columns_R11.tsv')  # the inserted columns of rounds 7 + 8 + 11
PREV_PLAN_SHA256 = 'f22b5919dda71796aaf3c85e3d9b2ac66b8db6b18a109b407f0f5659d0a489ff'
PREV_COLUMNS_SHA256 = 'afe61d64d69ea209424993e135a130ef4df3df196e92bb2edb1b11121ebe7df8'
# the names round 11's code used for "the previous freeze": aliases, so that the carried code reads the r11 freeze
R8_PLAN_FROZEN = PREV_PLAN_FROZEN
R8_COLUMNS_FROZEN = PREV_COLUMNS_FROZEN
R12_EMPTY = (os.environ.get('HZ_WEAVE_R12_EMPTY') or '').strip() == '1'

# ---- rounds -------------------------------------------------------------------------------------------------------
ROUND_COLUMN = True
ROUNDS = (7, 8, 11, 12)
FROZEN_ROUNDS = (7, 8, 11)           # their rows (but amended `and` lists), columns and column costs never change
CURRENT_ROUND = 12

# ---- round 12's own rules (DECISIONS_R12.md 6 and 11; the KT brief of 2026-12-01) ------------------------------------
CUTOFF_COL = 26                      # nothing of round 12, no inserted column, no new prerequisite at live column <= 26
MAX_ARROW_R11 = 8                    # round 11's rows keep round 11's limit (as installed)
MAX_ARROW_R12 = 3                    # round 12: the 3-column arrow rule of round 7 (the brief)
R12_NEW_COLUMNS = False              # round 12 inserts NO column (the brief: every technology takes a free cell)
R11_COLUMNS_AT_ERA_ENDS = True       # (round 11's rule; with R12_NEW_COLUMNS False any round-12 column is refused)
# AND icons of the INSTALLED tree (core lists as patched, pack rows as frozen) that a round-12 row makes implied are
# reported as side effects (they stay, like round 11's "existing icons that become implied"), not as violations
INSTALLED_ICONS_SIDE_EFFECT = True

# ---- the profile -------------------------------------------------------------------------------------------------
if R12_EMPTY:
    WORK = os.path.join(HERE, '_regress_r11')
    PLAN = os.path.join(WORK, 'TECH_PLAN_R12.tsv')
else:
    WORK = HERE
    PLAN = os.path.join(R12, 'TECH_PLAN_R12.tsv')
REPORT = os.path.join(WORK, 'TECH_WEAVE_REPORT_R12.md')
PLAN_NAME = os.path.basename(PLAN)
COLUMNS = os.path.join(WORK, 'columns.tsv')
GRID_AFTER = os.path.join(WORK, 'grid_after.tsv')
CHANGES = os.path.join(WORK, 'changes_existing.tsv')
PICS = os.path.join(WORK, 'pics')
DEVIATIONS = os.path.join(R8_FROZEN, 'deviations.tsv')            # round 7's (read only)
PRUNED = os.path.join(R8_FROZEN, 'pruned_ands.tsv')               # round 7's (read only)
DEVIATIONS_R12 = os.path.join(WORK, 'deviations_r12.tsv')
PRUNED_R12 = os.path.join(WORK, 'pruned_ands_r12.tsv')
AMENDMENTS_R12 = os.path.join(WORK, 'amendments_r12.tsv')
OUT = os.path.join(WORK, 'out')
VERIFY_LOG = os.path.join(WORK, 'verify_last.txt')
VERIFY_SCRATCH = os.path.join(WORK, '_verify')

# ---- what the emitted files say about themselves -------------------------------------------------------------------
# The file NAMES stay round 7's: the tech unit of batch TX is replaced as a whole (the round-11 install swaps the
# round-8 unit for this one; removing round 11 puts tools\tech_units\r8 back), so the installed
# Horizons_TX_CIV4TechInfos.xml is overwritten in place and never coexists with a second module tech file.
WEAVE_BATCH = 'TX'
MODULE_XML = 'Horizons_TX_CIV4TechInfos.xml'
PLACEHOLDER = 'Horizons_TX_placeholder_CIV4GameText.xml'
MODULE_HEADER = ('<!-- Horizons module, batch TX (round 7 Tapestry + round 8 Crescendo + round 11 Grandeur + round 12 '
                 'Worldwright): the %d '
                 'technologies of the tech weave. Grid cell, era, cost and prerequisites come from '
                 'HorizonsDev/content/r12/TECH_PLAN_R12.tsv; advisor, flavours and effect from the threads\' '
                 'techs_<thread>.tsv. The changes to existing techs are NOT here: they are made by '
                 'apply_core_patch_techs.py, and the two belong together (install and remove them in one step). '
                 'COST_FACTOR %s. Generated by HorizonsDev/content/r12/weave/techweave.py emit; do not edit by hand. -->')
PATCH_ABOUT = ('Round 7 + round 8 + round 11 + round 12 tech weave: old and new iGridX / OrPreReqs / AndPreReqs of every existing '
               'ENABLED tech that changes. Written by techweave.py emit; read by apply_core_patch_techs.py beside it.')

# ---- staging folders whose GameText may define the texts of new techs ----------------------------------------------
# round 7: every two-letter folder starting with T.  Round 8: the batches of its 28 threads.  Round 11: the rows of
# content\r11\BATCHES_R11.tsv with group `thread` whose status is not `dropped`, read at run time.
R8_THREADS = ('CA', 'CB', 'CS', 'CT', 'CI', 'CL', 'CF', 'CM', 'CW', 'CV', 'CD', 'CH', 'CR', 'CU', 'CP', 'CZ', 'CG',
              'CC', 'CO', 'CN', 'DS', 'DV', 'DG', 'DC', 'DK', 'DF', 'FA', 'FB')
R8_TEXT_BATCHES = R8_THREADS
BATCHES_R11 = os.path.join(R11, 'BATCHES_R11.tsv')


def read_r11_threads(path=BATCHES_R11):
    """Codes of BATCHES_R11.tsv with group `thread` and status not `dropped`, in file order (a code listed twice counts
    once).  An absent file gives ()."""
    out = []
    if not os.path.exists(path):
        return ()
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            code = (r.get('code') or '').strip()
            if (r.get('group') or '').strip().lower() != 'thread' or (r.get('status') or '').strip().lower() == 'dropped':
                continue
            if len(code) == 2 and code not in out:
                out.append(code)
    return tuple(out)


R11_THREADS = read_r11_threads()
R11_TEXT_BATCHES = R11_THREADS


# round 12: the Earthworks thread (content\r12\BATCHES_R12.tsv, code KT) - the one round-12 batch whose GameText holds
# tech texts
R12_THREADS = ('KT',)
R12_TEXT_BATCHES = R12_THREADS


def is_text_batch(name):
    if len(name) == 2 and name.startswith('T'):
        return True
    return name in R8_TEXT_BATCHES or name in R11_TEXT_BATCHES or name in R12_TEXT_BATCHES


# neutral author defaults (advisor, two flavours) of round-8 threads; round 7's stay in weave_emit.THREAD_DEFAULTS.
# Used only for a tech its batch's techs_<thread>.tsv has no row for.
R8_THREAD_DEFAULTS = {
    'CA': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_GROWTH', 2))),       # games and sport
    'CB': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 6), ('FLAVOR_GOLD', 2))),         # the arts
    'CS': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 5), ('FLAVOR_GOLD', 2))),         # the stage
    'CT': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_SCIENCE', 3))),      # the written word
    'CI': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 4), ('FLAVOR_CULTURE', 3))),         # travel and hospitality
    'CL': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_PRODUCTION', 2))),   # light and lenses
    'CF': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_PRODUCTION', 3))),   # chemistry
    'CM': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 5), ('FLAVOR_GOLD', 2))),      # mining
    'CW': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 3), ('FLAVOR_GOLD', 3))),      # roads and transit
    'CV': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_PRODUCTION', 3))),   # flight
    'CD': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 3), ('FLAVOR_CULTURE', 3))),         # administration and diplomacy
    'CH': ('ADVISOR_MILITARY', (('FLAVOR_ESPIONAGE', 5), ('FLAVOR_SCIENCE', 2))),   # secrets
    'CR': ('ADVISOR_MILITARY', (('FLAVOR_MILITARY', 3), ('FLAVOR_PRODUCTION', 3))), # ramparts
    'CU': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_PRODUCTION', 2))),     # relief and safety
    'CP': ('ADVISOR_RELIGION', (('FLAVOR_RELIGION', 4), ('FLAVOR_CULTURE', 3))),    # religious thought
    'CZ': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_SCIENCE', 3))),        # animals
    'CG': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_CULTURE', 3))),        # gardens
    'CC': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_GROWTH', 3))),       # weather and climate
    'CO': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_GOLD', 2))),           # the home
    'CN': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_CULTURE', 2))),      # the mind
    'DS': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_PRODUCTION', 4))),   # destinies: the Sun
    'DV': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_PRODUCTION', 3))),   # the voyage
    'DG': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 5), ('FLAVOR_SCIENCE', 3))),        # the garden worlds
    'DC': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_GOLD', 3))),         # the commons
    'DK': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 5), ('FLAVOR_SCIENCE', 3))),      # the keepers
    'DF': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_CULTURE', 2))),      # the filters
    'FA': ('ADVISOR_RELIGION', (('FLAVOR_RELIGION', 10), ('FLAVOR_CULTURE', 5))),   # religion leaves
    'FB': ('ADVISOR_RELIGION', (('FLAVOR_RELIGION', 10), ('FLAVOR_CULTURE', 5))),
}
# round 11's threads (BATCHES_R11.tsv, 2026-11-28 candidates).  A thread missing here gets weave_emit.FALLBACK_DEFAULT.
R11_THREAD_DEFAULTS = {
    'RW': ('ADVISOR_MILITARY', (('FLAVOR_MILITARY', 3), ('FLAVOR_PRODUCTION', 3))),  # the Sword
    'RP': ('ADVISOR_MILITARY', (('FLAVOR_MILITARY', 3), ('FLAVOR_SCIENCE', 3))),     # the Powder
    'RH': ('ADVISOR_MILITARY', (('FLAVOR_MILITARY', 3), ('FLAVOR_GROWTH', 3))),      # the Saddle
    'RC': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_GOLD', 3))),          # the Crown
    'RF': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_SCIENCE', 2))),       # the Forum
    'RM': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 3), ('FLAVOR_GROWTH', 3))),           # the Trek
    'RG': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 4), ('FLAVOR_GOLD', 3))),       # the Guild
    'RB': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 5), ('FLAVOR_CULTURE', 2))),          # the Bazaar
    'RU': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 3), ('FLAVOR_SCIENCE', 3))),          # the Courier
    'RJ': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 4), ('FLAVOR_CULTURE', 3))),          # the Jewel
    'RK': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 4), ('FLAVOR_CULTURE', 2))),    # the Kiln
    'RO': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 4), ('FLAVOR_PRODUCTION', 2))),       # the Harbor
    'RD': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 5), ('FLAVOR_CULTURE', 2))),         # the Cradle
    'RA': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_RELIGION', 2))),        # the Alms
    'RT': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_RELIGION', 3))),      # the Tomb
    'RE': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_CULTURE', 3))),         # the Feast
    'RL': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_SCIENCE', 3))),       # the Tongue
    'RY': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 3), ('FLAVOR_GOLD', 3))),            # the Street
    'RN': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_GOLD', 3))),          # the Net
    'RZ': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 4), ('FLAVOR_CULTURE', 3))),    # the Dome
    'RX': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 5), ('FLAVOR_GROWTH', 3))),        # the Helix
    'RR': ('ADVISOR_ECONOMY', (('FLAVOR_PRODUCTION', 5), ('FLAVOR_SCIENCE', 2))),    # the Gear
    'RV': ('ADVISOR_CULTURE', (('FLAVOR_CULTURE', 4), ('FLAVOR_SCIENCE', 3))),       # the Screen
    'RQ': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 3))),       # the Quest
    'LB': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_PRODUCTION', 3))),    # the Beacon
    'LF': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_SCIENCE', 3))),         # the Frost
    'LQ': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 6), ('FLAVOR_PRODUCTION', 2))),    # the Quantum
    'LE': ('ADVISOR_ECONOMY', (('FLAVOR_GOLD', 5), ('FLAVOR_SCIENCE', 2))),          # the Ledger
    'LM': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 3))),       # the Mirror
    'LA': ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_GROWTH', 3))),        # the Fathom
}
# round 12's thread (used only for a tech its techs_KT.tsv has no row for)
R12_THREAD_DEFAULTS = {
    'KT': ('ADVISOR_GROWTH', (('FLAVOR_GROWTH', 4), ('FLAVOR_PRODUCTION', 3))),     # the Earthworks
}
# religion leaves (plan column leaf = 1) are written as the 29 live founding techs are (core CIV4TechInfos.xml, read
# 2026-11-15: all 29 have Advisor ADVISOR_RELIGION, bGlobal 1, FirstFreeProphet UNIT_PROPHET and NO bTrade)
LEAF_ADVISOR = 'ADVISOR_RELIGION'
LEAF_PROPHET = 'UNIT_PROPHET'

# the freeze: what a row of an earlier round may change in this weave (nothing else)
FROZEN_MAY_CHANGE = ('x_new',)
FROZEN_MAY_AMEND = ('and',)      # round 12: only by appending round-12 Types (an amendment)


# ==== GENERATION R14 (r14-tools, Stage B proper, 2026-12-06; content\r14\weave, made by
#      content\r14\tools\make_weave_r14.py from content\r12\weave) =====================================================
# THE freeze of round 14 = the installed generation r12: content\r12\TECH_PLAN_R12.tsv (rounds 7 + 8 + 11 + 12, sha256
# below = plan_sha256 of the live content\r12\weave\out\core_patch_techs.json) and its columns (rounds 7 + 8 + 11;
# round 12 inserted none). Round 14's 112 rows come from weave_src_r12.py (module name kept: build imports it), which
# reads r14_rows.py. Round 12's rows (KT) are FROZEN now: only x_new may move (and an AND list may gain a round-14
# Type - an amendment, as in round 12). New columns: the seven era-end columns of CONTENT_PLAN_R14 (DECISIONS_R14).
# The names *_R12 below are the carried code's names for "the current round".
R14 = os.path.join(os.path.normpath(os.path.join(HERE, '..', '..', '..', '..')), 'r14')                                       # HorizonsDev\content\r14
R12_DIR = os.path.join(os.path.dirname(R14), 'r12')
R12_FROZEN = os.path.join(HERE, 'r12_frozen')
PREV_PLAN_FROZEN = os.path.join(R12_FROZEN, 'TECH_PLAN_R12.tsv')
PREV_COLUMNS_FROZEN = os.path.join(R12_FROZEN, 'columns_R12.tsv')
PREV_PLAN_SHA256 = '29a9f4d96b2ebf762a27db802fb5505c059a042e78c5df356fa6941a89038ca2'
PREV_COLUMNS_SHA256 = 'bb00d3e6f406c6444757bfb844f5cad74fa071f24e96354bd29da62b97cd374a'
R8_PLAN_FROZEN = PREV_PLAN_FROZEN
R8_COLUMNS_FROZEN = PREV_COLUMNS_FROZEN
ROUNDS = (7, 8, 11, 12, 14)
FROZEN_ROUNDS = (7, 8, 11, 12)
R7_AMEND_ROUNDS = (12, 14)          # round-7 rows: AND Types appended by round 12 (installed) or 14 are amendments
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
                 'Worldwright + round 14 Cavalcade): the %d '
                 'technologies of the tech weave. Grid cell, era, cost and prerequisites come from '
                 'HorizonsDev/content/r14/TECH_PLAN_R14.tsv; advisor, flavours and effect from the threads\' '
                 'techs_<thread>.tsv. The changes to existing techs are NOT here: they are made by '
                 'apply_core_patch_techs.py, and the two belong together (install and remove them in one step). '
                 'COST_FACTOR %s. Generated by HorizonsDev/content/r14/weave/techweave.py emit; do not edit by hand. -->')
PATCH_ABOUT = ('Round 7 + round 8 + round 11 + round 12 + round 14 tech weave: old and new iGridX / OrPreReqs / AndPreReqs '
               'of every existing ENABLED tech that changes. Written by techweave.py emit; read by apply_core_patch_techs.py '
               'beside it.')


# ==== GENERATION R15 (r14-tools, round 15 "The Long Voyages", 2026-12-06; made by
#      content\r15\tools\_stageb\make_weave_r15.py from content\r14\weave) ============================================
# THE freeze of round 15 = the installed generation r14: content\r14\TECH_PLAN_R14.tsv (rounds 7 + 8 + 11 + 12 + 14;
# sha256 below = plan_sha256 of the live content\r14\weave\out\core_patch_techs.json) and its columns
# (content\r14\weave\columns.tsv). Round 15's nine rows come from weave_src_r12.py, which reads r15_rows.py. Round 14's
# rows are FROZEN now: only x_new may move (it does not: round 15 inserts no column) and an AND list may gain a round-15
# Type (an amendment). The names *_R12 below are the carried code's names for "the current round".
R15 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))                      # HorizonsDev\content\r15
MOD = os.path.normpath(os.path.join(R15, '..', '..', '..'))
R14_DIR = os.path.join(os.path.dirname(R15), 'r14')
R14_FROZEN = os.path.join(HERE, 'r14_frozen')
PREV_PLAN_FROZEN = os.path.join(R14_FROZEN, 'TECH_PLAN_R14.tsv')
PREV_COLUMNS_FROZEN = os.path.join(R14_FROZEN, 'columns_R14.tsv')
PREV_PLAN_SHA256 = '0d8bd6bb266ec104a76a4ad3ffeb1ae857685e39090235de6d58aeca9f908409'
PREV_COLUMNS_SHA256 = '7bfc1bea10c9c84b2d2869bfa180f6b280af83229f80f3c2dca78c8de08f212a'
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
PLAN = os.path.join(os.path.dirname(HERE), 'TECH_PLAN_R15.tsv')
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


MODULE_HEADER = ('<!-- DRY-RUN CANDIDATE (content\\r15\\weave_out) - Horizons module, batch TX (round 7 Tapestry + round 8 Crescendo + round 11 Grandeur + '
                 'round 12 Worldwright + round 14 Cavalcade + round 15 The Long Voyages): the %d '
                 'technologies of the tech weave. Grid cell, era, cost and prerequisites come from '
                 'HorizonsDev/content/r15/TECH_PLAN_R15.tsv; advisor, flavours and effect from the threads\' '
                 'techs_<thread>.tsv. The changes to existing techs are NOT here: they are made by '
                 'apply_core_patch_techs.py, and the two belong together (install and remove them in one step). '
                 'COST_FACTOR %s. Generated by HorizonsDev/content/r15/weave/techweave.py emit; do not edit by hand. -->')
PATCH_ABOUT = ('Round 7 + round 8 + round 11 + round 12 + round 14 + round 15 tech weave: old and new iGridX / OrPreReqs / '
               'AndPreReqs of every existing ENABLED tech that changes. Written by techweave.py emit; read by '
               'apply_core_patch_techs.py beside it.')
