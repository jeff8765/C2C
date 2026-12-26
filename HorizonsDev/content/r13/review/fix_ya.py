# r13-rev: the reviewer's text fixes to batch YA, applied to its generator (staging\YA\_work\gen_ya.py).
# Each old string must occur exactly once. Run once; a second run reports "already applied".
import os, shutil
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
P = os.path.join(HZ, 'staging', 'YA', '_work', 'gen_ya.py')
BAK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_ya_before_review.py')

FIXES = [
    ('Y1 Meghalayan: Indus link hedged',
     "the drought of about 2200 BC, when the cities of the Indus thinned out and their people moved east toward the '\n"
     "      'Ganges.",
     "the drought of about 2200 BC, which some link to the thinning of the Indus cities as their people moved east '\n"
     "      'toward the Ganges."),
    ('Y2 Thera: the 2018 offset is a possible one',
     "In 2018 tree-ring scientists found an error of a '\n      'few decades",
     "In 2018 tree-ring scientists reported a possible '\n      'error of a few decades"),
    ('Y3 HH-39: cliff dwellings begun late in the 12th century',
     "the cliff houses of Mesa Verde were built in the '\n      '13th century.",
     "the cliff houses of Mesa Verde were built in the '\n      'late 12th and the 13th centuries."),
    ('Y4 Fiesch: the procession dates from 1862',
     "and they kept it with a yearly procession.",
     "and since 1862 they have also held a yearly procession."),
    ('Y5 Summit: GISP2 was the deepest core at the time',
     "the deepest yet recovered anywhere,",
     "at the time the deepest recovered anywhere,"),
    ('Y6 help line: an epoch build must be finished inside the epoch (engine drops the order)',
     "    s = 'Can only be begun %s.' % ' or '.join(parts)\n"
     "    if b['gate'][1][0][0] == 'EPOCH':\n"
     "        s += ' Once built it stays when the epoch ends.'",
     "    s = 'Can only be built %s.' % ' or '.join(parts)\n"
     "    if b['gate'][1][0][0] == 'EPOCH':\n"
     "        s += ' Work still unfinished when the epoch ends stops and waits; once built it stays.'"),
]

src = open(P, encoding='utf-8', newline='').read()
NL = '\r\n' if '\r\n' in src else '\n'
FIXES = [(a, b.replace('\n', NL), c.replace('\n', NL)) for a, b, c in FIXES]
if not os.path.exists(BAK):
    shutil.copyfile(P, BAK)
for name, old, new in FIXES:
    n = src.count(old)
    if n == 1:
        src = src.replace(old, new)
        print('applied', name)
    elif src.count(new) == 1:
        print('already applied', name)
    else:
        raise SystemExit('NOT FOUND (%d): %s' % (n, name))
open(P, 'w', encoding='utf-8', newline='').write(src)
