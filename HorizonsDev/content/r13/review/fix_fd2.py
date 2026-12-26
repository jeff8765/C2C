# r13-rev: the three FD judgement calls (team lead, 2026-12-05), applied to staging\FD\_work\gen_fd.py.
# F12 Ohalo II hedged, F13 giants story consistent with White Sands, F14 Cave of Swimmers date softened.
import os, shutil
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
P = os.path.join(HZ, 'staging', 'FD', '_work', 'gen_fd.py')
BAK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_fd_before_F12.py')

src = open(P, encoding='utf-8', newline='').read()
NL = '\r\n' if '\r\n' in src else '\n'
if not os.path.exists(BAK):
    shutil.copyfile(P, BAK)


def rep(name, old, new):
    global src
    n = src.count(old)
    if n == 1:
        src = src.replace(old, new)
        print('applied', name)
    elif src.count(new) == 1:
        print('already applied', name)
    else:
        raise SystemExit('NOT FOUND (%d): %s' % (n, name))


# F12 Ohalo II
rep('F12a Ohalo tech line', "left the oldest evidence of '", "left some of the oldest evidence of '")
rep('F12b Ohalo pedia',
    "'and the site holds the earliest known evidence of small-scale plant cultivation, some 11,000 years before '",
    "'and its excavators read the weeds among its wild grain as among the earliest evidence of small-scale plant '"
    + NL + "       'cultivation, some 11,000 years before '")

# F13 giants: replace the whole popup body (span from its first to its last string)
a = src.find("'In the last ice age most of the world")
b = src.find("'find the great beasts fewer.',", a)
NEW13 = NL.join([
    "'In the last ice age most of the world\\'s largest land animals vanished: in Australia from about 50,000 '",
    "      'years ago, after people had arrived, and in the Americas about 13,000 years ago, as the ice melted and '",
    "      'hunters spread, though footprints show that people had been there thousands of years before. Scholars weigh '",
    "      'the causes differently. Some blame hunting, the overkill; others the warming climate, which shrank the land '",
    "      'the great beasts needed. The losses were heaviest far from Africa, where animals had met people last, and '",
    "      'most scholars now give humans at least a share of the blame. The hunters of %s2_city '",
    "      'find the great beasts fewer.',"])
if a < 0 and NEW13 in src:
    print('already applied F13 giants body')
elif a < 0 or b < 0:
    raise SystemExit('NOT FOUND: F13 giants body')
else:
    src = src[:a] + NEW13 + src[b + len("'find the great beasts fewer.',"):]
    print('applied F13 giants body')

# F14 Cave of Swimmers
rep('F14 swimmers date',
    "Today the '" + NL + "       'paintings are thought to date from as early as 8000 BC, the start of the African Humid Period, when the '",
    "The '" + NL + "       'paintings are several thousand years old, from the African Humid Period, when the '")

open(P, 'w', encoding='utf-8', newline='').write(src)
