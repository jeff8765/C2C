# -*- coding: utf-8 -*-
"""regress_r11.py - proves that the round-12 copy of the weave, with its round-12 block taken as EMPTY, reproduces the
INSTALLED round-11 unit (content\\r11\\TECH_PLAN_R11.tsv and content\\r11\\weave\\out).

    python regress_r11.py      -> regress_r11_last.txt; exit 0 = REGRESS R11 OK

Runs `techweave.py build`, `check`, `emit` with HZ_WEAVE_R12_EMPTY=1 (everything goes to weave\\_regress_r11; the real
plan and out\\ are not touched) and compares: the plan and columns.tsv byte for byte; the emitted module file, the
patch script and the placeholder texts byte for byte except the module file's header comment (line 2, which names round
12); core_patch_techs.json in every key but "about".  Reads the staging folders like emit does (KT's texts are ignored
by an empty round-12 block).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R11W = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'r11', 'weave')
REG = os.path.join(HERE, '_regress_r11')
LOG = os.path.join(HERE, 'regress_r11_last.txt')


def run(cmd):
    env = dict(os.environ, HZ_WEAVE_R12_EMPTY='1')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'techweave.py'), cmd], cwd=HERE, env=env,
                       capture_output=True, text=True)
    return r.returncode, r.stdout


def main():
    lines, bad = [], 0

    def say(s):
        lines.append(s)
        print(s)
    for cmd in ('build', 'check', 'emit'):
        rc, out = run(cmd)
        say('%-6s exit %d' % (cmd, rc))
        bad += rc != 0
    pairs = [(os.path.join(REG, 'TECH_PLAN_R12.tsv'), os.path.join(HERE, 'r11_frozen', 'TECH_PLAN_R11.tsv'), 'exact'),
             (os.path.join(REG, 'columns.tsv'), os.path.join(HERE, 'r11_frozen', 'columns_R11.tsv'), 'exact'),
             (os.path.join(REG, 'out', 'Horizons_TX_CIV4TechInfos.xml'), os.path.join(R11W, 'out', 'Horizons_TX_CIV4TechInfos.xml'), 'line2'),
             (os.path.join(REG, 'out', 'apply_core_patch_techs.py'), os.path.join(R11W, 'out', 'apply_core_patch_techs.py'), 'exact'),
             (os.path.join(REG, 'out', 'Horizons_TX_placeholder_CIV4GameText.xml'), os.path.join(R11W, 'out', 'Horizons_TX_placeholder_CIV4GameText.xml'), 'exact'),
             (os.path.join(REG, 'out', 'core_patch_techs.json'), os.path.join(R11W, 'out', 'core_patch_techs.json'), 'json')]
    for a, b, how in pairs:
        ra, rb = open(a, 'rb').read(), open(b, 'rb').read()
        if how == 'exact':
            ok = ra == rb
        elif how == 'line2':
            la, lb = ra.split(b'\n'), rb.split(b'\n')
            ok = len(la) == len(lb) and all(x == y for i, (x, y) in enumerate(zip(la, lb)) if i != 1)
        else:
            ja, jb = json.loads(ra), json.loads(rb)
            ja.pop('about', None)
            jb.pop('about', None)
            ok = ja == jb
        say('%-5s %-45s %s' % ('SAME' if ok else 'DIFF', os.path.basename(a), {'exact': 'byte for byte', 'line2':
                                                                              'all lines but the header comment',
                                                                              'json': 'every key but "about"'}[how]))
        bad += not ok
    say('REGRESS R11 %s' % ('OK' if not bad else 'FAILED (%d)' % bad))
    open(LOG, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
