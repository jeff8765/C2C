"""Patch 15.1, F7 of round 15's decision 24: the eight civic buttons of the August 2026 civics round whose files never
existed (magenta squares on the civics screen). Painter r14-art-t5, 2026-12-06.

Matched to the neighbouring 'sparth' civic emblems (read from C2C0..3.FPK): 64 x 64, DXT1 with 1-bit alpha, no mips,
header flags 0x81007; a rounded tile with transparent corners, a dark slate bezel with a light inner edge, a vivid
gradient field with a diagonal sheen, and one bold dark (or light) emblem with a thin halo. No text, flags or logos.

    python icons_p151_civics.py        -> out/p151/art/Interface/buttons/civics/sparth/*.dds, sheet, README.md
"""
import hashlib
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'p151')
REL = 'art/Interface/buttons/civics/sparth'
N = 512                       # drawing size; the button is 64
K = N / 64.0


# ------------------------------------------------------------------------------------------------ DXT1 with 1-bit alpha
def _565(c):
    r = np.clip(np.round(c[..., 0] * 31 / 255), 0, 31).astype(np.uint16)
    g = np.clip(np.round(c[..., 1] * 63 / 255), 0, 63).astype(np.uint16)
    b = np.clip(np.round(c[..., 2] * 31 / 255), 0, 31).astype(np.uint16)
    return (r << 11) | (g << 5) | b, np.stack([r * 255 / 31, g * 255 / 63, b * 255 / 31], -1)


def encode_block(px, op):
    """px (16,3) float, op (16,) bool -> 8 bytes."""
    o = px[op] if op.any() else px
    mean = o.mean(0)
    d = o - mean
    cov = d.T @ d
    v = o.max(0) - o.min(0)
    v = v if np.linalg.norm(v) > 1e-6 else np.array([0.577, 0.577, 0.577])
    for _ in range(8):
        v2 = cov @ v
        n = np.linalg.norm(v2)
        if n < 1e-6:
            break
        v = v2 / n
    t = d @ v
    e0, e1 = mean + v * t.max(), mean + v * t.min()
    (c0, c1), dec = _565(np.stack([e0, e1]))
    d0, d1 = dec
    if op.all():
        if c0 < c1:
            c0, c1, d0, d1 = c1, c0, d1, d0
        if c0 == c1:
            return struct.pack('<HHI', int(c0), int(c1), 0)
        pal = np.stack([d0, d1, (2 * d0 + d1) / 3, (d0 + 2 * d1) / 3])
        idx = ((px[:, None, :] - pal[None]) ** 2).sum(-1).argmin(1)
    else:                                   # 3-colour mode: c0 <= c1, index 3 = transparent
        if c0 > c1:
            c0, c1, d0, d1 = c1, c0, d1, d0
        pal = np.stack([d0, d1, (d0 + d1) / 2])
        idx = ((px[:, None, :] - pal[None]) ** 2).sum(-1).argmin(1)
        idx[~op] = 3
    bits = sum(int(i) << (2 * k) for k, i in enumerate(idx))
    return struct.pack('<HHI', int(c0), int(c1), bits)


def save_dds(rgba, path):
    a = np.asarray(rgba, np.float64)
    h, w = a.shape[:2]
    data = b''.join(encode_block(a[y:y + 4, x:x + 4, :3].reshape(16, 3), a[y:y + 4, x:x + 4, 3].reshape(16) >= 128)
                    for y in range(0, h, 4) for x in range(0, w, 4))
    hdr = b'DDS ' + struct.pack('<7I', 124, 0x81007, h, w, len(data), 0, 0) + b'\0' * 44
    hdr += struct.pack('<2I4s5I', 32, 0x4, b'DXT1', 0, 0, 0, 0, 0) + struct.pack('<4I', 0x1000, 0, 0, 0) + struct.pack('<I', 0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(hdr + data)


# ------------------------------------------------------------------------------------------------ the tile
def P(x, y):
    return (x * K, y * K)


def tile(c_top, c_bot, sheen=0.35, grain=0.06, seed=1):
    """The rounded tile: field gradient (top-left -> bottom-right), sheen, grain; bezel; alpha mask."""
    y, x = np.mgrid[0:N, 0:N] / (N - 1.0)
    t = np.clip((x + y) / 2, 0, 1)[..., None]
    f = np.array(c_top, float) * (1 - t) + np.array(c_bot, float) * t
    sh = np.exp(-(((x - y) + 0.15) / 0.22) ** 2)[..., None]       # a soft diagonal sheen
    f = f + (255 - f) * sh * sheen
    rng = np.random.default_rng(seed)
    g = np.asarray(Image.fromarray((rng.random((64, 64)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255 - 0.5
    f = np.clip(f * (1 + g[..., None] * grain * 2), 0, 255)
    img = Image.fromarray(f.astype(np.uint8), 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(img)
    # bezel: slate ring, a light inner edge
    outer = Image.new('L', (N, N), 0)
    ImageDraw.Draw(outer).rounded_rectangle([P(2, 2), P(62, 62)], radius=9 * K, fill=255)
    ring = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.rounded_rectangle([P(2, 2), P(62, 62)], radius=9 * K, outline=(66, 69, 104, 255), width=int(3.2 * K))
    rd.rounded_rectangle([P(5, 5), P(59, 59)], radius=6.5 * K, outline=(160, 166, 160, 255), width=int(0.9 * K))
    rd.rounded_rectangle([P(2, 2), P(62, 62)], radius=9 * K, outline=(40, 42, 66, 255), width=int(0.8 * K))
    img.alpha_composite(ring)
    img.putalpha(outer)
    del dr
    return img


def emblem(img, draw_fn, col, halo=(255, 255, 255), halo_a=0.55, halo_w=1.2):
    """draw_fn(ImageDraw, fill) paints the emblem into a mask; the mask is laid on with a thin halo."""
    m = Image.new('L', (N, N), 0)
    draw_fn(ImageDraw.Draw(m), 255)
    hm = m.filter(ImageFilter.MaxFilter(int(halo_w * K) * 2 + 1)).filter(ImageFilter.GaussianBlur(K * 0.4))
    lay = Image.new('RGBA', (N, N), halo + (0,))
    lay.putalpha(hm.point(lambda v: int(v * halo_a)))
    img.alpha_composite(lay)
    lay = Image.new('RGBA', (N, N), col + (0,))
    lay.putalpha(m)
    img.alpha_composite(lay)
    return m


def finish(img):
    a = img.getchannel('A')
    out = img.resize((64, 64), Image.LANCZOS)
    out.putalpha(a.resize((64, 64), Image.BOX).point(lambda v: 255 if v >= 128 else 0))
    return out


# ------------------------------------------------------------------------------------------------ the eight emblems
def ell(d, cx, cy, r, fill, ry=None):
    ry = r if ry is None else ry
    d.ellipse([P(cx - r, cy - ry), P(cx + r, cy + ry)], fill=fill)


def ring_(d, cx, cy, r, w, fill):
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], outline=fill, width=int(w * K))


def drone(d, cx, cy, s, fill):
    """A small quad drone seen from above: body, four arms, four rotor discs."""
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.line([P(cx, cy), P(cx + dx * s, cy + dy * s)], fill=fill, width=int(s * 0.45 * K))
        ell(d, cx + dx * s, cy + dy * s, s * 0.55, fill)
    ell(d, cx, cy, s * 0.6, fill)


def autonomous_swarms():
    img = tile((214, 70, 52), (110, 18, 20), seed=11)
    def f(d, c):   # a flock in a chevron formation, the lead drone largest
        # delta-wing drones, all on one heading (up), in a wedge: the lead largest
        for (x, y, s) in ((32, 12, 6.0), (21, 25, 5.0), (43, 25, 5.0), (11, 38, 4.4), (32, 36, 4.4), (53, 38, 4.4), (21, 50, 4.0), (43, 50, 4.0)):
            d.polygon([P(x, y - s), P(x + s * 0.95, y + s * 0.75), P(x, y + s * 0.35), P(x - s * 0.95, y + s * 0.75)], fill=c)
    emblem(img, f, (245, 240, 230), halo=(60, 10, 10), halo_a=0.6)
    return img


def emulated_labor():
    img = tile((250, 168, 60), (196, 84, 16), seed=12)
    dark = (44, 26, 12)
    def f(d, c):
        # the workbench
        d.rectangle([P(10, 44), P(54, 47.5)], fill=c)
        d.rectangle([P(13, 47.5), P(16, 55)], fill=c)
        d.rectangle([P(48, 47.5), P(51, 55)], fill=c)
        d.rectangle([P(40, 38.5), P(48, 44)], fill=c)          # the work piece on the bench
        # the worker, standing at the bench, drawn only as circuit traces: head ring, body traces with nodes
        w = int(2.4 * K)
        ring_(d, 24, 15, 5.2, 2.2, c)
        tr = [((24, 20.5), (24, 36)), ((24, 24), (34, 30)), ((34, 30), (40, 37)), ((24, 26), (18, 33)), ((18, 33), (21, 40)),
              ((24, 36), (20, 43.5)), ((24, 36), (28, 43.5)), ((19, 24), (29, 24)), ((19, 24), (19, 31)), ((29, 24), (29, 30))]
        for a, b in tr:
            d.line([P(*a), P(*b)], fill=c, width=w)
        for (x, y) in ((24, 20.5), (24, 36), (34, 30), (40, 37), (18, 33), (21, 40), (19, 31), (29, 24), (19, 24), (24, 26)):
            ell(d, x, y, 1.6, c)
        ell(d, 24, 15, 1.4, c)
    emblem(img, f, dark, halo=(255, 230, 170), halo_a=0.45)
    return img


def habitat_autarky():
    img = tile((246, 224, 110), (190, 140, 30), seed=13)
    dark = (40, 34, 20)
    def f(d, c):   # the closed ring habitat, seen tilted: thick ring, spokes, and the hub as a separate disc
        d.ellipse([P(10, 12), P(54, 52)], outline=c, width=int(6.5 * K))
        for a in (45, 135, 225, 315):
            t = np.radians(a)
            d.line([P(32, 32), P(32 + 17 * np.cos(t), 32 + 15.5 * np.sin(t))], fill=c, width=int(2.6 * K))
    emblem(img, f, dark, halo=(255, 250, 220), halo_a=0.5)
    core = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    ell(cd, 32, 32, 9.0, (40, 34, 20, 255))
    ell(cd, 32, 32, 7.2, (60, 200, 70, 255))
    ell(cd, 30.0, 30.0, 2.8, (170, 250, 150, 255))
    for a in np.arange(0, 360, 30):                        # lit windows round the rim
        t = np.radians(a)
        ell(cd, 32 + 19 * np.cos(t), 32 + 17 * np.sin(t), 1.1, (255, 236, 150, 255))
    img.alpha_composite(core)
    return img


def ecosynthetic():
    img = tile((168, 228, 90), (40, 140, 40), seed=14)
    dark = (16, 48, 20)
    def f(d, c):
        # terraces: three stepped beds, each with a row of crop tufts, under a dome outline
        for k, (y, x0, x1) in enumerate(((49, 12, 52), (43, 17, 47), (37, 22, 42))):
            d.rectangle([P(x0, y), P(x1, y + 3)], fill=c)
            for x in np.arange(x0 + 3, x1 - 1.5, 5.0):
                d.line([P(x, y), P(x, y - 1.5)], fill=c, width=int(0.9 * K))
                ell(d, x, y - 3.6, 1.05, c, ry=2.6)
        d.rectangle([P(8, 52), P(56, 56)], fill=c)
        d.arc([P(8, 22), P(56, 82)], 180, 360, fill=c, width=int(2.4 * K))
    emblem(img, f, dark, halo=(240, 255, 220), halo_a=0.5)
    glint = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    ImageDraw.Draw(glint).arc([P(12, 26), P(52, 78)], 205, 240, fill=(255, 255, 255, 210), width=int(1.8 * K))
    img.alpha_composite(glint)
    return img


def ascendancy():
    img = tile((92, 70, 190), (24, 16, 70), seed=15)
    def f(d, c):   # a star wrapped in a swarm: two tilted orbits of small collector plates
        ell(d, 32, 32, 8.5, c)
        for (rx, ry, rot0) in ((22, 9, 0), (9, 22, 0)):
            for a in np.arange(0, 360, 26):
                t = np.radians(a + (13 if rx < ry else 0))
                x, y = 32 + rx * np.cos(t), 32 + ry * np.sin(t)
                d.rectangle([P(x - 1.5, y - 1.5), P(x + 1.5, y + 1.5)], fill=c)
    m = emblem(img, f, (255, 236, 150), halo=(255, 200, 90), halo_a=0.45)
    star = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    sd = ImageDraw.Draw(star)
    ell(sd, 32, 32, 6.0, (255, 255, 235, 255))
    img.alpha_composite(star.filter(ImageFilter.GaussianBlur(K * 0.8)))
    del m
    return img


def adapted_lineages():
    img = tile((90, 210, 200), (16, 100, 110), seed=16)
    dark = (10, 40, 44)
    def f(d, c):
        # one root, a fork into three branches, each ending in a person of a different build (no faces)
        w = int(2.2 * K)
        d.line([P(32, 57), P(32, 47)], fill=c, width=w)
        for x in (14, 32, 50):
            d.line([P(32, 47), P(x, 41)], fill=c, width=w)
        ell(d, 32, 57, 2.6, c)
        # tall slender (low gravity), medium, short broad (high gravity)
        for (x, hr, sw, top, base) in ((14, 2.4, 3.6, 7, 40), (32, 2.8, 5.0, 15, 40), (50, 3.2, 7.0, 22, 40)):
            ell(d, x, top + hr, hr, c)                                   # head
            st = top + 2 * hr + 0.4                                      # shoulders, a tapering torso, two legs
            hip = st + (base - st) * 0.55
            d.polygon([P(x - sw, st + 1.2), P(x + sw, st + 1.2), P(x + sw * 0.55, hip), P(x - sw * 0.55, hip)], fill=c)
            ell(d, x - sw + 1.2, st + 1.4, 1.2, c)
            ell(d, x + sw - 1.2, st + 1.4, 1.2, c)
            d.polygon([P(x - sw * 0.55, hip), P(x - 0.4, hip), P(x - 0.9, base), P(x - sw * 0.55, base)], fill=c)
            d.polygon([P(x + 0.4, hip), P(x + sw * 0.55, hip), P(x + sw * 0.55, base), P(x + 0.9, base)], fill=c)
    emblem(img, f, dark, halo=(220, 255, 250), halo_a=0.5)
    return img


def total_archive():
    img = tile((246, 248, 252), (176, 184, 200), sheen=0.2, seed=17)
    blue = (26, 70, 170)
    def f(d, c):   # a tall stack of storage drums - each a disc with its rim - ending in a fainter row of more below
        for k in range(5):
            y = 12 + k * 8.5
            d.rectangle([P(17, y), P(47, y + 6)], fill=c)
            ell(d, 32, y + 6, 15, c, ry=3.6)
            ell(d, 32, y, 15, c, ry=3.6)
    m = emblem(img, f, blue, halo=(255, 255, 255), halo_a=0.6)
    rims = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rims)
    for k in range(5):
        y = 12 + k * 8.5
        rd.ellipse([P(18.5, y - 2.6), P(45.5, y + 2.6)], outline=(150, 190, 255, 255), width=int(0.9 * K))
        for x in (22, 26, 30):
            ell(rd, x, y + 4.6, 0.8, (180, 230, 255, 255))
    img.alpha_composite(rims)
    del m
    return img


def closed_loop():
    img = tile((150, 154, 160), (52, 56, 62), sheen=0.3, grain=0.12, seed=18)
    dark = (24, 26, 30)
    def f(d, c):
        # a sealed sphere; inside, one closed loop of flow made of two curved arrows chasing each other (not the
        # three-chevron recycling mark)
        ring_(d, 32, 32, 25, 3.0, c)
        w = int(4.2 * K)
        d.arc([P(17, 17), P(47, 47)], 200, 330, fill=c, width=w)
        d.arc([P(17, 17), P(47, 47)], 20, 150, fill=c, width=w)
        for a, sgn in ((330, 1), (150, 1)):
            t = np.radians(a)
            x, y = 32 + 15 * np.cos(t), 32 + 15 * np.sin(t)
            tx, ty = -np.sin(t), np.cos(t)                # tangent, direction of travel (clockwise in image coords)
            nx, ny = np.cos(t), np.sin(t)
            d.polygon([P(x + tx * 7, y + ty * 7), P(x + nx * 5.5, y + ny * 5.5), P(x - nx * 5.5, y - ny * 5.5)], fill=c)
    emblem(img, f, dark, halo=(235, 240, 245), halo_a=0.55)
    return img


BUTTONS = [
    ('CIVIC_AUTONOMOUS_SWARMS', 'military_autonomous_swarms.dds', autonomous_swarms),
    ('CIVIC_EMULATED_LABOR', 'workforce_emulated_labor.dds', emulated_labor),
    ('CIVIC_AUTARKY', 'economy_habitat_autarky.dds', habitat_autarky),
    ('CIVIC_ECOSYNTHETIC', 'agriculture_ecosynthetic.dds', ecosynthetic),
    ('CIVIC_ASCENDANCY', 'power_ascendancy.dds', ascendancy),
    ('CIVIC_ADAPTED_LINEAGES', 'society_adapted_lineages.dds', adapted_lineages),
    ('CIVIC_TOTAL_ARCHIVE', 'education_total_archive.dds', total_archive),
    ('CIVIC_CLOSED_LOOP', 'garbage_closed_loop.dds', closed_loop),
]


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    import ddsio
    os.makedirs(os.path.join(OUT, 'png'), exist_ok=True)
    rows = []
    back = []
    for typ, fn, paint in BUTTONS:
        b = finish(paint())
        b.save(os.path.join(OUT, 'png', fn.replace('.dds', '.png')))
        path = os.path.join(OUT, *REL.split('/'), fn)
        save_dds(b, path)
        im, _ = ddsio.load(path)
        back.append((typ, im.convert('RGBA')))
        data = open(path, 'rb').read()
        rows.append('| `%s/%s` | %s | %d bytes, 64 x 64 DXT1 1-bit alpha | `%s` |' % (REL, fn, typ, len(data), hashlib.sha1(data).hexdigest()))
    # contact sheet: each decoded DDS at 64 px and at 3 x, on the screen's dark ground
    sheet = Image.new('RGBA', (len(back) * 210 + 10, 260), (34, 36, 44, 255))
    for i, (typ, im) in enumerate(back):
        x = 10 + i * 210
        sheet.alpha_composite(im.resize((192, 192), Image.LANCZOS), (x, 10))
        sheet.alpha_composite(im, (x + 64, 210))
    sheet.save(os.path.join(OUT, 'p151_civics_sheet.png'))
    with open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8') as f:
        f.write('# Patch 15.1 F7 - eight civic buttons (r14-art-t5, 2026-12-06)\n\n'
                'Made by `art/icons_p151_civics.py`. Place each file at `Assets/<path>` (r14-tools). Format matched to the\n'
                'neighbouring sparth emblems in the FPKs: 64 x 64, DXT1, transparent corners (1-bit alpha), no mips,\n'
                'header flags 0x81007. Contact sheet `p151_civics_sheet.png` (decoded DDS, 3 x and 1 x); PNG copies in `png/`.\n\n'
                '| path | civic | size | sha1 |\n|---|---|---|---|\n' + '\n'.join(rows) + '\n')
    print('\n'.join(rows))
