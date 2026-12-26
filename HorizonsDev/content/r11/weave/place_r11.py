# -*- coding: utf-8 -*-
"""place_r11.py - AUTHORING helper of the round-11 architect: places the draft's technologies (TECH_DRAFT_R11.tsv,
`must` rows + the `spare` rows named in place_r11_ovr.SPARES) on the installed tree (core + frozen rounds 7 / 8) under
the round-11 columns place_r11_ovr.NEW_COLS, and writes the result as weave_src_r11.py (`techweave.py build` turns it
into the plan; `check` is the judge).  Adapted from content\\r8\\weave\\place_r8.py.

    python place_r11.py [--dry] [--log FILE]

The source file is GENERATED: every hand decision lives in place_r11_ovr.py (NEW_COLS, SPARES, DROP, OVR), so a re-run
reproduces it.  Rules applied (the tool's, plus the brief's):
  * a cell of the row's era (OVR 'eras' may allow a neighbour era), never a gateway / the capstone column, column > 24,
    free, no arrow through it; the arrow from the OR source (at most MAX_ARROW_R11 columns) crosses no cell and lies on
    no other arrow's vertical run
  * the OR source is the draft's `from`, else one of its `also`, else a hand-vetted source (OVR 'ors': (name, why)),
    else (flagged BRIDGE, to be reviewed) a mandatory tech of the era that builds on the draft's `from`
  * prerequisites must be mandatory for the capstone (an optional one is dropped: it would become mandatory); no
    prerequisite may need a LATER era's gateway; the era gateway must be a forced ancestor (else it is added as AND)
  * dependents: CORE technologies only (rounds 7 / 8 are frozen), mandatory, not a gateway, not a religion, right of the
    cell, at most TWO round-11 prerequisites per existing tech, at most MAX_AND icons; first the draft's own `to`, then
    (fallback) the nearest core tech that builds on a draft `to` (depth DEP_DEPTH); up to MAX_DEPS dependents
  * an icon that would be implied by (or would imply) another round-11 icon on the same dependent is not given
"""
from __future__ import print_function
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402
from r11_base import Base, draft_rows, split_names, RELIGIONS  # noqa: E402

import place_r11_ovr as OV  # noqa: E402

MAXA = conf.MAX_ARROW_R11
MAX_DEPS = getattr(OV, 'MAX_DEPS', 2)
DEP_DEPTH = 2
PER_DEP_CAP = 2


class Placer(Base):
    def __init__(self):
        Base.__init__(self, OV.NEW_COLS)
        self.pic = tw.Picture(self.after)
        self.occ = dict(self.pic.cells)
        self.hit = collections.defaultdict(list)
        for k, v in self.pic.cells_hit_by_arrows().items():
            self.hit[k] = list(v)
        self.vruns = []
        for s, d in self.pic.arrows:
            self.add_vruns(s, d, self.after[s].x, self.after[s].y, self.after[d].x, self.after[d].y)
        self.ands_now = dict((t, list(a.ands)) for t, a in self.after.items())
        self.r11dep = collections.Counter()          # existing tech -> round-11 prerequisites given
        self.r11icons = collections.defaultdict(list)
        self.placed = collections.OrderedDict()
        self.failures = []
        self.colx = collections.defaultdict(list)
        for t, a in self.after.items():
            if not a.disabled and a.x > 0:
                self.colx[a.x].append(t)
        # live graph (core + rounds 7 / 8 + the round-11 techs placed so far) for the implied-icon guard
        self.g = collections.OrderedDict((k, v.copy()) for k, v in self.after.items())
        self.depmap = collections.defaultdict(list)
        for k, v in self.after.items():
            if not v.disabled:
                for q in v.prereqs():
                    self.depmap[q].append(k)
        self._bfs = {}
        self.red0 = self.red_list()
        self.red_base = len(self.red0)

    # -- implied icons (check rule `redundant`: an icon added by any round must stay an EXTRA requirement) --
    def red_count(self):
        return len(self.red_list())

    def red_list(self):
        """violations of check rule 'redundant' for existing techs: an icon added by any round (form c - the tech kept
        every core AND) that another prerequisite of the same tech now implies"""
        g = self.g
        idx = dict((k, i) for i, k in enumerate(g))
        nec = tw.necessary_sets(g, idx)
        out = []
        for E, b in self.before.items():
            if b.disabled:
                continue
            gE = g[E]
            if any(x not in gE.ands for x in b.ands):
                continue                # a form-b replacement: check reports it as information only
            for u in gE.ands:
                if u in b.ands:
                    continue
                for q in gE.prereqs():
                    if q == u or q not in g:
                        continue
                    if q in gE.ors and len(gE.ors) > 1:
                        continue
                    if (nec[q] >> idx[u]) & 1:
                        out.append((E, u, q))
                        break
        return out

    def g_add(self, t, O, ands, to):
        if t not in self.g:
            self.g[t] = tw.Tech(t, t, 'X', 0, 0, 1, False, [O], list(ands), new=True)
        for s in to:
            if t not in self.g[s].ands:
                self.g[s].ands.append(t)

    def verify(self, t, O, ands, deps):
        """the dependents of `deps` whose icon makes no added icon anywhere implied (cumulative), [] if none"""
        self.g[t] = tw.Tech(t, t, 'X', 0, 0, 1, False, [O], list(ands), new=True)
        kept = []
        for s, kind in deps:
            if kind != 'draft' and kept or len(kept) >= MAX_DEPS:
                break
            self.g[s].ands.append(t)
            if self.red_count() > self.red_base:
                self.g[s].ands.remove(t)
            else:
                kept.append((s, kind))
        for s, kind in kept:
            self.g[s].ands.remove(t)
        del self.g[t]
        return kept

    # -- geometry --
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

    # -- graph --
    def nm(self, t):
        if t in self.placed:
            return self.placed[t]['name']
        if t in self.after:
            return self.after[t].name
        return self.draft_by_type[t]['name'] if t in self.draft_by_type else t

    def needs(self, q, t):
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

    def builds_on(self, b, p, depth=2):
        if b in self.placed:
            direct = [self.placed[b]['or']] + self.placed[b]['and']
        elif b in self.after:
            direct = self.after[b].prereqs()
        else:
            return False
        if p in direct:
            return True
        return depth > 1 and any(self.builds_on(q, p, depth - 1) for q in direct)

    def core_dep_ok(self, s, x):
        a = self.after.get(s)
        return (a is not None and not a.disabled and s not in self.prior and s in self.mand and s not in tw.GATEWAY_TYPES
                and s not in RELIGIONS and a.x > x and a.x > conf.CUTOFF_COL and s != tw.CAPSTONE
                and self.r11dep[s] < PER_DEP_CAP and len(self.ands_now[s]) < tw.MAX_AND)

    def icon_conflict(self, t_prereqs, s):
        """Would a new icon on s be implied by (or imply) one of the round-11 icons s already carries?"""
        for u in self.r11icons[s]:
            if any(self.needs(p, u) for p in t_prereqs):
                return u
        return None

    def later_gateway(self, p, era):
        for e2, g2 in tw.GATEWAY.items():
            if tw.ERAS.index(e2) > tw.ERAS.index(era) and self.needs(p, g2):
                return g2
        return None

    # -- one tech --
    def place(self, d, commit=True):
        t = d['type']
        o = OV.OVR.get(t, {})
        eras = [tw.PLAN_ERA.get(e, e) for e in (o.get('eras') or [o.get('era') or d['era']])]
        if getattr(OV, 'AUTO_ERAS', False) and not o.get('eras') and not o.get('era'):
            i = tw.ERAS.index(eras[0])
            eras = eras + [tw.ERAS[i - 1], tw.ERAS[i + 1]]
        why0 = []
        names = split_names(d['from']) + split_names(d['also'])
        if 'or' in o:
            names = [o['or']] + list(o.get('and', []))
        names = [n for n in names if n not in o.get('drop_pre', [])] + list(o.get('and_extra', []))
        prereqs = []
        for nmx in names:
            p = self.res(nmx) if nmx not in self.name_r11 else self.name_r11[nmx]
            if p is None:
                if commit:
                    self.failures.append((t, 'unknown prerequisite %r' % nmx))
                return (0, None)
            if p not in self.after and p not in self.draft_by_type:
                why0.append('%s dropped as a prerequisite: that spare round-11 technology is not planned' % p)
                continue
            if p in self.draft_by_type and p not in self.placed:
                why0.append('%s dropped as a prerequisite: that round-11 technology could not be placed before it'
                            % self.nm(p))
                continue
            if p not in self.placed and p not in self.mand:
                why0.append('%s dropped as a prerequisite: it is optional for Kardashev Ascension and would become '
                            'mandatory' % self.nm(p))
                continue
            prereqs.append(p)
        if not prereqs:
            if commit:
                self.failures.append((t, 'no usable prerequisite'))
            return (0, None)
        # dependents: (s, kind) kind 'draft' | ('via', d0)
        dnames = split_names(d['to']) if 'to' not in o else list(o['to'])
        dnames = [n for n in dnames if n not in o.get('drop_to', [])] + list(o.get('extra_to', []))
        dts = []
        for nmx in dnames:
            s = self.res(nmx) if nmx not in self.name_r11 else self.name_r11[nmx]
            if s is None:
                if commit:
                    self.failures.append((t, 'unknown dependent %r' % nmx))
                return (0, None)
            if s not in dts:
                dts.append(s)
        best = None
        nopt = 0
        allc = []
        for x in range(conf.CUTOFF_COL + 1, self.maxx + 1):
            if x in self.gw_cols or x == self.cap_x:
                continue
            era = self.cols.era_of(x)
            if era not in eras:
                continue
            if any(self.xof(p) >= x for p in prereqs):
                continue
            if any(self.later_gateway(p, era) for p in prereqs):
                continue
            era_pen = 0 if era == tw.PLAN_ERA.get(d['era'], d['era']) else o.get('era_pen', 25)
            deps = self.choose_deps(t, x, dts, prereqs, o)
            if deps is None:
                continue
            dep_pen = deps[1]
            o2 = dict(o)
            o2['_deps_now'] = [s for s, k in deps[0]]
            for y in tw.ROWS:
                if (x, y) in self.occ or (x, y) in self.hit:
                    continue
                cand = self.choose_or(t, x, y, era, prereqs, o2, d)
                if cand is None:
                    continue
                O, how, extra_and, pen = cand
                nopt += 1
                score = (x - self.xof(O) - 1) * 6 + abs(y - self.yof(O)) + pen + dep_pen + era_pen
                if x in self.r11cols:
                    score -= getattr(OV, 'COLUMN_FILL_BONUS', 2)
                pref = o.get('cells')
                if pref and any((a == x if isinstance(a, int) else str(a) == self.cols.label(x)) and b == y for a, b in pref):
                    score -= 1000
                if o.get('col') and self.cols.label(x) == str(o['col']):
                    score -= 500
                if o.get('minx') and x < o['minx']:
                    score += 300
                allc.append((score, x, y, O, how, extra_and, deps[0], era))
                if best is None or score < best[0]:
                    best = (score, x, y, O, how, extra_and, deps[0], era)
        if not commit:
            return (nopt, best[0] if best else None)
        if best is None:
            for a, b in o.get('cells', []):
                x = a if isinstance(a, int) else ([xx for xx in range(1, self.maxx + 1) if self.cols.label(xx) == str(a)] or [None])[0]
                if x is None:
                    continue
                why_c = []
                if (x, b) in self.occ:
                    why_c.append('occupied by %s' % self.occ[(x, b)])
                if (x, b) in self.hit:
                    why_c.append('hit by %s' % self.hit[(x, b)][:2])
                deps = self.choose_deps(t, x, dts, prereqs, o)
                if deps is None:
                    why_c.append('no dependent')
                for nmx, w in [(self.nm(p), '') for p in prereqs] + list(o.get('ors', [])):
                    q = self.name_r11.get(nmx) or self.res(nmx)
                    if q is None or (q not in self.after and q not in self.placed):
                        why_c.append('%s unknown/unplaced' % nmx)
                        continue
                    if not 1 <= x - self.xof(q) <= MAXA:
                        continue
                    bad = self.arrow_bad(q, t, self.xof(q), self.yof(q), x, b)
                    why_c.append('%s: %s' % (self.nm(q), bad or 'ok'))
                self.failures.append((t, 'pinned cell %d:%d - %s' % (x, b, '; '.join(why_c))))
            self.failures.append((t, 'no cell (prereqs %s, deps %s)' % (
                [(self.nm(p), self.xof(p)) for p in prereqs], [(self.nm(s), self.xof(s) if s in self.after or s in self.placed else '?') for s in dts])))
            return
        best = None
        for c in sorted(allc, key=lambda c: (c[0], c[1], c[2])):
            kept = self.verify(t, c[3], [p for p in prereqs if p != c[3]] + c[5], c[6])
            if kept:
                best = c[:6] + (kept,) + c[7:]
                break
        if best is None:
            msg = 'no cell'
            if allc:
                c = sorted(allc, key=lambda c: (c[0], c[1], c[2]))[0]
                self.g[t] = tw.Tech(t, t, 'X', 0, 0, 1, False, [c[3]], [p for p in prereqs if p != c[3]] + c[5], new=True)
                s0 = c[6][0][0]
                self.g[s0].ands.append(t)
                newv = [v for v in self.red_list() if v not in self.red0]
                self.g[s0].ands.remove(t)
                del self.g[t]
                msg = 'every cell gives an implied (redundant) icon; e.g. on %s: %s' % (s0, newv[:3])
            self.failures.append((t, msg))
            return
        score, x, y, O, how, extra_and, deps, era = best
        why = list(why0)
        if how:
            why.append(how)
        ands = [p for p in prereqs if p != O] + extra_and
        to = []
        for s, kind in deps:
            if kind != 'draft':
                why.append(kind)
            to.append(s)
        for s in dts:
            if s not in [q for q, k in deps]:
                if s in self.prior:
                    pass
                elif s in self.draft_by_type:
                    pass
                else:
                    why.append('not required by %s (column %d): %s' % (
                        self.nm(s), self.xof(s), self.dep_reason(s, x)))
        for s in dts:
            if s in self.prior and s not in [q for q, k in deps]:
                why.append('%s is a round-%d technology (frozen): it cannot take a new prerequisite'
                           % (self.nm(s), self.prior[s]['round']))
        # commit
        self.occ[(x, y)] = t
        for xy in self.pic.arrow_cells(self.xof(O), self.yof(O), x, y):
            self.hit[xy].append((O, t))
        self.add_vruns(O, t, self.xof(O), self.yof(O), x, y)
        for s in to:
            self.ands_now[s].append(t)
            self.r11dep[s] += 1
            self.r11icons[s].append(t)
        self.g_add(t, O, ands, to)
        self.placed[t] = {'type': t, 'name': d['name'], 'x': x, 'y': y, 'or': O, 'and': ands, 'to': to, 'why': why,
                          'thread': d['batch'], 'era': tw.ERA_LABEL.get(era, era), 'era_draft': d['era'],
                          'score': score, 'extra_dev': o.get('dev'), 'deps': deps}

    def dep_reason(self, s, x):
        a = self.after.get(s)
        if a is None:
            return 'unknown'
        if a.x <= x:
            return 'it stands left of or beside the cell'
        if s not in self.mand:
            return 'it is optional for Kardashev Ascension'
        if s in tw.GATEWAY_TYPES:
            return 'an era gateway keeps its prerequisites'
        if s in RELIGIONS:
            return 'a religion founding technology stays a leaf'
        if self.r11dep[s] >= PER_DEP_CAP:
            return 'it already takes two round-11 prerequisites'
        if len(self.ands_now[s]) >= tw.MAX_AND:
            return 'it already shows %d AND icons' % len(self.ands_now[s])
        return 'icon would be implied by another round-11 icon'

    def choose_deps(self, t, x, dts, prereqs, o):
        """-> ([(s, kind)], penalty) or None."""
        direct = []
        for s in dts:
            if s in self.after and self.core_dep_ok(s, x) and not self.icon_conflict([t] + prereqs, s) and \
                    not self.implied_now(s, prereqs):
                direct.append((s, 'draft'))
        direct.sort(key=lambda sk: self.after[sk[0]].x)
        miss = len([s for s in dts if s not in self.draft_by_type]) - len(direct)
        if o.get('dep_later') and not direct:
            return [], 0
        # fallback: the nearest core tech that builds on a draft dependent
        cands = []
        for d0 in dts:
            if d0 in self.draft_by_type and d0 not in self.placed:
                continue
            # breadth first over the techs that build on d0 (depth <= FALLBACK_DEPTH_MAX), nearest right of the cell
            if d0 not in self._bfs:
                lst, frontier, seen_f = [], [(d0, [])], set([d0])
                for depth in range(1, getattr(OV, 'FALLBACK_DEPTH_MAX', 1) + 1):
                    nxt = []
                    for q, path in frontier:
                        for s in self.depmap.get(q, ()):
                            if s in seen_f:
                                continue
                            seen_f.add(s)
                            nxt.append((s, path + [s]))
                            lst.append((s, depth, path + [s]))
                    frontier = nxt
                self._bfs[d0] = lst
            span = getattr(OV, 'FALLBACK_SPAN', 14)
            for s, depth, path in self._bfs[d0]:
                a = self.after[s]
                if a.x <= x or a.x > x + span:
                    continue
                if not self.core_dep_ok(s, x) or self.icon_conflict([t] + prereqs, s):
                    continue
                cands.append((a.x + 100 * (depth - 1), s, d0, depth, path))
        cands.sort()
        fb = []
        for xx, s, d0, depth, path in cands:
            if s in [q for q, k in direct + fb]:
                continue
            if depth > 1:
                kind = ('required by %s, which builds on %s through %s'
                        % (self.nm(s), self.nm(d0), ' and '.join(self.nm(p) for p in path[:-1])))
            elif d0 in self.prior:
                kind = ('required by %s instead of the frozen round-%d %s, which it builds on'
                        % (self.nm(s), self.prior[d0]['round'], self.nm(d0)))
            else:
                kind = ('required by %s, which builds on %s (%s stands left of or beside the cell, or is full)'
                        % (self.nm(s), self.nm(d0), self.nm(d0)))
            fb.append((s, kind))
        if not direct and not fb:
            return None
        if direct:
            return direct + fb, 4 * max(0, miss)
        return fb, 10 + (cands[0][0] - x)

    def implied_now(self, s, prereqs):
        return False

    def choose_or(self, t, x, y, era, prereqs, o, d):
        gw = tw.GATEWAY.get(era)
        opts = []
        p0 = prereqs[0]
        for i, p in enumerate(prereqs):
            if 1 <= x - self.xof(p) <= MAXA:
                opts.append((p, None if i == 0 else 'arrow from %s, %s becomes an AND' % (self.nm(p), self.nm(p0)),
                             0 if i == 0 else getattr(OV, 'ALSO_PEN', 30)))
        for i, (nmx, why) in enumerate(o.get('ors', [])):
            b = self.res(nmx) if nmx not in self.name_r11 else self.name_r11[nmx]
            if b is None or b not in (self.placed if b in self.draft_by_type else self.after):
                continue
            if b not in self.placed and b not in self.mand:
                continue
            if 1 <= x - self.xof(b) <= MAXA:
                opts.append((b, 'arrow from %s (%s)' % (self.nm(b), why), 20 + i * 4))
        if getattr(OV, 'AUTO_BRIDGE', True) and not o.get('no_bridge'):
            for dx in range(1, MAXA + 1):
                for b in self.colx.get(x - dx, []) + [q for q, r in self.placed.items() if r['x'] == x - dx]:
                    if b in prereqs or b in tw.GATEWAY_TYPES or b in RELIGIONS:
                        continue
                    if b not in self.placed and (b not in self.mand or self.after[b].era != era):
                        continue
                    if b in self.placed and tw.PLAN_ERA.get(self.placed[b]['era'], self.placed[b]['era']) != era:
                        continue
                    if b in self.placed and self.placed[b]['thread'] != d['batch']:
                        continue
                    hit = None
                    for depth, pen in getattr(OV, 'BRIDGE_DEPTHS', ((1, 110),)):
                        for i, p in enumerate(prereqs):
                            if self.builds_on(b, p, depth):
                                hit = (p, pen + 5 * min(i, 1))
                                break
                        if hit:
                            break
                    if hit:
                        opts.append((b, 'BRIDGE arrow from %s, which builds on %s' % (self.nm(b), self.nm(hit[0])), hit[1]))
                    elif getattr(OV, 'AUTO_SIBLING', False) and not o.get('no_sibling'):
                        for s_ in o.get('_deps_now', []):
                            if s_ in self.after and b in self.after[s_].prereqs():
                                opts.append((b, 'SIBLING arrow from %s, which %s also requires' % (self.nm(b), self.nm(s_)), 160))
                                break
        if era in getattr(OV, 'AUTO_ANY_ERAS', ()) and not o.get('no_any'):
            for dx in range(1, MAXA + 1):
                for b in self.colx.get(x - dx, []) + [q for q, r in self.placed.items() if r['x'] == x - dx]:
                    if b in prereqs or b in tw.GATEWAY_TYPES or b in RELIGIONS:
                        continue
                    if b not in self.placed and b not in self.mand:
                        continue
                    if b in self.placed:
                        rb = self.placed[b]
                        rel = 3 if rb['thread'] == d['batch'] else 0
                        rel += len(set([rb['or']] + rb['and']) & set(prereqs)) + len(set(rb['to']) & set(o.get('_deps_now', [])))
                        pen = max(90, 170 - 20 * rel)
                    else:
                        pen = 120 if any(self.builds_on(b, p, 1) for p in prereqs) else 150
                    opts.append((b, 'LAYOUT arrow from %s (a source the era\'s last columns allow; the true predecessor '
                                    'is the AND icon)' % self.nm(b), pen + 2 * dx))
        best = None
        for O, how, pen in opts:
            if self.later_gateway(O, era):
                continue
            if self.arrow_bad(O, t, self.xof(O), self.yof(O), x, y):
                continue
            allp = [O] + [p for p in prereqs if p != O]
            extra = []
            if gw and not any(self.needs(p, gw) for p in allp):
                extra = [gw]
                pen += 40
                how = ((how + '; ') if how else '') + 'AND the era gateway %s (no other prerequisite is of its era)' % self.nm(gw)
            if len([p for p in allp[1:]] + extra) > tw.MAX_NEW_AND + 2:
                continue
            sc = pen + (x - self.xof(O)) * 6 + abs(y - self.yof(O))
            if best is None or sc < best[0]:
                best = (sc, O, how, extra, pen)
        if best is None:
            return None
        return best[1], best[2], best[3], best[4]


def main(argv):
    pl = Placer()
    rows = [r for r in draft_rows() if (r['priority'] == 'must' or r['type'] in OV.SPARES) and r['type'] not in OV.DROP]
    pl.draft_by_type = collections.OrderedDict((r['type'], r) for r in rows)
    pl.name_r11 = {}
    for r in rows:
        pl.name_r11['%s (%s)' % (r['name'], r['type'])] = r['type']
        pl.name_r11[r['name']] = r['type']
        pl.name_r11[r['type']] = r['type']

    def src_x(r):
        xs = []
        for n in split_names(r['from']) + split_names(r['also']):
            p = pl.res(n)
            if p in pl.after:
                xs.append(pl.after[p].x)
        return max(xs) if xs else 0

    def r11_pre(r):
        return [pl.res(n) for n in split_names(r['from']) + split_names(r['also'])
                if pl.res(n) in pl.draft_by_type]
    pending = sorted(rows, key=lambda r: (tw.ERAS.index(tw.PLAN_ERA.get(r['era'], r['era'])),
                                          OV.OVR.get(r['type'], {}).get('prio', 50), src_x(r), r['type']))
    # era by era (the era the row may take first); inside an era the most constrained row first (fewest feasible
    # cells), a row waiting for a round-11 prerequisite of the same pass until that one is placed or has failed
    def era_key(r):
        o = OV.OVR.get(r['type'], {})
        e = (o.get('eras') or [r['era']])[0]
        return tw.ERAS.index(tw.PLAN_ERA.get(e, e))
    done = set()
    for ek in sorted(set(era_key(r) for r in pending)):
        todo = [r for r in pending if era_key(r) == ek]
        while todo:
            ready = [r for r in todo if all(p in done for p in r11_pre(r))] or todo
            if len(todo) > getattr(OV, 'MRV_MAX', 25):
                ready = ready[:getattr(OV, 'MRV_MAX', 25)]
            ev = []
            for r in ready:
                n, sc = pl.place(r, commit=False)
                ev.append((OV.OVR.get(r['type'], {}).get('prio', 50), n if n else 10 ** 6, sc if sc is not None else 0, r['type'], r))
            ev.sort(key=lambda e: e[:4])
            r = ev[0][4]
            pl.place(r)
            done.add(r['type'])
            todo.remove(r)
    log = []
    for t, r in sorted(pl.placed.items(), key=lambda kv: (kv[1]['x'], kv[1]['y'])):
        log.append('%-40s %-4s %-5s %3d,%2d [%-6s] or %-28s and %-40s to %s%s' % (
            t, r['thread'], r['era'][:5] if r['era'] == r['era_draft'] else (r['era'][:2] + '<' + r['era_draft'][:2]), r['x'], r['y'], pl.cols.label(r['x']), pl.nm(r['or']),
            ', '.join(pl.nm(a) for a in r['and']), ', '.join(pl.nm(s) for s in r['to']),
            ('  WHY: ' + ' | '.join(r['why'])) if r['why'] else ''))
    for t, msg in pl.failures:
        log.append('FAIL %s: %s' % (t, msg))
    fill = collections.Counter(r['x'] for r in pl.placed.values())
    colline = 'r11 columns: ' + ', '.join('%s=x%d:%d' % (pl.cols.label(x), x, fill[x]) for x in sorted(pl.r11cols))
    log.append(colline)
    fe = collections.Counter(r['era'] for r in rows if r['type'] not in pl.placed)
    log.append('placed %d of %d, failed %d  %s' % (len(pl.placed), len(rows), len(pl.failures), dict(fe)))
    logf = argv[argv.index('--log') + 1] if '--log' in argv else os.path.join(HERE, '_place_last.txt')
    with open(logf, 'w', encoding='utf-8') as f:
        f.write('\n'.join(log) + '\n')
    print(colline)
    print(log[-1])
    nb = sum(1 for r in pl.placed.values() if any('BRIDGE' in w for w in r['why']))
    print('bridged arrows: %d; fallback dependents: %d' % (nb, sum(1 for r in pl.placed.values()
                                                                    if any(k != 'draft' for s, k in r['deps']))))
    if '--cols' in argv:
        for xs in argv[argv.index('--cols') + 1].split(','):
            x = int(xs)
            cells = []
            for y in tw.ROWS:
                t = pl.occ.get((x, y))
                cells.append('%d:%s' % (y, (pl.nm(t)[:16] + ('*' if t in pl.placed else '')) if t else
                                        ('hit' if (x, y) in pl.hit else '-')))
            print('x%d %s | %s' % (x, pl.cols.label(x), '  '.join(cells)))
    if '--dry' not in argv:
        write_src(pl, rows)
    return 0


def q(s):
    return repr(s)


def deviation(pl, r, d):
    """The build's diff (weave_build.build_block) for this row: [] when the row equals the draft."""
    def rs(n):
        return pl.name_r11.get(n) or pl.res(n)
    d_from = [rs(n) for n in split_names(d['from'])]
    d_also = [rs(n) for n in split_names(d['also'])]
    d_to = [rs(n) for n in split_names(d['to'])]
    d_to = [x for x in d_to if x in pl.before or x in pl.prior]
    diffs = []
    if [r['or']] != d_from:
        diffs.append('arrow')
    if r['era'] != d['era']:
        diffs.append('era')
    if set(r['and']) != set(d_also):
        diffs.append('and')
    if set(r['to']) != set(d_to):
        diffs.append('to')
    return diffs


def write_src(pl, rows):
    path = os.path.join(HERE, 'weave_src_r11.py')
    head = open(path, encoding='utf-8').read().split('\nCOLUMNS = [')[0]
    L = [head, 'COLUMNS = [']
    for a, note in OV.NEW_COLS:
        L.append('    (%d, %s),' % (a, q(note)))
    L += [']', '', 'PRUNE_IMPLIED_ANDS = True', '', 'NEW = []', '', '',
          "def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None, thread=None, name=None, note=''):",
          "    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),",
          "                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,",
          "                'thread': thread, 'name': name, 'note': note})", '',
          '', '# GENERATED by place_r11.py from TECH_DRAFT_R11.tsv + place_r11_ovr.py - edit those, then re-run', '']
    era0 = None
    for r in sorted(pl.placed.values(), key=lambda r: (r['x'], r['y'])):
        if r['era'] != era0:
            L += ['', '# ' + '-' * 110, '# ' + r['era'], '# ' + '-' * 110]
            era0 = r['era']
        d = pl.draft_by_type[r['type']]
        diffs = deviation(pl, r, d)
        dev = None
        if diffs:
            parts = list(r['why'])
            if r['extra_dev']:
                parts.append(r['extra_dev'])
            if 'era' in diffs and not any('ERA' in p for p in parts):
                parts.append('ERA moved %s -> %s' % (d['era'], r['era']))
            if not parts:
                parts.append('placement: %s differ from the draft' % '/'.join(diffs))
            dev = '; '.join(parts)

        def tn(t):
            return t
        L.append('N(%s, %s, %d, %s, %s, %s%s%s)' % (
            q(r['type']), q(pl.cols.label(r['x'])), r['y'], q(tn(r['or'])),
            '[' + ', '.join(q(tn(a)) for a in r['and']) + ']',
            '[' + ', '.join('(%s, %s)' % (q(s), q('c')) for s in r['to']) + ']',
            (",\n  dev=" + q(dev)) if dev else '',
            (', era=%s' % q(r['era'])) if r['era'] != d['era'] else ''))
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote weave_src_r11.py (%d entries)' % len(pl.placed))


if __name__ == '__main__':
    sys.exit(main(sys.argv))
