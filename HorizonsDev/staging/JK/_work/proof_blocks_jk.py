"""Proof that batch JK's marked blocks apply, revert byte for byte and coexist with the city governor's blocks in
either install order - on COPIES (read only towards the game; Python 3).

    python -I proof_blocks_jk.py         writes proof\\*.py / *.xml and proof_blocks_jk.txt next to this script

The payload is applied with the semantics of round 11's apply_core_patch_lg.py (anchor exactly once at the start of a
line, insert after / before it, revert = remove exactly the inserted text); the governor's blocks with the HOOKS table
and strip_hooks() of HorizonsDev\\governor\\install_governor.py itself (imported, its install() is not called).
The compile check of the results runs in the game's python24.dll: proof_compile_py24.py (see notes_JK.md).
"""
import importlib.util
import os
import re
import sys
import xml.dom.minidom
sys.dont_write_bytecode = True		# importing install_governor must not leave a .pyc in the governor's folder

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.dirname(HZ)
MAINUI = os.path.join(MOD, 'Assets', 'Python', 'Screens', 'CvMainInterface.py')
INIT = os.path.join(MOD, 'Assets', 'Config', 'init.xml')
OUT = os.path.join(HERE, 'proof')
LINES = []


def say(s):
    LINES.append(s)


def read(p):
    return open(p, 'rb').read().decode('latin-1')


def parse_md(path):
    out, anchor, target = [], None, None
    for kind, body in re.findall(r'^```([a-z-]+)[ \t]*\n(.*?)^```[ \t]*$', read(path).replace('\r\n', '\n'), re.M | re.S):
        if kind == 'file':
            target = body.strip()
        elif kind == 'anchor':
            anchor = body
        elif kind in ('insert-before', 'insert-after'):
            out.append((target, anchor, kind.split('-')[1], body))
            anchor = None
    return out


def at_line_start(src, anchor):
    n = 0
    for m in re.finditer(re.escape(anchor), src):
        if m.start() == 0 or src[m.start() - 1] == '\n':
            n += 1
    return n


def apply_jk(src, patches):
    for target, anchor, where, text in patches:
        if at_line_start(src, anchor) != 1:
            raise ValueError('anchor found %d times: %r' % (at_line_start(src, anchor), anchor[:60]))
        if where == 'after':
            src = src.replace(anchor, anchor + text, 1)
        else:
            src = src.replace(anchor, text + anchor, 1)
    return src


def revert_jk(src, patches):
    for target, anchor, where, text in patches:
        if src.count(text) != 1:
            raise ValueError('inserted text found %d times' % src.count(text))
        src = src.replace(text, '', 1)
    return src


spec = importlib.util.spec_from_file_location('install_governor', os.path.join(HZ, 'governor', 'install_governor.py'))
IG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(IG)


def apply_gov(src):
    """install_governor.install() on a text (MAINUI's hooks only)."""
    src = IG.strip_hooks(IG.MAINUI, src)
    for f, begin, end, anchor, where, block in IG.HOOKS:
        if f != IG.MAINUI:
            continue
        if src.count(anchor) != 1:
            raise ValueError('governor anchor %s found %d times' % (begin.strip(), src.count(anchor)))
        block = begin + '\n' + block + end + '\n'
        if where == 'after':
            src = src.replace(anchor, anchor + block, 1)
        else:
            src = src.replace(anchor, block + anchor, 1)
    return src


def undo_gov(src):
    return IG.strip_hooks(IG.MAINUI, src)


def save(name, src):
    p = os.path.join(OUT, name)
    f = open(p, 'wb')
    f.write(src.encode('latin-1'))
    f.close()
    return p


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    mp = parse_md(os.path.join(HERE, 'blocks', 'patch_mainui_JK.md'))
    ip = parse_md(os.path.join(HERE, 'blocks', 'patch_init_JK.md'))
    live = read(MAINUI)
    base = undo_gov(live)				# the file without the governor (what install_governor --undo leaves)
    ok = True

    def check(name, cond):
        say('%s  %s' % (cond and 'PASS' or 'FAIL', name))
        return cond
    for patch in mp:
        ok &= check('anchor once at a line start in the live file: %r' % patch[1].splitlines()[0].strip()[:50],
                    at_line_start(live, patch[1]) == 1)
        ok &= check('  ... and in the file without the governor', at_line_start(base, patch[1]) == 1)
        ok &= check('  the inserted text holds no governor marker and no other fence',
                    'CITYGOVERNOR' not in patch[3] and len(re.findall(r'# horizons-', patch[3])) == 2)
    # order A: JK first, then the governor
    a1 = apply_jk(base, mp)
    a2 = apply_gov(a1)
    ok &= check('A: JK then governor: every governor anchor found exactly once (apply_gov raises otherwise)', a2 != a1)
    ok &= check('A: governor --undo leaves JK intact', undo_gov(a2) == a1)
    ok &= check('A: JK revert after governor --undo gives the original back', revert_jk(undo_gov(a2), mp) == base)
    ok &= check('A: JK revert with the governor in place leaves exactly the governor state', revert_jk(a2, mp) == apply_gov(base))
    # order B: governor first (the live state), then JK
    b1 = apply_jk(live, mp)
    ok &= check('B: governor then JK (the live file): JK revert gives the live file back byte for byte', revert_jk(b1, mp) == live)
    ok &= check('B: a governor re-install (strip + insert) over JK keeps JK', apply_gov(b1) == b1)
    ok &= check('B: same file whatever the order', apply_gov(apply_jk(base, mp)) == apply_jk(apply_gov(base), mp))
    ok &= check('B: each JK block present once', b1.count('# horizons-history begin') == 4 and b1.count('# horizons-history end') == 4)
    save('CvMainInterface_jk_only.py', a1)
    save('CvMainInterface_jk_then_gov.py', a2)
    save('CvMainInterface_live_plus_jk.py', b1)
    # init.xml
    il = read(INIT)
    crlf = '\r\n' in il				# init.xml is CRLF (with one stray CR): the payload takes the file's line ends
    say('init.xml line ends: %s, %d CR, %d LF' % (crlf and 'CRLF' or 'LF', il.count('\r'), il.count('\n')))
    if crlf:
        ip = [(t, a.replace('\n', '\r\n'), w, x.replace('\n', '\r\n')) for t, a, w, x in ip]
    i1 = apply_jk(il, ip)
    back = revert_jk(i1, ip)
    ok &= check('init.xml: anchor once, revert gives the live file back byte for byte', back == il)
    try:
        xml.dom.minidom.parseString(i1.encode('latin-1'))
        wf = True
    except Exception as e:
        say('XML error: %s' % e)
        wf = False
    ok &= check('init.xml with the JK line is well-formed XML', wf)
    ok &= check('init.xml: the events line follows WoodlandCycle', i1.find('<events module="HzHistory"/>') > i1.find('WoodlandCycle'))
    save('init_plus_jk.xml', i1)
    # show the four blocks in place (3 lines of context)
    for patch in mp:
        k = b1.find(patch[3])
        s = b1.rfind('\n', 0, max(0, b1.rfind('\n', 0, k - 1) - 1))
        e = k + len(patch[3])
        for _ in range(2):
            e = b1.find('\n', e + 1)
        say('--- in place:\n' + b1[s + 1:e].replace('\t', '    '))
    say('%s' % (ok and 'ALL PASS' or 'SOME FAILED'))
    f = open(os.path.join(HERE, 'proof_blocks_jk.txt'), 'w', encoding='ascii', newline='\n')
    f.write('\n'.join(LINES) + '\n')
    f.close()
    print('\n'.join([l for l in LINES if l.startswith(('PASS', 'FAIL', 'ALL', 'SOME'))]))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
