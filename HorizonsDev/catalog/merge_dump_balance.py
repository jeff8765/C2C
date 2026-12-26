# -*- coding: utf-8 -*-
"""Balance update (2026-11-18/19): the game's new help text of the buildings the balance tools changed, and nothing else.

    python merge_dump_balance.py <new dump>        e.g. ..\\bench\\out\\capdump\\help_dump.tsv

The new dump was written by a short bench game (2026-11-19, quickstart Duel) with the wonder rebalance, the replacement
chains and the capstone buff installed. Its game settings differ from the run that wrote help_dump.tsv, and some texts
depend on them (espionage numbers of units, empty leader traits, "Needed to Build" / "Required to Build" wording), so a
row is only taken when its Type is one the balance tools changed:
    content\\balance\\wonder_plan.json, content\\balance\\capstones\\capstone_plan.json (raised wonders and capstones),
    content\\balance\\replace\\mapping.tsv REPLACE rows (our buildings that now obsolete into a replacement building),
plus bonus rows whose only difference names one of the rewritten replacement buildings (batch XR).
Writes help_dump.tsv in place (the old one is kept as help_dump.pre-balance.tsv) and help_dump_balance.log.
"""
import io, json, os, re, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
BAL = os.path.join(os.path.dirname(HERE), 'content', 'balance')


def rows(p):
    keys, d = [], {}
    for l in io.open(p, encoding='utf-8', newline=''):
        l = l.rstrip('\r\n')
        if not l:
            continue
        q = l.split('\t')
        k = (q[0], q[1])
        keys.append(k)
        d[k] = l
    return keys, d


def main():
    new = sys.argv[1]
    changed = set(p['type'] for p in json.load(io.open(os.path.join(BAL, 'wonder_plan.json'), encoding='utf-8')))
    changed |= set(p['type'] for p in json.load(io.open(os.path.join(BAL, 'capstones', 'capstone_plan.json'), encoding='utf-8')))
    targets = set()
    for l in io.open(os.path.join(BAL, 'replace', 'mapping.tsv'), encoding='utf-8').read().splitlines()[1:]:
        p = l.split('\t')
        if len(p) > 2 and p[1] == 'REPLACE':
            changed.add(p[0])
            targets.add(p[2])
    src = os.path.join(HERE, 'help_dump.tsv')
    bak = os.path.join(HERE, 'help_dump.pre-balance.tsv')
    if not os.path.isfile(bak):
        shutil.copy2(src, bak)
    okeys, old = rows(bak)
    nkeys, nw = rows(new)
    if set(okeys) - set(nkeys):
        raise SystemExit('the new dump lacks rows: %s' % sorted(set(okeys) - set(nkeys))[:10])
    taken, kept = [], []
    for k in okeys:
        if old[k] == nw[k]:
            continue
        if k[0] == 'building' and k[1] in changed:
            taken.append(k)
        elif k[0] == 'bonus':
            names = set(re.findall(r'\(with ([^)]+)\)', nw[k])) ^ set(re.findall(r'\(with ([^)]+)\)', old[k]))
            taken.append(k) if names else kept.append(k)
        else:
            kept.append(k)
    take = set(taken)
    out = [nw[k] if k in take else old[k] for k in okeys]
    io.open(src, 'w', encoding='utf-8', newline='').write('\n'.join(out) + '\n')
    log = ['taken (%d): %s' % (len(taken), ' '.join('%s:%s' % k for k in taken)),
           'kept as published although the new game words them differently (%d): %s' % (len(kept), ' '.join('%s:%s' % k for k in kept))]
    io.open(os.path.join(HERE, 'help_dump_balance.log'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
    print('help_dump.tsv: %d rows taken from the new dump (%d buildings), %d differing rows kept as published'
          % (len(taken), sum(1 for k in taken if k[0] == 'building'), len(kept)))


if __name__ == '__main__':
    main()
