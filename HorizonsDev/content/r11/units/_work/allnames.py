# -*- coding: utf-8 -*-
"""all_unit_names.txt: every unit (live, dead, culture, hero) Type | name | origin | col | combat"""
import io, os
from common import U, HERE
with io.open(os.path.join(HERE, 'all_unit_names.txt'), 'w', encoding='utf-8') as f:
    for t, r in sorted(U.items(), key=lambda kv: kv[1]['_name']):
        f.write('%s | %s | %s | %s | %s | %s\n' % (r['_name'], t, r['_origin'], r['_col'], (r.get('Combat') or '').replace('UNITCOMBAT_', ''), r['_status']))
