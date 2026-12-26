# -*- coding: utf-8 -*-
"""Round 15 (2026-12-06): give round 11's tools round 15's facts, in THIS process only.

    import r15_as_r11            (before importing validate_r11 / validate_r13 / names_r11)

Built on HZ\\tools\\r13_as_r11.py (-> r12_as_r11.py: the cost view of rounds 11 + 12) and HZ\\tools\\hz_r14.py's
cost view (round 14's technologies, live since the install of 2026-12-06). Nothing on disk changes; no bytecode is
written. What changes for round 15:
  * registry      -> hz_r15.load_registry() (content\\r15\\BATCHES_R15.tsv + probe ZZ);
  * cut-off       -> 170 (R11-CUT reads "column 171 or later", DECISIONS_R15 4; LIVE columns of generation r14);
  * technologies  -> the nine of content\\r15\\plan\\techs_r15.tsv (planned live column and cost_col);
  * fixed Types   -> every Type the plan names (items, triggers, techs): shared across round-15 batches by design;
  * staging root  -> content\\r15\\staging (round 11's "other batches of the round");
  * judging base  -> content\\r15\\tools\\hz_refs_r15.json and names_existing_r15.tsv (the game as installed, rounds
                     1-14) when they exist.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r15       # noqa: E402
sys.path.insert(1, hz_r15.TOOLS)
import r13_as_r11   # noqa: E402,F401  (r12's cost view, r13's registry - replaced below)
import hz_r11       # noqa: E402
import hz_r7        # noqa: E402
import hz_r14 as hz_r14_tools  # noqa: E402  (HZ\tools\hz_r14.py: round 14's cost view once live)

NOTES = []
try:
    hz_r14_tools.patch_cost_view(hz_r7)
except Exception as e:      # the view only completes rows; the refs carry the installed costs anyway
    NOTES.append('round-14 cost view not added (%s)' % e)
hz_r11.CUTOFF = hz_r15.CUTOFF
hz_r11.BATCHES_TSV = hz_r15.REGISTRY
hz_r11.load_registry = hz_r15.load_registry
hz_r11.r11_batches = lambda: list(hz_r15.load_registry()[0])
hz_r11.load_tech_plan = hz_r15.load_tech_plan
hz_r11.plan_is_final = lambda: True
hz_r11.draft_rows = lambda: {}
hz_r11.fixed_types = lambda: dict((t, v[0]) for t, v in hz_r15.plan_types().items())
hz_r11.STAGING = hz_r15.STAGING15
hz_r11.R11_STAGING_NOTE = 'content\\r15\\staging'
hz_r11.ROUND = 15
if os.path.isfile(hz_r15.REFS):
    hz_r11.REFS = hz_r15.REFS
else:
    NOTES.append('content\\r15\\tools\\hz_refs_r15.json is missing (python -B content\\r15\\tools\\build_refs_r15.py): '
                 'judged against %s instead' % hz_r11.REFS)
if os.path.isfile(hz_r15.NAMES):
    hz_r11.NAMES = hz_r15.NAMES
else:
    NOTES.append('content\\r15\\tools\\names_existing_r15.tsv is missing (python -B content\\r15\\tools\\build_names_r15.py): '
                 'names judged against %s' % hz_r11.NAMES)
