"""Write weave_check_r15.py (this folder) from content\\r14\\tools\\weave_dryrun_check_r14.py (r14-tools, 2026-12-06).
The independent check (its own XML reader, no weave code) for generation r15: method proof = pristine core + round 14's
emitted patch + its TX = the live tree; candidate = pristine + content\\r15\\weave_out\\wv\\weave\\out (or
HZ_R15_WEAVE_CHECK_OUT); no inserted column (every existing tech keeps its cell); cut-off: live column 171."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'r14', 'tools', 'weave_dryrun_check_r14.py'))
s = open(SRC, encoding='utf-8').read()
R = [
    ('"""Independent check of the round-14 weave dry run', '"""Independent check of the round-15 weave (generation r15; made by\n'
     'content\\\\r15\\\\tools\\\\_stageb\\\\make_weave_check_r15.py from round 14\'s check)'),
    ("T = os.path.dirname(os.path.abspath(__file__))\nR14 = os.path.dirname(T)\nHZ = os.path.dirname(os.path.dirname(R14))",
     "T = os.path.dirname(os.path.abspath(__file__))\nR14 = os.path.normpath(os.path.join(T, '..', '..'))   # = content\\r15 "
     "(the name R14 kept: 'the current round')\nHZ = os.path.dirname(os.path.dirname(R14))"),
    ("OUT = os.environ.get('HZ_R14_WEAVE_CHECK_OUT') or os.path.join(R14, 'weave', 'out')",
     "OUT = os.environ.get('HZ_R15_WEAVE_CHECK_OUT') or os.path.join(R14, 'weave_out', 'wv', 'weave', 'out')"),
    ("R12_OUT = os.path.join(HZ, 'content', 'r12', 'weave', 'out')", "R12_OUT = os.path.join(HZ, 'content', 'r14', 'weave', 'out')"),
    ("NEW_COLS_AFTER = [46, 60, 77, 95, 119, 119, 119]", "NEW_COLS_AFTER = []        # round 15 inserts no column"),
    ("CUT = 40", "CUT = 171"),
    ("os.path.join(R14, 'plan', 'techs_r14.tsv')", "os.path.join(R14, 'plan', 'techs_r15.tsv')"),
    ("    new14 = set(plan)", "    new14 = set(t for t in plan if t.startswith('TECH_'))"),
    ("'method proof: pristine core + round 12\\'s emitted patch", "'method proof: pristine core + round 14\\'s emitted patch"),
    ("the live tech tree is not round 12\\'s emitted weave", "the live tech tree is not round 14\\'s emitted weave"),
    ("than round 12\\'s')", "than round 14\\'s')"),
    ("print('== round-14 weave dry run checked against the game as it is now')",
     "print('== round-15 weave (%s) checked against the game as it is now' % OUT)"),
]
for a, b in R:
    if s.count(a) != 1:
        raise SystemExit('not exactly once: %r (%d)' % (a, s.count(a)))
    s = s.replace(a, b)
s = s.replace('round-14', 'round-15').replace('round 14', 'round 15').replace('R14-', 'R15-').replace('the 112', 'the 9')
for a in ("round 15\\'s emitted patch", "is not round 15\\'s emitted weave", "than round 15\\'s')"):     # the method proof is round 14's
    s = s.replace(a, a.replace('round 15', 'round 14'))
open(os.path.join(HERE, 'weave_check_r15.py'), 'w', encoding='utf-8', newline='\n').write(s)
print('wrote weave_check_r15.py (%d replacements + round labels)' % len(R))
