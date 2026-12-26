# -*- coding: utf-8 -*-
"""The game AS IT IS NOW (after round 13's install) read into a SEPARATE cache for comparison with
hz_refs_r14.json: content\\r14\\tools\\_round\\hz_refs_now.json. Same method as build_refs_r14.py (build_refs.main()
imported read-only from HZ\\tools). Run it under run_guarded.py so nothing outside content\\r14 can be written:

    python -B run_guarded.py "<R14>" build_refs_now_r14.py
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'tools')
OUT = os.path.join(HERE, '_round', 'hz_refs_now.json')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
os.environ['HZ_EXCLUDE'] = ''
os.environ['HZ_REFS_OUT'] = OUT
sys.path.insert(0, TOOLS)
import hz_r9  # noqa: E402
import hz_r7  # noqa: E402
hz_r9.patch_cost_view(hz_r7)
import hz_r11  # noqa: E402
hz_r11.patch_cost_view(hz_r7)
import hz_r12  # noqa: E402
hz_r12.patch_cost_view(hz_r7)
import build_refs  # noqa: E402

if __name__ == '__main__':
    build_refs.main()
    print('wrote %s' % OUT)
