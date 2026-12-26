"""One-off: round-16 edits of names_r16.py (copied from round 15). Idempotent."""
import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'names_r16.py')
s = io.open(p, encoding='utf-8').read()
R = [("Name search and name CLAIMS for round 15 (2026-12-06)", "Name search and name CLAIMS for round 16 (copy of round 15's, 2026-12-07)"),
     ('--mine LH BUILDING_HZ_X="Heliopause Observatory" ...    search, ignore LH\'s',
      '--mine MF FEATURE_HZ_SW_X="Some Name" ...             search, ignore MF\'s'),
     ("CLAIM every free query for LH", "CLAIM every free query for MF"),
     ("--batch LH       every name and Type staged in content\\\\r16\\\\staging\\\\LH",
      "--batch MF       every name and Type staged in content\\\\r16\\\\staging\\\\MF"),
     ('--release LH "Heliopause Observatory" | TYPE ...        drop LH\'s',
      '--release MF "Some Name" | TYPE ...                    drop MF\'s'),
     ("--claims [LH]", "--claims [MF]"),
     ("every round-15 batch", "every round-16 batch"), ("round-15 authors", "round-16 authors"),
     ("  plan      the nine technologies of content\\\\r16\\\\plan\\\\techs_r15.tsv", "  plan      none: round 16 plans no technology"),
     ("(plan\\\\items_r15.tsv, events_r15.tsv)", "(plan\\\\items_r16.tsv, events_r16.tsv; the live entries DY / MF restate are no names)"),
     ("(hz_r11 carries round 15's facts)", "(hz_r11 carries round 16's facts)"),
     ("round 15 in content\\\\r16\\\\staging (+ the probe). Rounds 1-14 are live",
      "round 16 in content\\\\r16\\\\staging (+ the probe). Rounds 1-15 are live"),
     ("        entries, texts, unread = N.staged_batch(code)\n",
      "        entries, texts, unread = N.staged_batch(code)\n"
      "        # a live entry the plan restates on purpose (DY's two cost entries, MF's unit merge entries) is no new name\n"
      "        entries = [e for e in entries if not hz_r16.is_override(e[1])]\n"),
     ("        if skip != 'LT':\n            ix.add(p['name'], 'tech', t, 'plan', 'round-15 tech plan %s' % p['thread'])",
      "        ix.add(p['name'], 'tech', t, 'plan', 'round-16 proof tech plan')"),
     ("print('(round 15: %d live rows", "print('(round 16: %d live rows"),
     ]
for a, b in R:
    if b in s:
        continue
    assert a in s, a
    s = s.replace(a, b)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('names_r16.py adapted')
