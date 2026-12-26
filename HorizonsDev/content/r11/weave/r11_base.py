# -*- coding: utf-8 -*-
"""r11_base.py - AUTHORING helper (architect, round 11): the installed tree (core + rounds 7 + 8) laid out under a
given list of round-11 inserted columns, with the helpers the placer and the explorers share.  Read only."""
from __future__ import print_function
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402
import weave_build as wb  # noqa: E402

TYPE_RE = re.compile(r'\((TECH_[A-Z0-9_]+)\)\s*$')
RELIGIONS = set(['TECH_SHAMANISM', 'TECH_DRUIDIC_TRADITIONS', 'TECH_TENGRIISM', 'TECH_MESOPOTAMISM', 'TECH_KEMETISM',
                 'TECH_YORUBA', 'TECH_SHINTO', 'TECH_NGAIISM', 'TECH_ANDEANISM', 'TECH_ZOROASTRIANISM', 'TECH_CANAANISM',
                 'TECH_HINDUISM', 'TECH_JUDAISM', 'TECH_RODNOVERA', 'TECH_ASATRU', 'TECH_BUDDHISM', 'TECH_HELLENISM',
                 'TECH_NAGHUALISM', 'TECH_CONFUCIANISM', 'TECH_TAOISM', 'TECH_JAINISM', 'TECH_CHRISTIANITY', 'TECH_ISLAM',
                 'TECH_VOODOO', 'TECH_SIKHISM', 'TECH_BAHAI', 'TECH_MORMON', 'TECH_CAO_DAI', 'TECH_SCIENTOLOGY'])


def split_names(s):
    return [x.strip() for x in (s or '').split(';') if x.strip()]


class Base(object):
    def __init__(self, new_cols):
        self.before = tw.load_graph()
        c8rows = tw.read_tsv(conf.R8_COLUMNS_FROZEN)
        cols_prev = [int(r['after_old_col']) for r in c8rows]
        layers = tw.frozen_layers(c8rows)
        self.cols8 = tw.Columns(self.before, cols_prev, layers)
        self.cols = tw.Columns(self.before, sorted(cols_prev + [a for a, n in new_cols]), layers)
        problems = []
        self.prior = wb.carried_rows(self.before, self.cols8, self.cols, problems)
        assert not problems, problems[:3]
        plan = [wb.to_newtech(t, r, r['round']) for t, r in self.prior.items()]
        self.after, errs = tw.expected_after(self.before, plan, self.cols)
        assert not errs, errs[:3]
        self.idx = dict((t, i) for i, t in enumerate(self.after))
        self.nec = tw.necessary_sets(self.after, self.idx)
        cap = self.nec[tw.CAPSTONE]
        self.mand = set(t for t in self.after if (cap >> self.idx[t]) & 1) | set([tw.CAPSTONE])
        self.byname = dict((a.name.strip().lower(), t) for t, a in self.after.items())
        self.r11cols = set(x for a, k, m, x in self.cols.ins if self.cols.round_of(a, k) == conf.CURRENT_ROUND)
        self.gw_cols = set(self.after[g].x for g in tw.GATEWAY_TYPES)
        self.cap_x = self.after[tw.CAPSTONE].x
        self.maxx = max(a.x for a in self.after.values() if not a.disabled)

    def res(self, name):
        m = TYPE_RE.search(name)
        if m:
            return m.group(1)
        k = name.strip().lower()
        if k.startswith('tech_'):
            return name.strip()
        return self.byname.get(k)


def draft_rows():
    return [dict(r) for r in tw.read_tsv(conf.R11_DRAFT)]


if __name__ == '__main__':
    b = Base([])
    rows = draft_rows()
    r11 = set(r['type'] for r in rows)
    print('enabled', sum(1 for a in b.after.values() if not a.disabled), 'mand', len(b.mand), 'maxx', b.maxx)
    c = collections.Counter((r['era'], r['priority']) for r in rows)
    for e in tw.ERAS:
        e2 = tw.ERA_LABEL.get(e, e)
        if c[(e2, 'must')] or c[(e2, 'spare')]:
            print('%-12s must %3d spare %3d' % (e2, c[(e2, 'must')], c[(e2, 'spare')]))
    out = []
    for r in rows:
        fr = [b.res(n) for n in split_names(r['from'])]
        al = [b.res(n) for n in split_names(r['also'])]
        to = [b.res(n) for n in split_names(r['to'])]

        def d(t):
            if t is None:
                return '?'
            if t in r11:
                return 'R11'
            a = b.after.get(t)
            if a is None:
                return 'UNK'
            tag = ''
            if t in b.prior:
                tag += 'p%d' % b.prior[t]['round']
            if t not in b.mand:
                tag += 'opt'
            return '%d%s' % (a.x, tag)
        out.append('\t'.join([r['batch'], r['priority'], r['scout_rank'], r['era'], r['type'],
                              ' '.join('%s@%s' % (t, d(t)) for t in fr), ' '.join('%s@%s' % (t, d(t)) for t in al),
                              ' '.join('%s@%s' % (t, d(t)) for t in to)]))
    with open(os.path.join(HERE, '_draft_stats.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('unresolved:', sum(l.count('@?') + l.count('@UNK') for l in out))
