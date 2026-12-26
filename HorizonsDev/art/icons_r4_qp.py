"""Horizons round 4 "Curiosities", painter QP: nine travelling troupes (unit buttons, jade frame) and the
"Perform" mission button (violet frame).

Each troupe has its own era, instrument, costume and colour key, so that the nine buttons tell apart at a glance:

    hz_bone_flute_band   night blue + campfire orange, cave mouth, white bone flute, a curious mammoth
    hz_epic_singers      red-ochre firelit hall, bald old singer with a white beard and a wooden lyre, a weeping listener
    hz_thespian_wagon    Greek noon: sky blue, white walls, terracotta, olive; ox-cart stage, tragic and comic masks
    hz_troubadours       violet dusk, castle balcony with a lady and a rose, green troubadour with a lute, red juggled balls
    hz_commedia_troupe   sunny piazza, trestle stage, harlequin diamonds, slapstick, Pantalone leaping in surprise
    hz_circus_caravan    red-and-gold big top, white horse with a standing rider, ringmaster cracking his whip in the air
    hz_touring_band      purple night, white and magenta beams, jumping guitarist, drummer, amp stacks, crowd hands
    hz_hologram_revue    black and electric blue, a singer made of light, glass pane, projector, a stagehand with a lamp
    hz_zero_g_acrobats   green habitat interior seen along the spin axis, two silver acrobats, five floating balls
    hz_perform           two gold masks (laughing, weeping) on a red velvet curtain in a round spotlight
    hz_perform_auto      the same with a round badge of two chasing gold arrows ("Automate Tour", added 2026-11-12)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_scenery as KS

XL, XR = XMIN - 0.06, XMAX + 0.06
SKIN = '#d6a070'


# ====================================================================== helpers
def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def bez3(p0, p1, p2, p3, n=24):
    out = []
    for t in np.linspace(0, 1, n):
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def taper(pts, w0, w1, soft=0.6):
    """Stroke along a polyline whose width runs from w0 at the start to w1 at the end (round joints)."""
    im, d = _P._new()
    n = len(pts)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = L[-1] or 1.0
    Wd = [w0 + (w1 - w0) * L[i] / tot for i in range(n)]
    P = _P._p(pts)
    for i in range(n):
        r = Wd[i] * U / 2.0
        x, y = P[i]
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        if i:
            (xa, ya), (xb, yb) = P[i - 1], P[i]
            dx, dy = xb - xa, yb - ya
            l = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / l, dx / l
            ra = Wd[i - 1] * U / 2.0
            d.polygon([(xa + nx * ra, ya + ny * ra), (xb + nx * r, yb + ny * r), (xb - nx * r, yb - ny * r),
                       (xa - nx * ra, ya - ny * ra)], fill=255)
    return _P._arr(im, soft)


def D(cv, m, col, bevel=0.006, gloss=0.2, **kw):
    """Detail sitting ON another shape: no shadow, no outline unless asked."""
    kw.setdefault('shadow', 0)
    kw.setdefault('outline', 0)
    cv.shape(m, col, bevel=bevel, gloss=gloss, **kw)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007, gloss=0.3):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow, gloss=gloss)


def limb(cv, pts, w, col, sh=0.15, gloss=0.15, ol=0.5):
    cv.shape(line(pts, w), col, bevel=max(0.004, w * 0.3), gloss=gloss, shadow=sh, outline=ol, ow=0.006,
             sh_off=(0.006, 0.01), sh_blur=0.012)


def hand(cv, x, y, r, col, ol=0.45):
    cv.shape(ell(x, y, r), col, bevel=r * 0.5, gloss=0.2, shadow=0.1, outline=ol, ow=0.005)


def lightpool(cv, x, y, r, col, a=0.35):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, np.clip(1 - d / r, 0, 1) ** 2 * a)


def texture(cv, amt=0.15, scale=7):
    n = noise(cv.rng, scale, 3)
    cv.img = np.clip(cv.img * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def ground(cv, y, col, tex=0.25, scale=14):
    g = vgrad(lighten(col, 0.12), darken(col, 0.38), y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - tex / 2 + tex * n[..., None]), 0, 1), band(y, 1.06, 1.0))


def ground(cv, y, col, tex=0.25, scale=14):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, lighten(col, 0.14), darken(col, 0.38), tex, scale)


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))


def sky2(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35):  # noqa: F811  (December 2026: the older one above stays as reference)
    KS.free_sky(cv, top, bottom, cl=cl, horizon=horizon, clouds=clouds)


def torso_m(n, p, wn, wp):
    dx, dy = p[0] - n[0], p[1] - n[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    q = poly([(n[0] + px * wn / 2, n[1] + py * wn / 2), (p[0] + px * wp / 2, p[1] + py * wp / 2),
              (p[0] - px * wp / 2, p[1] - py * wp / 2), (n[0] - px * wn / 2, n[1] - py * wn / 2)])
    caps = union(ell(n[0], n[1], wn / 2, wn * 0.32), ell(p[0], p[1], wp / 2, wp * 0.3))
    deg = math.degrees(math.atan2(dx, dy))
    if abs(deg) > 4:
        caps = union(rot(ell(n[0], n[1], wn / 2, wn * 0.32), deg, n[0], n[1]), rot(ell(p[0], p[1], wp / 2, wp * 0.3), deg, p[0], p[1]))
    return union(q, caps)


def fig(cv, P, s, top, legc=None, armc=None, skin=SKIN, feet='#2a2018', bk=0.25, mid=None, hands=True, tw=0.2,
        head=True, glove=None, aw=0.068, lw=0.09, before=None):
    """Stylised jointed figure of height ~s.  P: 'h' head centre, 'n' neck, 'p' pelvis, 'a1'/'a2' [elbow, hand] of the
    near / far arm (optional 'a1s'/'a2s' shoulder points), 'l1'/'l2' [knee, foot] of the near / far leg, 'dir' facing.
    Colours may be '#rrggbb' or H x W x 3 fields.  Order: far arm, far leg, before(), torso, near leg, head, mid(),
    near arm."""
    legc = legc if legc is not None else darken(top, 0.3)
    armc = armc if armc is not None else top
    glove = glove or skin
    aw, lw = s * aw, s * lw
    n, p = P['n'], P['p']
    d = P.get('dir', 1)
    shp = (n[0], n[1] + s * 0.04)

    def arm(key, dk):
        pts = [P.get(key + 's', shp)] + list(P[key])
        limb(cv, pts, aw, darken(armc, dk))
        if hands:
            hx, hy = pts[-1]
            cv.shape(ell(hx, hy, aw * 0.62), darken(glove, dk * 0.5), bevel=aw * 0.3, shadow=0.1, outline=0.45, ow=0.005)

    def leg(key, dk):
        pts = [p] + list(P[key])
        limb(cv, pts, lw, darken(legc, dk))
        if feet:
            fx, fy = pts[-1]
            dd = P.get(key + 'd', d)
            cv.shape(ell(fx + dd * lw * 0.35, fy - lw * 0.1, lw * 0.75, lw * 0.42), darken(feet, dk * 0.5), bevel=lw * 0.2,
                     shadow=0.15, outline=0.45, ow=0.005)

    if 'a2' in P:
        arm('a2', bk)
    if 'l2' in P:
        leg('l2', bk)
    if before is not None:
        before()
    cv.shape(torso_m(n, p, s * tw, s * tw * 0.8), top, bevel=s * tw * 0.3, gloss=0.2, shadow=0.2, outline=0.5, ow=0.006)
    if 'l1' in P:
        leg('l1', 0.0)
    if head:
        hx, hy = P['h']
        cv.shape(ell(hx, hy, s * 0.072, s * 0.082), skin, bevel=s * 0.04, gloss=0.2, shadow=0.15, outline=0.5, ow=0.006)
    if mid is not None:
        mid()
    if 'a1' in P:
        arm('a1', 0.0)


from kit_people import fig                  # noqa: E402,F401,F811  (December 2026: better figures with the same joints and arguments; the older one above stays as reference)


def pose(Pl, ang, k, anchor, at):
    """Place a pose drawn in local units: scale by k, rotate CLOCKWISE on screen by ang degrees about the local point
    `anchor`, and move that point to `at`."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)

    def tr(q):
        x, y = (q[0] - anchor[0]) * k, (q[1] - anchor[1]) * k
        return (at[0] + x * ca - y * sa, at[1] + x * sa + y * ca)
    out = {}
    for key, v in Pl.items():
        if isinstance(v, (int, float)):
            out[key] = v
        elif isinstance(v, tuple):
            out[key] = tr(v)
        else:
            out[key] = [tr(q) for q in v]
    return out


def stage_mask(cv, cx, cy, s, kind, col, ang=0.0, hole='#1e0c06', sh=0.35, ol=0.6, gloss=0.55, brows=True):
    """Greek theatre mask, s = half its height.  kind 'comic' (laughing eyes, wide grin) or 'tragic' (sad slanted eyes,
    open down-turned mouth).  ang tilts it (degrees, counter-clockwise like paint.rot)."""
    R = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    face = union(ell(cx, cy - s * 0.16, s * 0.80, s * 0.70), ell(cx, cy + s * 0.24, s * 0.58, s * 0.70))
    cv.shape(R(face), col, bevel=s * 0.3, depth=1.3, gloss=gloss, shadow=sh, outline=ol, ow=0.007)
    w = max(0.014, s * 0.11)
    ex, ey = s * 0.34, cy - s * 0.08
    feat, br = Z(), Z()
    if kind == 'comic':
        for sx in (-1, 1):
            x = cx + sx * ex
            feat = union(feat, arc(x, ey + s * 0.07, s * 0.17, s * 0.13, 195, 345, w))
            br = union(br, arc(x, ey - s * 0.13, s * 0.20, s * 0.12, 200, 340, w * 0.7))
        feat = union(feat, ell(cx, cy + s * 0.27, s * 0.46, s * 0.36) * band(cy + s * 0.27, 3.0))
        cheeks = union(ell(cx - s * 0.36, cy + s * 0.20, s * 0.16, s * 0.12), ell(cx + s * 0.36, cy + s * 0.20, s * 0.16, s * 0.12))
        cv.add('#ffffff', R(cheeks) * 0.18)
    else:
        for sx in (-1, 1):
            x = cx + sx * ex
            feat = union(feat, line([(x - sx * s * 0.15, ey - s * 0.03), (x + sx * s * 0.15, ey + s * 0.08)], w * 1.25))
            br = union(br, line([(x - sx * s * 0.17, ey - s * 0.22), (x + sx * s * 0.17, ey - s * 0.09)], w * 0.7))
        feat = union(feat, ell(cx, cy + s * 0.58, s * 0.31, s * 0.28) * band(-3.0, cy + s * 0.58))
    if brows:
        cv.mul(R(br), 0.38)
    cv.shape(R(feat), hole, bevel=0.004, depth=-1.0, shadow=0, gloss=0, outline=0.2, ow=0.004)


# ====================================================================== 1  Bone-Flute Band (Prehistoric)
def mammoth(cv, cx, cy, s, d=1, fur='#4a321e', warm='#e08a48'):
    """Woolly mammoth peering in from a picture edge (d = +1 looks right).  (cx, cy) = centre of the high skull dome,
    s = head size (dome to chin).  The side towards the fire is warm."""
    def P_(pts):
        return [(cx + d * a * s, cy + b * s) for a, b in pts]
    x0, x1 = cx - 0.7 * s, cx + 0.7 * s
    dark, lit = darken(fur, 0.5), mix(fur, warm, 0.5)
    furc = hgrad(dark, lit, x0, x1) if d > 0 else hgrad(lit, dark, x0, x1)
    hump = ell(cx - d * 0.62 * s, cy + 0.12 * s, 0.70 * s, 0.62 * s)
    dome = ell(cx, cy - 0.02 * s, 0.40 * s, 0.46 * s)
    face = poly(P_([(-0.30, -0.10), (0.18, -0.32), (0.40, -0.05), (0.45, 0.30), (0.32, 0.58), (-0.05, 0.64), (-0.40, 0.45)]))
    fringe = poly(P_([(-0.42, 0.40), (-0.34, 0.80), (-0.24, 0.62), (-0.16, 0.86), (-0.06, 0.64), (0.04, 0.82), (0.14, 0.58)]))
    head = union(hump, dome, face, fringe)
    cv.shape(head, furc, bevel=0.03, gloss=0.08, shadow=0.35, outline=0.45)
    n = noise(cv.rng, 34, 2)
    cv.mul(head * np.clip((n - 0.5) * 3.0, 0, 1), 0.3)
    cv.shape(ell(cx - d * 0.24 * s, cy + 0.14 * s, 0.12 * s, 0.17 * s), darken(fur, 0.35), bevel=0.012, gloss=0.05,
             shadow=0.15, outline=0.35)
    trunk = taper(bez3(*P_([(0.32, 0.30), (0.48, 0.72), (0.30, 1.02), (0.54, 1.18)]), n=22), 0.24 * s, 0.09 * s)
    cv.shape(trunk, furc, bevel=0.025, gloss=0.1, shadow=0.3, outline=0.45)
    cv.mul(trunk * lines([tuple(P_([(0.26, 0.55 + k * 0.12), (0.52, 0.52 + k * 0.12)])) for k in range(4)], 0.006), 0.35)
    tusk = taper(bez3(*P_([(0.28, 0.48), (0.34, 0.94), (0.72, 1.02), (0.80, 0.68)]), n=24), 0.11 * s, 0.035 * s)
    cv.shape(tusk, vgrad('#fff8e6', '#c8b48a', cy + 0.4 * s, cy + 1.1 * s), bevel=0.02, gloss=0.6, shadow=0.35, outline=0.55)
    ex, ey = cx + d * 0.20 * s, cy + 0.07 * s
    cv.shape(arc(ex, ey - 0.03 * s, 0.10 * s, 0.08 * s, 195, 335, 0.035 * s), darken(fur, 0.55), bevel=0.004, gloss=0.1,
             shadow=0, outline=0.3)
    cv.shape(ell(ex, ey, 0.075 * s, 0.065 * s), '#f2e8d4', bevel=0.008, gloss=0.3, shadow=0, outline=0.6, ow=0.005)
    D(cv, ell(ex + d * 0.028 * s, ey + 0.01 * s, 0.042 * s), '#1a0e08')
    cv.add('#ffffff', ell(ex + d * 0.04 * s, ey - 0.012 * s, 0.015 * s, soft=1.0))


def shaggy(cv, hx, hy, r, col, d=1):
    """Wild Ice-Age hair on a head of radius ~r at (hx, hy); d = facing (0 = towards the viewer)."""
    m = union(star(hx - d * r * 0.2, hy - r * 0.35, r * 1.08, n=7, inner=0.7, rot=0.3), ell(hx - d * r * 0.5, hy + r * 0.15, r * 0.55, r * 0.85))
    if d == 0:
        m = sub(m, ell(hx, hy + r * 0.35, r * 0.72, r * 0.68))
    else:
        m = sub(m, ell(hx + d * r * 0.3, hy + r * 0.35, r * 0.75, r * 0.68))
    cv.shape(m, col, bevel=r * 0.3, gloss=0.15, shadow=0.1, outline=0.5, ow=0.005)


def fur_skirt(cv, px, py, w, h, col, n=4):
    pts = [(px - w * 0.5, py - h * 0.2), (px + w * 0.5, py - h * 0.2)]
    for i in range(2 * n + 1):
        t = 1 - i / (2.0 * n)
        pts.append((px - w * 0.56 + w * 1.12 * t, py + h * (1.0 if i % 2 == 0 else 0.66)))
    cv.shape(poly(pts), col, bevel=0.012, gloss=0.1, shadow=0.2, outline=0.5, ow=0.006)


def hz_bone_flute_band():
    cv = Canvas(8401)
    fx, fy = 0.54, 0.935
    # outside the cave mouth: deep blue night over a moonlit steppe
    cv.fill(vgrad('#040822', '#2c427c', 0.0, 0.70))
    K.stars(cv, 60, region=lambda x, y: y < 0.52)
    K.hills(cv, 0.64, '#1e2a54', amp=0.03, seed_scale=4)
    ground(cv, 0.68, '#55668e', tex=0.15)
    # a woolly mammoth peers in from the dark left edge
    mammoth(cv, 0.10, 0.31, 0.29, d=1, fur='#5e3e24', warm='#f09a50')
    # cave rock: an overhang across the top and a wall on the right
    rockm = poly([(XL, -0.1), (XR, -0.1), (XR, 1.1), (0.93, 1.1), (0.935, 0.84), (0.915, 0.62), (0.875, 0.42),
                  (0.80, 0.26), (0.67, 0.165), (0.50, 0.13), (0.32, 0.125), (0.16, 0.10), (XL, 0.07)], soft=1.0)
    n = noise(cv.rng, 8, 3)
    rc = np.clip(vgrad('#6e5646', '#3a2a22', 0.0, 0.9) * (0.7 + 0.6 * n[..., None]), 0, 1)
    cv.shape(rockm, rc, bevel=0.05, depth=1.3, gloss=0.08, shadow=0.55, outline=0.45, sh_off=(0.0, 0.03), sh_blur=0.03)
    ground(cv, 0.82, '#5e3c22', tex=0.3)
    lightpool(cv, fx, fy - 0.10, 0.85, '#ff8a2a', 0.55)
    for x in (0.42, 0.48, 0.60, 0.66):
        cv.shape(ell(x, 0.945, 0.035, 0.022), '#6a5a50', bevel=0.012, gloss=0.2, shadow=0.25)
    for (a, b) in (((0.45, 0.955), (0.63, 0.915)), ((0.46, 0.915), (0.64, 0.96))):
        cv.shape(line([a, b], 0.03), '#5a3418', bevel=0.01, gloss=0.2, shadow=0.25, outline=0.5)
    fur1, fur2, fur3 = '#8a5a32', '#6e4a2e', '#9a6c3c'
    skin, hair = '#c47c4c', '#24140c'
    # the dancer, behind the fire, both arms raised
    Pd = dict(h=(0.575, 0.375), n=(0.575, 0.43), p=(0.58, 0.615), dir=1,
              a2s=(0.545, 0.455), a1s=(0.61, 0.455),
              a2=[(0.50, 0.385), (0.49, 0.295)], a1=[(0.655, 0.38), (0.675, 0.29)],
              l2=[(0.535, 0.71), (0.525, 0.80)], l1=[(0.64, 0.69), (0.665, 0.775)])

    def dmid():
        fur_skirt(cv, 0.58, 0.61, 0.12, 0.075, fur2)
        shaggy(cv, 0.575, 0.375, 0.038, hair, d=0)
        D(cv, ells([(0.555 + k * 0.01, 0.462 + abs(k - 2) * -0.002, 0.005, 0.005) for k in range(5)]), '#f0e6cc', outline=0.3)
    fig(cv, Pd, 0.46, fur2, legc=skin, armc=skin, skin=skin, feet='#4a3020', mid=dmid, tw=0.22)
    # the flute player on the left: a long white bone flute held down and forward from the mouth
    Pf = dict(h=(0.40, 0.47), n=(0.395, 0.53), p=(0.38, 0.71), dir=1,
              a2=[(0.46, 0.60), (0.495, 0.55)], a1=[(0.435, 0.645), (0.53, 0.585)],
              l2=[(0.34, 0.80), (0.33, 0.91)], l1=[(0.42, 0.80), (0.44, 0.91)])

    def fmid():
        fur_skirt(cv, 0.38, 0.70, 0.13, 0.08, fur1)
        cv.shape(ell(0.39, 0.545, 0.05, 0.02), lighten(fur1, 0.25), bevel=0.008, gloss=0.1, shadow=0.1, outline=0.4)
        shaggy(cv, 0.40, 0.47, 0.042, hair, d=1)
        fl = line([(0.435, 0.49), (0.605, 0.66)], 0.03)
        cv.glow(fl, '#fff0d0', 0.02, 0.35)
        cv.shape(fl, vgrad('#ffffff', '#e0d4bc', 0.49, 0.66), bevel=0.01, gloss=0.7, shadow=0.35, outline=0.7)
        for t in (0.62, 0.72, 0.82):
            D(cv, ell(0.435 + 0.17 * t, 0.49 + 0.17 * t, 0.006), '#3a2a20')
    fig(cv, Pf, 0.50, fur1, legc=skin, armc=skin, skin=skin, feet='#4a3020', mid=fmid)
    # the drummer on the right with a round hide frame drum and a bone beater
    Pr = dict(h=(0.775, 0.47), n=(0.78, 0.53), p=(0.79, 0.71), dir=-1,
              a2=[(0.73, 0.63), (0.70, 0.60)], a1=[(0.85, 0.50), (0.83, 0.41)],
              l1=[(0.755, 0.80), (0.745, 0.91)], l2=[(0.825, 0.80), (0.845, 0.91)])

    def rmid():
        fur_skirt(cv, 0.79, 0.70, 0.13, 0.08, fur3)
        shaggy(cv, 0.775, 0.47, 0.042, hair, d=-1)
        cv.shape(ell(0.672, 0.575, 0.064, 0.09), '#6a3e1e', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
        cv.shape(ell(0.672, 0.575, 0.052, 0.077), vgrad('#ecc68a', '#b07a44', 0.5, 0.66), bevel=0.02, depth=0.8, gloss=0.3,
                 shadow=0, outline=0.3)
        D(cv, ells([(0.672 + 0.022 * math.cos(a), 0.575 + 0.032 * math.sin(a), 0.006, 0.007) for a in np.arange(0, 6.28, 1.05)]),
          '#8a3a1c')
        thin(cv, line([(0.83, 0.41), (0.745, 0.44)], 0.014), '#efe4cc')
        cv.shape(ell(0.742, 0.441, 0.018), '#efe4cc', bevel=0.008, gloss=0.5, shadow=0.15, outline=0.5)
    fig(cv, Pr, 0.50, fur3, legc=skin, armc=skin, skin=skin, feet='#4a3020', mid=rmid)
    K.flame(cv, fx, fy, 0.20)
    lightpool(cv, fx, fy - 0.15, 0.50, '#ffb050', 0.28)
    return fin(cv, 'jade')


# ====================================================================== 2  Epic Singers (Ancient)
def lyre(cv, cx, base, h, ang=0.0, wood='#a0602a', shell='#5a3c22', strings='#fbeec8'):
    """Ancient lyre standing on its sound box: tortoise-shell bowl, two curved arms, yoke and five strings.
    (cx, base) = bottom of the bowl, h = height; ang tilts it (degrees, counter-clockwise)."""
    R = (lambda m: rot(m, ang, cx, base)) if ang else (lambda m: m)
    arms = Z()
    for sx in (-1, 1):
        arms = union(arms, taper(bez3((cx + sx * h * 0.13, base - h * 0.20), (cx + sx * h * 0.32, base - h * 0.48),
                                      (cx + sx * h * 0.15, base - h * 0.76), (cx + sx * h * 0.30, base - h * 1.0), n=18),
                                 h * 0.09, h * 0.05))
    cv.shape(R(arms), wood, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(R(line([(cx - h * 0.27, base - h * 0.84), (cx + h * 0.27, base - h * 0.84)], h * 0.065)), darken(wood, 0.12),
             bevel=0.01, gloss=0.4, shadow=0.25, outline=0.6)
    bowl = ell(cx, base - h * 0.13, h * 0.25, h * 0.15)
    cv.shape(R(bowl), shell, bevel=0.02, gloss=0.5, shadow=0.35, outline=0.6)
    cv.mul(R(bowl * lines([((cx - h * 0.2 + k * h * 0.1, base - h * 0.26), (cx - h * 0.16 + k * h * 0.1, base - h * 0.01)) for k in range(5)],
                          0.006)), 0.3)
    cv.shape(R(rect(cx - h * 0.14, base - h * 0.215, cx + h * 0.14, base - h * 0.18)), '#d8b070', bevel=0.004, gloss=0.4,
             shadow=0, outline=0.45)
    st = lines([((cx + (k - 2) * h * 0.05, base - h * 0.20), (cx + (k - 2) * h * 0.07, base - h * 0.84)) for k in range(5)],
               max(0.0065, h * 0.017))
    cv.over(strings, R(st) * 0.95)


def drop_m(cx, cy, s, ang=0.0):
    """A tear drop (point up) tilted by ang degrees (counter-clockwise)."""
    m = union(ell(cx, cy + s * 0.18, s * 0.30), poly([(cx - s * 0.25, cy + s * 0.04), (cx, cy - s * 0.50), (cx + s * 0.25, cy + s * 0.04)], soft=1.2))
    return rot(m, ang, cx, cy) if ang else m


def hz_epic_singers():
    cv = Canvas(8402)
    cv.fill(vgrad('#6e2c16', '#2c0e06', 0.0, 0.86))
    texture(cv, 0.28, 5)
    cv.mul(lines([((x, 0.0), (x, 0.86)) for x in np.arange(XMIN + 0.03, XMAX, 0.11)], 0.006), 0.25)
    cv.shape(band(-0.1, 0.075), vgrad('#4a2410', '#2a1006', 0.0, 0.075), bevel=0.012, gloss=0.1, shadow=0.5, outline=0.4)
    # the torch on the back wall lights the hall from the upper left
    lightpool(cv, 0.15, 0.30, 0.95, '#ff9440', 0.55)
    thin(cv, line([(0.155, 0.36), (0.135, 0.50)], 0.024), '#3a2414')
    cv.shape(rect(0.115, 0.35, 0.19, 0.375), '#2e2a28', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    K.flame(cv, 0.155, 0.36, 0.13)
    ground(cv, 0.86, '#40200e', tex=0.3)
    lightpool(cv, 0.40, 0.55, 0.55, '#ffb060', 0.18)
    skin, robe, white = '#c98a5c', '#c8902e', '#f4f0e4'
    # the old singer on his stool
    thin(cv, lines([((0.20, 0.66), (0.18, 0.885)), ((0.37, 0.66), (0.39, 0.885))], 0.022), '#5a3418')
    cv.shape(rrect(0.165, 0.625, 0.405, 0.67, 0.012), '#7a4620', bevel=0.01, gloss=0.3, shadow=0.3)
    limb(cv, [(0.37, 0.41), (0.45, 0.47), (0.485, 0.40)], 0.042, darken(robe, 0.3))
    hand(cv, 0.488, 0.398, 0.022, darken(skin, 0.2))
    body = poly([(0.25, 0.37), (0.40, 0.355), (0.445, 0.53), (0.575, 0.565), (0.595, 0.865), (0.455, 0.88), (0.44, 0.70),
                 (0.215, 0.695), (0.20, 0.52)])
    cv.shape(body, vgrad(lighten(robe, 0.12), darken(robe, 0.25), 0.36, 0.88), bevel=0.03, gloss=0.2, shadow=0.35)
    cv.mul(lines([((0.30, 0.42), (0.27, 0.68)), ((0.50, 0.60), (0.49, 0.86)), ((0.54, 0.60), (0.555, 0.86))], 0.006) * body, 0.3)
    D(cv, band(0.835, 0.875) * body, '#8a2618', bevel=0.004)
    cv.shape(ell(0.535, 0.885, 0.05, 0.022), '#4a2a14', bevel=0.008, gloss=0.2, shadow=0.2, outline=0.5)
    # head: bald crown, white hair and a long white beard; eyes shut, mouth wide open in song
    cv.shape(ell(0.335, 0.27, 0.072, 0.082), skin, bevel=0.035, gloss=0.45, shadow=0.2, outline=0.55)
    cv.shape(ell(0.283, 0.29, 0.03, 0.05), white, bevel=0.012, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(ell(0.302, 0.283, 0.012, 0.02), darken(skin, 0.15), bevel=0.006, gloss=0.1, shadow=0, outline=0.35)
    beard = poly([(0.285, 0.30), (0.40, 0.305), (0.415, 0.37), (0.395, 0.46), (0.35, 0.54), (0.315, 0.46), (0.28, 0.37)], soft=1.0)
    cv.shape(beard, vgrad('#ffffff', '#d8d0c4', 0.30, 0.54), bevel=0.02, gloss=0.3, shadow=0.25, outline=0.5)
    cv.mul(beard * lines([((0.31 + k * 0.02, 0.37), (0.325 + k * 0.012, 0.50)) for k in range(4)], 0.005), 0.2)
    cv.shape(ell(0.372, 0.345, 0.026, 0.033), '#2a0806', bevel=0.006, depth=-1.0, gloss=0, shadow=0, outline=0.45)
    D(cv, ell(0.372, 0.365, 0.016, 0.01), '#b03a2a')
    cv.shape(union(ell(0.352, 0.312, 0.026, 0.012), ell(0.392, 0.312, 0.022, 0.011)), white, bevel=0.006, gloss=0.3, shadow=0,
             outline=0.35)
    cv.shape(ell(0.405, 0.285, 0.016, 0.02), darken(skin, 0.08), bevel=0.01, gloss=0.3, shadow=0, outline=0.4)
    for (x, r) in ((0.345, 0.017), (0.39, 0.014)):
        D(cv, arc(x, 0.255, r, r * 0.6, 15, 165, 0.0075), '#2a1208')
        D(cv, ell(x, 0.236, r * 1.15, 0.008), white, outline=0.3)
    # his lyre, upright on the knee, and the plucking hand
    lyre(cv, 0.56, 0.60, 0.37, ang=-8)
    limb(cv, [(0.30, 0.42), (0.36, 0.56), (0.505, 0.505)], 0.046, robe)
    hand(cv, 0.51, 0.503, 0.024, skin)
    # the listeners' bench
    cv.shape(rect(0.635, 0.70, XR, 0.74), '#6a3a18', bevel=0.01, gloss=0.25, shadow=0.35)
    thin(cv, lines([((0.66, 0.74), (0.655, 0.88)), ((0.935, 0.74), (0.94, 0.88))], 0.02), '#4a2810')
    # rapt listener behind, chin on his fist
    olive = '#7a6a30'
    cv.shape(poly([(0.80, 0.71), (0.815, 0.52), (0.86, 0.47), (0.93, 0.50), (0.96, 0.71)]), vgrad(olive, darken(olive, 0.3), 0.47, 0.71),
             bevel=0.025, gloss=0.15, shadow=0.35)
    cv.shape(ell(0.845, 0.42, 0.045, 0.05), skin, bevel=0.022, gloss=0.25, shadow=0.2, outline=0.5)
    cv.shape(ell(0.852, 0.392, 0.047, 0.03) * band(0, 0.405), '#3a2214', bevel=0.01, gloss=0.2, shadow=0, outline=0.4)
    for x in (0.825, 0.857):
        D(cv, ell(x, 0.418, 0.011, 0.012), '#f6f2ea', outline=0.4)
        D(cv, ell(x - 0.004, 0.419, 0.006), '#1a0c06')
    limb(cv, [(0.90, 0.58), (0.86, 0.53), (0.84, 0.475)], 0.034, darken(olive, 0.1))
    hand(cv, 0.84, 0.47, 0.02, skin)
    # weeping listener in front, face buried in his red cloak
    red = '#a8301c'
    cv.shape(poly([(0.655, 0.72), (0.66, 0.58), (0.70, 0.505), (0.77, 0.49), (0.83, 0.55), (0.85, 0.72)]),
             vgrad(lighten(red, 0.12), darken(red, 0.3), 0.49, 0.72), bevel=0.03, gloss=0.2, shadow=0.35)
    cv.shape(ell(0.705, 0.465, 0.042, 0.046), skin, bevel=0.02, gloss=0.2, shadow=0.2, outline=0.5)
    cv.shape(ell(0.715, 0.445, 0.044, 0.032) * band(0, 0.46), '#5a3418', bevel=0.01, gloss=0.2, shadow=0, outline=0.4)
    limb(cv, [(0.79, 0.57), (0.72, 0.575), (0.685, 0.50)], 0.05, lighten(red, 0.05))
    cv.shape(poly([(0.655, 0.44), (0.70, 0.455), (0.71, 0.53), (0.665, 0.53)]), lighten(red, 0.1), bevel=0.012, gloss=0.2,
             shadow=0.2, outline=0.5)
    hand(cv, 0.686, 0.49, 0.022, skin)
    for (x, y, s, a) in ((0.632, 0.425, 0.046, 30), (0.612, 0.505, 0.04, 55), (0.638, 0.345, 0.036, 10)):
        m = drop_m(x, y, s, a)
        cv.shape(m, '#8fd4ff', bevel=0.01, gloss=0.8, shadow=0.15, outline=0.55, ow=0.005)
        cv.add('#ffffff', ell(x - s * 0.08, y + s * 0.08, s * 0.08, soft=1.0) * 0.8)
    return fin(cv, 'jade')


# ====================================================================== 3  Thespian Wagon (Classical)
def spoked_wheel(cv, cx, cy, r, col='#6a4020', n=2):
    sp = Z()
    for i in range(n):
        a = math.pi * i / n + 0.35
        sp = union(sp, line([(cx - r * 0.8 * math.cos(a), cy - r * 0.8 * math.sin(a)), (cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a))],
                            r * 0.17))
    cv.shape(sp, darken(col, 0.15), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(ring(cx, cy, r * 0.87, r * 0.87, r * 0.25), col, bevel=0.014, gloss=0.3, shadow=0.35, outline=0.55)
    cv.shape(ell(cx, cy, r * 0.22), darken(col, 0.3), bevel=0.01, gloss=0.4, shadow=0.2, outline=0.5)


def hz_thespian_wagon():
    cv = Canvas(8403)
    sky2(cv, '#2a74d0', '#d4ecf8', '#ffffff', horizon=0.60, clouds=0.22)
    K.hills(cv, 0.50, '#a0aa6a', amp=0.03, seed_scale=3)
    # white village houses with terracotta roofs
    roofc = '#c8582c'
    for (x0, x1, top) in ((-0.02, 0.17, 0.44), (0.62, 0.80, 0.40), (0.78, 1.02, 0.46)):
        cv.shape(rect(x0, top, x1, 0.61), vgrad('#ffffff', '#d8d0c0', top, 0.61), bevel=0.012, gloss=0.2, shadow=0.3, outline=0.4)
        cv.shape(poly([(x0 - 0.015, top + 0.005), ((x0 + x1) / 2, top - 0.06), (x1 + 0.015, top + 0.005)]), roofc, bevel=0.012,
                 gloss=0.2, shadow=0.25, outline=0.45)
        for k in range(2):
            wx = x0 + (x1 - x0) * (0.25 + 0.4 * k)
            D(cv, rect(wx, top + 0.06, wx + 0.035, top + 0.10), '#2a5aa0', outline=0.35)
    K.tree(cv, 0.10, 0.62, 0.30, kind='round', leaf='#7a8c4a', trunk='#6a5a48')
    ground(cv, 0.60, '#e8d09a', tex=0.18)
    cv.mul(lines([((XL, y), (XR, y)) for y in (0.70, 0.80, 0.92)], 0.004), 0.15)
    wood, dark = '#9a6232', '#5a3418'
    # the draught pole and yoke, the ox unhitched for the show
    thin(cv, line([(0.17, 0.69), (0.03, 0.72)], 0.024), dark)
    cv.shape(rrect(0.04, 0.70, 0.14, 0.725, 0.01), '#7a4a22', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5)
    # cart bed and wheels
    bed = rect(0.13, 0.64, 0.88, 0.71)
    cv.shape(bed, wood, bevel=0.012, gloss=0.25, shadow=0.45)
    cv.mul(lines([((x, 0.645), (x, 0.705)) for x in np.arange(0.21, 0.88, 0.085)], 0.005) * bed, 0.3)
    cv.shape(rect(0.12, 0.615, 0.89, 0.645), lighten(wood, 0.18), bevel=0.008, gloss=0.3, shadow=0.15)
    spoked_wheel(cv, 0.29, 0.775, 0.105, '#7a4a22')
    spoked_wheel(cv, 0.73, 0.775, 0.105, '#7a4a22')
    # curtain frame at the back of the cart, the cloth pulled aside at its left edge
    for x in (0.57, 0.865):
        thin(cv, line([(x, 0.62), (x, 0.165)], 0.018), dark)
    thin(cv, line([(0.555, 0.175), (0.88, 0.175)], 0.02), dark)
    cv.flat(poly([(0.578, 0.185), (0.67, 0.185), (0.655, 0.36), (0.675, 0.50), (0.60, 0.615), (0.578, 0.615)]), '#2a1a12', 0.95)
    cloth = poly([(0.64, 0.185), (0.86, 0.185), (0.86, 0.612), (0.615, 0.612), (0.678, 0.50), (0.66, 0.36)])
    folds = 0.82 + 0.18 * np.sin(XN * 115)
    cv.shape(cloth, np.clip(C('#7a8a30')[None, None, :] * folds[..., None], 0, 1), bevel=0.014, gloss=0.2, shadow=0.35)
    D(cv, band(0.565, 0.6) * cloth, '#c8582c')
    D(cv, band(0.20, 0.225) * cloth, '#c8582c')
    # the comic actor peeking out from behind the curtain
    stage_mask(cv, 0.612, 0.335, 0.09, 'comic', vgrad('#ffe08a', '#d8a040', 0.26, 0.42), ang=-12)
    hand(cv, 0.665, 0.43, 0.022, '#d8986a')
    # the tragic actor, arms flung wide, in a long terracotta robe and a white mask
    tunic = '#b84a2a'
    for pts in ([(0.33, 0.335), (0.25, 0.285), (0.155, 0.25)], [(0.41, 0.335), (0.49, 0.28), (0.545, 0.215)]):
        limb(cv, pts, 0.042, tunic)
        hand(cv, pts[-1][0], pts[-1][1], 0.022, '#d8986a')
    robe = poly([(0.31, 0.305), (0.43, 0.305), (0.455, 0.45), (0.485, 0.62), (0.255, 0.62), (0.285, 0.45)])
    cv.shape(robe, vgrad(lighten(tunic, 0.12), darken(tunic, 0.22), 0.30, 0.62), bevel=0.03, gloss=0.2, shadow=0.35)
    cv.mul(lines([((0.34, 0.40), (0.31, 0.61)), ((0.37, 0.40), (0.37, 0.61)), ((0.40, 0.40), (0.43, 0.61))], 0.006) * robe, 0.3)
    D(cv, band(0.575, 0.605) * robe, '#f0d070')
    D(cv, rect(0.30, 0.40, 0.44, 0.42) * robe, '#f0d070')
    cv.shape(ell(0.37, 0.205, 0.075, 0.07), '#2a1a12', bevel=0.02, gloss=0.2, shadow=0.25, outline=0.5)
    stage_mask(cv, 0.37, 0.23, 0.09, 'tragic', vgrad('#ffffff', '#d8d4ca', 0.15, 0.32))
    return fin(cv, 'jade')


# ====================================================================== 4  Troubadours (Medieval)
def lute(cv, cx, cy, s, ang, sound='#e8b866', neck='#6a3c1c'):
    """Lute with its pear-shaped body centred at (cx, cy) and the neck pointing along ang (degrees counter-clockwise
    from +x); s = total length.  The pegbox is bent back."""
    R = lambda m: rot(m, ang, cx, cy)
    nk = rect(cx + s * 0.24, cy - s * 0.032, cx + s * 0.70, cy + s * 0.032)
    pb = poly([(cx + s * 0.68, cy - s * 0.045), (cx + s * 0.73, cy - s * 0.045), (cx + s * 0.86, cy + s * 0.10), (cx + s * 0.80, cy + s * 0.13),
               (cx + s * 0.67, cy + s * 0.035)])
    cv.shape(R(union(nk, pb)), neck, bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
    body = union(ell(cx, cy, s * 0.24, s * 0.20), poly([(cx + s * 0.08, cy - s * 0.17), (cx + s * 0.30, cy - s * 0.05), (cx + s * 0.30, cy + s * 0.05),
                                                       (cx + s * 0.08, cy + s * 0.17)]))
    cv.shape(R(body), vgrad(lighten(sound, 0.15), darken(sound, 0.2), cy - s * 0.2, cy + s * 0.2), bevel=0.02, gloss=0.4, shadow=0.35,
             outline=0.6)
    cv.shape(R(ell(cx + s * 0.06, cy, s * 0.06)), '#3a2010', bevel=0.004, depth=-1.0, gloss=0, shadow=0, outline=0.2)
    cv.shape(R(rect(cx - s * 0.15, cy - s * 0.07, cx - s * 0.12, cy + s * 0.07)), '#4a2a14', bevel=0.003, shadow=0, outline=0.3)
    st = lines([((cx - s * 0.135, cy + k * s * 0.016), (cx + s * 0.70, cy + k * s * 0.012)) for k in (-2, -1, 0, 1, 2)], 0.0045)
    cv.over('#f8f0d8', R(st) * 0.8)
    for k in range(3):
        D(cv, R(ell(cx + s * (0.72 + 0.045 * k), cy + s * (0.0 + 0.04 * k) - s * 0.05, s * 0.018)), '#2a1408')


def hz_troubadours():
    cv = Canvas(8404)
    sky2(cv, '#1e1248', '#d07a9c', '#f0b0c8', horizon=0.82, clouds=0.18)
    K.stars(cv, 28, region=lambda x, y: y < 0.3)
    K.hills(cv, 0.80, '#2e2048', amp=0.02, seed_scale=4)
    ground(cv, 0.84, '#3c2c4c', tex=0.2)
    # castle tower on the right with a warm window
    tower = rect(0.62, -0.1, XR, 0.86)
    cv.shape(tower, vgrad('#9c8aac', '#4a3a5a', 0.0, 0.86), bevel=0.02, gloss=0.1, shadow=0.45, outline=0.45)
    joints = union(lines([((0.62, y), (XR, y)) for y in np.arange(0.05, 0.86, 0.07)], 0.004),
                   lines([((0.66 + 0.09 * (i % 2) + 0.18 * j, 0.05 + 0.07 * i), (0.66 + 0.09 * (i % 2) + 0.18 * j, 0.12 + 0.07 * i))
                          for i in range(12) for j in range(3)], 0.004))
    cv.mul(joints * tower, 0.3)
    win = union(rect(0.71, 0.15, 0.84, 0.34), ell(0.775, 0.15, 0.065))
    cv.glow(win, '#ffb040', 0.07, 0.8)
    cv.shape(win, vgrad('#fff4c0', '#ffa030', 0.09, 0.34), bevel=0.008, depth=-1, gloss=0.2, shadow=0, outline=0.55)
    D(cv, rect(0.77, 0.09, 0.78, 0.34), '#3a2a30')
    lightpool(cv, 0.70, 0.28, 0.40, '#ffb060', 0.25)
    # the lady on the balcony: blue gown, pointed hennin with a veil, a red rose held out
    gown, veil = '#2a52c8', '#f4eef6'
    lx, ly = 0.515, 0.225
    cv.shape(poly([(lx + 0.02, ly - 0.03), (lx + 0.10, ly - 0.20), (lx + 0.13, ly - 0.17), (lx + 0.11, ly + 0.10), (lx + 0.06, ly + 0.12)]),
             veil, bevel=0.01, gloss=0.3, shadow=0.2, outline=0.4)
    cv.shape(poly([(lx - 0.065, 0.39), (lx - 0.05, 0.27), (lx + 0.045, 0.262), (lx + 0.075, 0.39)]), vgrad('#3a66e0', '#1a3088', 0.26, 0.39),
             bevel=0.02, gloss=0.3, shadow=0.3)
    cv.shape(ell(lx, ly, 0.033, 0.038), '#f0c8a8', bevel=0.016, gloss=0.25, shadow=0.15, outline=0.5)
    cv.shape(poly([(lx - 0.03, ly - 0.025), (lx + 0.032, ly - 0.032), (lx + 0.105, ly - 0.205)]), vgrad('#f8d8e8', '#c890b0', ly - 0.2, ly),
             bevel=0.01, gloss=0.5, shadow=0.2, outline=0.5)
    limb(cv, [(lx - 0.035, 0.285), (lx - 0.065, 0.325), (lx - 0.022, 0.318)], 0.024, gown)
    # the balcony: rail, balusters, slab and corbels
    cv.shape(union(rect(0.42, 0.32, 0.63, 0.335), lines([((x, 0.335), (x, 0.385)) for x in np.arange(0.435, 0.62, 0.032)], 0.012),
                   rect(0.41, 0.385, 0.63, 0.41)), vgrad('#b0a0c0', '#5a4a6a', 0.32, 0.41), bevel=0.008, gloss=0.2, shadow=0.35, outline=0.5)
    for x in (0.45, 0.53):
        cv.shape(poly([(x - 0.02, 0.41), (x + 0.02, 0.41), (x + 0.02, 0.43), (x + 0.008, 0.46)]), '#6a5a7a', bevel=0.006, gloss=0.1,
                 shadow=0.3, outline=0.45)
    thin(cv, line([(lx - 0.012, 0.285), (lx - 0.03, 0.318)], 0.007), '#3a9a3a', sh=0.1)
    cv.glow(ell(lx - 0.008, 0.282, 0.02), '#ff6070', 0.02, 0.45)
    cv.shape(union(ell(lx - 0.008, 0.284, 0.02), ell(lx - 0.008, 0.271, 0.013)), '#f02a48', bevel=0.01, gloss=0.6, shadow=0.2, outline=0.55)
    hand(cv, lx - 0.026, 0.316, 0.014, '#f0c8a8')
    # the troubadour in a green tunic, playing his lute up at the balcony
    green, hose = '#3a9a3a', '#b0302a'
    P = dict(h=(0.355, 0.42), n=(0.35, 0.48), p=(0.34, 0.68), dir=1,
             a2=[(0.43, 0.555), (0.495, 0.535)], l2=[(0.31, 0.78), (0.29, 0.89)], l1=[(0.38, 0.78), (0.40, 0.89)],
             a1=[(0.30, 0.59), (0.37, 0.635)])

    def tmid():
        cv.shape(poly([(0.29, 0.64), (0.40, 0.64), (0.43, 0.75), (0.26, 0.75)]), green, bevel=0.016, gloss=0.2, shadow=0.2, outline=0.5)
        D(cv, rect(0.29, 0.635, 0.405, 0.655), '#5a3418', outline=0.3)
        cv.shape(ell(0.323, 0.432, 0.018, 0.03), '#5a3418', bevel=0.008, gloss=0.2, shadow=0, outline=0.35)
        cv.shape(union(ell(0.352, 0.387, 0.052, 0.02), ell(0.35, 0.377, 0.038, 0.024)), '#3a2448', bevel=0.012, gloss=0.4, shadow=0.1,
                 outline=0.5)
        cv.shape(taper(bez((0.32, 0.38), (0.26, 0.355), (0.24, 0.305), 10), 0.022, 0.008), '#f6f2e8', bevel=0.006, gloss=0.4, shadow=0.1,
                 outline=0.45)
        D(cv, ell(0.37, 0.418, 0.006), '#2a1408')
        D(cv, arc(0.368, 0.44, 0.014, 0.008, 20, 160, 0.006), '#7a2a1a')
        lute(cv, 0.385, 0.62, 0.30, 38)
        hand(cv, 0.495, 0.535, 0.019, '#e0a87a')
    fig(cv, P, 0.52, green, legc=hose, skin='#e0a87a', feet='#2a1a14', mid=tmid)
    # the jongleur in parti-colour, juggling three red balls
    yel, blu = '#f0c030', '#2a5ac8'
    jx = 0.16
    split = (XN < jx)[..., None]
    pc = np.where(split, C(yel), C(blu)).astype(np.float32)
    pcl = np.where(split, C(blu), C(yel)).astype(np.float32)
    J = dict(h=(jx, 0.475), n=(jx, 0.53), p=(jx + 0.005, 0.70), a2s=(jx - 0.03, 0.555), a1s=(jx + 0.03, 0.555),
             a2=[(jx - 0.065, 0.52), (jx - 0.06, 0.45)], a1=[(jx + 0.065, 0.52), (jx + 0.055, 0.45)],
             l2=[(jx - 0.02, 0.79), (jx - 0.03, 0.89)], l1=[(jx + 0.03, 0.79), (jx + 0.045, 0.89)])

    def jmid():
        cv.shape(union(ell(jx, 0.445, 0.042, 0.026), poly([(jx + 0.02, 0.43), (jx + 0.07, 0.40), (jx + 0.035, 0.455)])), '#2a7a3a', bevel=0.01,
                 gloss=0.3, shadow=0.1, outline=0.5)
    fig(cv, J, 0.44, pc, legc=pcl, armc=pc, skin='#e8b088', feet='#3a2a1a', mid=jmid, bk=0.0)
    cv.add('#ffe8f0', arc(jx + 0.005, 0.40, 0.10, 0.11, 200, 340, 0.006) * 0.35)
    for (x, y) in ((jx - 0.075, 0.375), (jx + 0.005, 0.285), (jx + 0.085, 0.37)):
        cv.shape(ell(x, y, 0.026), '#e8202a', bevel=0.014, gloss=0.8, shadow=0.3, outline=0.55)
    return fin(cv, 'jade')


# ====================================================================== 5  Commedia Troupe (Renaissance)
def diamond_field(size, cols, x0=0.0, y0=0.0):
    u = (XN - x0 + YN - y0) / size
    v = (XN - x0 - (YN - y0)) / size
    iu = np.floor(u).astype(np.int32)
    iv = np.floor(v).astype(np.int32)
    k = (iu % 2) + 2 * (iv % 2)
    out = np.zeros((H, W, 3), np.float32)
    for i, c in enumerate(cols):
        out += (k == i)[..., None] * C(c)
    fu, fv = u - iu, v - iv
    seam = np.clip(1 - np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) * size * U / 2.2, 0, 1)
    return out * (1 - 0.4 * seam[..., None])


def hz_commedia_troupe():
    cv = Canvas(8405)
    sky2(cv, '#3e86d4', '#f4e6c8', horizon=0.62, clouds=0.25)
    # the piazza: palazzo facades in ochre and sienna
    for (x0, x1, top, col) in ((XL, 0.24, 0.10, '#dca056'), (0.22, 0.78, 0.20, '#ecd2a0'), (0.76, XR, 0.06, '#c86a40')):
        cv.shape(rect(x0, top, x1, 0.70), vgrad(lighten(col, 0.08), darken(col, 0.2), top, 0.70), bevel=0.012, gloss=0.15, shadow=0.35, outline=0.4)
        cv.shape(rect(x0 - 0.01, top - 0.02, x1 + 0.01, top + 0.012), darken(col, 0.25), bevel=0.006, gloss=0.2, shadow=0.2, outline=0.4)
    for (x0, x1, top) in ((XL, 0.24, 0.10), (0.76, XR, 0.06)):
        for i in range(3):
            for j in range(2):
                wx = x0 + 0.04 + i * 0.07 if x0 > 0 else x1 - 0.06 - i * 0.07
                wy = top + 0.06 + j * 0.16
                D(cv, union(rect(wx, wy, wx + 0.035, wy + 0.08), ell(wx + 0.0175, wy, 0.0175)), '#3a2a24', outline=0.3)
                D(cv, rect(wx - 0.012, wy - 0.005, wx - 0.002, wy + 0.08), '#3a7a4a', outline=0.3)
    arc_m = Z()
    for i in range(5):
        ax = 0.27 + i * 0.115
        arc_m = union(arc_m, rect(ax, 0.40, ax + 0.07, 0.66), ell(ax + 0.035, 0.40, 0.035))
    cv.flat(arc_m, '#8a6a4a', 0.75)
    ground(cv, 0.70, '#c8b490', tex=0.2)
    # trestle stage
    wood = '#a06a3a'
    for x in (0.12, 0.50, 0.88):
        thin(cv, lines([((x - 0.06, 0.95), (x + 0.06, 0.72)), ((x + 0.06, 0.95), (x - 0.06, 0.72))], 0.022), darken(wood, 0.3))
    deck = rect(0.04, 0.665, 0.96, 0.72)
    cv.shape(deck, wood, bevel=0.012, gloss=0.25, shadow=0.45)
    cv.mul(lines([((x, 0.67), (x, 0.715)) for x in np.arange(0.10, 0.96, 0.09)], 0.005) * deck, 0.3)
    # Arlecchino: diamonds, black half-mask, swinging the slapstick
    dia = diamond_field(0.062, ('#e02828', '#22a040', '#f6c820', '#2a5ad8'))
    A = dict(h=(0.31, 0.29), n=(0.305, 0.345), p=(0.29, 0.52), dir=1,
             a2=[(0.24, 0.38), (0.185, 0.315)], l2=[(0.215, 0.60), (0.15, 0.665)], l1=[(0.37, 0.58), (0.39, 0.665)],
             a1=[(0.38, 0.40), (0.455, 0.425)])

    def amid():
        cv.shape(rot(rrect(0.27, 0.27, 0.355, 0.30, 0.012), -6, 0.31, 0.285), '#141418', bevel=0.006, gloss=0.5, shadow=0.1, outline=0.4)
        D(cv, ells([(0.298, 0.285, 0.009, 0.007), (0.334, 0.282, 0.009, 0.007)]), '#f4e8d0')
        D(cv, arc(0.318, 0.312, 0.022, 0.012, 15, 165, 0.007), '#5a1a10')
        hat = union(ell(0.305, 0.245, 0.075, 0.022), ell(0.305, 0.235, 0.045, 0.03) * band(0, 0.25))
        cv.shape(hat, '#1a1a1e', bevel=0.01, gloss=0.4, shadow=0.15, outline=0.5)
        cv.shape(ell(0.37, 0.235, 0.014), '#f4f0e8', bevel=0.006, gloss=0.3, shadow=0, outline=0.4)
        stick = line([(0.44, 0.43), (0.625, 0.465)], 0.032)
        cv.shape(stick, '#e8c890', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6)
        D(cv, line([(0.47, 0.437), (0.62, 0.465)], 0.006), '#6a4a24')
    fig(cv, A, 0.48, dia, legc=dia, armc=dia, skin='#e2aa7c', feet='#1a1a1e', mid=amid, bk=0.15)
    # Pantalone: red tights, black cloak, long-nosed mask, leaping up in surprise
    red = '#cc2a2a'
    Pp = dict(h=(0.715, 0.235), n=(0.705, 0.30), p=(0.67, 0.455), dir=1,
              a2=[(0.63, 0.25), (0.605, 0.15)], a1=[(0.78, 0.27), (0.835, 0.18)],
              l2=[(0.60, 0.53), (0.55, 0.585)], l1=[(0.745, 0.53), (0.80, 0.585)], l2d=-1)

    def cloak():
        cv.shape(poly([(0.665, 0.28), (0.735, 0.285), (0.70, 0.40), (0.62, 0.555), (0.50, 0.50), (0.60, 0.40)]), vgrad('#2a2a34', '#0a0a10', 0.28, 0.56),
                 bevel=0.02, gloss=0.3, shadow=0.35, outline=0.5)

    def pmid():
        cv.shape(poly([(0.69, 0.27), (0.745, 0.27), (0.715, 0.345)]), '#f6f4ee', bevel=0.008, gloss=0.3, shadow=0.1, outline=0.5)
        cv.shape(ell(0.718, 0.215, 0.048, 0.03), '#7a4626', bevel=0.012, gloss=0.4, shadow=0, outline=0.45)
        cv.shape(taper(bez((0.735, 0.225), (0.835, 0.20), (0.825, 0.275), 12), 0.032, 0.012), '#7a4626', bevel=0.008, gloss=0.4,
                 shadow=0.15, outline=0.55)
        D(cv, ell(0.73, 0.21, 0.01, 0.008), '#1a0a06')
        D(cv, ell(0.74, 0.258, 0.012, 0.016), '#2a0806')
        cv.shape(ell(0.705, 0.19, 0.045, 0.03) * band(0, 0.2), red, bevel=0.01, gloss=0.4, shadow=0, outline=0.45)
        D(cv, rect(0.68, 0.33, 0.73, 0.345), '#e8c040')
    fig(cv, Pp, 0.48, red, legc=red, armc='#1e1e26', skin='#e2aa7c', feet='#a01c1c', mid=pmid, before=cloak, bk=0.2)
    cv.mul(blur(ell(0.67, 0.685, 0.10, 0.018), 0.01), 0.45)
    cv.add('#ffffff', lines([((0.61, 0.60), (0.61, 0.635)), ((0.67, 0.61), (0.67, 0.645)), ((0.73, 0.60), (0.73, 0.635))], 0.007) * 0.6)
    # the smack
    cv.glow(ell(0.63, 0.46, 0.03), '#fff6a0', 0.03, 0.8)
    cv.shape(star(0.632, 0.462, 0.055, n=8, inner=0.42, rot=0.2), '#fff6c0', bevel=0.006, gloss=0.4, shadow=0, outline=0.5, ow=0.006)
    cv.add('#ffffff', union(arc(0.46, 0.50, 0.12, 0.10, 280, 340, 0.006), arc(0.46, 0.50, 0.15, 0.13, 285, 335, 0.006)) * 0.6)
    return fin(cv, 'jade')


# ====================================================================== 6  Circus Caravan (Industrial)
def horse(cv, cx, base, u, d=-1, col='#f8f6f0', shade='#b8b2a6', mane='#efe8da', hoof='#4a3e36'):
    """Cantering horse in side view; d = -1 heads left.  (cx, base) = under the belly at hoof level, u = body length."""
    def Q(a, b):
        return (cx + d * a * u, base - b * u)

    def QS(pts):
        return [Q(a, b) for a, b in pts]
    lw = 0.075 * u
    far = darken(shade, 0.18)
    coat = vgrad(col, shade, base - 1.0 * u, base - 0.45 * u)
    for pts in (QS([(0.26, 0.56), (0.40, 0.44), (0.33, 0.30)]), QS([(-0.28, 0.60), (-0.42, 0.36), (-0.56, 0.15)])):
        limb(cv, pts, lw, far)
        cv.shape(ell(pts[-1][0], pts[-1][1], lw * 0.55), hoof, bevel=0.004, shadow=0.1, outline=0.45, ow=0.005)
    tail = taper(bez3(Q(-0.40, 0.78), Q(-0.58, 0.86), Q(-0.64, 0.64), Q(-0.74, 0.56), n=16), 0.10 * u, 0.04 * u)
    cv.shape(tail, mane, bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
    body = union(ell(*Q(0.20, 0.66), 0.22 * u, 0.17 * u), ell(*Q(-0.22, 0.68), 0.21 * u, 0.18 * u), ell(*Q(0.0, 0.64), 0.30 * u, 0.15 * u))
    neck = taper(QS([(0.24, 0.72), (0.36, 0.88), (0.44, 1.00)]), 0.26 * u, 0.13 * u)
    head = union(ell(*Q(0.47, 1.00), 0.09 * u, 0.08 * u), taper(QS([(0.48, 0.99), (0.62, 0.87)]), 0.14 * u, 0.10 * u))
    ears = poly(QS([(0.42, 1.05), (0.43, 1.15), (0.47, 1.06)]))
    cv.shape(union(body, neck, head, ears), coat, bevel=0.03, gloss=0.35, shadow=0.35, outline=0.55)
    cv.shape(taper(QS([(0.43, 1.05), (0.36, 0.95), (0.26, 0.82)]), 0.06 * u, 0.09 * u), darken(mane, 0.05), bevel=0.01, gloss=0.3, shadow=0.1,
             outline=0.4)
    for pts in (QS([(0.22, 0.56), (0.38, 0.40), (0.50, 0.22), (0.56, 0.08)]), QS([(-0.20, 0.58), (-0.14, 0.32), (-0.08, 0.04)])):
        limb(cv, pts, lw, col)
        cv.shape(ell(pts[-1][0], pts[-1][1], lw * 0.58), hoof, bevel=0.004, shadow=0.1, outline=0.45, ow=0.005)
    D(cv, ell(*Q(0.50, 1.02), 0.013 * u * 1.6), '#1a1410', outline=0.3)
    D(cv, ell(*Q(0.61, 0.895), 0.012 * u * 1.4), '#5a4a44')
    D(cv, union(line(QS([(0.44, 0.94), (0.58, 0.92)]), 0.008), line(QS([(0.46, 1.04), (0.50, 0.93)]), 0.008)), '#c8202a', outline=0.3)
    pl = taper(QS([(0.44, 1.10), (0.40, 1.22), (0.44, 1.34)]), 0.07 * u, 0.03 * u)
    cv.shape(pl, '#e02a3a', bevel=0.01, gloss=0.4, shadow=0.15, outline=0.5)
    cv.shape(taper(QS([(0.46, 1.10), (0.50, 1.24)]), 0.05 * u, 0.02 * u), '#f6c84a', bevel=0.008, gloss=0.5, shadow=0.1, outline=0.45)
    cloth = poly(QS([(0.10, 0.83), (-0.18, 0.85), (-0.20, 0.66), (0.08, 0.64)]))
    cv.shape(cloth, '#c8202a', bevel=0.012, gloss=0.3, shadow=0.2, outline=0.5)
    D(cv, line(QS([(0.09, 0.645), (-0.20, 0.665)]), 0.012), '#f6c84a', outline=0.3)
    return Q(-0.03, 0.83)


def hz_circus_caravan():
    cv = Canvas(8406)
    # the big top: red and gold stripes radiating from the king pole
    ax, ay = 0.5, -0.32
    ang = np.arctan2(YN - ay, XN - ax)
    k = np.floor(ang / (math.pi / 30.0)) % 2
    stripes = np.where(k[..., None] > 0.5, C('#d42428'), C('#f6c84a')).astype(np.float32)
    cv.fill(np.clip(stripes * vgrad('#ffffff', '#9a8a8a', 0.0, 0.46), 0, 1))
    # the stands, dark, with the audience
    stands = band(0.43, 0.76)
    cv.over(vgrad('#2e1a2e', '#140a14', 0.43, 0.76), stands)
    cv.mul(lines([((XL, y), (XR, y)) for y in np.arange(0.50, 0.76, 0.07)], 0.004) * stands, 0.4)
    faces = []
    for row, y in enumerate(np.arange(0.475, 0.75, 0.07)):
        for x in np.arange(XMIN + 0.02 + 0.03 * (row % 2), XMAX, 0.06):
            faces.append((x + (cv.rng.random() - 0.5) * 0.02, y, 0.011, 0.013))
    cv.over('#c89a7a', ells(faces) * stands * 0.45)
    # the tent opening at the back, painted wagons outside
    gap = poly([(0.07, 0.76), (0.09, 0.50), (0.155, 0.44), (0.22, 0.50), (0.24, 0.76)])
    cv.over(vgrad('#3a4a8a', '#f0a070', 0.44, 0.70), gap)
    cv.shape(rect(0.095, 0.58, 0.23, 0.69) * gap, '#2a6ac8', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.4)
    D(cv, rect(0.095, 0.62, 0.23, 0.635) * gap, '#f6c84a')
    cv.shape(ell(0.13, 0.70, 0.028) * gap, '#f6c84a', bevel=0.006, gloss=0.4, shadow=0.1, outline=0.45)
    for sx in (-1, 1):
        flap = poly([(0.155, 0.44), (0.155 + sx * 0.09, 0.50), (0.155 + sx * 0.10, 0.76), (0.155 + sx * 0.07, 0.76), (0.155 + sx * 0.06, 0.52)])
        cv.shape(flap, '#d42428', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.45)
    # scalloped valance
    sc = union(band(0.38, 0.44), ells([(x, 0.44, 0.05, 0.035) for x in np.arange(XMIN - 0.03, XMAX + 0.05, 0.10)]))
    cv.shape(sc * band(0.38, 0.49), '#d42428', bevel=0.012, gloss=0.3, shadow=0.45, outline=0.4)
    D(cv, band(0.385, 0.40), '#f6c84a')
    # the ring: red-and-white curb, sawdust
    rc, ry_ = (0.5, 0.97), (0.82, 0.22)
    inner = ell(rc[0], rc[1], ry_[0], ry_[1])
    n = noise(cv.rng, 20, 3)
    cv.over(np.clip(vgrad('#f0d8a0', '#c8a068', 0.74, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), inner)
    curb = ring(rc[0], rc[1], ry_[0], ry_[1], 0.03)
    seg = (np.floor(np.arctan2((YN - rc[1]) / ry_[1], (XN - rc[0]) / ry_[0]) / 0.16) % 2)[..., None]
    cv.shape(curb, np.where(seg > 0.5, C('#d42428'), C('#f4f0e8')).astype(np.float32), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.45)
    # the white horse with the standing rider
    cv.mul(blur(ell(0.47, 0.885, 0.20, 0.03), 0.015), 0.35)
    bx, by = horse(cv, 0.47, 0.885, 0.42, d=-1)
    R = dict(h=(bx, 0.245), n=(bx, 0.30), p=(bx, 0.445), a2s=(bx - 0.03, 0.32), a1s=(bx + 0.03, 0.32),
             a2=[(bx - 0.095, 0.30), (bx - 0.17, 0.27)], a1=[(bx + 0.095, 0.30), (bx + 0.17, 0.265)],
             l2=[(bx - 0.022, 0.495), (bx - 0.025, by - 0.005)], l1=[(bx + 0.022, 0.495), (bx + 0.025, by - 0.005)])

    def rmid():
        tut = poly([(bx - 0.065, 0.455), (bx + 0.065, 0.455), (bx + 0.085, 0.475), (bx - 0.085, 0.475)])
        cv.shape(union(tut, ell(bx, 0.448, 0.05, 0.022)), '#f4f2f6', bevel=0.01, gloss=0.4, shadow=0.15, outline=0.5)
        sp = np.clip((noise(cv.rng, 60, 1) - 0.6) * 6, 0, 1)
        cv.add('#ffe070', sp * torso_m(R['n'], R['p'], 0.32 * 0.2, 0.32 * 0.16) * 0.9)
        cv.shape(ell(bx, 0.225, 0.03, 0.02) * band(0, 0.235), '#3a2214', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
        cv.shape(taper([(bx + 0.01, 0.215), (bx + 0.03, 0.15), (bx + 0.05, 0.12)], 0.016, 0.006), '#f6c84a', bevel=0.005, gloss=0.5,
                 shadow=0.1, outline=0.45)
    fig(cv, R, 0.32, '#f4f2f6', legc='#f4e6e0', skin='#f0c0a0', feet='#e8c040', mid=rmid, bk=0.1)
    # the ringmaster: red tailcoat, top hat, whip cracking up in the air
    M = dict(h=(0.835, 0.565), n=(0.835, 0.615), p=(0.83, 0.765), dir=-1,
             a2=[(0.795, 0.69), (0.80, 0.745)], a1=[(0.885, 0.585), (0.895, 0.505)],
             l2=[(0.815, 0.85), (0.81, 0.935)], l1=[(0.855, 0.85), (0.865, 0.935)])

    def mmid():
        cv.shape(poly([(0.80, 0.70), (0.865, 0.70), (0.875, 0.83), (0.845, 0.80), (0.82, 0.83)]), '#c01c24', bevel=0.01, gloss=0.3, shadow=0.2,
                 outline=0.5)
        D(cv, rect(0.825, 0.64, 0.845, 0.72), '#f4f0e8', outline=0.3)
        hat = union(rect(0.81, 0.47, 0.86, 0.545), ell(0.835, 0.545, 0.045, 0.012))
        cv.shape(hat, '#141418', bevel=0.008, gloss=0.5, shadow=0.15, outline=0.5)
        D(cv, rect(0.81, 0.52, 0.86, 0.532), '#c01c24')
        D(cv, union(ell(0.82, 0.585, 0.014, 0.006), ell(0.85, 0.585, 0.014, 0.006)), '#2a1a12')
        thin(cv, line([(0.895, 0.505), (0.905, 0.43)], 0.012), '#3a2a1a')
    fig(cv, M, 0.40, '#c01c24', legc='#f2eee4', skin='#e8b48c', feet='#141418', mid=mmid)
    lash = bez3((0.905, 0.43), (0.95, 0.20), (0.82, 0.06), (0.74, 0.17), n=28)
    cv.shape(taper(lash, 0.016, 0.007), '#2a1a12', bevel=0.003, gloss=0.2, shadow=0.15, outline=0.35, ow=0.004)
    cv.glow(ell(0.735, 0.175, 0.02), '#fff6c0', 0.025, 0.9)
    cv.shape(star(0.735, 0.175, 0.03, n=6, inner=0.4), '#fffbe0', bevel=0.004, gloss=0.3, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'jade')


# ====================================================================== 7  Touring Band (Atomic)
def light_beam(cv, x0, y0, x1, y1, w1, col, a=0.5):
    m = poly([(x0, y0), (x1 - w1, y1), (x1 + w1, y1)], soft=3.0)
    t = np.clip((YN - y0) / max(1e-3, (y1 - y0)), 0, 1)
    cv.add(col, m * (0.45 + 0.55 * (1 - t)) * a)


def amp_stack(cv, x0, x1, y0, y1):
    h = (y1 - y0) / 2.0
    for i in range(2):
        a, b = y0 + i * h + 0.004, y0 + (i + 1) * h - 0.004
        cv.shape(rect(x0, a, x1, b), '#1c1c24', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.5)
        gr = rect(x0 + 0.012, a + 0.012, x1 - 0.012, b - 0.012)
        cv.over('#3a3a48', gr * 0.9)
        cv.mul(gr * lines([((x0, yy), (x1, yy)) for yy in np.arange(a + 0.02, b, 0.016)], 0.004), 0.4)
        D(cv, rect(x0 + 0.01, a + 0.004, x1 - 0.01, a + 0.01), '#b8b8c4')


def hz_touring_band():
    cv = Canvas(8407)
    cv.fill(vgrad('#0c0420', '#3c0c5a', 0.0, 0.76))
    n = noise(cv.rng, 4, 3)
    cv.add('#a03ad0', np.clip((n - 0.45) * 1.5, 0, 1) * 0.25)
    # back screen glow and the lighting truss
    lightpool(cv, 0.62, 0.50, 0.5, '#ff3ac8', 0.35)
    truss = union(rect(XL, 0.065, XR, 0.075), rect(XL, 0.105, XR, 0.115),
                  lines([((x, 0.07), (x + 0.03, 0.11)) for x in np.arange(XMIN, XMAX, 0.06)], 0.006))
    cv.shape(truss, '#4a4a58', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.45, ow=0.005)
    lamps = ((0.12, 0.125), (0.33, 0.125), (0.67, 0.125), (0.88, 0.125))
    # crossing beams: white from the outer lamps, magenta from the inner ones
    light_beam(cv, 0.12, 0.125, 0.64, 0.80, 0.10, '#ffffff', 0.38)
    light_beam(cv, 0.88, 0.125, 0.36, 0.80, 0.10, '#ffffff', 0.38)
    light_beam(cv, 0.33, 0.125, 0.92, 0.80, 0.09, '#ff3ad0', 0.45)
    light_beam(cv, 0.67, 0.125, 0.08, 0.80, 0.09, '#ff3ad0', 0.45)
    for (x, y) in lamps:
        cv.shape(rrect(x - 0.025, y - 0.02, x + 0.025, y + 0.015, 0.008), '#2a2a34', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
        cv.glow(ell(x, y + 0.012, 0.018), '#ffffff', 0.03, 1.0)
    # amplifier stacks and the drum riser
    amp_stack(cv, 0.07, 0.22, 0.40, 0.745)
    amp_stack(cv, 0.80, 0.95, 0.40, 0.745)
    cv.shape(rect(0.52, 0.66, 0.84, 0.745), '#24202c', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.45)
    # the drummer behind his kit
    dx = 0.70
    limb(cv, [(dx - 0.03, 0.47), (dx - 0.08, 0.44), (dx - 0.11, 0.38)], 0.03, '#2a2a34')
    limb(cv, [(dx + 0.03, 0.47), (dx + 0.08, 0.42), (dx + 0.10, 0.35)], 0.03, '#2a2a34')
    thin(cv, lines([((dx - 0.11, 0.38), (dx - 0.16, 0.33)), ((dx + 0.10, 0.35), (dx + 0.15, 0.29))], 0.008), '#f0e0c0')
    cv.shape(torso_m((dx, 0.46), (dx, 0.60), 0.075, 0.065), '#2a2a34', bevel=0.015, gloss=0.3, shadow=0.2, outline=0.5)
    cv.shape(ell(dx, 0.415, 0.032, 0.036), '#d8a07a', bevel=0.015, gloss=0.3, shadow=0.15, outline=0.5)
    cv.shape(ell(dx, 0.395, 0.036, 0.022) * band(0, 0.405), '#2a1a12', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
    for (x, y, rx) in ((0.575, 0.455, 0.055), (0.83, 0.43, 0.05)):
        thin(cv, line([(x, y), (x + (0.01 if x < dx else -0.01), 0.66)], 0.008), '#8a8a96')
        cv.shape(rot(ell(x, y, rx, 0.012), -8 if x < dx else 8, x, y), '#f0c040', bevel=0.006, gloss=0.8, shadow=0.25, outline=0.5)
    for (x, y, r) in ((0.635, 0.53, 0.034), (0.765, 0.53, 0.034)):
        cv.shape(ell(x, y, r, r * 0.8), '#c02848', bevel=0.012, gloss=0.5, shadow=0.25, outline=0.5)
        D(cv, ell(x, y - r * 0.2, r * 0.82, r * 0.45), '#f0e8f0', gloss=0.3)
    bd = ell(dx, 0.60, 0.075)
    cv.shape(bd, '#b02040', bevel=0.02, gloss=0.5, shadow=0.35, outline=0.55)
    D(cv, ell(dx, 0.60, 0.058), '#1a1020', gloss=0.3)
    cv.add('#ff60d8', ring(dx, 0.60, 0.04, 0.04, 0.008) * 0.6)
    # the guitarist mid-jump, leaning back, sunburst guitar
    P = dict(h=(0.395, 0.215), n=(0.41, 0.275), p=(0.455, 0.46), dir=1,
             a2=[(0.33, 0.33), (0.30, 0.305)], l2=[(0.40, 0.56), (0.32, 0.61)], l1=[(0.57, 0.50), (0.565, 0.62)],
             a1=[(0.525, 0.345), (0.505, 0.425)], l2d=-1)

    def gbefore():
        hair = union(taper(bez((0.38, 0.20), (0.33, 0.17), (0.29, 0.12), 10), 0.05, 0.02),
                     taper(bez((0.38, 0.215), (0.32, 0.215), (0.285, 0.18), 10), 0.045, 0.018))
        cv.shape(hair, '#2a1a10', bevel=0.008, gloss=0.3, shadow=0.15, outline=0.45)

    def gmid():
        cv.shape(ell(0.40, 0.195, 0.042, 0.028) * band(0, 0.21), '#2a1a10', bevel=0.008, gloss=0.3, shadow=0, outline=0.4)
        cx, cy, gs, ga = 0.50, 0.425, 0.36, 150
        Rg = lambda m: rot(m, ga, cx, cy)
        neck = Rg(rect(cx + 0.18 * gs, cy - 0.024 * gs, cx + 0.80 * gs, cy + 0.024 * gs))
        headm = Rg(poly([(cx + 0.78 * gs, cy - 0.035 * gs), (cx + 0.95 * gs, cy - 0.065 * gs), (cx + 0.97 * gs, cy + 0.02 * gs), (cx + 0.78 * gs, cy + 0.035 * gs)]))
        cv.shape(neck, '#5a3418', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.55)
        cv.shape(headm, '#141418', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.5)
        body = sub(union(ell(cx - 0.05 * gs, cy + 0.03 * gs, 0.21 * gs, 0.18 * gs), ell(cx + 0.12 * gs, cy + 0.0 * gs, 0.15 * gs, 0.135 * gs)),
                   ell(cx + 0.21 * gs, cy - 0.13 * gs, 0.07 * gs, 0.065 * gs))
        body = Rg(body)
        cv.shape(body, rgrad(cx, cy + 0.01, 0.085, '#ffc840', '#4a0a04', 1.4), bevel=0.016, gloss=0.8, shadow=0.4, outline=0.6)
        D(cv, Rg(rect(cx - 0.04 * gs, cy - 0.06 * gs, cx - 0.01 * gs, cy + 0.06 * gs)), '#e8e8ee', gloss=0.6)
        D(cv, Rg(rect(cx + 0.04 * gs, cy - 0.055 * gs, cx + 0.07 * gs, cy + 0.055 * gs)), '#141418', gloss=0.5)
        cv.over('#f4ecd8', Rg(lines([((cx - 0.12 * gs, cy + k * 0.012 * gs), (cx + 0.80 * gs, cy + k * 0.01 * gs)) for k in (-1, 0, 1)], 0.003)) * 0.6)
    fig(cv, P, 0.56, '#f2f0f6', legc='#1e1e2c', skin='#e0a880', feet='#e02a3a', mid=gmid, before=gbefore)
    # stage edge and the crowd
    cv.shape(band(0.745, 0.785), vgrad('#3a2a4a', '#140c1c', 0.745, 0.785), bevel=0.006, gloss=0.3, shadow=0.3, outline=0.4)
    m = Z()
    rng = cv.rng
    xs = np.arange(XMIN - 0.02, XMAX + 0.04, 0.085)
    for i, x in enumerate(xs):
        x = x + (rng.random() - 0.5) * 0.03
        hy = 0.885 + (rng.random() - 0.5) * 0.03
        m = union(m, ells([(x, hy, 0.036, 0.042), (x, hy + 0.09, 0.075, 0.06)]))
        if rng.random() < 0.6:
            sx = 1 if (i % 2) else -1
            hx, hh = x + sx * (0.03 + 0.03 * rng.random()), hy - (0.09 + 0.07 * rng.random())
            m = union(m, line([(x + sx * 0.04, hy + 0.05), (hx, hh)], 0.024), ell(hx, hh, 0.017))
    top = m * (1 - shift(m, 0, 0.01))
    cv.over('#08040e', m)
    cv.add('#ff4ad8', top * 0.75)
    return fin(cv, 'jade')


# ====================================================================== 8  Hologram Revue (Nanotech)
def hz_hologram_revue():
    cv = Canvas(8408)
    cv.fill(vgrad('#020309', '#070b1c', 0.0, 0.82))
    floor = band(0.82, 1.06)
    cv.over(vgrad('#0c1630', '#04060e', 0.82, 1.0), floor)
    cv.add('#3a8aff', band(0.818, 0.826, 1.0) * 0.5)
    # the projector at the front left and its beam on the angled glass
    light_beam(cv, 0.12, 0.865, 0.30, 0.30, 0.10, '#2a8aff', 0.30)
    cv.shape(rrect(0.05, 0.835, 0.17, 0.895, 0.01), '#2a3040', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.5)
    cv.glow(ell(0.155, 0.862, 0.018), '#5ac8ff', 0.03, 1.0)
    cv.shape(ell(0.155, 0.862, 0.016), '#c8f0ff', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    glass = poly([(0.14, 0.83), (0.34, 0.79), (0.40, 0.08), (0.20, 0.03)])
    cv.add('#3a7ac8', glass * 0.15)
    cv.add('#a8e0ff', union(line([(0.14, 0.83), (0.20, 0.03)], 0.008), line([(0.20, 0.03), (0.40, 0.08)], 0.006)) * 0.7)
    cv.add('#ffffff', union(line([(0.22, 0.60), (0.30, 0.18)], 0.014), line([(0.25, 0.66), (0.32, 0.30)], 0.006)) * glass * 0.22)
    # the singer of light: long gown, one arm raised
    hx, hy = 0.57, 0.265
    gown = poly([(0.545, 0.40), (0.595, 0.40), (0.61, 0.52), (0.70, 0.82), (0.44, 0.82), (0.53, 0.52)])
    bodice = torso_m((hx, 0.325), (hx, 0.50), 0.075, 0.05)
    headm = union(ell(hx, hy, 0.033, 0.04), ell(hx - 0.012, hy - 0.035, 0.03, 0.025))
    arm_up = line([(hx + 0.03, 0.335), (hx + 0.075, 0.24), (hx + 0.095, 0.13)], 0.022)
    arm_out = line([(hx - 0.03, 0.34), (hx - 0.075, 0.40), (hx - 0.12, 0.43)], 0.022)
    m = union(gown, bodice, headm, arm_up, arm_out, ell(hx + 0.097, 0.12, 0.016), ell(hx - 0.125, 0.432, 0.016))
    cv.glow(m, '#1a8cff', 0.07, 0.7)
    cv.add('#2aa8ff', m * 0.28)
    scan = (np.sin(YN * 2 * math.pi / 0.032) > 0.35).astype(np.float32)
    cv.add('#8ad8ff', m * ndi.gaussian_filter(scan, 0.6) * 0.32)
    edge = np.clip(m - ndi.minimum_filter(m, size=max(3, int(0.012 * U))), 0, 1)
    cv.add('#e0f8ff', edge * 0.95)
    folds = lines([((0.565, 0.53), (0.50, 0.81)), ((0.575, 0.53), (0.57, 0.81)), ((0.585, 0.53), (0.64, 0.81))], 0.006)
    cv.add('#c8f0ff', folds * gown * 0.55)
    gl = band(0.60, 0.625)
    cv.add('#7ad0ff', shift(m * gl, 0.03, 0.0) * 0.5)
    cv.mul(m * gl, 0.5)
    for (x, y, r) in ((0.69, 0.10, 0.018), (0.43, 0.25, 0.014), (0.73, 0.40, 0.012), (0.40, 0.62, 0.012)):
        cv.add('#d8f4ff', star(x, y, r, n=4, inner=0.25, soft=1.0) * 0.9)
    # the stagehand peeking out of the right wing with a warm lamp
    wing = rect(0.84, -0.1, XR, 0.83)
    cv.shape(wing, vgrad('#1a1e2c', '#0a0c14', 0.0, 0.83), bevel=0.012, gloss=0.2, shadow=0.5, outline=0.45)
    sx_, sy_ = 0.825, 0.60
    lightpool(cv, sx_ - 0.01, sy_ + 0.06, 0.16, '#ffa040', 0.6)
    cv.shape(poly([(sx_ - 0.03, 0.83), (sx_ - 0.04, sy_ + 0.06), (sx_ + 0.02, sy_ + 0.04), (sx_ + 0.04, 0.83)]), '#3a3a48', bevel=0.012,
             gloss=0.2, shadow=0.3, outline=0.5)
    cv.shape(ell(sx_, sy_, 0.028, 0.032), '#e0a070', bevel=0.012, gloss=0.3, shadow=0.15, outline=0.5)
    cv.shape(ell(sx_ + 0.004, sy_ - 0.02, 0.032, 0.02) * band(0, sy_ - 0.012), '#2a4a7a', bevel=0.006, gloss=0.3, shadow=0, outline=0.4)
    D(cv, line([(sx_ - 0.024, sy_ - 0.005), (sx_ - 0.035, sy_ + 0.02)], 0.006), '#1a1a20')
    D(cv, ell(sx_ - 0.012, sy_ - 0.002, 0.006), '#1a0e08')
    lx, ly = sx_ - 0.035, sy_ + 0.085
    cv.glow(ell(lx, ly, 0.02), '#ffb040', 0.05, 1.0)
    cv.shape(rrect(lx - 0.016, ly - 0.022, lx + 0.016, ly + 0.022, 0.006), '#ffd070', bevel=0.006, gloss=0.8, shadow=0.15, outline=0.5)
    hand(cv, lx + 0.012, ly - 0.03, 0.012, '#e0a070')
    return fin(cv, 'jade')


# ====================================================================== 9  Zero-G Acrobats (Transhuman)
def hub_view(cv, cx, cy, R=0.9):
    """Inside a spinning habitat, looking along the axis from the weightless hub: green land strips and soft white
    window strips converge on the far end cap; haze grows with distance."""
    ang = (np.degrees(np.arctan2(YN - cy, XN - cx)) + 360) % 360
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) + 1e-4
    t = np.clip(d / R, 0, 1)
    cv.fill(rgrad(cx, cy, R, '#f8fcf4', '#bfe2ee'))
    for wc in (330, 90, 210):
        dw = np.abs(((ang - wc + 180) % 360) - 180) * np.radians(1) * d
        cv.add('#ffffff', np.clip(1 - dw / 0.03, 0, 1) * 0.6)
    crops = ('#5aa044', '#86bc52', '#3e8a3a', '#a2c45a')
    depth = np.floor(np.log(np.maximum(d, 1e-3) / R) * -3.2).astype(np.int32)
    for (ac, aw) in ((270, 96), (30, 96), (150, 96)):
        da = ((ang - ac + 180) % 360) - 180
        edge = (aw / 2 - np.abs(da)) * np.radians(1) * d * U
        m = np.clip(edge / 1.5, 0, 1)
        k = (np.floor((da + aw / 2) / aw * 4).astype(np.int32) + depth) % len(crops)
        col = np.zeros((H, W, 3), np.float32)
        for i, c in enumerate(crops):
            col += (k == i)[..., None] * C(c)
        cv.over(col, m)
        cv.add('#fffbe8', m * np.clip(1 - edge / (0.035 * U), 0, 1) * 0.35)
    for zz in (1.25, 1.8, 2.8):
        rr = R / zz
        rm = np.clip((0.022 * rr / R + 0.004 - np.abs(d - rr)) * U / 1.5, 0, 1)
        cv.over('#5a6a5a', rm * 0.35)
    hz_ = np.clip(1 - t * 1.35, 0, 1) ** 1.2
    cv.over('#eef6ec', hz_ * 0.85)
    cv.glow(ell(cx, cy, R * 0.03), '#ffffff', 0.03, 0.7)
    cv.shape(ell(cx, cy, R * 0.038), rgrad(cx, cy, R * 0.038, '#ffffff', '#d8ecf0'), bevel=0.006, gloss=0.3, shadow=0, outline=0.2)


# local poses (pelvis at the origin, head up): the catcher spread-eagled, one arm out to the flyer; the flyer in a
# piked layout, one arm swung down past the hip to the catcher's hand, the other flung out (placed upside down)
ACRO_A = dict(h=(0.0, -0.245), n=(0.0, -0.19), p=(0.0, 0.0), a1s=(0.035, -0.175), a2s=(-0.035, -0.175),
              a1=[(0.12, -0.20), (0.21, -0.22)], a2=[(-0.11, -0.23), (-0.17, -0.30)],
              l1=[(0.08, 0.11), (0.17, 0.20)], l2=[(-0.08, 0.11), (-0.17, 0.20)])
ACRO_B = dict(h=(0.0, -0.245), n=(0.0, -0.19), p=(0.0, 0.0), a1s=(0.035, -0.175), a2s=(-0.035, -0.175),
              a1=[(0.11, -0.11), (0.184, -0.041)], a2=[(-0.10, -0.24), (-0.16, -0.31)],
              l1=[(0.045, 0.12), (0.0, 0.24)], l2=[(0.02, 0.125), (-0.035, 0.235)])


def acrobat(cv, P, s, suit, sash, hairc, skin='#e8b890'):
    """A silver acrobat from a placed pose: sash at the waist, hair on the crown (whatever way up the body is)."""
    n, p, (hx, hy) = P['n'], P['p'], P['h']
    ux, uy = hx - n[0], hy - n[1]
    L = math.hypot(ux, uy) or 1.0
    ux, uy = ux / L, uy / L
    r = s * 0.078

    def mid():
        wx, wy = n[0] + (p[0] - n[0]) * 0.78, n[1] + (p[1] - n[1]) * 0.78
        D(cv, line([(wx - uy * s * 0.085, wy + ux * s * 0.085), (wx + uy * s * 0.085, wy - ux * s * 0.085)], s * 0.05), sash, gloss=0.5,
          outline=0.3)
        cv.shape(sub(ell(hx + ux * r * 0.45, hy + uy * r * 0.45, r * 0.95), ell(hx - ux * r * 0.55, hy - uy * r * 0.55, r * 0.9)), hairc,
                 bevel=0.008, gloss=0.35, shadow=0, outline=0.45)
    fig(cv, P, s, suit, legc=suit, armc=suit, skin=skin, feet=None, mid=mid, bk=0.15, tw=0.22, aw=0.085, lw=0.10)


def _zero_g(J=(0.58, 0.48), angA=60, angB=170, k=0.84, vp=(0.66, 0.30), balls=None, seed=8409):
    cv = Canvas(seed)
    hub_view(cv, vp[0], vp[1], 0.95)
    silver = vgrad('#ffffff', '#8692a8', 0.12, 0.88)
    A = pose(ACRO_A, angA, k, ACRO_A['a1'][-1], J)
    B = pose(ACRO_B, angB, k, ACRO_B['a1'][-1], (J[0] + 0.012, J[1] + 0.006))
    acrobat(cv, A, 0.56, silver, '#1fa88a', '#3a2214')
    acrobat(cv, B, 0.56, silver, '#e8a020', '#d0642a')
    hx, hy = A['a1'][-1]
    hand(cv, hx, hy, 0.024, '#e8b890')
    for (x, y, c) in balls or ():
        cv.mul(blur(ell(x + 0.012, y + 0.02, 0.03), 0.01), 0.25)
        cv.shape(ell(x, y, 0.033), c, bevel=0.018, gloss=0.85, shadow=0, outline=0.6)
    return cv


ZG_BALLS = ((0.31, 0.20, '#ff5a4a'), (0.80, 0.17, '#ffd23a'), (0.79, 0.81, '#4ab0ff'), (0.25, 0.75, '#ff7ad0'), (0.52, 0.82, '#ff9a2a'))


def hz_zero_g_acrobats():
    cv = _zero_g(balls=ZG_BALLS)
    return fin(cv, 'jade')


# ====================================================================== 10  Perform (mission button)
def hz_perform():
    return fin(_perform_scene(), 'violet')


def _perform_scene():
    cv = Canvas(8410)
    folds = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(XN * 2 * math.pi * 5.0 + 0.5 * np.sin(YN * 4.0)))
    cv.fill(np.clip(vgrad('#c01822', '#4a0408', 0.0, 1.0) * folds[..., None], 0, 1))
    hl = (np.sin(XN * 2 * math.pi * 5.0 + 0.5 * np.sin(YN * 4.0)) > 0.85).astype(np.float32)
    cv.add('#ff8a7a', ndi.gaussian_filter(hl, 2.0) * 0.18)
    # the spotlight: a round pool of warm light
    d = np.sqrt((XN - 0.5) ** 2 + (YN - 0.50) ** 2)
    cv.add('#ffd0a0', np.clip((0.40 - d) / 0.04, 0, 1) * 0.40)
    cv.add('#fff4dc', np.clip((0.34 - d) / 0.30, 0, 1) * 0.35)
    gold = vgrad('#fff0a0', '#c88a20', 0.2, 0.8)
    stage_mask(cv, 0.615, 0.575, 0.195, 'tragic', gold, ang=16, gloss=0.7)
    stage_mask(cv, 0.395, 0.425, 0.205, 'comic', gold, ang=-15, gloss=0.7)
    rib = taper(bez3((0.27, 0.30), (0.16, 0.42), (0.26, 0.58), (0.14, 0.72), n=20), 0.03, 0.02)
    cv.shape(rib, '#7a3ac8', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5)
    rib2 = taper(bez3((0.74, 0.70), (0.84, 0.76), (0.78, 0.86), (0.88, 0.90), n=20), 0.028, 0.018)
    cv.shape(rib2, '#7a3ac8', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5)
    return cv


# ====================================================================== 11  Automate Tour (automation button, 2026-11-12)
def hz_perform_auto():
    """The Perform button with a round badge in the lower right: two gold arrows chasing each other (= automatic)."""
    cv = _perform_scene()
    cx, cy, r = 0.725, 0.725, 0.215
    cv.mul(blur(ell(cx + 0.015, cy + 0.022, r), 0.02), 0.35)
    cv.shape(ell(cx, cy, r), '#2a1450', bevel=0.02, gloss=0.6, shadow=0, outline=0.8)
    rr = 0.125
    for a0, a1 in ((30.0, 150.0), (210.0, 330.0)):
        t = np.radians(np.linspace(a0, a1, 18))
        pts = list(zip(cx + rr * np.cos(t), cy + rr * np.sin(t)))
        cv.shape(taper(pts, 0.05, 0.05), '#ffd23a', bevel=0.01, gloss=0.7, shadow=0, outline=0.6)
        e = math.radians(a1)
        ex, ey = cx + rr * math.cos(e), cy + rr * math.sin(e)
        tx, ty = -math.sin(e), math.cos(e)            # direction of travel (growing angle)
        nx, ny = math.cos(e), math.sin(e)
        head = poly([(ex + tx * 0.075, ey + ty * 0.075), (ex + nx * 0.06, ey + ny * 0.06), (ex - nx * 0.06, ey - ny * 0.06)])
        cv.shape(head, '#ffd23a', bevel=0.01, gloss=0.7, shadow=0, outline=0.6)
    return fin(cv, 'violet')


ICONS = {
    'hz_bone_flute_band': hz_bone_flute_band,
    'hz_epic_singers': hz_epic_singers,
    'hz_thespian_wagon': hz_thespian_wagon,
    'hz_troubadours': hz_troubadours,
    'hz_commedia_troupe': hz_commedia_troupe,
    'hz_circus_caravan': hz_circus_caravan,
    'hz_touring_band': hz_touring_band,
    'hz_hologram_revue': hz_hologram_revue,
    'hz_zero_g_acrobats': hz_zero_g_acrobats,
    'hz_perform': hz_perform,
    'hz_perform_auto': hz_perform_auto,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r4_qp', 'r4_qp', procs=10)
