# -*- coding: utf-8 -*-
"""List every DllExport member of CvPlot (CvPlot.h) with the line of its definition in CvPlot.cpp and the member
fields / calls its body touches, so we can judge what a visual proxy plot must mirror. Read only.

Usage: python -I exported_plot_funcs.py  > exported_plot_funcs_out.txt
"""
import re

SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\c2c\Sources"
h = open(SRC + r'\CvPlot.h', encoding='latin-1').read().splitlines()
cpp = open(SRC + r'\CvPlot.cpp', encoding='latin-1').read()
cpp_lines = cpp.splitlines()
DEF = open(SRC + r'\CvGameCoreDLL.def', encoding='latin-1').read()

for i, line in enumerate(h, 1):
    if 'DllExport' not in line or line.strip().startswith('//'):
        continue
    m = re.search(r'(\w+)\s*\(', line.split('DllExport', 1)[1])
    if not m:
        continue
    name = m.group(1)
    inline = '{' in line
    # find definition
    dm = re.search(r'^[^\n;]*\bCvPlot::%s\s*\(' % name, cpp, re.M)
    body, dline = '', None
    if dm:
        dline = cpp.count('\n', 0, dm.start()) + 1
        # grab the body by brace matching
        j = cpp.index('{', dm.end())
        depth, k = 0, j
        while True:
            if cpp[k] == '{':
                depth += 1
            elif cpp[k] == '}':
                depth -= 1
                if depth == 0:
                    break
            k += 1
        body = cpp[j:k + 1]
    elif inline:
        body = line
    members = sorted(set(re.findall(r'\bm_\w+', body)))
    calls = sorted(set(re.findall(r'\b(GC\.getMap\(\)|plotDirection|plotCardinalDirection|getAdjacent\w*|adjacent\(\)|area\(\)|GET_PLAYER|GET_TEAM|GC\.getGame\(\)|gDLL->\w+)', body)))
    renamed = 'def-alias' if ('@CvPlot@@' in DEF and ('?%s@CvPlot' % name) in DEF) else ''
    print('%-34s h:%-4d cpp:%-6s %s %s\n      members %s\n      reaches %s' % (
        name, i, dline if dline else ('inline' if inline else '?'), renamed, '(%d lines)' % body.count('\n'),
        members, calls))
