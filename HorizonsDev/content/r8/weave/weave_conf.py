# -*- coding: utf-8 -*-
"""weave_conf.py - every path and constant of the tech weave that differs between round 7 and the extended weave
(round 7 + round 8 in ONE plan, one module tech file, one core patch).  CHANGES_R8.md lists them.

Two profiles, chosen by the environment variable HZ_WEAVE_PROFILE (default r8):

  r8   the real one.  Plan HorizonsDev\\content\\r8\\TECH_PLAN_R8.tsv (round-7 rows + round-8 rows, `round` column),
       work files in this folder, emitted files in weave\\out.
  r7   REGRESSION ONLY.  The round-7 block alone, written exactly as round 7 wrote it (no `round` column, round-7
       texts in the module header and the patch data) into weave\\_regress_r7\\ - proves that this copy of the tool
       reproduces round 7 byte for byte (regress_r7.py).

Read-only inputs outside this folder: the pristine core tech file (<mod>\\Assets\\XML\\Technologies\\
CIV4TechInfos.xml.pre-horizons.bak while the live file is patched), the authors' tables and staged texts under
HorizonsDev\\staging, the coordinator's draft HorizonsDev\\content\\r8\\TECH_DRAFT_R8.tsv (and TECH_RENAMES_R8.tsv if it
ever exists).  Everything the tool writes lands in this folder, except the plan file of profile r8.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.dirname(HERE)                                        # HorizonsDev\content\r8
MOD = os.path.normpath(os.path.join(R8, '..', '..', '..'))

PROFILE = (os.environ.get('HZ_WEAVE_PROFILE') or 'r8').strip().lower()
if PROFILE not in ('r7', 'r8'):
    raise SystemExit('HZ_WEAVE_PROFILE must be r7 or r8, not %r' % PROFILE)

# ---- inputs (copies made once on 2026-11-14 from content\r7; never edited) -------------------------------------
INPUTS = os.path.join(HERE, 'inputs')
GRAPH = os.path.join(INPUTS, 'tech_graph.tsv')                    # the UNWOVEN core tree (944 techs), = r7's
FROZEN = os.path.join(HERE, 'r7_frozen')
R7_PLAN_FROZEN = os.path.join(FROZEN, 'TECH_PLAN_R7.tsv')         # round 7 as installed: the freeze reference
R7_DRAFT = os.path.join(FROZEN, 'TECH_PLAN_R7_draft.tsv')
R7_RENAMES = os.path.join(FROZEN, 'TECH_RENAMES_R7.tsv')
R8_DRAFT = os.path.join(R8, 'TECH_DRAFT_R8.tsv')                  # the coordinator's (read only)
R8_RENAMES = os.path.join(R8, 'TECH_RENAMES_R8.tsv')              # optional, same format as round 7's
# HZ_WEAVE_R8_EMPTY=1 (regress_r7.py): profile r8 with the round-8 block taken as EMPTY (no draft, no entries, no columns)
R8_EMPTY = (os.environ.get('HZ_WEAVE_R8_EMPTY') or '').strip() == '1'
# the religion leaves of round 8 (thread FA, FB): the faith authors' tables are their draft rows (header type name era
# leaf_under ...; leaf_under = OR then ANDs).  Read only.
R8_LEAF_TABLES = [os.path.join(MOD, 'HorizonsDev', 'staging', b, 'techs_%s.tsv' % b) for b in ('FA', 'FB')]
# draft threads not placed yet (Stage 2b: the destinies D*): skipped by build until the architect places them
R8_SKIP_THREADS = ('#',)

# ---- the profile -------------------------------------------------------------------------------------------------
if PROFILE == 'r7':
    WORK = os.path.join(HERE, '_regress_r7')
    PLAN = os.path.join(WORK, 'TECH_PLAN_R7.tsv')
    ROUND_COLUMN = False
    ROUNDS = (7,)
    REPORT = os.path.join(WORK, 'TECH_WEAVE_REPORT.md')
else:
    WORK = HERE
    PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
    ROUND_COLUMN = True
    ROUNDS = (7, 8)
    REPORT = os.path.join(WORK, 'TECH_WEAVE_REPORT_R8.md')
PLAN_NAME = os.path.basename(PLAN)
COLUMNS = os.path.join(WORK, 'columns.tsv')
GRID_AFTER = os.path.join(WORK, 'grid_after.tsv')
CHANGES = os.path.join(WORK, 'changes_existing.tsv')
PICS = os.path.join(WORK, 'pics')
DEVIATIONS = os.path.join(WORK, 'deviations.tsv')                 # round 7's, byte-identical in both profiles
PRUNED = os.path.join(WORK, 'pruned_ands.tsv')                    # round 7's, byte-identical in both profiles
DEVIATIONS_R8 = os.path.join(WORK, 'deviations_r8.tsv')
PRUNED_R8 = os.path.join(WORK, 'pruned_ands_r8.tsv')
OUT = os.path.join(WORK, 'out')
VERIFY_LOG = os.path.join(WORK, 'verify_last.txt')
VERIFY_SCRATCH = os.path.join(WORK, '_verify')

# ---- what the emitted files say about themselves -------------------------------------------------------------------
# The file NAMES stay round 7's: the tech unit of batch TX is replaced as a whole (integrate.py swaps the old patch for
# the new one, R7_TOOLS.md proof C1-C2), so the installed Horizons_TX_CIV4TechInfos.xml is overwritten in place and
# can never coexist with a second module tech file that defines the same 141 Types.
WEAVE_BATCH = 'TX'
MODULE_XML = 'Horizons_TX_CIV4TechInfos.xml'
PLACEHOLDER = 'Horizons_TX_placeholder_CIV4GameText.xml'
if PROFILE == 'r7':
    MODULE_HEADER = ('<!-- Horizons module, batch TX (round 7 Tapestry): the %d technologies of the tech weave. Grid cell, era, '
                     'cost and prerequisites come from HorizonsDev/content/r7/TECH_PLAN_R7.tsv; advisor, flavours and effect from '
                     'the threads\' techs_<thread>.tsv. The changes to existing techs are NOT here: they are made by '
                     'apply_core_patch_techs.py, and the two belong together (install and remove them in one step). '
                     'COST_FACTOR %s. Generated by HorizonsDev/content/r7/weave/techweave.py emit; do not edit by hand. -->')
    PATCH_ABOUT = ('Round 7 tech weave: old and new iGridX / OrPreReqs / AndPreReqs of every existing ENABLED tech that '
                   'changes. Written by techweave.py emit; read by apply_core_patch_techs.py beside it.')
else:
    MODULE_HEADER = ('<!-- Horizons module, batch TX (round 7 Tapestry + round 8 Crescendo): the %d technologies of the tech '
                     'weave. Grid cell, era, cost and prerequisites come from HorizonsDev/content/r8/TECH_PLAN_R8.tsv; advisor, '
                     'flavours and effect from the threads\' techs_<thread>.tsv. The changes to existing techs are NOT here: '
                     'they are made by apply_core_patch_techs.py, and the two belong together (install and remove them in one '
                     'step). COST_FACTOR %s. Generated by HorizonsDev/content/r8/weave/techweave.py emit; do not edit by '
                     'hand. -->')
    PATCH_ABOUT = ('Round 7 + round 8 tech weave: old and new iGridX / OrPreReqs / AndPreReqs of every existing ENABLED tech '
                   'that changes. Written by techweave.py emit; read by apply_core_patch_techs.py beside it.')

# ---- staging folders whose GameText may define the texts of new techs ----------------------------------------------
# round 7: every two-letter folder starting with T.  Round 8 (Stage 3, 2026-11-15): the batches of its 28 threads,
# each staged as HZ\staging\<thread>\XML\GameText (the thread code is the batch code)
R8_THREADS = ('CA', 'CB', 'CS', 'CT', 'CI', 'CL', 'CF', 'CM', 'CW', 'CV', 'CD', 'CH', 'CR', 'CU', 'CP', 'CZ', 'CG',
              'CC', 'CO', 'CN', 'DS', 'DV', 'DG', 'DC', 'DK', 'DF', 'FA', 'FB')
R8_TEXT_BATCHES = R8_THREADS


def is_text_batch(name):
    if len(name) == 2 and name.startswith('T'):
        return True
    return PROFILE == 'r8' and name in R8_TEXT_BATCHES


# neutral author defaults (advisor, two flavours) of round-8 threads; round 7's stay in weave_emit.THREAD_DEFAULTS.
# Used only for a tech its batch's techs_<thread>.tsv has no row for (at Stage 3: thread CG, table not written yet)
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
# religion leaves (plan column leaf = 1) are written as the 29 live founding techs are (core CIV4TechInfos.xml, read
# 2026-11-15: all 29 have Advisor ADVISOR_RELIGION, bGlobal 1, FirstFreeProphet UNIT_PROPHET and NO bTrade)
LEAF_ADVISOR = 'ADVISOR_RELIGION'
LEAF_PROPHET = 'UNIT_PROPHET'

# the freeze: what a round-7 row of the plan may change in the extended weave (nothing else)
FROZEN_MAY_CHANGE = ('x_new',)
