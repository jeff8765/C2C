# -*- coding: utf-8 -*-
"""place_r8.py - AUTHORING helper of Stage 2: proposes a cell, an OR / AND split and the dependents of every round-8
technology (the draft TECH_DRAFT_R8.tsv + the religion leaves of staging\\FA, FB) on the tree as round 7 left it, and
writes the proposal as weave_src_r8.py (which `techweave.py build` then turns into the plan; `check` is the judge).

    python place_r8.py [--dry]

Rules it applies (the tool's own, plus the brief's): one OR within MAX_ARROW columns, prerequisites left and dependents
right, the era's columns but never a gateway column, a cell no tech and no arrow uses, the new arrow crosses no cell and
lies on no other arrow's vertical run; every non-leaf tech gets at least one dependent that is MANDATORY for the
capstone (form c, an AND icon, unless OVR asks for a subdivision, form a); its prerequisites must already be mandatory
(no optional tech may become mandatory); an icon that another prerequisite of the dependent already implies is left
out; a dependent with four icons gets no fifth; a frozen round-7 dependent is replaced by the core technologies it
feeds; the era gateway must be a forced ancestor.
Fallbacks, each written into the entry's reason (dev=...):
  OR      the draft's `from` if it reaches the cell; else another draft prerequisite that does; else a BRIDGE - a
          mandatory tech of the same era that itself needs the draft's `from` (so the requirement stays, implied); else
          the era gateway
  to      the draft's dependents right of the cell; if none is, the nearest mandatory core tech that builds on the
          first of them (it needs it)
Decisions taken by hand are in OVR / NEW_COLS below.
"""
from __future__ import print_function
import collections
import os
import sys

os.environ.setdefault('HZ_WEAVE_PROFILE', 'r8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402
import weave_build as wb  # noqa: E402

# ---- hand decisions ----------------------------------------------------------------------------------------------
# round-8 inserted columns: (OLD column after which, note)
NEW_COLS = [
    (40, 'CLASSICAL: room at the end of the era (the edge into Medieval is crossed by one arrow)'),
    (60, 'RENAISSANCE: room at the end of the era (the edge into Industrial is crossed by one arrow)'),
    (70, 'INDUSTRIAL: fourth column at the end of the era'),
    (85, 'ATOMIC: third column at the end of the era'),
    (98, 'INFORMATION: room at the end of the era (the edge into Nanotech is crossed by three arrows)'),
    (98, 'INFORMATION: second column at the end of the era'),
    (109, 'NANOTECH: second column at the end of the era'),
    (31, 'ANCIENT: room at the end of the era (the edge into Classical is crossed by one arrow)'),
    (49, 'MEDIEVAL: room at the end of the era (the edge into Renaissance is crossed by one arrow)'),
    (70, 'INDUSTRIAL: room at the end of the era (the edge into Atomic is crossed by one arrow); Industrial had 4 usable cells'),
    (70, 'INDUSTRIAL: second column at the end of the era'),
    (70, 'INDUSTRIAL: third column at the end of the era'),
    (85, 'ATOMIC: room at the end of the era (the edge into Information is crossed by one arrow)'),
    (85, 'ATOMIC: second column at the end of the era'),
    (109, 'NANOTECH: room at the end of the era (the edge into Transhuman is crossed by two arrows)'),
]
# per type: or / and (display names, replace the draft's prerequisites), to (list of (name, form[, replaced]) replacing
# the draft's), drop_to / extra_to (names), cells ((slot, row) tried first), dev (reason, appended)
OVR = {}
BRIDGE_DEPTHS = ((1, 120), (2, 126), (3, 134))
COLUMN_FILL_BONUS = 3
STRICT = False
DEP_DEPTH = 2
try:
    from place_r8_ovr import OVR  # noqa: F401,E402  (the hand decisions, kept apart)
except ImportError:
    pass

# Part 2b (the destinies, threads D*) is placed later: skipped while SKIP_THREADS holds 'D'
SKIP_THREADS = ('#',)
LEAF_TABLES = [os.path.join(conf.MOD, 'HorizonsDev', 'staging', b, 'techs_%s.tsv' % b) for b in ('FA', 'FB')]
RELIGIONS = set(['TECH_SHAMANISM', 'TECH_DRUIDIC_TRADITIONS', 'TECH_TENGRIISM', 'TECH_MESOPOTAMISM', 'TECH_KEMETISM',
                 'TECH_YORUBA', 'TECH_SHINTO', 'TECH_NGAIISM', 'TECH_ANDEANISM', 'TECH_ZOROASTRIANISM', 'TECH_CANAANISM',
                 'TECH_HINDUISM', 'TECH_JUDAISM', 'TECH_RODNOVERA', 'TECH_ASATRU', 'TECH_BUDDHISM', 'TECH_HELLENISM',
                 'TECH_NAGHUALISM', 'TECH_CONFUCIANISM', 'TECH_TAOISM', 'TECH_JAINISM', 'TECH_CHRISTIANITY', 'TECH_ISLAM',
                 'TECH_VOODOO', 'TECH_SIKHISM', 'TECH_BAHAI', 'TECH_MORMON', 'TECH_CAO_DAI', 'TECH_SCIENTOLOGY'])


def leaf_rows():
    out = []
    for p in LEAF_TABLES:
        if not os.path.exists(p):
            continue
        thread = os.path.basename(p)[len('techs_'):-4]
        for r in tw.read_tsv(p):
            under = r['leaf_under'].split()
            out.append({'thread': thread, 'type': r['type'], 'name': r['name'], 'era': r['era'],
                        'from': under[0], 'also': ';'.join(under[1:]), 'to': '', 'note': r.get('note', ''), 'leaf': True})
    return out


def r7_columns():
    """Round 7's inserted columns (old numbering), from round 7's own source - never from columns.tsv, which the build
    of the extended weave rewrites with round 8's columns in it."""
    import weave_src
    return sorted(a for a, note in weave_src.COLUMNS)


def remap_r7(before, plan, cols):
    """Round-7 rows carry x under round 7's columns only; recompute them under `cols` (round 7 + round 8 columns)."""
    ins7 = r7_columns()
    c7 = tw.Columns(before, ins7, collections.Counter(ins7))
    for n in plan:
        a, k = wb.parse_slot(c7.label(n.x))
        n.x = cols.new_x(a) if k == 0 else [x for aa, kk, m, x in cols.ins if aa == a and kk == k][0]
    return plan


class Placer(object):
    def __init__(self):
        self.before = tw.load_graph()
        ins7 = r7_columns()
        self.fr = collections.Counter(ins7)
        self.cols = tw.Columns(self.before, sorted(ins7 + [a for a, nt in NEW_COLS]), self.fr)
        plan = tw.load_plan(conf.R7_PLAN_FROZEN)        # round 7 as installed (x under round 7's columns)
        self.plan7 = remap_r7(self.before, plan, self.cols)
        self.after, errs = tw.expected_after(self.before, self.plan7, self.cols)
        assert not errs, errs[:3]
        self.idx = dict((t, i) for i, t in enumerate(self.after))
        self.nec = tw.necessary_sets(self.after, self.idx)
        cap = self.nec[tw.CAPSTONE]
        self.mand = set(t for t in self.after if (cap >> self.idx[t]) & 1) | set([tw.CAPSTONE])
        self.r7 = set(n.type for n in self.plan7)
        self.r7req = dict((n.type, [s for s, f, p in n.req if f in ('a', 'b', 'c')]) for n in self.plan7)
        self.byname = dict((a.name.strip().lower(), t) for t, a in self.after.items())
        self.pic = tw.Picture(self.after)
        self.occ = dict(self.pic.cells)
        self.hit = collections.defaultdict(list)
        for k, v in self.pic.cells_hit_by_arrows().items():
            self.hit[k] = list(v)
        self.vruns = []
        for s, d in self.pic.arrows:
            self.add_vruns(s, d, self.after[s].x, self.after[s].y, self.after[d].x, self.after[d].y)
        self.gw_cols = set(self.after[g].x for g in tw.GATEWAY_TYPES)
        self.ands_now = dict((t, list(a.ands)) for t, a in self.after.items())
        self.placed = collections.OrderedDict()
        self.failures = []
        self.maxx = max(a.x for a in self.after.values() if not a.disabled)
        self.r8cols = set(x for a, k, m, x in self.cols.ins if k > self.fr.get(a, 0))
        self.colx = collections.defaultdict(list)
        for t, a in self.after.items():
            if not a.disabled and a.x > 0:
                self.colx[a.x].append(t)

    # -- geometry helpers --
    def add_vruns(self, s, d, x1, y1, x0, y0):
        for kind, x, y, w, h in self.pic.geo.arrow(x1, y1, x0, y0):
            if kind == 'v':
                self.vruns.append((x, min(y, y + h), max(y, y + h), s, d))

    def tangles(self, s, d, x1, y1, x0, y0):
        for kind, x, y, w, h in self.pic.geo.arrow(x1, y1, x0, y0):
            if kind != 'v':
                continue
            a, b = min(y, y + h), max(y, y + h)
            for (x2, a2, b2, s2, d2) in self.vruns:
                if x2 == x and s2 != s and d2 != d and min(b, b2) - max(a, a2) > tw.ARROW_SIZE:
                    return (s2, d2)
        return None

    def arrow_bad(self, s, d, x1, y1, x0, y0):
        for xy in self.pic.arrow_cells(x1, y1, x0, y0):
            if xy in self.occ:
                return 'crosses %s' % self.occ[xy]
        t = self.tangles(s, d, x1, y1, x0, y0)
        if t:
            return 'tangles with %s -> %s' % t
        return None

    def res(self, name):
        k = name.replace('(R8)', '').strip().lower()
        if k.startswith('tech_'):
            return name.strip()
        if k in self.byname:
            return self.byname[k]
        for t, r in self.placed.items():
            if r['name'].lower() == k:
                return t
        return None

    def nm(self, t):
        if t in self.after:
            return self.after[t].name
        return self.placed[t]['name'] if t in self.placed else t

    def needs(self, q, t):
        """does q necessarily need t?"""
        if q == t:
            return True
        if q in self.placed:
            r = self.placed[q]
            return any(self.needs(p, t) for p in [r['or']] + r['and'])
        if q in self.idx and t in self.idx:
            return bool((self.nec[q] >> self.idx[t]) & 1)
        return False

    def xof(self, t):
        return self.placed[t]['x'] if t in self.placed else self.after[t].x

    def yof(self, t):
        return self.placed[t]['y'] if t in self.placed else self.after[t].y

    def era_of_t(self, t):
        return tw.PLAN_ERA.get(self.placed[t]['era'], self.placed[t]['era']) if t in self.placed else self.after[t].era

    def religion_dist(self, x, y, era):
        rel = [a for a in self.after.values() if not a.disabled and a.era == era and a.type in RELIGIONS]
        if not rel:
            return 0
        return min(abs(a.x - x) * 3 + abs(a.y - y) // 2 for a in rel)

    def core_ok_dep(self, s):
        a = self.after.get(s)
        return a is not None and not a.disabled and s not in self.r7 and s in self.mand and s not in tw.GATEWAY_TYPES

    def builds_on(self, b, p, depth=2):
        """b lists p as a direct prerequisite, or one of b's direct prerequisites does (depth 2)."""
        if b in self.placed:
            direct = [self.placed[b]['or']] + self.placed[b]['and']
        elif b in self.after:
            direct = self.after[b].prereqs()
        else:
            return False
        if p in direct:
            return True
        return depth > 1 and any(self.builds_on(q, p, depth - 1) for q in direct)

    # -- one tech --
    def place(self, d):
        t = d['type']
        leaf = d.get('leaf', False)
        o = OVR.get(t, {})
        if o.get('era'):
            d = dict(d)
            d['era'] = o['era']
        era = tw.PLAN_ERA.get(d['era'], d['era'])
        gw = tw.GATEWAY.get(era)
        why0 = []
        src_names = [d['from']] + [x for x in d['also'].split(';') if x.strip()]
        if 'or' in o:
            src_names = [o['or']] + list(o.get('and', []))
        src_names = src_names + list(o.get('and_extra', []))
        prereqs = []
        for nmx in src_names:
            p = self.res(nmx)
            if p is None:
                self.failures.append((t, 'unknown prerequisite %r' % nmx))
                return
            if not leaf and p not in self.mand and p not in self.placed:
                why0.append('%s dropped as a prerequisite: it is optional for Kardashev Ascension and would become '
                            'mandatory' % self.nm(p))
                continue
            prereqs.append(p)
        # dependents (s, form, replaced, why)
        deps = []
        if not leaf:
            names = [x.strip() for x in d['to'].split(';') if x.strip()] if 'to' not in o else [x[0] for x in o['to']]
            names = [x for x in names if x not in o.get('drop_to', [])] + list(o.get('extra_to', []))
            for nmx in names:
                s = self.res(nmx)
                if s is None:
                    self.failures.append((t, 'unknown dependent %r' % nmx))
                    return
                if s in tw.GATEWAY_TYPES:
                    why0.append('not required by %s: an era gateway keeps its prerequisites' % self.nm(s))
                    continue
                if s in self.placed:
                    deps.append((s, 'n', None, None))
                    continue
                if s in self.r7:
                    for x in self.r7req.get(s, []):
                        if self.core_ok_dep(x):
                            deps.append((x, 'c', None, '%s is a round-7 technology (frozen): required instead by %s, '
                                                       'which %s feeds' % (self.nm(s), self.nm(x), self.nm(s))))
                    continue
                if s not in self.mand:
                    why0.append('not required by %s: it is optional for Kardashev Ascension' % self.nm(s))
                    continue
                form, rep = 'c', None
                for item in o.get('to', []):
                    if item[0] == nmx and len(item) > 1:
                        form = item[1]
                        rep = self.res(item[2]) if len(item) > 2 else None
                deps.append((s, form, rep, None))
        tos = []
        for item in o.get('tos', []):
            s_ = self.res(item[0])
            if s_ is None:
                self.failures.append((t, 'unknown OVR dependent %r' % item[0]))
                return
            tos.append((s_, 'n' if s_ in self.placed else 'c', None, 'required by %s instead (%s)' % (self.nm(s_), item[1])))
        best = None
        for x in range(1, self.maxx + 1):
            if x in self.gw_cols or self.cols.era_of(x) != era:
                continue
            if any(self.xof(p) >= x for p in prereqs):
                continue
            # dependents right of x
            dl = [dd for dd in deps if self.xof(dd[0]) > x and (dd[1] != 'c' or len(self.ands_now[dd[0]]) < tw.MAX_AND)]
            fb = None
            if not leaf and not dl and o.get('dep_later'):
                dl = []
            elif not leaf and not dl and tos:
                tl = [dd for dd in tos if self.xof(dd[0]) > x and (dd[1] != 'c' or len(self.ands_now[dd[0]]) < tw.MAX_AND)]
                if not tl:
                    continue
                dl = tl[:1]
                fb = dl[0]
            if not leaf and not dl and deps and not tos and not o.get('dep_later'):
                # the nearest mandatory core tech that builds on the first draft dependent
                d0 = deps[0][0]
                cands = [s for s in self.after if self.after[s].x > x and self.core_ok_dep(s) and s != d0
                         and len(self.ands_now[s]) < tw.MAX_AND
                         and self.builds_on(s, d0, DEP_DEPTH)]
                if not cands:
                    continue
                s = sorted(cands, key=lambda s: (self.after[s].x, s))[0]
                fb = (s, 'c', None, 'required by %s, which builds on %s: %s stands in column %d, left of or beside the '
                                    'free cells' % (self.nm(s), self.nm(d0), self.nm(d0), self.xof(d0)))
                dl = [fb]
            if not leaf and not dl and not o.get('dep_later'):
                continue
            for y in tw.ROWS:
                if (x, y) in self.occ or (x, y) in self.hit:
                    continue
                cand = self.choose_or(t, x, y, era, prereqs, o)
                if cand is None:
                    continue
                O, how, extra_and, pen = cand
                okA = True
                for (s, form, rep, w) in dl:
                    if form == 'a' and (self.xof(s) - x > tw.MAX_ARROW_R8 or self.arrow_bad(t, s, x, y, self.xof(s), self.yof(s))):
                        okA = False
                if not okA:
                    continue
                score = (x - self.xof(O) - 1) * 10 + abs(y - self.yof(O)) + pen
                score += 8 * (len(deps) - len([dd for dd in dl if dd in deps])) + (12 if fb else 0)
                # fill round 8's own columns (an inserted column must hold at least three techs)
                if x in self.r8cols:
                    score -= COLUMN_FILL_BONUS
                if o.get('col') and self.cols.label(x) == o['col'] and not STRICT:
                    score -= 500
                pref = o.get('cells')
                if pref and (self.cols.label(x), y) in [(str(a), b) for a, b in pref]:
                    score -= 1000
                if leaf:
                    score += self.religion_dist(x, y, era)
                if best is None or score < best[0]:
                    best = (score, x, y, O, how, extra_and, dl)
        if best is None:
            self.failures.append((t, 'no cell (prereqs %s, deps %s)' % (
                [(self.nm(p), self.xof(p)) for p in prereqs], [(self.nm(dd[0]), self.xof(dd[0])) for dd in deps])))
            return
        score, x, y, O, how, extra_and, dl = best
        why = list(why0)
        if how:
            why.append(how)
        ands = [p for p in prereqs if p != O] + extra_and
        for dd in deps:
            if dd not in dl and dd[3] is None:
                why.append('not required by %s: it stands in column %d, left of or beside the free cells'
                           % (self.nm(dd[0]), self.xof(dd[0])))
        to, given = [], []
        seen_s = set()
        for (s, form, rep, w) in sorted(dl, key=lambda dd: self.xof(dd[0])):
            if s in seen_s:
                continue
            seen_s.add(s)
            if form == 'n':
                to.append((s, 'n', None))
                continue
            if form == 'c':
                imp = [q for q in self.after[s].prereqs() + self.ands_now[s] if any(self.needs(q, g) for g in given)]
                if imp:
                    why.append('%s gets no icon: it already needs it through %s' % (self.nm(s), self.nm(imp[0])))
                    continue
                if len(self.ands_now[s]) >= tw.MAX_AND:
                    why.append('%s gets no icon: it already shows %d' % (self.nm(s), len(self.ands_now[s])))
                    continue
            if w:
                why.append(w)
            to.append((s, form, rep))
            given.append(s)
        if not leaf and not o.get('dep_later') and not [s for s, f, r in to if s in self.mand or s in self.placed]:
            self.failures.append((t, 'no mandatory dependent left after the icon rules (%s)' % '; '.join(why)))
            return
        # commit
        self.occ[(x, y)] = t
        for xy in self.pic.arrow_cells(self.xof(O), self.yof(O), x, y):
            self.hit[xy].append((O, t))
        self.add_vruns(O, t, self.xof(O), self.yof(O), x, y)
        for s, f, r in to:
            if f == 'c':
                self.ands_now[s].append(t)
            if f == 'a':
                for xy in self.pic.arrow_cells(x, y, self.xof(s), self.yof(s)):
                    self.hit[xy].append((t, s))
                self.add_vruns(t, s, x, y, self.xof(s), self.yof(s))
        self.placed[t] = {'type': t, 'name': d['name'], 'x': x, 'y': y, 'or': O, 'and': ands, 'to': to, 'why': why,
                          'leaf': leaf, 'thread': d['thread'], 'era': d['era'], 'score': score, 'extra_dev': o.get('dev')}

    def choose_or(self, t, x, y, era, prereqs, o):
        """(OR, reason or None, extra ANDs, penalty) for the cell, or None."""
        gw = tw.GATEWAY.get(era)
        opts = []
        if STRICT:
            # repair pass (2026-11-15): the arrow comes from the draft's own predecessors (from, then also) or from
            # a hand-vetted TRUE predecessor in OVR 'true_ors' - never from a bridge, a gateway or a weak source
            o = dict(o)
            o['ors'] = [(self.nm(p), 'draft') for p in prereqs] + list(o.get('true_ors', []))
        if 'ors' in o:
            p0 = prereqs[0] if prereqs else None
            for i, (nmx, why) in enumerate(o['ors']):
                b = self.res(nmx)
                if b is None or not (1 <= x - self.xof(b) <= tw.MAX_ARROW_R8):
                    continue
                if b == p0:
                    opts.append((b, None, i * 6))
                elif b in prereqs:
                    opts.append((b, 'arrow from %s (%s), %s becomes an AND' % (self.nm(b), why, self.nm(p0)), 60 + i * 6))
                    continue
                else:
                    opts.append((b, 'arrow from %s (%s)%s' % (self.nm(b), why, (
                        '; %s becomes an AND: no free cell lies within reach of it' % self.nm(p0)) if p0 and p0 in prereqs else ''),
                        100 + i * 6))
            prereqs = list(prereqs)
        for i, p in enumerate(prereqs if 'ors' not in o else []):
            if 1 <= x - self.xof(p) <= tw.MAX_ARROW_R8:
                opts.append((p, None if i == 0 else 'arrow from %s, %s becomes an AND: it lies %d columns to the left '
                             '(an arrow may span %d)' % (self.nm(p), self.nm(prereqs[0]), x - self.xof(prereqs[0]),
                                                          tw.MAX_ARROW_R8), 0 if i == 0 else 60))
        if prereqs and 'or' not in o and 'ors' not in o:
            p0 = prereqs[0]
            for dx in range(1, tw.MAX_ARROW_R8 + 1):
                for b in self.colx.get(x - dx, []):
                    if b in self.mand and self.after[b].era == era and b != p0 and b not in tw.GATEWAY_TYPES:
                        for depth, pen in BRIDGE_DEPTHS:
                            if self.builds_on(b, p0, depth):
                                opts.append((b, 'arrow from %s, which builds on %s (%s stays required through it; it '
                                             'lies %d columns to the left, an arrow may span %d)'
                                             % (self.nm(b), self.nm(p0), self.nm(p0), x - self.xof(p0), tw.MAX_ARROW_R8), pen))
                                break
        if gw and 1 <= x - self.xof(gw) <= tw.MAX_ARROW_R8 and 'or' not in o and 'ors' not in o:
            opts.append((gw, 'arrow from the era gateway %s' % self.nm(gw), 110))
        best = None
        for O, how, pen in opts:
            bad = self.arrow_bad(O, t, self.xof(O), self.yof(O), x, y)
            if bad:
                continue
            allp = [O] + [p for p in prereqs if p != O]
            extra = []
            if gw and not any(self.needs(p, gw) for p in allp):
                extra = [gw]
                pen += 40
                how = ((how + '; ') if how else '') + 'AND the era gateway %s (no other prerequisite is of its era)' % self.nm(gw)
            sc = pen + (x - self.xof(O)) * 10 + abs(y - self.yof(O))
            if best is None or sc < best[0]:
                best = (sc, O, how, extra, pen)
        if best is None:
            return None
        return best[1], best[2], best[3], best[4]


def main(argv):
    pl = Placer()
    draft = [d for d in tw.read_tsv(conf.R8_DRAFT) if not d['thread'].startswith(SKIP_THREADS)] + leaf_rows()
    def key(d):
        p = pl.res(d['from'])
        e = OVR.get(d['type'], {}).get('era') or d['era']
        return (tw.ERAS.index(tw.PLAN_ERA.get(e, e)), OVR.get(d['type'], {}).get('prio', 50),
                pl.xof(p) if p else 0, d['type'])
    for d in sorted(draft, key=key):
        pl.place(d)
    for t, r in pl.placed.items():
        print('%-34s %-5s %3d,%2d [%-5s] or %-26s and %-40s to %s%s' % (
            t, r['era'][:5], r['x'], r['y'], pl.cols.label(r['x']), pl.nm(r['or']), ', '.join(pl.nm(a) for a in r['and']),
            ', '.join('%s:%s' % (pl.nm(s), f) for s, f, rp in r['to']), ('  WHY: ' + ' | '.join(r['why'])) if r['why'] else ''))
    fe = collections.Counter()
    for t, msg in pl.failures:
        print('FAIL %s: %s' % (t, msg))
    for d in draft:
        if d['type'] not in pl.placed:
            fe[d['era']] += 1
    print('placed %d, failed %d  %s' % (len(pl.placed), len(pl.failures), dict(fe)))
    if '--dry' not in argv:
        # since the repair pass (2026-11-15) weave_src_r8.py = _valid_0012 + _rep_edits.py (hand edits, _rep_apply.py);
        # a full re-placement would rewrite every row
        if '--force-overwrite' not in argv:
            print('NOT written: weave_src_r8.py is maintained by _rep_apply.py now (pass --force-overwrite to '
                  'replace it with this placement anyway)')
            return 1
        write_src(pl, draft)
    return 0


def q(s):
    return repr(s)


def write_src(pl, draft):
    head = open(os.path.join(HERE, 'weave_src_r8.py'), encoding='utf-8').read().split('\nCOLUMNS = [')[0]
    L = [head, 'COLUMNS = [']
    for a, note in NEW_COLS:
        L.append('    (%d, %s),' % (a, q(note)))
    L += [']', '', 'PRUNE_IMPLIED_ANDS = True', '', 'NEW = []', '', '',
          "def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None):",
          "    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),",
          "                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era})", '']
    era0 = None
    for r in sorted(pl.placed.values(), key=lambda r: (r['x'], r['y'])):
        era = tw.ERA_LABEL.get(tw.PLAN_ERA.get(r['era'], r['era']), r['era'])
        if era != era0:
            L += ['', '# ' + '-' * 110, '# ' + era, '# ' + '-' * 110]
            era0 = era
        to = [(pl.nm(s), f) if not rp else (pl.nm(s), f, pl.nm(rp)) for s, f, rp in r['to'] if f != 'n']
        dev = ('; '.join(r['why'] + ([r['extra_dev']] if r['extra_dev'] else []))) or None
        L.append('N(%s, %s, %d, %s, %s, %s%s%s%s)' % (q(r['type']), q(pl.cols.label(r['x'])), r['y'], q(pl.nm(r['or'])),
                                                 '[' + ', '.join(q(pl.nm(a)) for a in r['and']) + ']',
                                                 '[' + ', '.join('(' + ', '.join(q(v) for v in tt) + ')' for tt in to) + ']',
                                                 (',\n  dev=' + q(dev)) if dev else '', ', leaf=True' if r['leaf'] else '',
                                                 (', era=%s' % q(r['era'])) if OVR.get(r['type'], {}).get('era') else ''))
    with open(os.path.join(HERE, 'weave_src_r8.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote weave_src_r8.py')


if __name__ == '__main__':
    sys.exit(main(sys.argv))
