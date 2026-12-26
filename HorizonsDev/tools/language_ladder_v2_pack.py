# -*- coding: ascii -*-
"""The language ladder, second version, PACK part (DECISIONS_R11 6.4; tools-B 2026-11-28) - a PREPARED patch of the
generators and checkers of batches TI and VB. Nothing is applied until the install engineer runs it at the round-11
install (tools/INSTALL_PLAN_R11.md, step L).

    python tools\\language_ladder_v2_pack.py check     the state of the five files (default; writes nothing)
    python tools\\language_ladder_v2_pack.py apply     v1 -> v2 values in the generators / checkers / selftest
    python tools\\language_ladder_v2_pack.py revert    v2 -> v1 (byte for byte the files as they are today)
    option --staging <dir>                             another staging root (proofs on a copy)

Decision 6.4 moves the gold / research of three pack civics (Sacred Language keeps 22/23):
    CIVIC_HZ_VERNACULAR          24/26 -> 25/26   (staging/TI)
    CIVIC_HZ_MULTILINGUALISM     41/41 -> 47/47   (staging/TI)
    CIVIC_HZ_LANGUAGE_ACADEMIES  26/28 -> 31/32   (staging/VB)
    CIVIC_HZ_PLAIN_LANGUAGE      45/45 -> 53/53   (staging/VB)
Culture / espionage stay. After apply: python staging\\TI\\_work\\gen_ti.py, gen_vb.py, then their verify_ / selftest_
scripts, then (PRIMER 8.1) tools\\wonder_rebalance.py apply staging, capstone_plan.py apply staging, replace_apply.py
apply staging final\\Assets\\Modules - as decision 1's change was installed (content/r11/research/LANGUAGE_LADDER.md).
Each edit is one exact text in one file; check reports every edit as v1 / v2 / MISSING (a file changed by someone
else since 2026-11-28 is refused, nothing written).
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.join(os.path.dirname(HERE), 'staging')
if '--staging' in sys.argv:
    STAGING = sys.argv[sys.argv.index('--staging') + 1]

# (file below staging, v1 text, v2 text) - every v1 text occurs exactly once in its file today
EDITS = [
    ('TI/_work/gen_ti.py', '("CommerceModifiers", (24, 26, 5, 0)),     # round 11 language ladder: was 1/2/5/0',
     '("CommerceModifiers", (25, 26, 5, 0)),     # round 11 language ladder (decision 6.4; decision 1: 24/26): was 1/2/5/0'),
    ('TI/_work/gen_ti.py', '("CommerceModifiers", (41, 41, 8, 0)),     # round 11 language ladder: was 4/4/8/0',
     '("CommerceModifiers", (47, 47, 8, 0)),     # round 11 language ladder (decision 6.4; decision 1: 41/41): was 4/4/8/0'),
    ('TI/_work/verify_ti.py', '"CIVIC_HZ_VERNACULAR": (24, 26, 5, 0),', '"CIVIC_HZ_VERNACULAR": (25, 26, 5, 0),'),
    ('TI/_work/verify_ti.py', '"CIVIC_HZ_MULTILINGUALISM": (41, 41, 8, 0),', '"CIVIC_HZ_MULTILINGUALISM": (47, 47, 8, 0),'),
    ('VB/_work/gen_vb.py', '[("CommerceModifiers", (26, 28, 6, 0)),     # round 11 language ladder (content\\r11\\DECISIONS_R11.md 1): was 0/2/6/0',
     '[("CommerceModifiers", (31, 32, 6, 0)),     # round 11 language ladder (content\\r11\\DECISIONS_R11.md 6.4; 1: 26/28): was 0/2/6/0'),
    ('VB/_work/gen_vb.py', '("CommerceModifiers", (45, 45, 0, 0)),     # round 11 language ladder: was 3/3/-3/0 (culture -3 removed)',
     '("CommerceModifiers", (53, 53, 0, 0)),     # round 11 language ladder (decision 6.4; decision 1: 45/45): was 3/3/-3/0 (culture -3 removed)'),
    ('VB/_work/verify_vb.py', '"CIVIC_HZ_LANGUAGE_ACADEMIES": (26, 28, 6, 0),', '"CIVIC_HZ_LANGUAGE_ACADEMIES": (31, 32, 6, 0),'),
    ('VB/_work/verify_vb.py', '"CIVIC_HZ_PLAIN_LANGUAGE": (45, 45, 0, 0),', '"CIVIC_HZ_PLAIN_LANGUAGE": (53, 53, 0, 0),'),
    ('VB/_work/selftest_vb.py', 'in_entry("CIVIC_HZ_PLAIN_LANGUAGE", "<iCommerce>45</iCommerce>", "<iCommerce>3</iCommerce>")',
     'in_entry("CIVIC_HZ_PLAIN_LANGUAGE", "<iCommerce>53</iCommerce>", "<iCommerce>3</iCommerce>")'),
]


def main(argv):
    args = [a for a in argv if not a.startswith('--') and a != STAGING]
    cmd = args[0] if args else 'check'
    if cmd not in ('check', 'apply', 'revert'):
        print(__doc__)
        return 2
    texts, states, bad = {}, [], []
    for rel, v1, v2 in EDITS:
        p = os.path.join(STAGING, *rel.split('/'))
        if p not in texts:
            texts[p] = io.open(p, encoding='latin-1', newline='').read() if os.path.isfile(p) else None
        t = texts[p]
        n1 = t.count(v1) if t is not None else 0
        n2 = t.count(v2) if t is not None else 0
        st = 'v1' if (n1, n2) == (1, 0) else ('v2' if (n1, n2) == (0, 1) else 'MISSING')
        states.append(st)
        print('%-8s %-26s %s' % (st, rel, v2.split('(', 2)[1].split(')')[0] if '(' in v2 else v2[:40]))
        if st == 'MISSING':
            bad.append(rel)
    if bad:
        print('REFUSED: %d edits do not find their text exactly once (files changed since 2026-11-28?): %s - nothing '
              'written' % (len(bad), ', '.join(sorted(set(bad)))))
        return 1
    if cmd == 'check':
        print('state: %s' % ('v1 (decision 1)' if set(states) == {'v1'} else 'v2 (decision 6.4)' if set(states) == {'v2'}
                             else 'mixed'))
        return 0
    want = 'v2' if cmd == 'apply' else 'v1'
    n = 0
    for (rel, v1, v2), st in zip(EDITS, states):
        if st == want:
            continue
        p = os.path.join(STAGING, *rel.split('/'))
        texts[p] = texts[p].replace(v1, v2) if want == 'v2' else texts[p].replace(v2, v1)
        n += 1
    for p, t in texts.items():
        old = io.open(p, encoding='latin-1', newline='').read()
        if t != old:
            io.open(p + '.hz-tmp', 'w', encoding='latin-1', newline='').write(t)
            os.replace(p + '.hz-tmp', p)
            print('wrote %s' % p)
    print('%s: %d edits; next: run gen_ti.py / gen_vb.py, their verify_ and selftest_ scripts (see the header)'
          % ('applied (v2)' if want == 'v2' else 'reverted (v1)', n))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
