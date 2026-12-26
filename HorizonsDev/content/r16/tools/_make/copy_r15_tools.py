"""One-off: copy round 15's author tools into content\\r16\\tools with round 16's names (then hand-adapted).
Never re-run after the hand edits (it refuses when a target exists)."""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T16 = os.path.dirname(HERE)
T15 = os.path.join(os.path.dirname(os.path.dirname(T16)), 'r15', 'tools')
FILES = ['hz_r15.py', 'r15_as_r11.py', 'names_r15.py', 'validate_r15.py', 'cost_r15.py', 'build_refs_r15.py',
         'build_names_r15.py', 'prove_r15.py', os.path.join('_make', 'make_probe_r15.py')]
for f in FILES:
    src = os.path.join(T15, f)
    dst = os.path.join(T16, f.replace('r15', 'r16'))
    if os.path.exists(dst):
        print('exists, skipped:', dst)
        continue
    s = io.open(src, encoding='utf-8').read()
    for a, b in (('hz_r15', 'hz_r16'), ('r15_as_r11', 'r16_as_r11'), ('names_r15', 'names_r16'),
                 ('validate_r15', 'validate_r16'), ('cost_r15', 'cost_r16'), ('prove_r15', 'prove_r16'),
                 ('make_probe_r15', 'make_probe_r16'), ('build_refs_r15', 'build_refs_r16'),
                 ('build_names_r15', 'build_names_r16'), ('hz_refs_r15', 'hz_refs_r16'),
                 ('names_existing_r15', 'names_existing_r16'), ('claims_r15', 'claims_r16'),
                 ('content\\\\r15', 'content\\\\r16'), ('content/r15', 'content/r16'), ('STAGING15', 'STAGING16'),
                 ('HZ_R15_', 'HZ_R16_'), ('BATCHES_R15', 'BATCHES_R16'), ('R15 = ', 'R16 = '), ('T15', 'T16'),
                 ('(R15)', '(R16)'), ('(R15,', '(R16,'), ('R15,', 'R16,')):
        s = s.replace(a, b)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    io.open(dst, 'w', encoding='utf-8', newline='\n').write(s)
    print('wrote', dst)
