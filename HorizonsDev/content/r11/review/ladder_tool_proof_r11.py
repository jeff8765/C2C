"""Proof for item 9 (round 11 integration): tools\\language_ladder.py --v2 / --undo on a COPY of the installed core
civic file. Never touches the game: the installed CIV4CivicInfos.xml and its .pre-language-ladder.bak are COPIED to
<scratch>\\Assets\\XML\\Civilizations and the tool runs there with --root.

    python content\\r11\\review\\ladder_tool_proof_r11.py <scratch dir>

Checks: the copy starts as v1 (decision 1, installed); --v2 gives exactly decision 22's values for the eight core rungs
(gold / research / culture / espionage); every byte outside those numbers unchanged; --undo returns the backup's bytes;
then plain (v1) returns the installed bytes.  Last line RESULT: n checks, m failed.
"""
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
MOD = os.path.dirname(HZ)
SRC = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
TOOL = os.path.join(HZ, 'tools', 'language_ladder.py')
DEC22 = {'CIVIC_NATIVE_LANGUAGE': (6, 6, 1, 0), 'CIVIC_TRADE_LANGUAGE': (13, 13, 3, 0), 'CIVIC_INTERPRETERS': (19, 19, 4, 1),
         'CIVIC_CODIFIED': (34, 35, 5, 0), 'CIVIC_WORLD_LANGUAGE': (44, 44, 7, -2),
         'CIVIC_UNIVERSAL_TRANSLATOR': (61, 61, 10, -3), 'CIVIC_TELEPATHIC': (70, 70, 15, -10),
         'CIVIC_XENOSEMIOTIC': (82, 90, 20, -5)}
DEC1 = {'CIVIC_NATIVE_LANGUAGE': (6, 6, 1, 0), 'CIVIC_TRADE_LANGUAGE': (13, 13, 3, 0), 'CIVIC_INTERPRETERS': (19, 19, 4, 1),
        'CIVIC_CODIFIED': (30, 30, 5, 0), 'CIVIC_WORLD_LANGUAGE': (37, 37, 7, -2),
        'CIVIC_UNIVERSAL_TRANSLATOR': (50, 50, 10, -3), 'CIVIC_TELEPATHIC': (60, 60, 15, -10),
        'CIVIC_XENOSEMIOTIC': (70, 80, 20, -5)}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def ladder(p):
    s = re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
    out = {}
    for b in re.findall(r'<CivicInfo>.*?</CivicInfo>', s, re.S):
        t = re.search(r'<Type>(\w+)</Type>', b)
        if t and t.group(1) in DEC22:
            cm = re.search(r'<CommerceModifiers>(.*?)</CommerceModifiers>', b, re.S)
            v = [int(x) for x in re.findall(r'<iCommerce>(-?\d+)</iCommerce>', cm.group(1))] + [0] * 4
            out[t.group(1)] = tuple(v[:4])
    return out


def strip_numbers(p):
    """the file with the eight civics' CommerceModifiers numbers blanked: equal = nothing else changed"""
    s = open(p, 'rb').read().decode('utf-8', 'replace')
    return re.sub(r'<CommerceModifiers>.*?</CommerceModifiers>', '<CM/>', s, flags=re.S)


def main(scratch):
    root = os.path.join(scratch, 'mod')
    d = os.path.join(root, 'Assets', 'XML', 'Civilizations')
    if os.path.isdir(root):
        shutil.rmtree(root)
    os.makedirs(d)
    tgt = os.path.join(d, 'CIV4CivicInfos.xml')
    shutil.copy2(SRC, tgt)
    shutil.copy2(SRC + '.pre-language-ladder.bak', tgt + '.pre-language-ladder.bak')
    installed, backup = sha(SRC), sha(SRC + '.pre-language-ladder.bak')
    res = []

    def check(name, ok, detail=''):
        res.append((name, ok, detail))
        print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, ('  [' + detail + ']') if detail and not ok else ''))

    def tool(*a):
        p = subprocess.run([sys.executable, TOOL] + list(a) + ['--root', root], capture_output=True, text=True)
        return (p.stdout + p.stderr).strip().splitlines()[-1] if (p.stdout + p.stderr).strip() else '(no output)'

    check('the copy starts as the installed v1 (decision 1)', ladder(tgt) == DEC1, str(ladder(tgt)))
    print('  --check:', tool('--check'))
    print('  --v2:', tool('--v2'))
    v2 = ladder(tgt)
    check('--v2 = decision 22 for all eight core rungs (Codified 34/35)', v2 == DEC22,
          ' '.join('%s=%s' % (k, v2.get(k)) for k in DEC22 if v2.get(k) != DEC22[k]))
    check('--v2 changed nothing outside the CommerceModifiers numbers', strip_numbers(tgt) == strip_numbers(SRC))
    print('  --undo:', tool('--undo'))
    check('--undo returns the pre-ladder backup byte for byte', sha(tgt) == backup)
    print('  v1:', tool())
    check('v1 again returns the installed bytes', sha(tgt) == installed)
    print('  --v2 again:', tool('--v2'))
    print('  --undo from v2:', tool('--undo'))
    check('--undo straight from v2 returns the backup byte for byte', sha(tgt) == backup)
    check('the installed file was not touched', sha(SRC) == installed)
    n = len([r for r in res if not r[1]])
    print('RESULT: %d checks, %d failed' % (len(res), n))
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
