# -*- coding: utf-8 -*-
"""Round 6: write the painters' id lists from the staged art request tables.

    python make_r6_ids.py            writes art\\r6_ids_<painter>_<kind>.txt and prints a summary

One id per line.  Alias rows (brief starts with '=') and 'model' rows are not painted and are left out.
A natural wonder has an 'icon' and a 'splash' row with the same id: both lists carry it (one scene function,
rendered in two modes).  Re-run whenever a batch's art_<B>.tsv changes; batches not staged yet are skipped.
"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)

# painter -> list of (batch, selector); selector(row_index_of_subject, id, kind) -> bool
PAINTERS = [
    ('landa', [('AN', 'first_half')]),      # Earth wonders 1-14: splash + icon
    ('landb', [('AN', 'second_half')]),     # Earth wonders 15-28
    ('space', [('AS', 'all')]),             # 18 Solar System wonders
    ('ages', [('AA', 'all')]),              # 10 era pictures + 30 spirit icons
    ('outbound', [('AO', 'all')]),          # 6 wonders (icon + splash) + report events
    ('ships', [('AX', 'all'), ('AB', 'all'), ('AY', 'all')]),   # worldships, generic landmark icons, the survey picture
    ('peoplea', [('AP', 'all')]),           # portraits + flags
    ('peopleb', [('AQ', 'all')]),
]


def rows(batch):
    p = os.path.join(S, 'staging', batch, 'art_%s.tsv' % batch)
    if not os.path.exists(p):
        return None
    out = []
    with open(p, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if not r.get('id'):
                continue
            out.append({k: (v or '').strip() for k, v in r.items() if k})
    return out


def main():
    summary = []
    for painter, parts in PAINTERS:
        lists = {}
        missing = []
        for batch, sel in parts:
            rs = rows(batch)
            if rs is None:
                missing.append(batch)
                continue
            subjects = []                       # ids in first-appearance order (a wonder = one subject)
            for r in rs:
                if r['id'] not in subjects:
                    subjects.append(r['id'])
            half = (len(subjects) + 1) // 2
            for r in rs:
                if r['kind'] == 'model' or r.get('brief', '').startswith('=') or r.get('subject', '').startswith('='):
                    continue
                i = subjects.index(r['id'])
                if sel == 'first_half' and i >= half:
                    continue
                if sel == 'second_half' and i < half:
                    continue
                lists.setdefault(r['kind'], [])
                if r['id'] not in lists[r['kind']]:
                    lists[r['kind']].append(r['id'])
                if r['kind'] == 'flag':
                    # a civilization's button is its flag scene drawn once more in icon mode (as batch LD did)
                    lists.setdefault('icon', [])
                    if r['id'] not in lists['icon']:
                        lists['icon'].append(r['id'])
        for kind, ids in sorted(lists.items()):
            p = os.path.join(HERE, 'r6_ids_%s_%s.txt' % (painter, kind))
            with open(p, 'w', encoding='ascii', newline='\n') as f:
                f.write('\n'.join(ids) + '\n')
        summary.append('%-9s %s%s' % (painter, '  '.join('%s %d' % (k, len(v)) for k, v in sorted(lists.items())) or '-',
                                      ('   (not staged yet: %s)' % ' '.join(missing)) if missing else ''))
    print('\n'.join(summary))


if __name__ == '__main__':
    main()
