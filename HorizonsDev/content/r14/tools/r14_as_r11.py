# -*- coding: utf-8 -*-
"""Round 14 (r14-tools, 2026-12-05): give round 11's tools round 14's facts, in THIS process only.

    import r14_as_r11            (before importing validate_r11 / validate_r13 / names_r11)

Built on HZ\\tools\\r13_as_r11.py (-> r12_as_r11.py: the cost view of rounds 11 + 12). Nothing on disk changes; no
bytecode is written (sys.dont_write_bytecode). What changes for round 14:
  * registry      -> hz_r14.load_registry() (content\\r14\\BATCHES_R14.tsv + DECISIONS_R14 10 codes + probe ZZ);
  * cut-off       -> 39 (R11-CUT reads "column 40 or later", DECISIONS_R14 7);
  * technologies  -> the round-14 plan content\\r14\\plan\\techs_r14.tsv (planned column and cost_col);
  * staging root  -> content\\r14\\staging (round 11's "other batches of the round"); the base validator still reads
                     HZ\\staging (round 13 staged) and validate_r14 adds content\\r14\\staging to it;
  * judging base  -> content\\r14\\tools\\hz_refs_r14.json and names_existing_r14.tsv when they exist.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r14       # noqa: E402
sys.path.insert(1, hz_r14.TOOLS)
import r13_as_r11   # noqa: E402,F401  (r12's cost view, r13's registry - replaced below)
import hz_r11       # noqa: E402

NOTES = []
hz_r11.CUTOFF = hz_r14.CUTOFF
hz_r11.BATCHES_TSV = hz_r14.REGISTRY
hz_r11.load_registry = hz_r14.load_registry
hz_r11.r11_batches = lambda: list(hz_r14.load_registry()[0])
hz_r11.load_tech_plan = hz_r14.load_tech_plan
hz_r11.plan_is_final = lambda: True
hz_r11.draft_rows = lambda: {}
hz_r11.STAGING = hz_r14.STAGING14
hz_r11.R11_STAGING_NOTE = 'content\\r14\\staging'
hz_r11.ROUND = 14
if os.path.isfile(hz_r14.REFS):
    hz_r11.REFS = hz_r14.REFS
else:
    NOTES.append('content\\r14\\tools\\hz_refs_r14.json is missing (python content\\r14\\tools\\build_refs_r14.py): '
                 'judged against %s instead' % hz_r11.REFS)
if os.path.isfile(hz_r14.NAMES):
    hz_r11.NAMES = hz_r14.NAMES
else:
    NOTES.append('content\\r14\\tools\\names_existing_r14.tsv is missing (python content\\r14\\tools\\build_names_r14.py): '
                 'names judged against %s' % hz_r11.NAMES)
