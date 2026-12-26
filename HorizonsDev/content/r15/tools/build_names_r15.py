# -*- coding: utf-8 -*-
"""Round 15's names registry of the game AS INSTALLED (rounds 1-14): content\\r15\\tools\\names_existing_r15.tsv.

    python -B content\\r15\\tools\\build_names_r15.py      (about a minute; reads the live game only)

HZ\\tools\\build_names_r9.py imported read-only and run with --out here (columns kind type name source hz_batch
tech_era state tech bclass dead).
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'tools')
OUT = os.path.join(HERE, 'names_existing_r15.tsv')
sys.path.insert(0, TOOLS)
import build_names_r9  # noqa: E402

if __name__ == '__main__':
    sys.exit(build_names_r9.main(['--out', OUT]))
