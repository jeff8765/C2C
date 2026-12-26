# -*- coding: utf-8 -*-
"""Tech DAG with 'guaranteed ancestor' sets. usage: python techdag.py TECH_A TECH_B ...  (prints prereqs and tests ancestry pairs A<B)"""
import sys, os, pickle
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'techdag.pkl')
def ln(e): return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def build():
    root = etree.parse(MOD + r'\XML\Technologies\CIV4TechInfos.xml', etree.XMLParser(remove_comments=True)).getroot()
    AND, OR, X, DIS = {}, {}, {}, {}
    for e in root.iter():
        if ln(e) != 'TechInfo': continue
        d = dict((ln(c), c) for c in e if ln(c))
        t = (d['Type'].text or '').strip()
        AND[t] = [(c.text or '').strip() for c in d['AndPreReqs']] if 'AndPreReqs' in d else []
        OR[t] = [(c.text or '').strip() for c in d['OrPreReqs']] if 'OrPreReqs' in d else []
        AND[t] = [a for a in AND[t] if a]
        OR[t] = [a for a in OR[t] if a]
        X[t] = int((d['iGridX'].text or '0').strip()) if 'iGridX' in d else 0
        DIS[t] = ('bDisable' in d and (d['bDisable'].text or '').strip() == '1')
    return AND, OR, X, DIS
if os.path.exists(CACHE):
    AND, OR, X, DIS = pickle.load(open(CACHE, 'rb'))
else:
    AND, OR, X, DIS = build()
    pickle.dump((AND, OR, X, DIS), open(CACHE, 'wb'))
_memo = {}
def anc(t):
    """techs guaranteed to be known when t is known (excluding t itself)"""
    if t in _memo: return _memo[t]
    _memo[t] = set()   # cycle guard
    s = set()
    for a in AND.get(t, []):
        if a in AND:
            s.add(a); s |= anc(a)
    ors = [o for o in OR.get(t, []) if o in AND and not DIS.get(o)]
    if ors:
        inter = None
        for o in ors:
            so = anc(o) | {o}
            inter = so if inter is None else (inter & so)
        s |= inter
    _memo[t] = s
    return s
def guaranteed(early, late):
    return early == late or early in anc(late)
if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'pairs':
        for p in args[1:]:
            a, b = p.split('<')
            print('%-40s before %-40s : %s' % (a, b, guaranteed(a, b)))
    else:
        for t in args:
            print(t, 'x%d' % X[t], 'AND', AND[t], 'OR', OR[t], 'n_anc', len(anc(t)))
