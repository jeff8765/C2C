"""python -I grepnames.py <regex> [all]  -- search live display names (names_all.tsv); default: info kinds only"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
pat = re.compile(sys.argv[1], re.I)
allk = len(sys.argv) > 2
kinds = ('BUILDING', 'UNIT_', 'PROJECT', 'IMPROVEMENT', 'CIVIC', 'TECH_', 'FEATURE', 'BUILD_', 'CORPORATION', 'SPECIALIST', 'BONUS',
         'PROMOTION', 'EVENTTRIGGER', 'EVENT_', 'TERRAIN', 'ROUTE', 'RELIGION')
for l in open(os.path.join(HERE, 'names_all.tsv'), encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    if len(p) < 2:
        continue
    t = p[0].replace('TXT_KEY_', '')
    if (allk or t.startswith(kinds)) and pat.search(p[1]):
        print('%-52s %s' % (t[:52], p[1][:70]))
