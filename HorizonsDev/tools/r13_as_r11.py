# -*- coding: utf-8 -*-
"""Round 13 (tools, 2026-12-05): give round 11's tools round 13's facts, in THIS process only.

    import r13_as_r11            (before importing validate_r11 / names_r11)

Built on tools/r12_as_r11.py (imported first: its cost view knows the technologies of rounds 11 AND 12, live since
their installs). Round 13 has NO technologies of its own (DECISIONS_R13: no tech tree change). What changes:
  * the batch registry  -> content/r13/BATCHES_R13.tsv (tools/hz_r13.py; the "group" of a row is its kind);
  * the cut-off         -> column 34 (DECISIONS_R13 5: R11-CUT then reads "column 35 or later");
  * the technology plan -> empty (every technology a round-13 entry names must be live);
  * the judging base    -> the game as installed (tools/hz_refs_r11_installed.json, rebuilt 2026-12-02 14:01 after
                           the round-12 install; content/r11/names_existing_r11.tsv of 2026-12-02 09:56 holds round 12).
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r12_as_r11   # noqa: E402,F401  (the cost view of rounds 11 + 12)
import hz_r11       # noqa: E402
import hz_r13       # noqa: E402


def load_registry():
    """(active, dropped) in hz_r11's form, from content/r13/BATCHES_R13.tsv."""
    active, dropped = collections.OrderedDict(), set()
    for r in hz_r13.ROWS:
        if r['code'] in hz_r13.DROPPED:
            dropped.add(r['code'])
            continue
        active[r['code']] = {'group': r['kind'], 'title': r['note'], 'status': r['status'], 'note': r['note'],
                             'act': r['act']}
    return active, dropped


hz_r11.CUTOFF = hz_r13.CUTOFF_COLUMN
hz_r11.BATCHES_TSV = hz_r13.REGISTRY
hz_r11.load_registry = load_registry
hz_r11.r11_batches = lambda: list(load_registry()[0])
hz_r11.load_tech_plan = lambda: (collections.OrderedDict(), 'none')
hz_r11.plan_is_final = lambda: True
hz_r11.draft_rows = lambda: {}
hz_r11.ROUND = 13
