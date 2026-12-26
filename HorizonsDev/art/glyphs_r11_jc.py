# -*- coding: utf-8 -*-
"""Round 11 "Grandeur": the font signs of batch JC's nine corporations (corporation TGA 31-39).

    python glyphs_r11_jc.py           draw every sign in both font sizes into art/prod/glyph/ (the font tool's folder, as
                                      glyphs_r8.py) and write the preview art/out/r11_jc/r11_jc_glyphs_preview.png (real
                                      size + x3 beside three live corporation signs, dark / black / parchment)
    python glyphs_r11_jc.py --proof   also art/out/r11_jc/r11_jc_glyphs_cells_proof.png: both installed font textures
                                      with the signs placed IN MEMORY, and a check that every target cell is today's
                                      white placeholder or empty - nothing is written to the game's font files

Interface (round 8's glyphs_r8.py, unchanged): files <id>.png / <id>_16.png (plain) and <id>_star.png /
<id>_star_16.png (headquarters: the same badge with the small gold star at the top right), 20 x 20 and 16 x 16 RGBA,
each size drawn by itself; CELLS = [{'id', 'variant', 'code', 'row', 'col', 'png20', 'png16'}]; write_all(); draw().
Corporation TGA t -> codes 8650 + 2t (plain) and 8651 + 2t (star): TGA 31 -> 8712 / 8713 ... TGA 39 -> 8728 / 8729,
as the glyph rows of staging/JC/art_JC.tsv say.  Painter r11-art-u2.  Writes nothing outside art/prod/glyph/ and
art/out/r11_jc/.
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glyphs_r8 import (Canvas, CLEAR, badge, inner, holy_star, WHITE_BADGE, NAVY_BADGE, SPEC, BGS, LIVE,   # noqa: E402
                       cell_box, live, group_row, FONTS)

PROD = os.path.join(HERE, 'prod', 'glyph')
OUT = os.path.join(HERE, 'out', 'r11_jc')


def shade3(rgb, k_hi=0.45, k_lo=0.45):
    """(hi, base, lo) from one colour"""
    hi = tuple(int(v + (255 - v) * k_hi) for v in rgb)
    lo = tuple(int(v * (1 - k_lo)) for v in rgb)
    return hi, tuple(rgb), lo


def ink(c, m, rgb, rim=True, spread=1.0):
    hi, base, lo = shade3(rgb, 0.35, 0.45)
    c.grad(m, hi, base, lo, spread=spread)
    if rim:
        c.rim(m, tuple(int(v * 0.4) for v in rgb), 0.5, 200)


# =====================================================================================================================
def g_peruzzi(c):
    """Peruzzi Company: merchant scales over a bale of wool, Florentine blue on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    b = (30, 58, 138)
    w = 1.0 if not s else 1.2
    beam = c.OR(c.stroke([(4.4, 4.6), (15.6, 4.6)], w, smooth=False), c.stroke([(10, 3.0), (10, 11.2)], w, smooth=False))
    strings = c.blank()
    for x in (5.2, 14.8):
        strings = c.OR(strings, c.OR(c.stroke([(x, 4.8), (x - 1.8, 8.6)], 0.5 if not s else 0.7, smooth=False),
                                     c.stroke([(x, 4.8), (x + 1.8, 8.6)], 0.5 if not s else 0.7, smooth=False)))
    pans = c.OR(c.AND(c.ell(5.2, 8.6, 2.6, 1.6), c.poly([(0, 8.6), (20, 8.6), (20, 20), (0, 20)])),
                c.AND(c.ell(14.8, 8.6, 2.6, 1.6), c.poly([(0, 8.6), (20, 8.6), (20, 20), (0, 20)])))
    c.flat(c.OR(beam, strings), b)
    ink(c, pans, b)
    bale = c.rrect(5.0, 11.4, 15.0, 16.6, 1.4) if not s else c.rrect(4.6, 11.2, 15.4, 16.8, 1.5)
    ink(c, bale, b)
    cord = (238, 234, 226)
    c.line([(8.2, 11.6), (7.8, 16.4)], 0.6 if not s else 0.8, cord, 230, smooth=False)
    c.line([(11.8, 11.6), (12.2, 16.4)], 0.6 if not s else 0.8, cord, 230, smooth=False)
    if not s:
        c.line([(5.4, 14.0), (14.6, 13.8)], 0.5, cord, 200, smooth=False)


def g_levant(c):
    """Levant Company: a three-masted merchant ship under full sail, dark green on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    g = (30, 96, 58)
    hull = c.poly([(3.2, 12.6), (16.8, 12.6), (15.0, 15.4), (5.0, 15.4)])
    hull = c.OR(hull, c.poly([(3.0, 12.8), (2.8, 11.2), (5.6, 11.6), (5.6, 12.8)]))
    masts = c.blank()
    for x, top in ((6.4, 4.4), (10.2, 2.6), (14.0, 4.0)):
        masts = c.OR(masts, c.stroke([(x, 12.6), (x, top)], 0.6 if not s else 0.8, smooth=False))
    c.flat(masts, tuple(int(v * 0.6) for v in g))
    for x, top, w in ((6.4, 5.4, 1.6), (10.2, 3.6, 2.0), (14.0, 5.0, 1.6)):
        if not s:
            sl = c.OR(c.rrect(x - w * 0.75, top, x + w * 0.75, top + 2.6, 0.4), c.rrect(x - w, top + 3.2, x + w, 11.6, 0.5))
        else:
            sl = c.rrect(x - w * 0.95, top, x + w * 0.95, 11.6, 0.6)
        c.flat(c.SUB(c.grow(sl, 0.5), sl), (250, 248, 240), 255)
        ink(c, sl, (46, 124, 78))
    ink(c, hull, g)
    c.flat(c.stroke([(16.4, 12.4), (18.0, 10.6)], 0.6 if not s else 0.8, smooth=False), g)


def g_canton(c):
    """Canton Cohong: a tall lidded porcelain jar, cobalt blue with white bands, on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    cb = (42, 74, 168)
    pts = [(8.4, 5.6), (11.6, 5.6)] + [(10 + 1.6 + 3.4 * math.sin(math.pi * t) ** 1.2, 6.0 + 10.4 * t) for t in [i / 12.0 for i in range(13)]] + \
          [(10 - 1.6 - 3.4 * math.sin(math.pi * t) ** 1.2, 6.0 + 10.4 * t) for t in [i / 12.0 for i in range(12, -1, -1)]]
    body = c.poly(pts)
    foot = c.rrect(7.4, 15.6, 12.6, 17.0, 0.4)
    lid = c.OR(c.rrect(7.6, 4.0, 12.4, 5.8, 0.6), c.ell(10, 3.2, 1.2 if not s else 1.4))
    jar = c.OR(c.OR(body, foot), lid)
    c.grad(jar, (120, 150, 230), cb, (16, 30, 90), mode='rad', focus=(8.4, 8.0))
    c.rim(jar, (12, 20, 64), 0.5, 210)
    white = (240, 240, 236)
    c.flat(c.AND(body, c.poly([(0, 7.6), (20, 7.6), (20, 8.4 if not s else 8.7), (0, 8.4 if not s else 8.7)])), white, 230)
    c.flat(c.AND(body, c.poly([(0, 13.6), (20, 13.6), (20, 14.4 if not s else 14.7), (0, 14.4 if not s else 14.7)])), white, 230)
    if not s:
        c.line([(7.6, 11.6), (9.0, 10.2), (10.6, 11.6), (12.2, 10.4)], 0.55, white, 220)


def g_regie(c):
    """Regie des Poudres: a small powder keg with a flame above it, black and orange on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    keg = c.OR(c.ell(10, 13.0, 4.1, 4.0), c.rrect(6.4, 9.2, 13.6, 16.8, 1.0))
    keg = c.AND(keg, c.poly([(0, 9.2), (20, 9.2), (20, 16.8), (0, 16.8)]))
    c.grad(keg, (110, 100, 96), (40, 34, 30), (10, 8, 6))
    org = (232, 120, 32)
    for y in (10.8, 15.2):
        c.flat(c.AND(keg, c.poly([(0, y - 0.5), (20, y - 0.5), (20, y + 0.5), (0, y + 0.5)])), org, 235)
    c.rim(keg, (0, 0, 0), 0.5, 210)
    fl = c.blob([(10, 1.6), (11.6, 4.4), (12.6, 6.4), (11.6, 8.2), (10, 8.6), (8.4, 8.2), (7.4, 6.4), (8.6, 4.2)], 6)
    c.flat(c.grow(fl, 0.4), (150, 50, 0), 200)
    c.grad(fl, (255, 230, 120), (246, 140, 30), (200, 70, 10), mode='rad', focus=(10, 7.0))
    if not s:
        c.flat(c.blob([(10, 4.6), (10.9, 6.4), (10, 7.8), (9.1, 6.4)], 4), (255, 248, 200), 230)


HORSE = [(16.0, 5.0), (17.0, 6.2), (18.6, 8.4), (18.1, 9.5), (16.6, 9.0), (15.0, 10.2), (15.4, 11.4), (18.2, 13.2), (17.6, 14.2),
         (14.0, 12.9), (11.0, 13.4), (7.6, 13.2), (5.2, 13.8), (2.0, 15.8), (1.6, 14.9), (4.0, 12.4), (4.2, 11.0), (2.0, 11.8),
         (2.4, 10.4), (4.6, 9.2), (8.0, 9.0), (11.6, 9.0), (13.4, 7.4), (14.8, 5.8)]


def g_pony(c):
    """Russell, Majors and Waddell (the Pony Express): a galloping horse with its rider bent low over the neck, saddle brown on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    br = (122, 74, 34)
    horse = c.poly(HORSE)
    rider = c.OR(c.stroke([(8.8, 8.6), (12.2, 6.6)], 2.2 if not s else 2.5, smooth=False), c.ell(13.2, 5.8, 1.25 if not s else 1.45))
    if not s:
        rider = c.OR(rider, c.stroke([(11.6, 7.0), (14.6, 7.8)], 0.7, smooth=False))
    c.flat(c.grow(rider, 0.45), (250, 248, 240), 230)
    ink(c, horse, br)
    ink(c, rider, (86, 50, 20))


def g_atlantic(c):
    """Atlantic Telegraph Company: a coil of cable crossing a wavy line of sea, a small lightning stroke, dark red."""
    s = c.small
    badge(c, *WHITE_BADGE)
    red = (138, 26, 26)
    wave = [(3.0 + 14.0 * i / 20.0, 14.6 + 1.0 * math.sin(i / 20.0 * 4 * math.pi)) for i in range(21)]
    c.flat(c.stroke(wave, 1.0 if not s else 1.25), red)
    coil = c.blank()
    for k in range(2 if s else 3):
        coil = c.OR(coil, c.ring(8.2 + k * 1.1, 9.4, 2.2, 3.3 if not s else 3.6, ry_k=0.62))
    coil = c.OR(coil, c.stroke([(11.6, 10.0), (13.4, 12.0), (15.4, 13.6)], 1.0 if not s else 1.2))
    ink(c, coil, red)
    bolt = c.poly([(14.6, 2.6), (12.4, 6.4), (14.0, 6.4), (12.6, 9.2), (16.4, 5.4), (14.8, 5.4), (16.2, 2.6)])
    c.flat(c.grow(bolt, 0.35), (255, 255, 255), 200)
    c.grad(bolt, (250, 110, 90), (206, 40, 34), (120, 16, 12))


def g_geostationary(c):
    """Geostationary Relay Company: a small satellite with two solar wings above a curved arc of the Earth, teal."""
    s = c.small
    badge(c, *WHITE_BADGE)
    t = (26, 122, 122)
    face = inner(c)
    arc_ = c.AND(c.SUB(c.ell(10, 27.0, 13.2, 11.6), c.ell(10, 27.6, 12.6, 11.0) if not s else c.ell(10, 27.9, 12.4, 10.8)), face)
    ink(c, arc_, t, rim=False)
    wings = c.OR(c.rrect(2.6, 6.8, 7.8, 9.8, 0.3), c.rrect(12.2, 6.8, 17.4, 9.8, 0.3))
    ink(c, wings, (40, 150, 150))
    if not s:
        for x in (4.3, 6.0, 13.9, 15.6):
            c.line([(x, 7.0), (x, 9.6)], 0.4, (230, 240, 238), 200, smooth=False)
    body = c.OR(c.rrect(8.2, 5.8, 11.8, 10.8, 0.6), c.AND(c.ell(10, 5.0, 2.0, 1.3), c.poly([(0, 0), (20, 0), (20, 5.2), (0, 5.2)])))
    body = c.OR(body, c.stroke([(10, 10.6), (10, 13.0)], 0.6 if not s else 0.8, smooth=False))
    ink(c, body, t)


def g_asteroid(c):
    """Asteroid Prospecting Company: a lumpy grey asteroid with a small pick crossed over it, silver on dark blue."""
    s = c.small
    badge(c, *NAVY_BADGE)
    rock = c.blob([(9.6, 4.6), (12.8, 5.0), (15.2, 7.4), (15.0, 11.2), (13.2, 14.4), (9.4, 15.2), (6.2, 13.8), (4.6, 10.8), (5.4, 7.0), (7.4, 5.6)], 6)
    c.grad(rock, (236, 238, 244), (170, 174, 184), (90, 94, 106), mode='rad', focus=(8.0, 7.6))
    c.rim(rock, (30, 34, 46), 0.5, 200)
    if not s:
        for x, y, r in ((8.4, 11.6, 1.1), (12.4, 8.8, 0.9)):
            c.flat(c.ell(x, y, r), (110, 114, 126), 220)
    haft = c.stroke([(4.2, 16.8), (13.6, 6.0)], 1.2 if not s else 1.5, smooth=False)
    head = c.blob([(9.8, 2.6), (12.6, 3.4), (15.4, 5.4), (17.8, 8.8), (15.0, 7.2), (12.8, 5.8), (10.6, 4.2)], 4)
    pick = c.OR(haft, head)
    c.flat(c.grow(pick, 0.45), (14, 20, 44), 230)
    c.grad(pick, (255, 255, 255), (220, 224, 232), (150, 156, 170))


def g_cycler(c):
    """Cycler Lines: two small worlds, one blue, one red, joined by a looping orbit line, white on dark violet."""
    s = c.small
    badge(c, (120, 86, 180), (58, 36, 102), (22, 12, 46), (12, 6, 28))
    loop = c.ring(10, 10, 6.0, 7.0 if not s else 7.2, ry_k=0.55)
    c.flat(loop, (250, 248, 240))
    blue = c.ell(3.6, 10, 2.1 if not s else 2.3)
    red = c.ell(16.4, 10, 1.7 if not s else 1.9)
    c.flat(c.grow(c.OR(blue, red), 0.4), (250, 248, 240), 230)
    c.grad(blue, (150, 200, 255), (58, 122, 216), (18, 50, 120), mode='rad')
    c.grad(red, (255, 160, 130), (208, 80, 58), (120, 30, 20), mode='rad')


GLYPHS = [
    ('hz_corp_peruzzi', 31, g_peruzzi),
    ('hz_corp_levant_company', 32, g_levant),
    ('hz_corp_canton_cohong', 33, g_canton),
    ('hz_corp_regie_des_poudres', 34, g_regie),
    ('hz_corp_pony_express', 35, g_pony),
    ('hz_corp_atlantic_telegraph', 36, g_atlantic),
    ('hz_corp_geostationary_relay', 37, g_geostationary),
    ('hz_corp_asteroid_prospecting', 38, g_asteroid),
    ('hz_corp_cycler_lines', 39, g_cycler),
]


def _file(gid, variant, size):
    return gid + ('_star' if variant == 'star' else '') + ('' if size == 20 else '_16') + '.png'


CELLS = []
for _gid, _num, _fn in GLYPHS:
    for _variant, _code in (('plain', 8650 + 2 * _num), ('star', 8651 + 2 * _num)):
        CELLS.append({'id': _gid, 'variant': _variant, 'code': _code, 'row': (_code - 8475) // 25, 'col': (_code - 8475) % 25,
                      'png20': _file(_gid, _variant, 20), 'png16': _file(_gid, _variant, 16)})


def draw(gid, variant, size):
    fn = dict((g[0], g[2]) for g in GLYPHS)[gid]
    c = Canvas(size)
    fn(c)
    if variant == 'star':
        holy_star(c)
    return c.result()


def write_all():
    os.makedirs(PROD, exist_ok=True)
    new = {}
    for cell in CELLS:
        for size in (20, 16):
            im = draw(cell['id'], cell['variant'], size)
            new[(cell['id'], cell['variant'], size)] = im
            im.save(os.path.join(PROD, cell['png20'] if size == 20 else cell['png16']))
    return new


def preview(new):
    rows = []
    ids = [g[0] for g in GLYPHS]
    for size in (20, 16):
        tex = Image.open(os.path.join(FONTS, SPEC[size]['fn'])).convert('RGBA')
        seq = live(size, LIVE['corp'], tex) + [None] + [new[(i, 'plain', size)] for i in ids]
        seq2 = live(size, LIVE['corp_star'], tex) + [None] + [new[(i, 'star', size)] for i in ids]
        for bg in BGS:
            rows.append(group_row(seq, size, bg))
        for bg in BGS:
            rows.append(group_row(seq2, size, bg))
    W = max(r.size[0] for r in rows)
    H = sum(r.size[1] for r in rows)
    block = Image.new('RGBA', (W, H), (128, 128, 128, 255))
    y = 0
    for r in rows:
        block.paste(r, (0, y))
        y += r.size[1]
    big = block.resize((W * 4, H * 4), Image.NEAREST)
    out = Image.new('RGB', (W * 4, H + 8 + H * 4), (128, 128, 128))
    out.paste(block.convert('RGB'), (0, 0))
    out.paste(big.convert('RGB'), (0, H + 8))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'r11_jc_glyphs_preview.png')
    out.save(p)
    return p


def proof(new):
    parts, lines = [], []
    for size in (20, 16):
        sp = SPEC[size]
        tex = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
        pat = tex.copy()
        for cell in CELLS:
            box = cell_box(size, cell['code'])
            vals = set(tex.crop(box).getdata())
            state = 'white' if vals == {(255, 255, 255, 255)} else ('empty' if all(v[3] == 0 for v in vals) else 'USED')
            if state == 'USED':
                lines.append('%s %s %s code %d: target cell is NOT a placeholder' % (sp['fn'], cell['id'], cell['variant'], cell['code']))
            pat.paste(Image.new('RGBA', (size, size), (0, 0, 0, 0)), box[:2])
            pat.paste(new[(cell['id'], cell['variant'], size)], box[:2])
        r0 = (8712 - 8475) // 25
        top, bot = sp['y0'] + (r0 - 1) * sp['pitch'], sp['y0'] + (r0 + 2) * sp['pitch']
        crop = pat.crop((0, top, 25 * sp['pitch'], bot))
        for bg in ((43, 31, 22), (226, 208, 166)):
            b = Image.new('RGBA', crop.size, bg + (255,))
            b.alpha_composite(crop)
            parts.append(b.resize((b.size[0] * 3, b.size[1] * 3), Image.NEAREST).convert('RGB'))
        lines.append('%s: %d cells placed in memory' % (sp['fn'], len(CELLS)))
    W = max(p.size[0] for p in parts)
    out = Image.new('RGB', (W, sum(p.size[1] + 6 for p in parts)), (255, 0, 255))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.size[1] + 6
    path = os.path.join(OUT, 'r11_jc_glyphs_cells_proof.png')
    out.save(path)
    return path, lines


if __name__ == '__main__':
    new = write_all()
    print('wrote %d files to %s' % (len(new), PROD))
    print(preview(new))
    if '--proof' in sys.argv:
        p, lines = proof(new)
        for ln in lines:
            print(ln)
        print(p)
    print('DONE')
