# -*- coding: utf-8 -*-
"""Print the tag paths the validator corpus knows for EventInfo / EventTriggerInfo (and counts)."""
import json, os, sys
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
print('top keys:', list(R.keys()))
for k in sys.argv[1:] or ['EventInfo', 'EventTriggerInfo']:
    c = R['kinds'].get(k)
    if not c:
        print(k, 'not in corpus')
        continue
    print('==', k, 'paths:', len(c['paths']))
    for p, n in sorted(c['paths'].items()):
        print('  %5d  %s' % (n, p))
