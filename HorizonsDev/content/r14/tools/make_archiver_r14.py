"""Write tools/archive_r12_unit_r14.py from tools/archive_r11_unit_r12.py (r14-tools, Stage B proper, 2026-12-06)."""
import os

HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
T = os.path.join(HZ, 'tools')
s = open(os.path.join(T, 'archive_r11_unit_r12.py'), encoding='utf-8').read()
R = [
    ('"""archive_r11_unit_r12.py - round 12: freeze the INSTALLED round-11 tech unit (and the font textures as they are now)\n'
     'into tools/tech_units/r11, so that a later removal of round 12\'s Act I can swap round 11\'s unit back byte for byte.\n'
     '(r12-tools, 2026-12-01; round 11\'s tools/archive_r8_unit_r11.py with the round-11 sources)',
     '"""archive_r12_unit_r14.py - round 14: freeze the INSTALLED round-12 tech unit (and the font textures as they are now)\n'
     'into tools/tech_units/r12, so that a later removal of round 14 can swap round 12\'s unit back byte for byte.\n'
     '(r14-tools, 2026-12-06; a copy of tools/archive_r11_unit_r12.py with the round-12 sources. Round 13 changed no\n'
     'technology, so the installed unit is generation r12; the fingerprint of record is the round-13 install\'s.)'),
    ('    python tools/archive_r11_unit_r12.py            make the archive (refuses if tools/tech_units/r11 exists: then it\n',
     '    python tools/archive_r12_unit_r14.py            make the archive (refuses if tools/tech_units/r12 exists: then it\n'),
    ('    python tools/archive_r11_unit_r12.py --check', '    python tools/archive_r12_unit_r14.py --check'),
    ('writes only tools/tech_units/r11.', 'writes only tools/tech_units/r12.'),
    ("ARCH = os.environ.get('HZ_R11_UNIT_ARCHIVE') or cu.R11_UNIT", "ARCH = os.environ.get('HZ_R12_UNIT_ARCHIVE') or cu.R12_UNIT"),
    ("CANDIDATES = [os.path.join(S, 'final', 'weave'), os.path.join(S, 'content', 'r11', 'weave', 'out')]",
     "CANDIDATES = [os.path.join(S, 'content', 'r12', 'weave', 'out'), os.path.join(S, 'final', 'weave')]"),
    ("FP_R11 = os.path.join(HERE, 'fingerprint_after_install_r11.json')",
     "FP_R11 = os.environ.get('HZ_R12_UNIT_FP') or os.path.join(HERE, 'fingerprint_after_install_r13.json')"),
    ("    if gen not in ('r11',):", "    if gen not in ('r12',):"),
    ("not round 11\\'s' % gen)", "not round 12\\'s' % gen)"),
    ("    meta = {'round': 11,", "    meta = {'round': 12,"),
    ("'by': 'tools/archive_r11_unit_r12.py (round 12)'}", "'by': 'tools/archive_r12_unit_r14.py (round 14)'}"),
    ("    lines = ['archive_r11_unit_r12 - game %s' % root]", "    lines = ['archive_r12_unit_r14 - game %s' % root]"),
    ("    fonts = {'round': 'after round 11 (as installed on %s)'",
     "    fonts = {'round': 'after round 13 (the round-12 unit; as installed on %s)'"),
]
for a, b in R:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(os.path.join(T, 'archive_r12_unit_r14.py'), 'w', encoding='utf-8', newline='\n').write(s)
print('wrote tools/archive_r12_unit_r14.py')
