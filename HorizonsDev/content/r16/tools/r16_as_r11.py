# -*- coding: utf-8 -*-
"""Round 16 (2026-12-07): give round 11's tools round 16's facts, in THIS process only.

    import r16_as_r11            (before importing validate_r11 / validate_r13 / names_r11)

Copy of content\\r15\\tools\\r15_as_r11.py. Built on HZ\\tools\\r13_as_r11.py (the cost view of rounds 11 + 12) and the
cost views of HZ\\tools\\hz_r14.py and hz_r15.py (rounds 14 and 15, live). Nothing on disk changes; no bytecode is
written. What changes for round 16:
  * registry      -> hz_r16.load_registry() (content\\r16\\BATCHES_R16.tsv + probe ZZ);
  * cut-off       -> 170 (R11-CUT reads "column 171 or later": Mercury Disassembly 171 is the round's earliest gate);
  * technologies  -> none planned (round 16 adds no technology; the five it leans on are live);
  * fixed Types   -> every Type the plan names (items, triggers): shared across round-16 batches by design;
  * staging root  -> content\\r16\\staging (round 11's "other batches of the round");
  * judging base  -> content\\r16\\tools\\hz_refs_r16.json and names_existing_r16.tsv (the game as installed, rounds
                     1-15) when they exist.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r16       # noqa: E402
sys.path.insert(1, hz_r16.TOOLS)
import r13_as_r11   # noqa: E402,F401  (r12's cost view, r13's registry - replaced below)
import hz_r11       # noqa: E402
import hz_r7        # noqa: E402
import hz_r14 as hz_r14_tools  # noqa: E402  (HZ\tools\hz_r14.py: round 14's cost view)
import hz_r15 as hz_r15_tools  # noqa: E402  (HZ\tools\hz_r15.py: round 15's cost view)

NOTES = []
for _m in (hz_r14_tools, hz_r15_tools):
    try:
        _m.patch_cost_view(hz_r7)
    except Exception as e:      # the view only completes rows; the refs carry the installed costs anyway
        NOTES.append('%s cost view not added (%s)' % (_m.__name__, e))
hz_r11.CUTOFF = hz_r16.CUTOFF
hz_r11.BATCHES_TSV = hz_r16.REGISTRY
hz_r11.load_registry = hz_r16.load_registry
hz_r11.r11_batches = lambda: list(hz_r16.load_registry()[0])
hz_r11.load_tech_plan = hz_r16.load_tech_plan
hz_r11.plan_is_final = lambda: True
hz_r11.draft_rows = lambda: {}
hz_r11.fixed_types = lambda: dict((t, v[0]) for t, v in hz_r16.plan_types().items())
hz_r11.STAGING = hz_r16.STAGING16
hz_r11.R11_STAGING_NOTE = 'content\\r16\\staging'
hz_r11.ROUND = 16
if os.path.isfile(hz_r16.REFS):
    hz_r11.REFS = hz_r16.REFS
else:
    NOTES.append('content\\r16\\tools\\hz_refs_r16.json is missing (python -B content\\r16\\tools\\build_refs_r16.py): '
                 'judged against %s instead' % hz_r11.REFS)
if os.path.isfile(hz_r16.NAMES):
    hz_r11.NAMES = hz_r16.NAMES
else:
    NOTES.append('content\\r16\\tools\\names_existing_r16.tsv is missing (python -B content\\r16\\tools\\build_names_r16.py): '
                 'names judged against %s' % hz_r11.NAMES)
