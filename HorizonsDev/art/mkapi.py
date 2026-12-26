# -*- coding: utf-8 -*-
"""mkapi - writes API_V2.txt: every drawing function of the painter and its kits with its arguments and the first line of its description.
    python mkapi.py            (run it after a change of a kit; it reads the files, it does not import them)"""
import ast
import os
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ('paint', 'kit', 'kit_extra', 'kit_scenery', 'kit_planets', 'kit_props', 'kit_people', 'kit_animals', 'r11kit')


def line(n, src, pre=''):
    a = ast.unparse(n.args)
    doc = (ast.get_docstring(n) or '').strip().split('\n\n')[0].replace('\n', ' ')
    doc = ' '.join(doc.split())
    if not doc:                                        # a comment behind the def line
        t = src[n.lineno - 1]
        doc = t.split('#', 1)[1].strip() if '#' in t else ''
    return '%s%s(%s)%s' % (pre, n.name, a, '   # ' + doc[:330] if doc else '')


out = ['Functions of the painter (written by mkapi.py; rules and examples: PAINTER_V2.md, ART_GUIDE.md).',
       'Units: x and y run from 0 to 1 over the height of the picture; a splash shows x from -0.25 to 1.25, a portrait 0.11 to 0.89.', '']
for f in FILES:
    p = os.path.join(HERE, f + '.py')
    s = open(p, encoding='utf-8').read()
    src = s.split('\n')
    out.append('## ' + f)
    for n in ast.parse(s).body:
        if isinstance(n, ast.FunctionDef) and (not n.name.startswith('_') or n.name in ('_rng', '_tube')):
            out.append(line(n, src))
        elif isinstance(n, ast.ClassDef) and n.name == 'Canvas':
            out += [line(q, src, 'cv.') for q in n.body if isinstance(q, ast.FunctionDef) and not q.name.startswith('_')]
    out.append('')
open(os.path.join(HERE, 'API_V2.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print(len(out), 'lines')
