# -*- coding: utf-8 -*-
"""weave_render.py - pictures of the tech tree before and after the weave.

The cells and arrows are placed with the arithmetic of CvTechChooser.refresh (techweave.Geo is the
port), then scaled: 520 game pixels of column pitch become PITCH picture pixels, 95 game pixels of row
pitch become ROWPITCH picture pixels.  AND prerequisites, which the game shows as small icons inside
the cell, are written as small name tags under the tech's name.

  python techweave.py render            all pictures (after + before + overviews)
  python techweave.py render after      only the AFTER pictures      (also: before, overview)
  python techweave.py render ANCIENT    only the pictures of one era (plan name: STELLAR for the last)

Colours:  green cell = new tech;  yellow cell = existing tech whose prerequisite lists change;
          red arrow = new or re-routed arrow;  red tag = AND prerequisite added by the weave;
          red column header = inserted column.
"""
from __future__ import print_function
import collections
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import techweave as tw

PITCH = 196          # picture pixels per grid column
ROWPITCH = 70        # picture pixels per grid row
COLS_PER_PIC = 8
TOP = 50             # header band
LEFT = 10
BOTTOM = 22

C_BG = (255, 255, 255)
C_BAND = [(244, 247, 251), (251, 248, 242)]
C_INS = (255, 232, 232)
C_CELL = (233, 236, 240)
C_CELL_EDGE = (120, 126, 134)
C_NEW = (190, 236, 196)
C_NEW_EDGE = (20, 120, 50)
C_CHG = (255, 244, 190)
C_CHG_EDGE = (190, 140, 0)
C_ARROW = (95, 100, 108)
C_ARROW_NEW = (214, 39, 40)
C_TEXT = (0, 0, 0)
C_TAG = (70, 80, 95)
C_TAG_NEW = (200, 20, 20)
C_HEAD = (60, 60, 60)
C_HEAD_INS = (190, 20, 20)


def _font(names, size):
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except Exception:
            pass
    return ImageFont.load_default()


F_NAME = _font(['ARIALNB.TTF', 'arialbd.ttf'], 13)
F_NAME_S = _font(['ARIALNB.TTF', 'arialbd.ttf'], 11)
F_TAG = _font(['ARIALN.TTF', 'arial.ttf'], 11)
F_HEAD = _font(['arial.ttf'], 11)
F_HEADB = _font(['arialbd.ttf'], 11)
F_TITLE = _font(['arialbd.ttf'], 14)
F_TINY = _font(['ARIALN.TTF', 'arial.ttf'], 9)


def text_w(draw, s, font):
    box = draw.textbbox((0, 0), s, font=font)
    return box[2] - box[0]


def fit(draw, s, font, width):
    if text_w(draw, s, font) <= width:
        return s
    while len(s) > 3 and text_w(draw, s + '..', font) > width:
        s = s[:-1]
    return s.rstrip() + '..'


class Scene(object):
    """A graph ready to draw: which techs are new / changed, which arrows are new."""

    def __init__(self, g, cols, plan=None, before=None, title=''):
        self.g = g
        self.cols = cols
        self.title = title
        self.pic = tw.Picture(g)
        self.geo = self.pic.geo
        self.thread = dict((n.type, n.thread) for n in (plan or []))
        self.changed = set()
        self.new_arrows = set()
        self.new_ands = set()
        if before is not None:
            for t, a in g.items():
                if a.new:
                    for o in a.ors:
                        self.new_arrows.add((o, t))
                    continue
                b = before.get(t)
                if b is None:
                    continue
                if b.ors != a.ors or b.ands != a.ands:
                    self.changed.add(t)
                for o in a.ors:
                    if o not in b.ors:
                        self.new_arrows.add((o, t))
                for p in a.ands:
                    if p not in b.ands:
                        self.new_ands.add((p, t))
        self.sx = PITCH / float(self.geo.xCellDist)
        self.sy = ROWPITCH / float(self.geo.yCellDist)

    # game pixel -> picture pixel, for a picture whose first column is x_first
    def px(self, gx, x_first):
        return LEFT + (gx - (x_first * self.geo.xCellDist - self.geo.minX)) * self.sx

    def py(self, gy):
        return TOP + gy * self.sy

    def era_of_col(self, x):
        return self.cols.era_of(x)

    def draw_part(self, x_first, x_last, path, subtitle=''):
        geo = self.geo
        ncol = x_last - x_first + 1
        W = LEFT * 2 + int(round(ncol * PITCH))
        H = TOP + int(round(geo.panelH * self.sy)) + BOTTOM
        img = Image.new('RGB', (W, H), C_BG)
        d = ImageDraw.Draw(img)
        # column bands and headers
        for x in range(x_first, x_last + 1):
            x0 = LEFT + (x - x_first) * PITCH
            era = self.era_of_col(x)
            ei = tw.ERAS.index(era) if era in tw.ERAS else 0
            ins = self.cols.is_inserted(x)
            d.rectangle([x0, TOP - 4, x0 + PITCH - 1, H - BOTTOM], fill=C_INS if ins else C_BAND[ei % 2])
            cost, cc = self.cols.cost_of(x)
            if ins:
                head = 'NEW COLUMN x=%d (after old %d)' % (x, self.cols.ins_by_x[x][0])
                d.rectangle([x0, 20, x0 + PITCH - 1, TOP - 5], fill=(255, 205, 205))
                d.text((x0 + 4, 22), head, font=F_HEADB, fill=C_HEAD_INS)
            else:
                old = self.cols.old_by_new.get(x)
                head = 'x=%d' % x if old == x else 'x=%d (old %s)' % (x, old)
                d.text((x0 + 4, 22), head, font=F_HEADB, fill=C_HEAD)
            d.text((x0 + 4, 35), '%s  cost %s' % (tw.ERA_LABEL.get(era, era), cost), font=F_TINY, fill=C_HEAD)
        d.text((LEFT, 3), '%s   %s' % (self.title, subtitle), font=F_TITLE, fill=C_TEXT)
        # row numbers
        for y in tw.ROWS:
            cx, cy, cw, ch = geo.cell(x_first, y)
            d.text((1, self.py(cy) + 2), str(y), font=F_TINY, fill=(150, 150, 150))
        # cells
        for (x, y), t in sorted(self.pic.cells.items()):
            if x < x_first or x > x_last:
                continue
            self.draw_cell(d, t, x_first)
        # arrows: unchanged first, new on top
        for layer in (False, True):
            for s, t in self.pic.arrows:
                is_new = (s, t) in self.new_arrows
                if is_new != layer:
                    continue
                a, b = self.g[s], self.g[t]
                if b.x < x_first or a.x > x_last:
                    continue
                self.draw_arrow(d, a, b, x_first, is_new)
        # legend
        ly = H - BOTTOM + 5
        lx = LEFT
        for fill, edge, label in ((C_NEW, C_NEW_EDGE, 'new tech'), (C_CHG, C_CHG_EDGE, 'existing tech, prerequisites changed'),
                                  (C_CELL, C_CELL_EDGE, 'existing tech, unchanged')):
            d.rectangle([lx, ly, lx + 16, ly + 10], fill=fill, outline=edge)
            d.text((lx + 21, ly - 1), label, font=F_HEAD, fill=C_TEXT)
            lx += 30 + text_w(d, label, F_HEAD) + 14
        d.line([lx, ly + 5, lx + 22, ly + 5], fill=C_ARROW_NEW, width=2)
        d.text((lx + 27, ly - 1), 'new / re-routed arrow (OR prerequisite)', font=F_HEAD, fill=C_TEXT)
        lx += 40 + text_w(d, 'new / re-routed arrow (OR prerequisite)', F_HEAD)
        d.text((lx, ly - 1), '& tags = AND prerequisites (icons in the game);', font=F_HEAD, fill=C_TAG)
        lx += 6 + text_w(d, '& tags = AND prerequisites (icons in the game);', F_HEAD)
        d.text((lx, ly - 1), 'red tag = added by the weave', font=F_HEAD, fill=C_TAG_NEW)
        img.save(path)
        return W, H

    def draw_cell(self, d, t, x_first):
        geo = self.geo
        tech = self.g[t]
        cx, cy, cw, ch = geo.cell(tech.x, tech.y)
        x0, y0 = self.px(cx, x_first), self.py(cy)
        x1, y1 = self.px(cx + cw, x_first), self.py(cy + ch)
        if tech.new:
            fill, edge, wd = C_NEW, C_NEW_EDGE, 2
        elif t in self.changed:
            fill, edge, wd = C_CHG, C_CHG_EDGE, 2
        else:
            fill, edge, wd = C_CELL, C_CELL_EDGE, 1
        d.rectangle([x0, y0, x1, y1], fill=fill, outline=edge, width=wd)
        inner = x1 - x0 - 8
        name = tech.name
        font = F_NAME
        thr = self.thread.get(t)
        room = inner - (16 if thr else 0)
        if text_w(d, name, font) > room:
            font = F_NAME_S
        d.text((x0 + 4, y0 + 2), fit(d, name, font, room), font=font, fill=C_TEXT)
        if thr:
            d.text((x1 - 15, y0 + 3), thr, font=F_TINY, fill=C_NEW_EDGE)
        # AND tags: up to two lines
        tags = [(self.g[p].name if p in self.g else p, (p, t) in self.new_ands or (tech.new and p in self.g and self.g[p].new))
                for p in tech.ands]
        if tags:
            lines = self.wrap_tags(d, tags, inner)
            ty = y0 + 17
            for line in lines[:3]:
                tx = x0 + 4
                for txt, red in line:
                    d.text((tx, ty), txt, font=F_TAG, fill=C_TAG_NEW if red else C_TAG)
                    tx += text_w(d, txt, F_TAG)
                ty += 11

    def wrap_tags(self, d, tags, width):
        """Lays the AND tags out in lines of (text, is_new) pieces; shortens names when needed."""
        n = len(tags)
        for limit in (40, 22, 16, 12, 9):
            pieces = []
            for i, (name, red) in enumerate(tags):
                nm = name if len(name) <= limit else name[:limit - 1].rstrip() + '.'
                pieces.append((('& ' if i == 0 else '') + nm + ('; ' if i < n - 1 else ''), red))
            lines, cur, curw = [], [], 0
            for txt, red in pieces:
                w = text_w(d, txt, F_TAG)
                if cur and curw + w > width:
                    lines.append(cur)
                    cur, curw = [], 0
                cur.append((txt, red))
                curw += w
            if cur:
                lines.append(cur)
            if len(lines) <= 3 and all(sum(text_w(d, t, F_TAG) for t, r in ln) <= width for ln in lines):
                return lines
        return lines

    def draw_arrow(self, d, a, b, x_first, is_new):
        col = C_ARROW_NEW if is_new else C_ARROW
        wd = 2 if is_new else 1
        for kind, x, y, w, h in self.geo.arrow(a.x, a.y, b.x, b.y):
            if kind == 'h':
                yy = self.py(y + h / 2.0)
                d.line([self.px(x, x_first), yy, self.px(x + w, x_first), yy], fill=col, width=wd)
            elif kind == 'v':
                xx = self.px(x + w / 2.0, x_first)
                d.line([xx, self.py(y), xx, self.py(y + h)], fill=col, width=wd)
            else:
                xx = self.px(x, x_first)
                yy = self.py(y + h / 2.0)
                s = 5 if is_new else 4
                d.polygon([(xx + s, yy), (xx - 1, yy - s), (xx - 1, yy + s)], fill=col)


def era_parts(scene, era):
    """Column ranges of the pictures of one era: its columns plus the last column of the era before."""
    xs = [x for x in range(1, scene.cols.max_new() + 1) if scene.era_of_col(x) == era]
    last_enabled = max(t.x for t in scene.g.values() if not t.disabled and t.x > 0)
    xs = [x for x in xs if x <= last_enabled]
    if not xs:
        return []
    lo, hi = min(xs), max(xs)
    if lo > 1:
        lo -= 1
    n = hi - lo + 1
    w = COLS_PER_PIC
    if n <= w:
        return [(lo, hi)]
    k = int(math.ceil((n - 1) / float(w - 1)))
    parts = []
    for i in range(k):
        s = lo + int(round(i * (n - w) / float(k - 1)))
        parts.append((s, s + w - 1))
    return parts


def overview(scene, path, title):
    """The whole tree as two stacked strips at minimap scale (arrows included)."""
    geo = scene.geo
    last = max(t.x for t in scene.g.values() if not t.disabled and t.x > 0)
    half = int(math.ceil(last / 2.0))
    pitch, rowp = 20.0, 13.0
    sx, sy = pitch / geo.xCellDist, rowp / geo.yCellDist
    top, gap, left = 40, 40, 8
    sh = int(geo.panelH * sy) + 8
    W = left * 2 + int(half * pitch)
    H = top + sh * 2 + gap + 36
    img = Image.new('RGB', (W, H), C_BG)
    d = ImageDraw.Draw(img)
    d.text((left, 3), title, font=F_TITLE, fill=C_TEXT)
    for strip, (xa, xb) in enumerate(((1, half), (half + 1, last))):
        oy = top + strip * (sh + gap)

        def px(gx):
            return left + (gx - (xa * geo.xCellDist - geo.minX)) * sx

        def py(gy):
            return oy + gy * sy
        prev_era = None
        for x in range(xa, xb + 1):
            x0 = left + (x - xa) * pitch
            era = scene.era_of_col(x)
            ei = tw.ERAS.index(era)
            ins = scene.cols.is_inserted(x)
            d.rectangle([x0, oy - 2, x0 + pitch - 1, oy + sh - 4], fill=(255, 190, 190) if ins else C_BAND[ei % 2])
            if era != prev_era:
                d.line([x0, oy - 14, x0, oy + sh - 4], fill=(150, 150, 150))
                # label only when the era has room in this strip (a strip may start with the tail of an era)
                span = sum(1 for xx in range(x, xb + 1) if scene.era_of_col(xx) == era)
                label = tw.ERA_LABEL.get(era, era)
                if span * pitch >= text_w(d, label, F_TINY) + 6:
                    d.text((x0 + 3, oy - 15), label, font=F_TINY, fill=C_HEAD)
                prev_era = era
            if ins:
                d.text((x0 + 5, oy + sh - 5), '+', font=F_HEADB, fill=C_HEAD_INS)
            elif x % 5 == 0:
                d.text((x0 + 2, oy + sh - 3), str(x), font=F_TINY, fill=(120, 120, 120))
        for s, t in scene.pic.arrows:
            a, b = scene.g[s], scene.g[t]
            if b.x < xa or a.x > xb:
                continue
            is_new = (s, t) in scene.new_arrows
            col = C_ARROW_NEW if is_new else (150, 154, 160)
            for kind, x, y, w, h in geo.arrow(a.x, a.y, b.x, b.y):
                if kind == 'h':
                    d.line([px(x), py(y + h / 2.0), px(x + w), py(y + h / 2.0)], fill=col)
                elif kind == 'v':
                    d.line([px(x + w / 2.0), py(y), px(x + w / 2.0), py(y + h)], fill=col)
        for (x, y), t in scene.pic.cells.items():
            if x < xa or x > xb:
                continue
            tech = scene.g[t]
            cx, cy, cw, ch = geo.cell(x, y)
            if tech.new:
                fill = (30, 150, 60)
            elif t in scene.changed:
                fill = (225, 170, 0)
            else:
                fill = (120, 128, 138)
            d.rectangle([px(cx + 20), py(cy), px(cx + cw - 20), py(cy + ch)], fill=fill)
    ly = H - 16
    lx = left
    for fill, label in (((30, 150, 60), 'new tech'), ((225, 170, 0), 'existing, prerequisites changed'),
                        ((120, 128, 138), 'existing, unchanged'), ((255, 190, 190), 'inserted column'),
                        (C_ARROW_NEW, 'new / re-routed arrow')):
        d.rectangle([lx, ly, lx + 12, ly + 8], fill=fill)
        d.text((lx + 16, ly - 2), label, font=F_HEAD, fill=C_TEXT)
        lx += 30 + text_w(d, label, F_HEAD)
    img.save(path)
    return W, H


def cmd_render(args):
    before, plan, cols, notes = tw.load_all()
    after, errors = tw.expected_after(before, plan, cols)
    for e in errors:
        print('ERROR ' + e)
    if not os.path.isdir(tw.PICS):
        os.makedirs(tw.PICS)
    want = [a.upper() for a in args]
    kinds = [k for k in ('AFTER', 'BEFORE', 'OVERVIEW') if k in want] or ['AFTER', 'BEFORE', 'OVERVIEW']
    eras_wanted = [tw.PLAN_ERA.get(a, a) for a in want if tw.PLAN_ERA.get(a, a) in tw.ERAS]
    cols0 = tw.Columns(before, [])
    s_after = Scene(after, cols, plan, before, 'AFTER the weave')
    s_before = Scene(before, cols0, None, None, 'BEFORE (live tree)')
    made = []
    for kind, scene in (('AFTER', s_after), ('BEFORE', s_before)):
        if kind not in kinds:
            continue
        for ei, era in enumerate(tw.ERAS):
            if eras_wanted and era not in eras_wanted:
                continue
            parts = era_parts(scene, era)
            for pi, (xa, xb) in enumerate(parts):
                label = tw.ERA_LABEL.get(era, era)
                name = '%s_%02d_%s%s.png' % (kind.lower(), ei, label, ('_' + 'abcdef'[pi]) if len(parts) > 1 else '')
                path = os.path.join(tw.PICS, name)
                sub = '%s  part %d of %d   columns %d-%d' % (label, pi + 1, len(parts), xa, xb)
                w, h = scene.draw_part(xa, xb, path, sub)
                made.append((name, w, h))
    if 'OVERVIEW' in kinds and not eras_wanted:
        w, h = overview(s_after, os.path.join(tw.PICS, 'overview_after.png'),
                        'AFTER the weave: %d columns, %d new techs in green, %d inserted columns in red'
                        % (max(t.x for t in after.values() if not t.disabled), len(plan), len(cols.ins)))
        made.append(('overview_after.png', w, h))
        w, h = overview(s_before, os.path.join(tw.PICS, 'overview_before.png'), 'BEFORE: the live tree, %d columns'
                        % max(t.x for t in before.values() if not t.disabled))
        made.append(('overview_before.png', w, h))
    for name, w, h in made:
        print('%-36s %dx%d' % (name, w, h))
    print('%d pictures in %s' % (len(made), tw.PICS))
    return 1 if errors else 0
