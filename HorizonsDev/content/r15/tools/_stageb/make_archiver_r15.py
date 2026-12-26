"""Write new_tools/archive_r14_unit_r15.py from tools/archive_r12_unit_r14.py (r14-tools, round 15 Stage B preparation,
2026-12-06; read only for tools/). Every change is in R; each old text must occur exactly once."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
SRC = os.path.join(HZ, 'tools', 'archive_r12_unit_r14.py')
DST = os.path.join(HERE, 'new_tools', 'archive_r14_unit_r15.py')
s = open(SRC, encoding='utf-8', newline='').read()
R = [
    ('"""archive_r12_unit_r14.py - round 14: freeze the INSTALLED round-12 tech unit (and the font textures as they are now)\n'
     'into tools/tech_units/r12, so that a later removal of round 14 can swap round 12\'s unit back byte for byte.\n'
     '(r14-tools, 2026-12-06; a copy of tools/archive_r11_unit_r12.py with the round-12 sources. Round 13 changed no\n'
     'technology, so the installed unit is generation r12; the fingerprint of record is the round-13 install\'s.)',
     '"""archive_r14_unit_r15.py - round 15: freeze the INSTALLED round-14 tech unit (and the font textures as they are now)\n'
     'into tools/tech_units/r14, so that a later removal of round 15 can swap round 14\'s unit back byte for byte.\n'
     '(r14-tools, 2026-12-06; made by content/r15/tools/_stageb/make_archiver_r15.py from tools/archive_r12_unit_r14.py\n'
     'with the round-14 sources. The fingerprint of record is tools/fingerprint_before_install_r15.json, taken by Stage B\n'
     'step B0 with tools/fingerprint.py; round 14\'s own install fingerprint has size + time only.)'),
    ('    python tools/archive_r12_unit_r14.py            make the archive (refuses if tools/tech_units/r12 exists: then it\n',
     '    python tools/archive_r14_unit_r15.py            make the archive (refuses if tools/tech_units/r14 exists: then it\n'),
    ('    python tools/archive_r12_unit_r14.py --check', '    python tools/archive_r14_unit_r15.py --check'),
    ('writes only tools/tech_units/r12.', 'writes only tools/tech_units/r14.'),
    ("ARCH = os.environ.get('HZ_R12_UNIT_ARCHIVE') or cu.R12_UNIT", "ARCH = os.environ.get('HZ_R14_UNIT_ARCHIVE') or cu.R14_UNIT"),
    ("CANDIDATES = [os.path.join(S, 'content', 'r12', 'weave', 'out'), os.path.join(S, 'final', 'weave')]",
     "CANDIDATES = [os.path.join(S, 'content', 'r14', 'weave', 'out'), os.path.join(S, 'final', 'weave')]"),
    ("FP_R11 = os.environ.get('HZ_R12_UNIT_FP') or os.path.join(HERE, 'fingerprint_after_install_r13.json')",
     "FP_R11 = os.environ.get('HZ_R14_UNIT_FP') or os.path.join(HERE, 'fingerprint_before_install_r15.json')"),
    ("    if gen not in ('r12',):", "    if gen not in ('r14',):"),
    ("not round 12\\'s' % gen)", "not round 14\\'s' % gen)"),
    ("    meta = {'round': 12,", "    meta = {'round': 14,"),
    ("'by': 'tools/archive_r12_unit_r14.py (round 14)'}", "'by': 'tools/archive_r14_unit_r15.py (round 15)'}"),
    ("    lines = ['archive_r12_unit_r14 - game %s' % root]", "    lines = ['archive_r14_unit_r15 - game %s' % root]"),
    ("    fonts = {'round': 'after round 13 (the round-12 unit; as installed on %s)'",
     "    fonts = {'round': 'after round 14 (the round-14 unit; as installed on %s)'"),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        raise SystemExit('not exactly once (%d): %r' % (n, a[:80]))
    s = s.replace(a, b)
left = [ln for ln in s.splitlines() if 'r12' in ln or 'R12' in ln]
os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, 'w', encoding='utf-8', newline='').write(s)
print('wrote %s (%d edits); lines still naming r12 / R12: %d' % (DST, len(R), len(left)))
for ln in left:
    print('   ' + ln.strip()[:150])
