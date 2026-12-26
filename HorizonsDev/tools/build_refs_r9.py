# -*- coding: utf-8 -*-
"""Builds round 9's reference cache of the INSTALLED game (rounds 1-8 of the pack included):
HZ\\content\\r9\\tools_wip\\hz_refs_r9_installed.json, same shape as tools\\hz_refs.json.

    python build_refs_r9.py            (about 15 s, one core)

How: tools\\build_refs.py main() is imported read-only and run with
  * HZ_EXCLUDE cleared - the Horizons module is part of the game that round 9 is judged against (VALIDATOR_R9.md,
    "Judging base");
  * HZ_REFS_OUT pointing here (build_refs writes os.path.join(tools, HZ_REFS_OUT): an absolute path wins);
  * hz_r7.cost_columns_view completed with round 8's 175 technologies (hz_r9.patch_cost_view): content\\r7\\
    cost_columns.tsv has no row for them and build_refs would stop.
Nothing under HZ\\tools, HZ\\content\\r7 or HZ\\content\\r8 is written. Run it again whenever the installed game
changes (the validator says so when the cache is older than the Horizons module folder).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'hz_refs_r9_installed.json')
os.environ['HZ_EXCLUDE'] = ''
os.environ['HZ_REFS_OUT'] = OUT
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402

sys.path.insert(0, os.path.join(hz_r9.HZ, 'tools'))
import hz_r7  # noqa: E402
hz_r9.patch_cost_view(hz_r7)
import build_refs  # noqa: E402

if __name__ == '__main__':
    build_refs.main()
    print('wrote %s' % OUT)
