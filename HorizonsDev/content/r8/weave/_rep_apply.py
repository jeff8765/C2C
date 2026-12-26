# -*- coding: utf-8 -*-
"""_rep_apply.py - repair pass (2026-11-15): rebuild weave_src_r8.py = the last VALID source (_valid_0012) + the hand
edits of _rep_edits.py (EDITS: type -> fields to replace in its N(...) call). Idempotent: always starts from the valid
copy, so the edits file is the whole record of the repair.

    python _rep_apply.py          writes weave_src_r8.py and prints old -> new per edited row
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BASE = os.path.join(HERE, '_valid_0012', 'weave_src_r8.py')
OUT = os.path.join(HERE, 'weave_src_r8.py')


def lit(node):
    return ast.literal_eval(node)


def calls(src):
    tree = ast.parse(src)
    out = {}
    for st in tree.body:
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and getattr(st.value.func, 'id', '') == 'N':
            c = st.value
            a = [lit(x) for x in c.args]
            kw = dict((k.arg, lit(k.value)) for k in c.keywords)
            f = {'type': a[0], 'slot': a[1], 'row': a[2], 'or_': a[3],
                 'and_': list(a[4]) if len(a) > 4 else kw.get('and_', []),
                 'to': [tuple(t) for t in (a[5] if len(a) > 5 else kw.get('to', []))],
                 'dev': kw.get('dev'), 'leaf': kw.get('leaf', False), 'era': kw.get('era')}
            out[f['type']] = (st.lineno, st.end_lineno, f)
    return out


def fmt(f):
    q = repr
    to = '[' + ', '.join('(' + ', '.join(q(v) for v in tt) + ')' for tt in f['to']) + ']'
    return 'N(%s, %s, %d, %s, %s, %s%s%s%s)' % (
        q(f['type']), q(f['slot']), f['row'], q(f['or_']), '[' + ', '.join(q(a) for a in f['and_']) + ']', to,
        (',\n  dev=' + q(f['dev'])) if f['dev'] else '', ', leaf=True' if f['leaf'] else '',
        (', era=%s' % q(f['era'])) if f['era'] else '')


def main():
    import importlib
    import _rep_edits
    importlib.reload(_rep_edits)
    src = open(BASE, encoding='utf-8').read()
    lines = src.split('\n')
    cs = calls(src)
    repl = {}
    for t, ch in _rep_edits.EDITS.items():
        if t not in cs:
            raise SystemExit('no N() entry for %s' % t)
        a, b, f = cs[t]
        g = dict(f)
        g.update(ch)
        repl[a] = (b, fmt(g))
        print('%-34s %s,%s %s %s -> %s,%s %s %s%s' % (t[8:], f['slot'], f['row'], f['or_'], f['and_'], g['slot'], g['row'],
                                                   g['or_'], g['and_'], (' era ' + g['era']) if g['era'] != f['era'] else ''))
    out = []
    i = 1
    while i <= len(lines):
        if i in repl:
            b, txt = repl[i]
            out.append(txt)
            i = b + 1
        else:
            out.append(lines[i - 1])
            i += 1
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(out))
    print('wrote weave_src_r8.py (%d rows edited)' % len(repl))


if __name__ == '__main__':
    main()
