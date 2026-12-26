# -*- coding: utf-8 -*-
import pickle, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
C = pickle.load(open(os.path.join(HERE, 'cache.pkl'), 'rb'))
B, T, BO, NAMES, TEXT = C['B'], C['T'], C['BO'], C['names'], C['text']

def leaves(v, name=None):
    """all leaf (name, text) pairs below a converted value"""
    out = []
    if isinstance(v, str):
        return [(name, v)]
    for n, c in v:
        out.extend(leaves(c, n))
    return out

def vals(b, tag, leaf=None):
    v = b.get(tag)
    if v is None:
        return []
    return [t for n, t in leaves(v, tag) if leaf is None or n == leaf]

def cats(b):
    return vals(b, 'MapCategoryTypes')

def tech(b):
    return b.get('PrereqTech') if isinstance(b.get('PrereqTech'), str) else None

def techs(b):
    out = []
    if tech(b):
        out.append(tech(b))
    out += vals(b, 'TechTypes')
    return out

def live_tech(t):
    return t in T and not T[t]['disabled']

def is_live(b):
    ts = techs(b)
    return all(live_tech(t) for t in ts)

def x_of(b):
    xs = [T[t]['x'] for t in techs(b) if t in T]
    return max(xs) if xs else None

def free_bonuses(b):
    v = b.get('ExtraFreeBonuses')
    out = []
    if v is None or isinstance(v, str):
        return out
    for n, c in v:
        d = dict(c) if not isinstance(c, str) else {}
        out.append((d.get('FreeBonus'), d.get('iNumFreeBonuses')))
    return out

def req_bonuses(b):
    out = []
    if isinstance(b.get('Bonus'), str) and b.get('Bonus'):
        out.append(('AND', b['Bonus']))
    for t in vals(b, 'PrereqBonuses'):
        out.append(('OR', t))
    return out

def show(v, depth=1, skip=('TechYieldChanges', 'TechHappinessChanges', 'TechHealthChanges')):
    out = []
    for n, c in v:
        if isinstance(c, str):
            out.append('  ' * depth + '%s = %s' % (n, c))
        else:
            if n in skip:
                out.append('  ' * depth + '%s: <%d skipped>' % (n, len(c)))
                continue
            flat = ' '.join('%s=%s' % (a, b_) for a, b_ in leaves(c, n))
            if len(flat) < 240:
                out.append('  ' * depth + '%s: %s' % (n, flat))
            else:
                out.append('  ' * depth + n + ':')
                out.extend(show(c, depth + 1, skip))
    return out

def dump(t):
    b = B[t]
    print('=== %s  [%s]  (%s)' % (t, NAMES.get(t), b['_file']))
    print('\n'.join(show([(k, v) for k, v in b.items() if not k.startswith('_')])))
