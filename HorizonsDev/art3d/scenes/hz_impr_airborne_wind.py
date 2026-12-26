# -*- coding: ascii -*-
"""Round 10 "Strata", plan section 7 E8 - Airborne Wind Station (IMPROVEMENT_HZ_AIRBORNE_WIND, batch GS), home NW.

An airborne wind energy ground station of the rigid-kite kind tested in the 2010s: on the ground a small white
control hut, a big winch drum on two stands and a steel launch mast with a perch arm on top; from the perch a taut
tether (ONE camera-facing ribbon, soft edges, so it reads as a line and never as a pipe) runs up to a rigid kite
wing flying at z 140 north of the station: a white wing of 30 span with red tips, four rotor pods on its leading
edge, a tail boom with tailplane and fin. Ground station 22 x 22, mast 14 high. Solids on the ground run on down to
z = -20; the wing floats (no ground contact).

    python scenes\\hz_impr_airborne_wind.py [quick|full]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r10e_common as E  # noqa: E402
from _r10e_common import G, tk, preview  # noqa: E402
from _r8_gfx_improvements_common import C, box_mask, lay, fill, noise_img  # noqa: E402

NAME = 'hz_impr_airborne_wind'
HOME = 'NW'
WING = np.array([6.0, 34.0, 140.0])        # centre of the wing (local); north of the station, downwind
PERCH = np.array([5.0, 5.0, 14.4])

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.add('tether', 128, 128, 32, 128, pad=2)
A.grid(['hut', 'hut_end', 'roof', 'drum', 'drum_end', 'steel', 'mast', 'wing', 'wing_under', 'tip', 'pod',
        'rotor', 'dark'], 128, 0, 4, 32)


def p_hut(U, V, iw, ih):
    col = fill(U, '#e6e7e3') * (0.95 + 0.06 * noise_img(U, V, iw, ih, 0.2, 2))[..., None]
    col = lay(col, '#2d6aa3', box_mask(U, V, 0.62, 0.80, 0.25, 0.96))
    col = lay(col, '#2b3138', box_mask(U, V, 0.14, 0.42, 0.25, 0.50))
    return lay(col, '#7d7f80', V > 0.95)


def p_drum(U, V, iw, ih):
    col = fill(U, '#3a3d40')
    return col * (0.8 + 0.3 * (np.modf(V * 14)[0] > 0.5))[..., None]


def p_wing(U, V, iw, ih):
    col = fill(U, '#f2f3f1') * (0.96 + 0.04 * noise_img(U, V, iw, ih, 0.2, 3))[..., None]
    return lay(col, '#c8cbcc', (np.modf(U * 6)[0] < 0.03).astype(float) * 0.6)


def p_tether(U, V, iw, ih):
    """dark cable profile across U (gaussian, alpha 0 at both edges), fading to 0 over the last 3 % at both ends"""
    prof = np.exp(-((U - 0.5) / 0.22) ** 2)
    a = np.clip(prof * 1.25 - 0.1, 0, 1) * tk.smoothstep(0.0, 0.03, V) * tk.smoothstep(1.0, 0.97, V)
    col = fill(U, '#2a2b2d')
    return np.concatenate([col, a[..., None]], -1)


A.paint('hut', p_hut)
A.paint('hut_end', G.p_flat('#e6e7e3', 0.04, 4))
A.paint('roof', G.p_flat('#9fa4a7', 0.05, 5))
A.paint('drum', p_drum)
A.paint('drum_end', G.p_flat('#c9a227', 0.05, 6))
A.paint('steel', G.p_flat('#6c737a', 0.06, 7))
A.paint('mast', G.p_flat('#b9bfc4', 0.06, 8))
A.paint('wing', p_wing)
A.paint('wing_under', G.p_flat('#c7cacc', 0.04, 9))
A.paint('tip', G.p_flat('#c8352b', 0.04, 10))
A.paint('pod', G.p_flat('#5d6266', 0.05, 11))
A.paint('rotor', G.p_flat('#2b2e31', 0.04, 12))
A.paint('dark', G.p_flat('#26292b', 0.04, 13))
A.paint('tether', p_tether)

B = G.Builder()
S, W, T = 'solid', 'wing', 'tether'
# the control hut (west, front) with a flat overhanging roof
E.ybox(B, A, S, -6.0, -4.5, 0, 8.0, 6.0, 2.5, 6.0, 'hut_end', None, front='hut', faces='nsew')
E.fbox(B, A, S, -6.0, -4.5, 6.3, 0, 9.0, 7.0, 0.6, 'roof')
E.fbox(B, A, S, -4.0, -3.5, 7.0, 0, 1.2, 1.2, 0.8, 'steel')
# the winch: a drum lying east-west on two stands
DX, DY, DZ, DR = 4.0, -5.0, 4.4, 2.4
E.cyl(B, A, S, 0, 0, DR, 0, 0, 'drum', seg=12, cap='drum_end', axis=((DX - 2.8, DY, DZ), (DX + 2.8, DY, DZ)))
for sx in (-3.2, 3.2):
    E.ybox(B, A, S, DX + sx, DY, 0, 0.7, 3.6, -1.0, DZ + 0.4, 'steel', 'steel')
E.ybox(B, A, S, DX + 5.0, DY, 0, 2.2, 2.6, -1.0, 4.0, 'pod', 'pod')
# the launch mast: four tapering legs with braces, a perch arm on top
for sx in (-1, 1):
    for sy in (-1, 1):
        E.bar(B, A, S, (PERCH[0] + 2.0 * sx, PERCH[1] + 2.0 * sy, -6.0), (PERCH[0] + 0.5 * sx, PERCH[1] + 0.5 * sy, PERCH[2]),
              0.22, 'mast', seg=4)
for z in (4.0, 9.0):
    k = 2.0 - 1.5 * (z + 6.0) / (PERCH[2] + 6.0)
    E.bar(B, A, S, (PERCH[0] - k, PERCH[1] - k, z), (PERCH[0] + k, PERCH[1] - k, z), 0.12, 'mast', seg=3)
    E.bar(B, A, S, (PERCH[0] - k, PERCH[1] + k, z), (PERCH[0] - k, PERCH[1] - k, z), 0.12, 'mast', seg=3)
E.fbox(B, A, S, PERCH[0], PERCH[1], PERCH[2] + 0.3, 0, 9.0, 1.0, 0.6, 'steel')
for sx in (-4.2, 4.2):
    E.fbox(B, A, S, PERCH[0] + sx, PERCH[1], PERCH[2] + 1.2, 0, 0.5, 1.0, 1.6, 'steel')
E.cyl(B, A, S, 0, 0, 0.8, 0, 0, 'dark', seg=8, cap='dark', axis=((PERCH[0], PERCH[1] - 0.4, PERCH[2] + 1.0), (PERCH[0], PERCH[1] + 0.4, PERCH[2] + 1.0)))
# the kite: wing span along x, its upper face tilted toward the camera
E.fbox(B, A, W, WING[0], WING[1], WING[2], 90, 5.0, 30.0, 0.7, 'wing', top='wing', pitch=40, faces='nsewt')
E.fbox(B, A, W, WING[0], WING[1], WING[2] - 0.05, 90, 5.0, 30.0, 0.62, 'wing_under', faces='b', pitch=40)
for sx in (-1, 1):
    E.fbox(B, A, W, WING[0] + sx * 15.6, WING[1], WING[2], 90, 4.6, 1.4, 0.9, 'tip', pitch=40)
for px in (-9.0, -3.5, 3.5, 9.0):
    c = WING + [px, -2.6, -0.9]
    E.cyl(B, A, W, 0, 0, 0.55, 0, 0, 'pod', seg=6, cap='pod', axis=(c + [0, -1.6, -0.6], c + [0, 2.2, 0.8]))
    E.cyl(B, A, W, 0, 0, 2.2, 0, 0, 'rotor', seg=10, cap='rotor', axis=(c + [0, -1.75, -0.65], c + [0, -1.6, -0.6]))
TAIL = WING + [0, 9.0, 3.4]
E.bar(B, A, W, WING + [0, 1.6, 0.6], TAIL, 0.35, 'wing', seg=4)
E.fbox(B, A, W, TAIL[0], TAIL[1], TAIL[2], 90, 2.2, 9.0, 0.35, 'wing', pitch=40)
E.fbox(B, A, W, TAIL[0], TAIL[1], TAIL[2] + 1.6, 90, 2.2, 0.35, 3.2, 'tip', pitch=40)
# the tether: perch -> bridle point under the wing
E.ribbon(B, A, T, PERCH + [0, 0, 1.0], WING + [0, -1.0, -1.2], 1.6, 'tether', segs=1)
for sx in (-5.0, 5.0):
    E.ribbon(B, A, T, WING + [0, -1.0, -1.2] + [0, -0.8, -5.0], WING + [sx, -0.4, -0.4], 0.45, 'tether')


def ground(X, Y):
    rgb, a = E.earth_patch('#6f6450', '#857a63', seed=71, amount=0.55, radius=12.0, sx=1.0, sy=0.9)(X, Y)
    return rgb, a


E.contact_decal(B, A, 'decal', 14.0, solids=(S,), ground=ground, seed=21, rim=0.88)

SPEC = [(S, 'opaque', {}), (W, 'opaque', {}), ('decal', 'blend', {}), (T, 'blend', {'double_sided': True})]
NOTES = ('E8 Airborne Wind Station: control hut 8 x 6 (roof 6.6), winch drum r 2.4 on stands, launch mast with perch '
         'arm to 15.6; tether = one camera-facing soft ribbon 1.6 wide to the bridle; rigid kite wing span 30 (+ red '
         'tips), chord 5, four rotor pods, tail boom with tailplane and fin, centred at (6, 34, 140) local, upper '
         'face pitched 40 degrees toward the camera; soft sheet r 14.')


def wide():
    """extra view: the station at its home on the mine plot and the kite above, game zoom, uncropped"""
    import os
    d = os.path.join(E.OUT_R10, NAME)
    nif = os.path.join(d, NAME + '.nif')
    hx, hy = E.HOME[HOME]
    ms = [E.live('mine'), preview.Model(nif, 1.0, (hx, hy, 0.0)), E.live('town', (E.PLOT, 0, 0)),
          preview.Model(nif, 1.0, (E.PLOT + hx, hy, 0.0))]
    cam = E._cam_game(2, target=(E.PLOT / 2, 60.0, 0.0))
    im = E._render(ms, cam, 'grassland', 2)
    cam2 = preview.oblique(target=(hx + 4, hy + 20, 60.0), dist=330, pitch=45, W=1040, H=760, fov=40)
    im2 = E._render([preview.Model(nif, 1.0, (hx, hy, 0.0)), E.live('mine')], cam2, 'grassland', 2)
    out = G._sheet(os.path.join(d, 'wide.png'), [('game zoom, uncropped: mine plot and town plot, station at NW', im),
                                                   ('oblique: station, tether and kite', im2)])
    print(out)


if __name__ == '__main__':
    E.main(NAME, B, A, SPEC, HOME, NOTES)
    wide()
