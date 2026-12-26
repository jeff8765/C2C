# -*- coding: ascii -*-
"""Private helpers of round-12 modeller r12-model-probe (Act II "Skylines": World Wonder models standing in their
city, drawn through the generic city lots LSYSTEM_2x2 / 3x3 / 4x4 of Civ4CityLSystem.xml).

Builds on round 8's and round 10's helpers (imported read-only: Atlas, Builder, box, wall, flared, post, cyl, fbox,
sun_shadow ...). What is new here:

    OUT_R12          art3d/out/r12/<name>/   (the brief's output folder; names hz_wm_<name>, "wm" = wonder model)
    LOTS / lot_units()   the lot sizes in world units: LSYSTEM_NxM = N x M city-LSystem units x 18 world units
                     (ENGINE_MAP_SKYLINE A1.6, [infer]; the probe's step S3 measures it)
    F_SCALE          4.0 = 1 / CITY_BUILDING_SCALE 0.25: models are built in world units AT THEIR DRAWN SIZE, the art
                     define's fScale cancels the 0.25 the exe applies to every city building (CIV4DetailManager.xml)
    frustum()        a rectangular block with battered (inward-sloping) sides - pyramid steps, platforms, mastabas
    disc_poly() / ring_band() / cap_dome()   round pieces with smooth normals (drums, step rings, saucer domes)
    decal()          one soft blended ground sheet (court, contact shadow) with a CALLER-GIVEN outline mask
    finish()         landmark.finish(out_root=OUT_R12, meta=...) + previews() + review()
    previews()       preview_036 / 072 / 256.png: the brief's views (45 degrees down, from the south, neutral ground,
                     the lot framed to the picture width) + preview_twist.png (the four city-twist corners at 36 / 72)
    review()         review.png: game zoom beside stock wonders at their DRAWN size (NIF x fScale x 0.25), the four
                     corners on plains, rough ground (relief 16, drop 0 / 6) and a hill-like relief of 30

Every model: static NIF 20.0.0.4, one 256 texture (DXT1, or DXT5 when a blended ground sheet is used), origin =
lot centre at ground level, front (main facade) toward -y, every ground-touching solid runs on down to z = -20 (no
slab, no plate; round 8 / 10 rule).

CALIBRATION FROM THE REAL GAME (picture session 2026-12-01, BENCH_PROBES_R12.md section 5, frames in
bench\\out\\r12_pic_sky_a4 / _b / _save / _solo; DECISIONS_R12 20). Read this before you model:
* SCALE IS RIGHT. fScale 4.0 on a model built in world units draws it at that size: the 72-unit Step Pyramid
  enclosure stood as wide as 5-6 of the city's round huts and as large as the stock Great Pyramid (drawn 53 units),
  the 32-unit Pantheon about three huts wide and larger than Stonehenge. So an early generic house is about 9-10
  units across and 6-8 high (HOUSE_UNITS; my reading of the frames, +-20 percent). Keep fScale 4.0.
* BRIGHTNESS / COLOUR: what the previews show is what the game showed (limestone, granite, lead and brick read the
  same); no correction. Sun-lit faces from the south-east look alike - carry steps and storeys in the TEXTURE.
* FACING: the camera at turn 0 sees the model across a CORNER (the city layout is turned 45 degrees and lots by 90):
  the Pantheon's portico turned with the layout. Judge a model on its four corner views (previews_sides(): yaw 45 /
  135 / 225 / 315), never only on the south view.
* LOTS: only LSYSTEM_2x2 and LSYSTEM_3x3 (ALLOWED_LOTS). A size-8 city drew one of two 4x4 wonders, and the capital
  (pop 13) did not draw the granted 4x4 Step Pyramid at all; finish() refuses other lots.
* HILLS: on a hill city the model stands at one height while the ground falls away: on the downhill side about
  10-15 units of what is below z = 0 come into view (Djoser's 72-unit enclosure stood as a raised box with a tall dark
  skirt). So: (a) NO enclosure, court, platform or sheet that covers the lot - the model is the building itself on the
  city's ground; (b) keep the footprint compact; (c) what runs below z = 0 must look like the building's own lower
  wall / foundation (use the facade or a masonry swatch for the buried part, or a battered plinth), never a near-black
  'under' swatch; (d) a ground sheet no bigger than the building + about 4 units (the Pantheon's forecourt passed).
  review() now adds a tilted-ground view (TILT, 0.3 units per unit, 8 units down at a 3x3 lot's edge).
* CITY CLUTTER: the city's wheat fields and huts are placed without regard to models and grow through any empty
  part of a big footprint - another reason for compact models.
* What passed: the Pantheon (3x3, 31.7 x 43.2, 24 high, a small paved sheet) and the Stelae of Aksum (2x2, 36.5 high)
  on flat and hill ground and in the player's own crowded cities; the Stelae's low platform showed on a hill as a grey
  wedge beside them (its bevelled sides) - acceptable, but no wider platforms.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
for _p in (HERE, ART3D):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
import _r10e_common as E  # noqa: E402
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

HZ = os.path.dirname(ART3D)
OUT_R12 = os.path.join(ART3D, 'out', 'r12')
STOCK_DIR = os.path.join(HZ, 'content', 'r12', 'research', '_work_skyline', 'models')
PLOT = 180.0
BASE = G.BASE                     # -20
CITY_BUILDING_SCALE = 0.25        # CIV4DetailManager.xml CITY_BUILDING_SCALE
LSYS_UNIT = 18.0                  # world units per city-LSystem unit (ENGINE_MAP_SKYLINE A1.6, [infer], probe S3)
F_SCALE = 1.0 / CITY_BUILDING_SCALE
LOTS = {'LSYSTEM_2x2': (2, 2), 'LSYSTEM_3x3': (3, 3), 'LSYSTEM_4x4': (4, 4)}
NEUTRAL = (0.50, 0.49, 0.46)
ALLOWED_LOTS = ('LSYSTEM_2x2', 'LSYSTEM_3x3')      # decision 20: no 4x4 (too few such lots in a city)
HOUSE_UNITS = 9.5                 # an early generic city house across (game pictures 2026-12-01, +-20 percent)
TILT = 0.3                        # review(): ground falling 0.3 units per unit toward the camera (a hill city)

# stock wonders (read-only copies made by r12-eng-skyline): folder/nif, art-define fScale, lot
STOCK = {
    'great_pyramid': ('the_great_pyramid/Pyramid.nif', 3.03, 'LSYSTEM_4x4'),
    'stonehenge': ('stonehenge/Stonehenge.nif', 1.54, 'LSYSTEM_3x3'),
    'taj_mahal': ('taj_mahal/TajMahal.nif', 1.5, 'LSYSTEM_3x3'),
    'hagia_sophia': ('hagia_sophia/HagiaSophia.nif', 1.5, 'LSYSTEM_3x3'),
    'eiffel_tower': ('eiffel_tower/EiffelTower.nif', 1.5, 'LSYSTEM_2x2'),
    'angkor_wat': ('angkor_wat/AngkorWat.nif', 1.25, 'LSYSTEM_2x2'),
    'kremlin': ('the_kremlin/Kremlin.nif', 1.21, 'LSYSTEM_2x2'),
}


def lot_units(lsystem):
    nx, ny = LOTS[lsystem]
    return nx * LSYS_UNIT, ny * LSYS_UNIT


# ================================================================================================ geometry
def frustum(B, A, part, cx, cy, b0, b1, z0, z1, side, top, under=None, base=None, faces='nsewt'):
    """A rectangular block centred (cx, cy) in the builder's frame: b0 = (sx, sy) at z0, b1 = (sx, sy) at z1 (smaller
    = battered sides). side: one swatch for all four sides or a dict {'n','s','e','w'} -> swatch; top: swatch or None.
    base: continue every side at its own slope down to z = base on the `under` swatch (buried, never seen)."""
    def corners(b, z):
        hx, hy = b[0] / 2.0, b[1] / 2.0
        return {'sw': (cx - hx, cy - hy, z), 'se': (cx + hx, cy - hy, z), 'ne': (cx + hx, cy + hy, z), 'nw': (cx - hx, cy + hy, z)}
    lo, hi = corners(b0, z0), corners(b1, z1)
    order = {'s': ('sw', 'se', (0, -1, 0)), 'e': ('se', 'ne', (1, 0, 0)), 'n': ('ne', 'nw', (0, 1, 0)), 'w': ('nw', 'sw', (-1, 0, 0))}
    if base is not None:
        k = (z0 - base) / max(z1 - z0, 1e-9)
        bb = (b0[0] + (b0[0] - b1[0]) * k, b0[1] + (b0[1] - b1[1]) * k)
        deep = corners(bb, base)
    for f, (a, b, out) in order.items():
        if f not in faces:
            continue
        cell = side[f] if isinstance(side, dict) else side
        pts = np.array([lo[a], lo[b], hi[b], hi[a]])
        B.poly(part, pts, G.quad_uv(A.uv(cell)), out=out)
        if base is not None:
            pts = np.array([deep[a], deep[b], lo[b], lo[a]])
            B.poly(part, pts, G.quad_uv(A.uv(under or cell)), out=out)
    if 't' in faces and top:
        pts = np.array([hi['sw'], hi['se'], hi['ne'], hi['nw']])
        B.poly(part, pts, G.quad_uv(A.uv(top)), out=(0, 0, 1))


def ring_band(B, A, part, cx, cy, r0, r1, z0, z1, cell, seg=20, u_rep=1.0, flip=False):
    """The side of a round band (frustum of a cone) from radius r0 at z0 to r1 at z1, smooth normals, u around
    (repeated u_rep times over the swatch), v from the top (0) to the bottom (1) of the swatch."""
    u0, v0, u1, v1 = A.uv(cell)
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    dr, dz = r1 - r0, z1 - z0
    L = math.hypot(dr, dz)
    nz, nr = -dr / L, dz / L                          # outward normal of the slanted side
    for i in range(seg):
        a, b = ang[i], ang[i + 1]
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        pts = np.array([[cx + r0 * ca, cy + r0 * sa, z0], [cx + r0 * cb, cy + r0 * sb, z0],
                        [cx + r1 * cb, cy + r1 * sb, z1], [cx + r1 * ca, cy + r1 * sa, z1]])
        fa = (i * u_rep / float(seg)) % 1.0
        if fa + u_rep / float(seg) > 1.0001:          # never run past the swatch's edge (seg / u_rep not whole)
            fa = 1.0 - u_rep / float(seg)
        ua = u0 + (u1 - u0) * fa
        ub = ua + (u1 - u0) * (u_rep / float(seg))
        uvs = np.array([[ua, v1], [ub, v1], [ub, v0], [ua, v0]])
        nrm = np.array([[nr * ca, nr * sa, nz], [nr * cb, nr * sb, nz], [nr * cb, nr * sb, nz], [nr * ca, nr * sa, nz]])
        if flip:
            nrm = -nrm
        out = nrm.mean(0)
        B.poly(part, pts, uvs, out=out, normal=nrm, local=False)


def ring_arc(B, A, part, cx, cy, r0, r1, z0, z1, cell, a0, a1, seg=8, u_rep=1.0):
    """Like ring_band() but only over the angles a0..a1 (degrees, 0 = +x, counter-clockwise): a curved facade on part
    of a drum (Newgrange's quartz front), smooth normals, u along the arc."""
    u0, v0, u1, v1 = A.uv(cell)
    ang = np.radians(np.linspace(a0, a1, seg + 1))
    dr, dz = r1 - r0, z1 - z0
    L = math.hypot(dr, dz)
    nz, nr = -dr / L, dz / L
    for i in range(seg):
        a, b = ang[i], ang[i + 1]
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        pts = np.array([[cx + r0 * ca, cy + r0 * sa, z0], [cx + r0 * cb, cy + r0 * sb, z0],
                        [cx + r1 * cb, cy + r1 * sb, z1], [cx + r1 * ca, cy + r1 * sa, z1]])
        fa = (i * u_rep / float(seg)) % 1.0
        if fa + u_rep / float(seg) > 1.0001:          # never run past the swatch's edge (seg / u_rep not whole)
            fa = 1.0 - u_rep / float(seg)
        ua = u0 + (u1 - u0) * fa
        ub = ua + (u1 - u0) * (u_rep / float(seg))
        nrm = np.array([[nr * ca, nr * sa, nz], [nr * cb, nr * sb, nz], [nr * cb, nr * sb, nz], [nr * ca, nr * sa, nz]])
        B.poly(part, pts, np.array([[ua, v1], [ub, v1], [ub, v0], [ua, v0]]), out=nrm.mean(0), normal=nrm, local=False)


def annulus(B, A, part, cx, cy, r0, r1, z, cell, seg=20, up=True):
    """A flat ring (r0 inner, r1 outer) at height z facing up (or down), planar uvs over the swatch."""
    u0, v0, u1, v1 = A.uv(cell)
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    for i in range(seg):
        a, b = ang[i], ang[i + 1]
        pts = np.array([[cx + r0 * math.cos(a), cy + r0 * math.sin(a), z], [cx + r1 * math.cos(a), cy + r1 * math.sin(a), z],
                        [cx + r1 * math.cos(b), cy + r1 * math.sin(b), z], [cx + r0 * math.cos(b), cy + r0 * math.sin(b), z]])
        uv = np.stack([u0 + (u1 - u0) * (0.5 + 0.5 * (pts[:, 0] - cx) / r1), v0 + (v1 - v0) * (0.5 - 0.5 * (pts[:, 1] - cy) / r1)], 1)
        B.poly(part, pts, uv, out=(0, 0, 1 if up else -1), local=False)


def disc_poly(B, A, part, cx, cy, r, z, cell, seg=12, up=True):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    pts = np.stack([cx + r * np.cos(a), cy + r * np.sin(a), np.full(seg, z)], 1)
    uv = G.rect_uv(A.uv(cell), 0.5 + 0.5 * np.cos(a), 0.5 - 0.5 * np.sin(a))
    B.poly(part, pts, uv, out=(0, 0, 1 if up else -1), local=False)


def cap_dome(B, A, part, cx, cy, r_base, z_base, z_top, r_hole, cell, seg=20, rings=4):
    """A saucer dome: a spherical cap through the circle (r_base, z_base) with its crown at z_top, cut open at the
    top by a hole of radius r_hole (the oculus). Smooth normals from the sphere centre; v runs from the hole (0) to
    the base (1) of the swatch, u around."""
    h = z_top - z_base
    R = (r_base ** 2 + h ** 2) / (2 * h)               # sphere radius
    zc = z_top - R
    t0 = math.asin(min(r_hole / R, 1.0))              # polar angle of the hole rim
    t1 = math.asin(min(r_base / R, 1.0))
    ts = np.linspace(t0, t1, rings + 1)
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    u0, v0, u1, v1 = A.uv(cell)
    for j in range(rings):
        for i in range(seg):
            P, N, UV = [], [], []
            for (tt, aa, vv, uu) in ((ts[j + 1], ang[i], j + 1, i), (ts[j + 1], ang[i + 1], j + 1, i + 1),
                                     (ts[j], ang[i + 1], j, i + 1), (ts[j], ang[i], j, i)):
                n = np.array([math.sin(tt) * math.cos(aa), math.sin(tt) * math.sin(aa), math.cos(tt)])
                P.append([cx + R * n[0], cy + R * n[1], zc + R * n[2]])
                N.append(n)
                UV.append([u0 + (u1 - u0) * uu / float(seg), v0 + (v1 - v0) * vv / float(rings)])
            P, N = np.array(P), np.array(N)
            B.poly(part, P, np.array(UV), out=N.mean(0), normal=N, local=False)
    return zc + R * math.cos(t0)                       # height of the hole rim


def prism(B, A, part, x, y, r, z0, z1, cell, seg=6, cap=None, rot=0.0):
    """A faceted upright column (seg sides) from z0 to z1, flat-shaded, u around the swatch."""
    u0, v0, u1, v1 = A.uv(cell)
    ang = np.linspace(0, 2 * np.pi, seg + 1) + math.radians(rot)
    for i in range(seg):
        a, b = ang[i], ang[i + 1]
        pts = np.array([[x + r * math.cos(a), y + r * math.sin(a), z0], [x + r * math.cos(b), y + r * math.sin(b), z0],
                        [x + r * math.cos(b), y + r * math.sin(b), z1], [x + r * math.cos(a), y + r * math.sin(a), z1]])
        ua, ub = u0 + (u1 - u0) * i / seg, u0 + (u1 - u0) * (i + 1) / seg
        B.poly(part, pts, np.array([[ua, v1], [ub, v1], [ub, v0], [ua, v0]]), out=(math.cos((a + b) / 2), math.sin((a + b) / 2), 0), local=False)
    if cap:
        disc_poly(B, A, part, x, y, r, z1, cap, seg=seg)


def p_frond(U, V, iw, ih):
    """Painter for a palm frond card WITH ALPHA (use kind 'cutout', double_sided): a midrib along U with leaflets,
    tapering to the tip at U = 1. Paint it into a swatch of an Atlas: A.paint('frond', p_frond)."""
    from _r8_gfx_improvements_common import fill, lay, noise_img
    w = 0.45 * (1 - U) ** 0.6 + 0.04
    leaf = np.abs(V - 0.5) < w * 0.5 * (0.75 + 0.25 * np.cos(U * 60))
    col = fill(U, '#4a7a2e') * (0.8 + 0.3 * noise_img(U, V, iw, ih, 0.5, 6))[..., None]
    col = lay(col, '#2f5a1e', (np.abs(V - 0.5) < 0.03).astype(float))
    return np.concatenate([col, leaf[..., None].astype(float)], -1)


def palm(B, A, x, y, h, seed=0, trunk_part='solid', frond_part='fronds', trunk='trunk', frond='frond', n=8, L=4.2,
         base=-8.0, width=0.9):
    """A date palm: a 5-sided trunk from `base` to h on swatch `trunk`, and n drooping fronds (two cards each) on
    swatch `frond` (p_frond) in part frond_part - give that part kind 'cutout' with double_sided=True."""
    import math as _m
    prism(B, A, trunk_part, x, y, 0.38, base, h, trunk, seg=5)
    rng = np.random.default_rng(seed)
    u0, v0, u1, v1 = A.uv(frond)
    um = u0 + (u1 - u0) * 0.55
    for k in range(n):
        a = 2 * _m.pi * k / n + rng.uniform(-0.2, 0.2)
        ll = L + rng.uniform(-0.5, 0.5)
        d = np.array([_m.cos(a), _m.sin(a), 0.0])
        side = np.array([-_m.sin(a), _m.cos(a), 0.0]) * width
        p0 = np.array([x, y, h + 0.2])
        p1 = p0 + d * ll * 0.55 + np.array([0, 0, 0.6])
        p2 = p0 + d * ll + np.array([0, 0, -1.6])
        B.poly(frond_part, np.array([p0 - side, p0 + side, p1 + side, p1 - side]),
               np.array([[u0, v1], [u0, v0], [um, v0], [um, v1]]), out=(0, 0, 1), local=False)
        B.poly(frond_part, np.array([p1 - side, p1 + side, p2 + side * 0.3, p2 - side * 0.3]),
               np.array([[um, v1], [um, v0], [u1, v0], [u1, v1]]), out=(0, 0, 1), local=False)


# ================================================================================================ ground sheet
def decal(B, A, cell, R, solids, ground=None, mask=None, shade=0.55, ao_k=0.45, z=2.5, n=8, max_dark=0.7):
    """A soft square sheet of half-width R at height z (contact shadow + ambient occlusion of the solid parts over an
    optional painted ground: ground(X, Y) -> (rgb, alpha)); its outline is mask(X, Y) -> 0..1 (the caller's soft,
    irregular outline: a court inside walls, a blob round a platform) - never a square."""
    X, Y = G.decal_points(A, cell, R)
    if ground is not None:
        rgb, a = ground(X, Y)
    else:
        rgb, a = np.zeros(X.shape + (3,)), np.zeros(X.shape)
    meshes = [B.mesh(p) for p in solids if p in B.P]
    vis, ao, inside = G.sun_shadow(meshes, X, Y, z, res=256)
    sh = np.clip(shade * (1 - vis) + ao_k * (1 - ao), 0, max_dark)
    rgb, a = G.over(np.broadcast_to(G.C('#1d1a14'), rgb.shape), sh, rgb, a)
    if mask is not None:
        a = a * np.clip(mask(X, Y), 0, 1)
    A.put(cell, np.concatenate([rgb, a[..., None]], -1))
    B.add_mesh('decal', G.square_decal_mesh(R, z, A, cell, n=n), local=False)


def rect_outside(X, Y, hx, hy):
    """Distance of points outside the rectangle |x| <= hx, |y| <= hy (0 inside)."""
    dx = np.maximum(np.abs(X) - hx, 0)
    dy = np.maximum(np.abs(Y) - hy, 0)
    return np.hypot(dx, dy)


# ================================================================================================ preview scenery
class Flat(object):
    """A flat ground of one colour (the brief's 'neutral ground'), drawn like the terrain: not lit by the sun."""

    def __init__(self, rgb=NEUTRAL, half=4000.0, z=0.0, lines=None, slope=(0.0, 0.0)):
        """slope = (dz/dx, dz/dy): a tilted plane through (0, 0, z) - a hill city's ground (orthographic views only)."""
        self.path, self.label, self.skipped = 'flat', 'neutral ground', []
        v = np.array([[-half, -half, z], [half, -half, z], [half, half, z], [-half, half, z]], np.float64)
        v[:, 2] += slope[0] * v[:, 0] + slope[1] * v[:, 1]
        f = np.array([[0, 1, 2], [0, 2, 3]], np.int64)
        img = np.ones((4, 4, 4), np.float32)
        img[..., :3] = rgb
        k = 1.0 / (preview.AMBIENT + preview.SUN_DIFFUSE * preview.SUN[2])
        props = dict(textures={'base': ('flat', 3, 0)}, alpha_flags=None, alpha_threshold=0, zflags=0xF, zfunc=3,
                     draw_mode=0, vertex_mode=0,
                     material=dict(ambient=(k, k, k), diffuse=(k, k, k), specular=(0, 0, 0), emissive=(0, 0, 0), glossiness=10, alpha=1))
        self.shapes = [dict(name='flat', type='NiTriShape', v=v, n=np.tile([0, 0, 1.0], (4, 1)), uv=np.zeros((4, 2)), c=None,
                            f=f, props=props, hidden=False, tex=[img], tex_name='(flat)')]


class LotFrame(object):
    """Thin flat strips on the ground outlining a lot (w x d world units) at (x, y) - for the review sheet only."""

    def __init__(self, w, d, x=0.0, y=0.0, rgb=(0.95, 0.95, 0.95), t=0.8, z=0.4):
        self.path, self.label, self.skipped = 'lot', 'lot frame', []
        hx, hy = w / 2.0, d / 2.0
        quads = [(-hx - t, -hy - t, hx + t, -hy), (-hx - t, hy, hx + t, hy + t), (-hx - t, -hy, -hx, hy), (hx, -hy, hx + t, hy)]
        V, F = [], []
        for x0, y0, x1, y1 in quads:
            b = len(V)
            V += [[x + x0, y + y0, z], [x + x1, y + y0, z], [x + x1, y + y1, z], [x + x0, y + y1, z]]
            F += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
        V = np.array(V, np.float64)
        img = np.ones((4, 4, 4), np.float32)
        img[..., :3] = rgb
        props = dict(textures={'base': ('lot', 3, 0)}, alpha_flags=None, alpha_threshold=0, zflags=0xF, zfunc=3,
                     draw_mode=3, vertex_mode=0,
                     material=dict(ambient=(1, 1, 1), diffuse=(0, 0, 0), specular=(0, 0, 0), emissive=(0.7, 0.7, 0.7), glossiness=10, alpha=1))
        self.shapes = [dict(name='lot', type='NiTriShape', v=V, n=np.tile([0, 0, 1.0], (len(V), 1)), uv=np.zeros((len(V), 2)),
                            c=None, f=np.array(F, np.int64), props=props, hidden=False, tex=[img], tex_name='(lot)')]


class HouseMarker(object):
    """A stand-in for an early generic city house (a round hut HOUSE_UNITS across, 4.5 walls + a cone roof to 8) at
    (x, y) - the scale reference the game pictures gave (review sheets only; it is not the game's model)."""

    def __init__(self, x, y, d=HOUSE_UNITS):
        self.path, self.label, self.skipped = 'hut', 'house marker', []
        r = d / 2.0
        wall = mk.cylinder(r, 4.5, seg=10, caps=False, z0=0.0, smooth=True)
        roof = mk.cylinder(r * 1.1, 3.5, seg=10, r_top=0.0, caps=False, z0=4.5, smooth=True)
        self.shapes = []
        for m, rgb in ((wall, (0.55, 0.47, 0.36)), (roof, (0.42, 0.36, 0.28))):
            img = np.ones((4, 4, 4), np.float32)
            img[..., :3] = rgb
            props = dict(textures={'base': ('hut', 3, 0)}, alpha_flags=None, alpha_threshold=0, zflags=0xF, zfunc=3,
                         draw_mode=0, vertex_mode=0,
                         material=dict(ambient=(1, 1, 1), diffuse=(1, 1, 1), specular=(0, 0, 0), emissive=(0, 0, 0), glossiness=10, alpha=1))
            self.shapes.append(dict(name='hut', type='NiTriShape', v=m.v + np.array([x, y, 0.0]), n=m.n, uv=np.zeros((len(m.v), 2)),
                                    c=None, f=m.f, props=props, hidden=False, tex=[img], tex_name='(hut)'))


def stock(key, offset=(0.0, 0.0, 0.0)):
    rel, sc, lot = STOCK[key]
    return preview.Model(os.path.join(STOCK_DIR, rel), sc * CITY_BUILDING_SCALE, offset, label='%s (%s)' % (key, lot))


def ortho_cam(yaw, pitch, points, px_w, ss, margin=0.06, aspect=None):
    """An orthographic camera looking from `yaw` (0 = from the south, looking north) `pitch` degrees down, framed so
    that the given world points span px_w pixels (x supersampling ss) with a margin; returns (camera, W, H)."""
    a, y = math.radians(pitch), math.radians(yaw)
    d = np.array([-math.sin(y) * math.cos(a), -math.cos(y) * math.cos(a), math.sin(a)])   # toward the camera
    c0 = np.asarray(points, np.float64).mean(0)
    cam = preview.Camera(c0 + 5000 * d, c0, 100, 100, ortho_halfh=50.0)
    q = np.asarray(points, np.float64) - cam.eye
    xs, ys = q @ cam.r, q @ cam.u
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    span_x = (x1 - x0) * (1 + 2 * margin)
    span_y = (y1 - y0) * (1 + 2 * margin)
    if aspect:
        span_y = max(span_y, span_x * aspect)
        span_x = max(span_x, span_y / aspect)
    W = int(px_w * ss)
    s = W / span_x
    H = int(round(span_y * s / ss)) * ss
    centre = cam.eye + cam.r * (x0 + x1) / 2 + cam.u * (y0 + y1) / 2 + cam.f * 5000
    cam = preview.Camera(centre + 5000 * d, centre, W, H, ortho_halfh=(H / 2.0) / s)
    return cam, W, H


def _img(models, cam, ss, terrain='grassland', ground=True, grid=False):
    return preview._to_im(preview._downsample(preview.render(models, cam, terrain, grid=grid, ground=ground), ss))


def lot_points(lsystem, model_bounds):
    w, d = lot_units(lsystem)
    lo, hi = model_bounds
    pts = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)]
    pts += [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (max(lo[2], 0.0), hi[2])]
    return pts


def model_bounds(nif):
    m = preview.Model(nif, 1.0)
    V = np.vstack([s['v'] for s in m.shapes])
    return V.min(0), V.max(0)


def previews(name, lsystem, ss_small=8, ss_big=4):
    """The brief's preview pictures from the finished files: 45 degrees down from the south, the lot framed to the
    picture width (36 / 72 / 256 px) on a neutral ground; preview_036_x8.png enlarges the 36 px picture (nearest)
    for reading; preview_twist.png: the four corners the city layout's 45-degree twist shows (36 and 72 px)."""
    d = os.path.join(OUT_R12, name)
    nif = os.path.join(d, name + '.nif')
    bounds = model_bounds(nif)
    pts = lot_points(lsystem, bounds)
    out = []
    for px in (36, 72, 256):
        ss = ss_small if px < 100 else ss_big
        cam, W, H = ortho_cam(0, 45, pts, px, ss)
        im = _img([preview.Model(nif, 1.0), Flat()], cam, ss, ground=False)
        p = os.path.join(d, 'preview_%03d.png' % px)
        im.save(p)
        out.append(p)
        if px == 36:
            im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(os.path.join(d, 'preview_036_x8.png'))
    tiles = []
    for px in (72, 36):
        row = []
        for yaw in (45, 135, 225, 315):
            cam, W, H = ortho_cam(yaw, 45, pts, px, ss_small, aspect=0.9)
            row.append(_img([preview.Model(nif, 1.0), Flat()], cam, ss_small, ground=False))
        tiles.append(row)
    k = 3
    Wt = max(t.width for t in tiles[0]) * k
    Ht = max(t.height for t in tiles[0]) * k
    sheet = Image.new('RGB', (4 * (Wt + 8) + 8, 2 * (Ht + 22) + 8), (30, 32, 36))
    dr = ImageDraw.Draw(sheet)
    for r, row in enumerate(tiles):
        for c, t in enumerate(row):
            x, y = 8 + c * (Wt + 8), 8 + r * (Ht + 22)
            dr.text((x, y), 'yaw %d, %d px (x%d nearest)' % (45 + 90 * c, (72, 36)[r], k), fill=(225, 225, 225))
            sheet.paste(t.resize((t.width * k, t.height * k), Image.NEAREST), (x, y + 14))
    p = os.path.join(d, 'preview_twist.png')
    sheet.save(p)
    out.append(p)
    print('\n'.join(out))
    return out


def previews_sides(name, lsystem, ss_small=8, ss_big=4):
    """The four corner views the game shows (yaw 45 / 135 / 225 / 315, 45 degrees down, neutral ground, the lot
    framed to the width) at 36, 72 and 256 px: preview_<px>_y<yaw>.png, and one sheet preview_sides.png (36 and 72
    enlarged x4 / x2 nearest so all rows are about the same size) plus a fourth row: 72 px on TILTED ground (a hill
    city, ground falling TILT units per unit toward the camera)."""
    d = os.path.join(OUT_R12, name)
    nif = os.path.join(d, name + '.nif')
    pts = lot_points(lsystem, model_bounds(nif))
    rows = []
    for px, k in ((36, 4), (72, 2), (256, 1)):
        row = []
        for yaw in (45, 135, 225, 315):
            ss = ss_small if px < 100 else ss_big
            cam, W, H = ortho_cam(yaw, 45, pts, px, ss, aspect=0.9)
            im = _img([preview.Model(nif, 1.0), Flat()], cam, ss, ground=False)
            im.save(os.path.join(d, 'preview_%03d_y%03d.png' % (px, yaw)))
            row.append(('%d px, yaw %d' % (px, yaw), im.resize((im.width * k, im.height * k), Image.NEAREST)))
        rows.append(row)
    row = []
    for yaw in (45, 135, 225, 315):
        a = math.radians(yaw)
        slope = (TILT * math.sin(a), TILT * math.cos(a))          # rising away from the camera, falling toward it
        cam, W, H = ortho_cam(yaw, 45, pts, 72, ss_small, aspect=0.9)
        im = _img([preview.Model(nif, 1.0), Flat(slope=slope)], cam, ss_small, ground=False)
        row.append(('72 px, yaw %d, TILTED ground (hill)' % yaw, im.resize((im.width * 2, im.height * 2), Image.NEAREST)))
    rows.append(row)
    Wt = max(t.width for r in rows for _, t in r)
    hs = [max(t.height for _, t in r) + 22 for r in rows]
    sheet = Image.new('RGB', (4 * (Wt + 8) + 8, sum(hs) + 8), (30, 32, 36))
    dr = ImageDraw.Draw(sheet)
    y = 8
    for i, r in enumerate(rows):
        for j, (label, t) in enumerate(r):
            x = 8 + j * (Wt + 8)
            dr.text((x, y), label, fill=(225, 225, 225))
            sheet.paste(t, (x, y + 14))
        y += hs[i]
    p = os.path.join(d, 'preview_sides.png')
    sheet.save(p)
    print(p)
    return p


def review(name, lsystem, terrain='grassland', neighbours=('great_pyramid', 'stonehenge', 'eiffel_tower')):
    """review.png: (1) game zoom (plot ~120 px), enlarged x3: the model on its lot frame beside stock wonders at their
    drawn size, (2) the same row oblique and closer, (3) rough ground relief 16 drop 0 / 6 and relief 30 (a hill)."""
    d = os.path.join(OUT_R12, name)
    nif = os.path.join(d, name + '.nif')
    w, dd = lot_units(lsystem)
    ss = 2
    tiles = []
    row = [preview.Model(nif, 1.0, label=name), LotFrame(w, dd)]
    x_right, x_left = w / 2 + 6, -w / 2 - 6
    for i, k in enumerate(neighbours):
        lw = lot_units(STOCK[k][2])[0]
        if i % 2 == 0:
            cx = x_left - lw / 2
            x_left = cx - lw / 2 - 6
        else:
            cx = x_right + lw / 2
            x_right = cx + lw / 2 + 6
        row += [stock(k, (cx, 0, 0)), LotFrame(lw, lot_units(STOCK[k][2])[1], cx, 0, rgb=(0.6, 0.6, 0.6))]
    # a row of house markers in front (south) of the lots: the scale the game pictures gave
    hy = -max([dd] + [lot_units(STOCK[k][2])[1] for k in neighbours]) / 2 - HOUSE_UNITS
    for i in range(-6, 7):
        row.append(HouseMarker(i * (HOUSE_UNITS + 3.0), hy))
    cam = G._game_cam(ss, W=900, H=420)
    g = _img(row, cam, ss, terrain, grid=True)
    g = g.crop((g.width // 2 - 200, g.height // 2 - 70, g.width // 2 + 200, g.height // 2 + 55)).resize((1200, 375), Image.LANCZOS)
    tiles.append(('game zoom x3 (plot ~120 px, plot lines): %s on its %s lot frame; stock wonders at drawn size: %s; '
                  'brown huts = house markers %.1f across' % (name, lsystem, ', '.join(neighbours), HOUSE_UNITS), g))
    cam = preview.oblique(target=(0, 0, 8.0), dist=330, pitch=45, W=600 * ss, H=300 * ss, fov=40)
    tiles.append(('oblique, same row', _img(row, cam, ss, terrain)))
    for relief, drop in ((16, 0), (16, 6), (30, 0)):
        tm = preview.with_rough([preview.Model(nif, 1.0)], terrain, relief, drop=drop)
        cam = preview.oblique(target=(0, 0, 6.0), dist=150 + w, pitch=25, yaw=30, W=600 * ss, H=300 * ss, fov=40)
        tiles.append(('rough ground relief %d drop %d (low view, yaw 30)' % (relief, drop), _img(tm, cam, ss, terrain)))
    p = G._sheet(os.path.join(d, 'review.png'), tiles, cols=1)
    print(p)
    return p


# ================================================================================================ output
def write_files(name, B, A, spec):
    d = os.path.join(OUT_R12, name)
    os.makedirs(d, exist_ok=True)
    tex = name + '.dds'
    fmt = 'dxt5' if (A.img[..., 3] < 0.999).any() else 'dxt1'
    parts = [nifkit.Part(p, B.mesh(p), tex, kind=k, **kw) for p, k, kw in spec if p in B.P]
    return d, tex, fmt, parts


def solid_bounds(B, parts=None, zmin=-1.5):
    """Footprint and height of what stands above the ground (vertices at z >= zmin of the solid parts)."""
    V = np.vstack([B.mesh(p).v for p in B.order if (parts is None or p in parts) and p != 'decal'])
    V = V[V[:, 2] >= zmin]
    return V.min(0), V.max(0)


def finish(name, B, A, spec, meta, notes='', terrains=('grassland', 'plains', 'desert'), mode='full', neighbours=None):
    """mode 'quick': files + previews only; 'full': landmark.finish (verify, button, kit sheets, report), meta.json,
    previews, review."""
    lsys = meta['LSystem']
    if lsys not in ALLOWED_LOTS and not meta.get('allow_lot'):
        raise SystemExit('%s: lot %s refused - decision 20 allows only %s' % (name, lsys, ', '.join(ALLOWED_LOTS)))
    d, tex, fmt, parts = write_files(name, B, A, spec)
    tris = B.tris()
    lo, hi = solid_bounds(B)
    meta = dict(meta)
    meta.pop('allow_lot', None)
    lw, ld = lot_units(lsys)
    meta = dict(meta)
    meta.update({
        'name': name,
        'lot_world_units': [lw, ld],
        'fScale': F_SCALE,
        'scale_derivation': ('%s = %d x %d city-LSystem units x %.0f world units per unit = %.0f x %.0f world units '
                             '(ENGINE_MAP_SKYLINE A1.6: CITY_LAYOUT_SIZE 0.8 -> the 16-unit city grid spans 1.6 plots = 288 '
                             'world units, 288 / 16 = 18). The model is built in world units at its drawn size; the exe '
                             'draws a building at NIF units x fScale x CITY_BUILDING_SCALE 0.25 (CIV4DetailManager.xml) x '
                             'ArtRef Scale 1.0 (generic LSYSTEM_NxN leaves), so fScale = 1 / 0.25 = 4.0. If the probe '
                             '(step S3) measures another unit, only fScale changes (fScale = 4.0 x 18 / measured unit).'
                             % (lsys, LOTS[lsys][0], LOTS[lsys][1], LSYS_UNIT, lw, ld)),
        'footprint_model_units': [round(float(hi[0] - lo[0]), 1), round(float(hi[1] - lo[1]), 1)],
        'footprint_x_range': [round(float(lo[0]), 1), round(float(hi[0]), 1)],
        'footprint_y_range': [round(float(lo[1]), 1), round(float(hi[1]), 1)],
        'height_model_units': round(float(hi[2]), 1),
        'lot_fill_percent': [int(round(100 * (hi[0] - lo[0]) / lw)), int(round(100 * (hi[1] - lo[1]) / ld))],
        'buried_to_z': BASE,
        'triangles': int(sum(tris.values())),
        'triangles_per_part': tris,
        'texture': '%s 256x256 %s' % (tex, fmt.upper()),
        'KFM': '', 'bAnimated': 0,
        'axes': '+x east, +y north, +z up; origin = lot centre at ground level',
    })
    if mode == 'full':
        landmark.finish(name, parts, {tex: (A.img if fmt == 'dxt5' else A.img[..., :3], fmt)}, terrain=list(terrains),
                        refs=(), out_root=OUT_R12, notes=notes + '\ntriangles %s' % tris, meta=meta)
        sizes = dict((f, os.path.getsize(os.path.join(d, f))) for f in (name + '.nif', tex))
        meta['files_bytes'] = sizes
        meta['model_bytes_total'] = sum(sizes.values())
        json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
        previews(name, lsys)
        previews_sides(name, lsys)
        review(name, lsys, neighbours=neighbours or ('great_pyramid', 'stonehenge', 'eiffel_tower'))
    else:
        tk.save(A.img if fmt == 'dxt5' else A.img[..., :3], os.path.join(d, tex), fmt)
        nifkit.write(os.path.join(d, name + '.nif'), parts)
        previews(name, lsys)
        previews_sides(name, lsys)
    print('triangles per part:', tris, 'total', sum(tris.values()))
    print('solid bounds: x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f; lot %s %gx%g' % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], lsys, lw, ld))
    return d


def main(name, B, A, spec, meta, notes, **kw):
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    return finish(name, B, A, spec, meta, notes, mode=mode, **kw)
