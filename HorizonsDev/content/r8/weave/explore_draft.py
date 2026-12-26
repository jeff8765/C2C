# -*- coding: utf-8 -*-
"""Exploration helper: shows every draft entry against the live graph.

Usage: python explore_draft.py [THREAD ...]
"""
import csv, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R7 = os.path.join(HERE, 'r7_frozen')        # round 8: round 7's inputs, copied
INPUTS = os.path.join(HERE, 'inputs')

rows = list(csv.DictReader(open(os.path.join(INPUTS, 'tech_graph.tsv'), encoding='utf-8'), delimiter='\t'))
T = {r['type']: r for r in rows}
byname = {r['name'].lower(): r for r in rows}
draft = list(csv.DictReader(open(os.path.join(R7, 'TECH_PLAN_R7_draft.tsv'), encoding='utf-8'), delimiter='\t'))
newnames = {d['name'].lower(): d for d in draft}

def lst(s):
    return [t for t in s.replace(';', ' ').split() if t.strip()] if s else []

def nlst(s):
    return [t.strip() for t in s.split(';') if t.strip()] if s else []

def short(t):
    r = T[t]
    return '%s(%s,%s)' % (r['name'], r['x'], r['y'])

def desc_old(r):
    return '%s [%s x%s y%s] OR{%s} AND{%s}' % (
        r['name'], r['era'][:4], r['x'], r['y'],
        '; '.join(short(t) for t in lst(r['or'])), '; '.join(short(t) for t in lst(r['and'])))

dependents = collections.defaultdict(list)
for r in rows:
    if r['disabled'] != '0':
        continue
    for t in lst(r['or']):
        dependents[t].append((r['type'], 'or'))
    for t in lst(r['and']):
        dependents[t].append((r['type'], 'and'))

def show(n):
    k = n.strip().lower()
    if k in newnames:
        return 'NEW ' + newnames[k]['name'] + ' [' + newnames[k]['era'][:4] + ']'
    r = byname[k]
    s = desc_old(r)
    if r['disabled'] != '0':
        s += '  DISABLED'
    return s

want = set(a.upper() for a in sys.argv[1:])
for d in draft:
    if want and d['thread'] not in want:
        continue
    print('=' * 100)
    print('%s %s  "%s"  era=%s' % (d['thread'], d['type'], d['name'], d['era']))
    print('   note: ' + d['note'])
    print('   FROM : ' + show(d['from']))
    k = d['from'].strip().lower()
    if k in byname:
        r = byname[k]
        print('          its dependents: ' + '; '.join('%s/%s' % (short(t), f) for t, f in dependents[r['type']]))
    for n in nlst(d['also']):
        print('   ALSO : ' + show(n))
    for n in nlst(d['to']):
        print('   TO   : ' + show(n))
