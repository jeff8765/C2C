# -*- coding: utf-8 -*-
"""Batch GO (round 10 "Strata", space complementaries; the Listening Node's builders are batch GX's): GL, GW and GO are written by
ONE generator, staging\\GL\\_work\\gen_lwo.py (one table, one live index). This file only runs it.

    python gen_go.py [--check]
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.normpath(os.path.join(HERE, '..', '..', 'GL', '_work', 'gen_lwo.py'))
sys.path.insert(0, os.path.dirname(GEN))
runpy.run_path(GEN, run_name='__main__')
