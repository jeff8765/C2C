# -*- coding: utf-8 -*-
"""Builds round 11's reference cache of the game AS INSTALLED TODAY (Horizons rounds 1-10, XB, XR, the wonder
rebalance and the capstone buff included): HZ\\tools\\hz_refs_r11_installed.json, same shape as tools\\hz_refs.json.

    python tools\\build_refs_r11.py        (about 15 s, one core)

Exactly tools\\build_refs_r9.py with another output file (that one's cache, hz_refs_r9_installed.json, was written
2026-11-16 15:03, before the round-10 install, and is not round 11's to rewrite): tools\\build_refs.py main() is
imported read-only and run with HZ_EXCLUDE cleared, HZ_REFS_OUT pointing at the new file and hz_r7.cost_columns_view
completed with round 8's technologies (hz_r9.patch_cost_view). Run it again after every install; validate_r11.py
says so when the cache is older than the installed Horizons module.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'hz_refs_r11_installed.json')
os.environ['HZ_EXCLUDE'] = ''
os.environ['HZ_REFS_OUT'] = OUT
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402
import hz_r7  # noqa: E402
hz_r9.patch_cost_view(hz_r7)
import hz_r11  # noqa: E402
hz_r11.patch_cost_view(hz_r7)       # tools-B Part 3: after the round-11 install its technologies are live - their cost
                                    # columns come from the plan (frozen, never the live iGridX), like round 8's
import hz_r12  # noqa: E402
hz_r12.patch_cost_view(hz_r7)       # r12-tools2 2026-12-02: round 12's 22 technologies are live since the install;
                                    # their cost columns come from content\r12\TECH_PLAN_R12.tsv the same way
import hz_r14  # noqa: E402
hz_r14.patch_cost_view(hz_r7)       # r14-tools 2026-12-06: round 14's 112 technologies once live (none before the install)
import importlib.util as _ilu15  # noqa: E402  (round 15: by path - content/r15/tools has an hz_r15 of its own)
_sp15 = _ilu15.spec_from_file_location('hz_r15_tools', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hz_r15.py'))
hz_r15 = _ilu15.module_from_spec(_sp15)
_sp15.loader.exec_module(hz_r15)
hz_r15.patch_cost_view(hz_r7)       # r14-tools round 15: round 15's 9 technologies once live (none before the install)
import build_refs  # noqa: E402

if __name__ == '__main__':
    build_refs.main()
    print('wrote %s' % OUT)
