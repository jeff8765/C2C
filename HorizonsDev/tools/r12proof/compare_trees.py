# -*- coding: ascii -*-
"""Round 12 proof helper: compare two folder trees byte for byte.

    python compare_trees.py <tree A> <tree B> [--diff-lines]

Prints: files only in A, only in B, differing; with --diff-lines the changed lines of each differing text file.
Exit 0 when the trees are identical, 1 otherwise. Read only.
"""
import difflib, hashlib, os, sys


def listing(root):
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for f in files:
            p = os.path.join(base, f)
            out[os.path.relpath(p, root).replace(os.sep, '/')] = p
    return out


def h(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main(a, b, diff_lines=False):
    la, lb = listing(a), listing(b)
    only_a = sorted(set(la) - set(lb))
    only_b = sorted(set(lb) - set(la))
    differ = sorted(k for k in set(la) & set(lb) if os.path.getsize(la[k]) != os.path.getsize(lb[k]) or h(la[k]) != h(lb[k]))
    print('files: %d in A, %d in B; only in A %d, only in B %d, differing %d' % (len(la), len(lb), len(only_a), len(only_b), len(differ)))
    for k in only_a[:20]:
        print('  only in A: ' + k)
    for k in only_b[:20]:
        print('  only in B: ' + k)
    for k in differ[:20]:
        print('  differs: ' + k)
        if diff_lines:
            ta = open(la[k], 'rb').read().decode('latin-1').splitlines(True)
            tb = open(lb[k], 'rb').read().decode('latin-1').splitlines(True)
            for l in difflib.unified_diff(ta, tb, 'A/' + k, 'B/' + k, n=1):
                sys.stdout.write('    ' + l if l.endswith('\n') else '    ' + l + '\n')
    return 0 if not (only_a or only_b or differ) else 1


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    sys.exit(main(args[0], args[1], '--diff-lines' in sys.argv))
