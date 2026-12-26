# -*- coding: ascii -*-
"""Batch IB helper (read-only): print live buildings whose name or Type matches a pattern, with technology, new-grid
column, obsolete technology and its column, replacement, map categories.

    python look_ib.py <regex> [<regex> ...]
"""
import os, re, sys, pickle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grid_ib as G

CACHE = os.path.join(HERE, '_live_cache.pkl')


def load():
    if os.path.isfile(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    import live_types as L
    import c2c_model as M
    live, files = L.load_all()
    text = M.load_gametext()[0]
    out = {}
    for t, e in live['building'].items():
        out[t] = dict(name=M.clean_name(text.get(e.get('Description') or '', '') or '') or '',
                      tech=e.get('PrereqTech') or '', obs=e.get('ObsoleteTech') or '',
                      obsto=e.get('ObsoletesToBuilding') or '',
                      maps=','.join(x.replace('MAPCATEGORY_', '') for x in e.list('MapCategoryTypes')),
                      maxg=e.get('iMaxGlobalInstances') or '', maxp=e.get('iMaxPlayerInstances') or '',
                      cost=e.get('iCost') or '')
    pickle.dump(out, open(CACHE, 'wb'))
    return out


if __name__ == '__main__':
    b = load()
    col = G.columns()
    for pat in sys.argv[1:]:
        rx = re.compile(pat, re.I)
        for t, d in sorted(b.items()):
            if rx.search(t) or rx.search(d['name']):
                print('%-44s %-34s %-34s c%-4s obs %-30s c%-4s -> %-28s %s %s' % (
                    t, d['name'][:34], d['tech'], col.get(d['tech'], '?'), d['obs'], col.get(d['obs'], '-'),
                    d['obsto'], d['maps'], 'W' if d['maxg'] not in ('', '-1', '0') else ''))
