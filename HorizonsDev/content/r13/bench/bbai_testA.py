# Summarise a BBAI.log (level 2) per player for RIVALS_ONE_CITY test A (r13-bench, 2026-12-05).
#   python bbai_testA.py <BBAI.log> > out.txt
import re
import sys
from collections import defaultdict, Counter

cur = None
cnt = defaultdict(Counter)
sites = {}
settle = defaultdict(list)
rx_turn = re.compile(r'Player (\d+) \((.*?)\) setTurnActive for turn (\d+)')
rx_sites = re.compile(r'Player (\d+) \(.*?\) have (\d+) City Sites, best value is (-?\d+)')
rx_city = re.compile(r'^\[[\d.]+\]\s+City (.+?) (pop \d+ )?(builds unit of AIType: (\w+) at priority \d+ \(reason: (.*)\)|puts out tenders for -?\d+ unit strength of AIType: (\w+) at priority \d+ \(reason: (.*)\)|builds building (.*)|pushes production of (\w+)|uses (choose [\w ]+|financial difficulty resolution)|chooses to build wealth.*|uses choose financial trouble gold)')
names = {}
for line in open(sys.argv[1], encoding='latin-1'):
    m = rx_turn.search(line)
    if m:
        cur = int(m.group(1))
        names[cur] = m.group(2)
        cnt[cur]['turns'] += 1
        continue
    m = rx_sites.search(line)
    if m:
        sites[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
        continue
    low = line.lower()
    if ('settler' in low or 'tribe' in low) and ('escort' in low or 'inhibited' in low or 'found' in low):
        settle[cur].append(line.strip()[:160])
    if 'settler needed' in low or 'unitai_settle' in low:
        cnt[cur]['SETTLE mention'] += 1
    if 'financial' in low:
        cnt[cur]['financial'] += 1
    m = rx_city.search(line)
    if not m or cur is None:
        continue
    if m.group(4):
        cnt[cur]['unit %s (%s)' % (m.group(4), m.group(5))] += 1
    elif m.group(6):
        cnt[cur]['tender %s (%s)' % (m.group(6), m.group(7))] += 1
    elif m.group(8):
        cnt[cur]['builds building'] += 1
    elif m.group(9):
        cnt[cur]['pushes %s' % m.group(9)] += 1
    elif m.group(10):
        cnt[cur]['uses %s' % m.group(10)] += 1
    else:
        cnt[cur][m.group(3)[:40]] += 1
for p in sorted(cnt):
    if p is None or p >= 40:
        continue
    print('P%d %s: sites %s' % (p, names.get(p, '?'), sites.get(p)))
    for k, v in cnt[p].most_common():
        print('   %4d %s' % (v, k))
    for s in settle[p][:6]:
        print('   SETTLE-LINE ' + s)
