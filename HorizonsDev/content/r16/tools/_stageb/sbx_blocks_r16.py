# -*- coding: utf-8 -*-
"""Sandbox proof of tools/apply_core_patch_sw.py (new_tools copy) on COPIES of the game's two patched files
(r16-census, Stage B preparation 2026-12-07). Reads the live CvRandomEventInterface.py and init.xml, writes only under
content/r16/tools/_stageb/sbx/blocks; the game is not touched.

    python -B sbx_blocks_r16.py      -> last line "BLOCKS: PASS" or "BLOCKS: FAIL (...)"

Steps: copy the two files; check (exit 0, both 'pending'); apply; the python block sits directly after
'# horizons-voyages end' and the xml block directly after '<!-- horizons-voyages end -->'; the inserted text equals
the payload; apply again = no change; revert; both files byte-equal to the copies; no backup left.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
MOD = os.path.dirname(HZ)
SBX = os.path.join(HERE, 'sbx', 'blocks')
TOOL = os.path.join(HERE, 'new_tools', 'apply_core_patch_sw.py')
PAYLOAD = os.path.join(HZ, 'content', 'r16', 'staging', 'SW', '_work')
REI = os.path.join('Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
INIT = os.path.join('Assets', 'Config', 'init.xml')


def run(mode):
    r = subprocess.run([sys.executable, '-B', TOOL, mode, '--root', SBX, '--payload', PAYLOAD],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    if os.path.isdir(SBX):
        shutil.rmtree(SBX)
    orig = {}
    for rel in (REI, INIT):
        dst = os.path.join(SBX, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(MOD, rel), dst)
        orig[rel] = open(dst, 'rb').read()
    fails = []
    rc, out = run('check')
    print('check: rc %d' % rc)
    if rc != 0 or out.count('pending') < 2:
        fails.append('check')
        print(out)
    rc, out = run('apply')
    print('apply: rc %d' % rc)
    if rc != 0:
        fails.append('apply')
        print(out)
    rei = open(os.path.join(SBX, REI), 'rb').read().decode('latin-1').replace('\r\n', '\n')
    ini = open(os.path.join(SBX, INIT), 'rb').read().decode('latin-1').replace('\r\n', '\n')
    md = open(os.path.join(PAYLOAD, 'blocks_SW.md'), encoding='latin-1').read().replace('\r\n', '\n')
    py = md.split('```python\n', 1)[1].split('```', 1)[0]
    xml = md.split('```xml\n', 1)[1].split('```', 1)[0]
    i = rei.find('# horizons-voyages end\n')
    if i < 0 or not rei[i + len('# horizons-voyages end\n'):].startswith('\n' + py):
        fails.append('python block not directly after the voyages block')
    j = ini.find('<!-- horizons-voyages end -->\n')
    if j < 0 or not ini[j + len('<!-- horizons-voyages end -->\n'):].startswith(xml):
        fails.append('xml block not directly after the voyages block')
    print('placement: python after voyages %s, xml after voyages %s' % (
        'yes' if 'python block' not in ' '.join(fails) else 'NO', 'yes' if 'xml block' not in ' '.join(fails) else 'NO'))
    after1 = {rel: open(os.path.join(SBX, rel), 'rb').read() for rel in (REI, INIT)}
    rc, out = run('apply')
    if rc != 0 or any(open(os.path.join(SBX, rel), 'rb').read() != after1[rel] for rel in (REI, INIT)):
        fails.append('second apply changed something')
    print('apply again: rc %d, unchanged %s' % (rc, 'second apply' not in ' '.join(fails)))
    rc, out = run('revert')
    print('revert: rc %d' % rc)
    same = all(open(os.path.join(SBX, rel), 'rb').read() == orig[rel] for rel in (REI, INIT))
    baks = [rel for rel in (REI, INIT) if os.path.exists(os.path.join(SBX, rel) + '.pre-horizons.bak')]
    print('after revert: byte-equal to the copies %s; backups left %s' % (same, baks or 'none'))
    if rc != 0 or not same or baks:
        fails.append('revert')
    shutil.rmtree(SBX)
    print('BLOCKS: %s' % ('PASS' if not fails else 'FAIL (%s)' % '; '.join(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
