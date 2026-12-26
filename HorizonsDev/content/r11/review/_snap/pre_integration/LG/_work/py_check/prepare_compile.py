# -*- coding: utf-8 -*-
"""Writes the input folder of compile_lg.py: LG's HzGrandeur.py, HzGrandeurData.py, wrappers_LG.py, and the three core
files of the INSTALLED game as apply_core_patch_lg.py leaves them (patch_text on the installed bytes; the game is
only read). python prepare_compile.py <out dir>"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
LG = os.path.dirname(WORK)
HZ = os.path.dirname(os.path.dirname(LG))
MOD = os.path.dirname(HZ)
sys.dont_write_bytecode = True
sys.path.insert(0, WORK)
import apply_core_patch_lg as P


def main(out):
    os.makedirs(out, exist_ok=True)
    names = []
    for rel in ('Python/Contrib/HzGrandeur.py', 'Python/Contrib/HzGrandeurData.py', 'Python/wrappers_LG.py'):
        n = rel.split('/')[-1]
        open(os.path.join(out, n), 'wb').write(open(os.path.join(LG, *rel.split('/')), 'rb').read())
        names.append(n)
    for rel in P.FILES:
        raw = open(os.path.join(MOD, *rel.split('/')), 'rb').read()
        n = 'patched_' + rel.split('/')[-1]
        open(os.path.join(out, n), 'wb').write(P.patch_text(rel, raw, os.path.join(LG, 'Python')))
        names.append(n)
    open(os.path.join(out, 'files.txt'), 'w').write('\n'.join(names) + '\n')
    print('prepared %d files in %s' % (len(names), out))


if __name__ == '__main__':
    main(sys.argv[1])
