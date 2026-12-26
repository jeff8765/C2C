# -*- coding: utf-8 -*-
"""Moved to HZ\\tools\\rehome_check_r8.py (2026-11-15). This stub runs it with the same arguments."""
import os
import runpy
import sys

T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'rehome_check_r8.py'))
sys.path[0] = os.path.dirname(T)
sys.argv[0] = T
runpy.run_path(T, run_name='__main__')
