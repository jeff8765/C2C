# -*- coding: ascii -*-
"""Claim names: python claim.py ZL names_f4.txt  (one display name per line) -> runs names_r14.py --mine"""
import sys, re, subprocess, io
sys.dont_write_bytecode = True
T = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r14\tools\names_r14.py"


def tkey(name):
    return 'BUILDING_HZ_' + re.sub(r'[^A-Z0-9]+', '_', name.upper().replace("'", '')).strip('_')


b = sys.argv[1]
names = [l.strip() for l in io.open(sys.argv[2], encoding='utf-8') if l.strip()]
args = ['%s=%s' % (tkey(n), n) for n in names]
r = subprocess.run([sys.executable, '-B', T, '--exact', '--mine', b] + args, capture_output=True, text=True)
print('\n'.join(l for l in r.stdout.splitlines() if 'PLANNED' not in l))
print(r.stderr[-2000:], 'exit', r.returncode)
