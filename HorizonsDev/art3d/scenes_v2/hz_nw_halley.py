# -*- coding: utf-8 -*-
"""Halley's Comet as Giotto saw it in 1986: a coal-black, peanut-shaped nucleus against its own glowing dust, bright jets on
the sunny side, a broad yellowish dust tail and a narrow blue ion tail that point away from the sun.

Parts (the arrangement of the first model, proven in the game): the nucleus is opaque; the comet's light is one picture on
a card that faces the camera and lies wholly behind it, the dust in front of the sunny limb a second one wholly in front."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import k_water as kw      # noqa: E402

NAME = 'hz_nw_halley'
TERRAINS = ['outer_solar_system', 'transneptunian_space']
AT = np.array([19.0, -14.0, 43.0])                                          # middle of the nucleus
TURN = kw.rot(18, -14, 34)
SUNWARD, TAIL = math.radians(-22), math.radians(152)                        # on the screen, 0 = right, anticlockwise
VX0, VX1, VU0, VU1 = -107.0, 69.0, -40.0, 81.0                              # the card behind, units from the nucleus on the screen
WX0, WX1, WU0, WU1 = -6.0, 58.0, -34.0, 30.0                                # the card in front


def seen(x, u, B):
    """Direction (in the body's own frame) of the place that the camera sees x to the right and u up."""
    return B @ (ex.VIEW + x * kw.SCREEN_X + u * kw.SCREEN_U)


def nucleus(w=512, h=512):
    B = kw.Body((36.0, 18.5, 17.5), w, h)
    x = B.D[..., 0] * B.r
    B.r = B.r * (1 - 0.27 * np.exp(-((x - 5.0) / 12.0) ** 2) + 0.07 * np.tanh(-x / 14.0))
    B.r = B.r * (1 + 0.17 * B.noise(1.25, 3, 11) + 0.10 * B.noise(2.8, 4, 12))
    M = TURN.T
    for (a, b), rad, dep, rim, seed in [((-1.15, -0.10), 9.0, 3.2, 0.5, 1), ((0.85, -0.45), 7.5, 2.8, 0.5, 2), ((0.10, 0.45), 6.0, 2.0, 0.4, 3),
                                        ((-0.35, -0.55), 5.0, 1.8, 0.4, 4), ((-2.1, 0.55), 6.0, 2.0, 0.4, 5), ((1.9, 0.75), 6.0, 2.0, 0.4, 6),
                                        ((0.35, -0.30), 3.6, 1.2, 0.3, 7), ((-0.75, 0.50), 3.8, 1.3, 0.3, 8), ((1.35, 0.25), 3.6, 1.2, 0.3, 9)]:
        B.dent(seen(a, b, M), rad, dep, rim, seed, 0.25)
    rough = B.noise(6.0, 4, 21, 1)
    fine = B.noise(17.0, 4, 22)
    B.r = B.r + 1.25 * (rough - 0.45) + 0.40 * fine
    B.place(AT, TURN)
    kw.light_bodies([B], reach=13.0, soft=0.16, sun=kw.low_phase(0.55))
    dust = B.noise(3.5, 4, 31)
    col = ramp(np.clip(0.5 + 0.9 * dust + 0.35 * fine, 0, 1), [(0.0, '#26211d'), (0.45, '#39332c'), (0.75, '#4a4239'), (1.0, '#625849')])
    ao = np.clip(B.ao, 0, 1)
    glow = np.clip(0.55 - 0.45 * (B.N @ ex.VIEW), 0, 1)                     # the shining dust behind lights the limb a little
    lit = ao[..., None] * (0.20 * np.array([0.80, 0.95, 1.25]) + 0.30 * glow[..., None]) + (1.55 * B.lit * (0.40 + 0.60 * ao))[..., None] * np.array([1.05, 1.0, 0.93])
    return B, np.clip(col * lit, 0, 1)


def polar(sx, su, seed):
    p, r = np.arctan2(su, sx), np.hypot(sx, su)
    return p, r


def turn(p, a):
    return np.mod(p - a + math.pi, 2 * math.pi) - math.pi


JETS = [(-0.62, 0.085, 1.0, 52), (-0.36, 0.055, 0.75, 44), (-0.12, 0.10, 0.95, 58), (0.20, 0.05, 0.6, 40), (0.52, 0.09, 0.55, 36), (-0.95, 0.07, 0.45, 34)]


def light(sx, su, ehead, etail):
    """The comet's own light at places on the screen (units from the nucleus): rgb, 0..1 strength. ehead, etail = how far
    the edge of the card lets head and tails shine."""
    p, r = np.arctan2(su, sx), np.hypot(sx, su)
    # ---- tail coordinates: t away from the sun, s across it
    ca, sa = math.cos(TAIL), math.sin(TAIL)
    t, s = sx * ca + su * sa, -sx * sa + su * ca
    # parabola-shaped head that opens into the dust tail; the dust lags behind and bends
    f = 11.0
    bend = s - 0.0021 * np.maximum(t, 0) ** 2
    env = np.sqrt(np.maximum(4 * f * (t + 2.6 * f), 0)) + 1e-6
    q = (bend + 0.10 * np.maximum(t, 0)) / (env * 0.60)
    th = np.arctan2(bend, np.maximum(t + 34.0, 1.0))
    streak = fbm(th * 5.0, t * 0.006, 1.0, 3, 41) + 0.35 * fbm(th * 17.0, t * 0.010 + 5, 1.0, 3, 42)
    dust = np.exp(-(np.abs(q) ** 2.0) * 2.1) * sstep(-2.6 * f, 6.0, t) * (0.80 + 0.55 * streak) / (1 + np.maximum(t, 0) / 85.0)
    dust = np.clip(dust, 0, 1) * 0.72
    # ---- narrow blue ion tail: straight threads
    w = 2.2 + 0.050 * np.maximum(t, 0)
    kink = 1.6 * fbm(t * 0.05, 0 * t, 1.0, 3, 43) * sstep(10, 70, t)
    s2 = s + 9.0 * sstep(0, 60, t) * t / 90.0 + kink
    ray = 0.55 + 1.2 * fbm(s2 / w * 1.7, t * 0.012, 1.0, 4, 44)
    ion = np.exp(-(s2 / w) ** 2 * 0.8) * np.clip(ray, 0.1, 1.3) * sstep(4, 30, t) * 0.80
    # ---- head: bright dust that gets thinner outwards, bluish gas far out
    lump = fbm(p * 2.6, r * 0.02, 1.0, 4, 45)
    head = 1.0 / (1 + (r / 25.0) ** 2.3)
    gas = np.exp(-(r / 33.0) ** 1.7)
    # ---- jets towards the sun
    jet = np.zeros_like(r)
    for a, wd, st, ln in JETS:
        d = turn(p, SUNWARD - a - 0.0035 * r)
        core = np.exp(-(d / (wd * (1 + 0.004 * r))) ** 2) * (0.75 + 0.8 * fbm(d / wd * 1.2, r * 0.035, 1.0, 3, 46 + int(ln)))
        jet = np.maximum(jet, st * core * np.exp(-np.maximum(r - 14, 0) / (0.52 * ln)))
    fan = np.exp(-(turn(p, SUNWARD) / 0.95) ** 2) * np.exp(-np.maximum(r - 12, 0) / 17.0) * (0.72 + 0.9 * fbm(p * 7.0, r * 0.03, 1.0, 4, 47))
    a1 = 0.88 * head * (0.88 + 0.35 * lump)
    a2 = np.clip(0.95 * jet, 0, 1)
    a3 = np.clip(0.75 * fan, 0, 1)
    a1, a2, a3, gas = a1 * ehead, a2 * ehead, a3 * ehead, gas * ehead
    dust, ion = dust * etail, ion * etail
    al = 1 - (1 - np.clip(a1, 0, 1)) * (1 - a2) * (1 - a3) * (1 - dust) * (1 - np.clip(ion, 0, 1)) * (1 - 0.30 * gas)
    cw = np.stack([a1 + 1e-6, a2 * 1.5, a3, dust, np.clip(ion, 0, 1) * 1.25, 0.30 * gas], -1)
    cs = np.stack([C('#dfe6ef'), C('#ffffff'), C('#fbf3e4'), C('#ecdcbc'), C('#5f9dff'), C('#79a6e6')])
    col = (cw @ cs) / cw.sum(-1, keepdims=True)
    return col, al


def edge(sx, su, x0, x1, u0, u1, m, p=2.0):
    """1 inside, 0 at the border of the card, with the shape of an egg: no straight line can show."""
    q = (np.where(sx < 0, sx / x0, sx / x1) ** p + np.where(su < 0, su / u0, su / u1) ** p) ** (1 / p)
    return sstep(0.98, m, q)


def picture(n=512):
    """512 x 512 atlas: rows 0..351 the card behind, the square of 160 below left the card in front."""
    q = n / 512.0
    img = np.zeros((n, n, 4))
    img[..., :3] = C('#cfd8e6')
    h, w = int(352 * q), n
    su, sx = np.mgrid[0:h, 0:w] + 0.5
    sx, su = VX0 + sx / w * (VX1 - VX0), VU1 + su / h * (VU0 - VU1)
    col, al = light(sx, su, edge(sx, su, VX0, VX1, VU0, VU1, 0.38), edge(sx, su, VX0, VX1, VU0, VU1, 0.42, 2.5))
    img[:h] = kw.rgba(col, al)
    k = int(160 * q)
    su, sx = np.mgrid[0:k, 0:k] + 0.5
    sx, su = WX0 + sx / k * (WX1 - WX0), WU1 + su / k * (WU0 - WU1)
    p, r = np.arctan2(su, sx), np.hypot(sx, su)
    a = np.zeros_like(r)
    for (x0, u0), ang, wd, st, ln in [((8.5, -6.5), -0.55, 0.12, 0.95, 44), ((18.5, 4.5), -0.12, 0.11, 0.9, 40), ((2.5, -11.0), -1.0, 0.12, 0.7, 32)]:
        dx, du = sx - x0, su - u0
        d, rr = turn(np.arctan2(du, dx), ang), np.hypot(dx, du)
        j = np.exp(-(d / wd) ** 2) * (0.75 + 0.8 * fbm(d / wd * 1.2, rr * 0.05, 1.0, 3, 61 + int(ln))) * np.exp(-rr / (0.5 * ln)) * sstep(0.0, 3.0, rr)
        j = np.maximum(j, 0.8 * np.exp(-(rr / 1.9) ** 2))                      # the vent itself
        a = np.maximum(a, st * j)
    veil = 0.42 * sstep(12, 40, sx - 0.25 * su) * np.exp(-(turn(p, SUNWARD) / 0.8) ** 2) * (0.7 + 0.8 * fbm(p * 6.0, r * 0.03, 1.0, 4, 48))
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(veil, 0, 1))
    img[h:h + k, :k] = kw.rgba(np.broadcast_to(C('#fdf8ee'), sx.shape + (3,)), a * edge(sx - 22, su, WX0 - 22, WX1 - 22, WU0, WU1, 0.45))
    return img


def build(n=768):
    m = 512 if n >= 700 else 384
    B, col = nucleus(m, m)
    tex = resize(col, 512)
    fx = resize(picture(1024 if n >= 700 else 512), 512)
    glow = dict(emissive=(0.62, 0.64, 0.68), double_sided=True)
    back, front = AT - 27.0 * ex.VIEW, AT + 27.0 * ex.VIEW
    parts = [nifkit.Part('nucleus', B.mesh(60, 30), NAME + '.dds', emissive=(0.10, 0.10, 0.10)),
             kw.card('coma', NAME + '_fx.dds', back, VX0, VX1, VU0, VU1, (0, 0, 1, 352 / 512.0), 6, 4, 'blend', **glow),
             kw.card('jets', NAME + '_fx.dds', front, WX0, WX1, WU0, WU1, (0.5 / 512, 352.5 / 512, 159.5 / 512, 511.5 / 512), 2, 2, 'blend', **glow)]
    return parts, {NAME + '.dds': (tex, 'dxt1'), NAME + '_fx.dds': (fx, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
