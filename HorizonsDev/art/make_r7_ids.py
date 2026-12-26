# -*- coding: utf-8 -*-
"""Round 7: write the painters' id lists from the staged art request tables (staging\\<B>\\art_<B>.tsv).

    python make_r7_ids.py                                  one group per staged batch: art\\r7_ids_<batch>_<kind>.txt
    python make_r7_ids.py --groups loom=TL,TH,TN keel=TQ,TC   painters' groups (any number of name=batch,batch items)
    python make_r7_ids.py --missing                        only the ids that have no master in art\\prod\\<kind> yet
    python make_r7_ids.py --dry                            print the summary, write nothing

One id per line; kinds icon | splash | event | glyph (| portrait | flag).  Alias rows (subject or brief starts with
'=') and `model` rows are not painted and are left out.  A wonder has an `icon` and a `splash` row with the same id:
both lists carry it (one scene function, rendered in two modes).  Technology icons (hz_tech_<name>) are requested by
the thread batch that owns the technology, so a thread's list holds its technologies and its buildings.
Batch TR: `glyph` ids (hz_glyph_<name>) are the small font symbols - the painter returns a square RGBA picture with a
transparent background from a GLYPHS function (PAINT_MODE=glyph python build_art.py render <id>); a resource without a
painted glyph gets its icon, reduced.
Re-run whenever a batch's art_<B>.tsv changes; batches without a table are skipped and named.
GROUPS below may be filled in instead of passing --groups.
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
PROD = os.environ.get('HZ_ART_PROD') or os.path.join(HERE, 'prod')
sys.path.insert(0, HERE)
# painter group -> batches; empty = one group per batch, named by its code
GROUPS = []         # e.g. [('loom', ['TL', 'TH', 'TN']), ('civics', ['TV', 'TI'])]
KINDS = ('icon', 'splash', 'event', 'glyph', 'portrait', 'flag')


def r7_batches():
    try:
        import build_art
        return list(build_art.R7_BATCHES)
    except Exception:
        return ['TX', 'TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM', 'TS', 'TJ', 'TP', 'TA', 'TF', 'TG', 'TW', 'TU', 'TB', 'TE', 'TO',
                'TD', 'TV', 'TI', 'TR', 'ZA', 'ZB', 'ZC', 'TY']


def rows(batch):
    p = os.path.join(S, 'staging', batch, 'art_%s.tsv' % batch)
    if not os.path.exists(p):
        return None
    out = []
    with open(p, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if not r.get('id'):
                continue
            out.append({k: (v or '').strip() for k, v in r.items() if k})
    return out


def main(argv):
    groups = list(GROUPS)
    if '--groups' in argv:
        groups = []
        for a in argv[argv.index('--groups') + 1:]:
            if a.startswith('--'):
                break
            for item in a.split():
                name, _, bs = item.partition('=')
                groups.append((name, [b.strip().upper() for b in bs.split(',') if b.strip()]))
    known = r7_batches()
    if not groups:
        groups = [(b.lower(), [b]) for b in known]
    missing_only = '--missing' in argv
    dry = '--dry' in argv
    used = [b for g, bs in groups for b in bs]
    for b in used:
        if b not in known:
            print('NOTE: %s is not a round-7 batch code' % b)
    summary = []
    total = {}
    for name, bs in groups:
        lists = {}
        not_staged = []
        for batch in bs:
            rs = rows(batch)
            if rs is None:
                not_staged.append(batch)
                continue
            for r in rs:
                kind = r.get('kind', '').lower()
                if kind not in KINDS or r.get('brief', '').startswith('=') or r.get('subject', '').startswith('='):
                    continue
                k = r['id'].lower()
                if missing_only and os.path.exists(os.path.join(PROD, kind, k + '.png')):
                    continue
                lists.setdefault(kind, [])
                if k not in lists[kind]:
                    lists[kind].append(k)
                if kind == 'flag':
                    # a civilization's button is its flag scene drawn once more in icon mode (as batch LD did)
                    lists.setdefault('icon', [])
                    if k not in lists['icon']:
                        lists['icon'].append(k)
        for kind, ids in sorted(lists.items()):
            total[kind] = total.get(kind, 0) + len(ids)
            if not dry:
                p = os.path.join(HERE, 'r7_ids_%s_%s.txt' % (name, kind))
                with open(p, 'w', encoding='ascii', newline='\n') as f:
                    f.write('\n'.join(ids) + '\n')
        if lists or not_staged:
            summary.append('%-9s %-24s %s%s' % (name, ','.join(bs), '  '.join('%s %d' % (k, len(v)) for k, v in sorted(lists.items())) or '-',
                                                ('   (no art table yet: %s)' % ' '.join(not_staged)) if not_staged else ''))
    print('\n'.join(summary))
    left = [b for b in known if b not in used and rows(b) is not None]
    if left:
        print('NOTE: staged batches in no group: %s' % ' '.join(left))
    print('total%s: %s%s' % (' still to paint' if missing_only else '', '  '.join('%s %d' % kv for kv in sorted(total.items())) or '-',
                             '' if dry else '   -> art\\r7_ids_<group>_<kind>.txt'))


if __name__ == '__main__':
    main(sys.argv[1:])
