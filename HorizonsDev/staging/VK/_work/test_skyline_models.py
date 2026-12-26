# -*- coding: ascii -*-
"""Runs the skyline_models() function exactly as it stands in build_art_patch.diff against the staged VK table (no
build_art.py involved).   python -I test_skyline_models.py"""
import csv
import os
import sys

WORK = os.path.dirname(os.path.abspath(__file__))
lines = open(os.path.join(WORK, 'build_art_patch.diff')).read().splitlines()
start = lines.index('+def skyline_models():')
body = []
for l in lines[start:]:
    if not l.startswith('+'):
        break
    body.append(l[1:])
g = {'csv': csv, 'os': os, 'sys': sys, 'S': os.path.dirname(os.path.dirname(os.path.dirname(WORK)))}
exec('\n'.join(body), g)
sys.argv = ['x', '--skyline=VK,VZ']
m, bad = g['skyline_models']()
for t in sorted(m):
    print(t, m[t]['lsystem'], m[t]['fscale'], m[t]['finterfacescale'], m[t]['nif'])
print('problems:', bad)
sys.argv = ['x']
print('no batch named:', g['skyline_models']())
