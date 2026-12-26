# -*- coding: utf-8 -*-
# usage: python showlive.py PATTERN ... ; '=TYPE' for an exact Type; '-s' also prints the strategy text
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl
d = rtl.load_live()
args = [a for a in sys.argv[1:] if a != '-s']
strat = '-s' in sys.argv
pats = [a.upper() for a in args]
for r in d['buildings']:
    hit = False
    for p in pats:
        if p.startswith('='):
            hit = hit or p[1:] == r['type']
        else:
            hit = hit or p in r['type'] or p in r['name'].upper()
    if hit:
        print('## %s | %s | %s | %s col %s %s | cost %s | obs %s | %s' % (r['type'], r['name'], r['cls'], r['tech'],
              rtl.eff_col(r), rtl.TECH_ERA.get(r['tech']), r['cost'], r['obsolete'], r.get('src', '')))
        print('   EFF: ' + r['eff'][:1500])
        print('   REQ: ' + r['req'][:700])
        if strat:
            print('   STRAT: ' + r.get('strategy', '')[:600])
