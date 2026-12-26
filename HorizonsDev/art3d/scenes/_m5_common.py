# -*- coding: utf-8 -*-
"""Private helpers of modeller M5 (round 6 space landmarks). NOT part of the kit; the kit files are not modified.

* decal sheet builder, texel -> world coordinate grids, rgba packing, notes writer, rotation helpers.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, ART)
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

# ------------------------------------------------------------------------------------------------ texture space
def texel_world(size, ex, ey):
    """World X (east), Y (north) of every texel centre of a size x size image that planar_uv maps onto
    [-ex, ex] x [-ey, ey] (image row 0 = north edge)."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    return (xx - 0.5) * 2 * ex, (0.5 - yy) * 2 * ey


def rgba(col, a):
    return np.concatenate([np.clip(col, 0, 1), np.clip(a, 0, 1)[..., None]], -1)


def fbm2(X, Y, scale, octaves=4, seed=0, Z=0.0):
    return tk.fbm(tk.p3(X, Y, Z), scale, octaves, seed).reshape(np.shape(X))


def ramp2(t, stops):
    t = np.asarray(t)
    return tk.ramp(t.ravel(), stops).reshape(t.shape + (3,))


def mix2(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


# ------------------------------------------------------------------------------------------------ geometry
def decal_sheet(ex, ey, nx, ny, zfun, keep=None):
    """Flat grid sheet over [-ex, ex] x [-ey, ey], heights zfun(X, Y), planar uv over the same extent, up normals.
    keep(X, Y) -> bool per vertex: triangles with no kept vertex are dropped (saves fill where the alpha is 0)."""
    X, Y = mk.field(nx, ny, 2 * ex, 2 * ey)
    Z = zfun(X, Y)
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    f = mk._grid_faces(nx, ny)
    if keep is not None:
        k = np.asarray(keep(X, Y)).ravel()
        f = f[k[f].any(1)]
        used = np.unique(f)
        remap = -np.ones(len(v), np.int64)
        remap[used] = np.arange(len(used))
        v, f = v[used], remap[f]
    m = mk.Mesh(v, f)
    mk.planar_uv(m, extent=(-ex, ex, -ey, ey))
    m.smooth_normals()
    return m


def write_notes(name, exaggerated, compromised, game_only):
    d = os.path.join(ART, 'out', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'notes.txt'), 'w', encoding='utf-8') as fh:
        fh.write('Exaggerated: %s\nCompromised: %s\nOnly the game can tell: %s\n' % (exaggerated, compromised, game_only))


def button(name, terrain, target=(0.0, 0.0, 0.0), dist=330.0, pitch=70.0, fov=36.0, yaw=0.0, sharpen=True):
    """Re-render <name>_button.dds/.png (64 x 64 A8R8G8B8, like landmark.button) with a chosen camera: flat decals
    read better from steeply above than from landmark.button's 38-degree close-up."""
    import preview
    from PIL import Image, ImageFilter
    sys.path.insert(0, os.path.join(os.path.dirname(ART), 'art'))
    import ddsio
    d = os.path.join(ART, 'out', name)
    m = preview.Model(os.path.join(d, name + '.nif'))
    cam = preview.oblique(target=target, dist=dist, pitch=pitch, yaw=yaw, W=512, H=512, fov=fov)
    img = preview.render([m], cam, terrain, grid=False)
    im = Image.fromarray(np.clip(np.round(img * 255), 0, 255).astype(np.uint8), 'RGB').resize((64, 64), Image.LANCZOS)
    if sharpen:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    im = im.convert('RGBA')
    ddsio.save_a8r8g8b8(im, os.path.join(d, name + '_button.dds'))
    im.save(os.path.join(d, name + '_button.png'))
    return os.path.join(d, name + '_button.png')


def texel_rect(size, x0, x1, y0, y1):
    """World X, Y of the texel centres of an image mapped by planar_uv onto [x0, x1] x [y0, y1] (row 0 = north)."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    return x0 + xx * (x1 - x0), y1 - yy * (y1 - y0)


def rect_sheet(x0, x1, y0, y1, nx, ny, zfun, keep=None):
    """decal_sheet over an off-centre rectangle; uv = planar over the same rectangle (pairs with texel_rect)."""
    X, Y = mk.field(nx, ny, x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2)
    Z = zfun(X, Y)
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    f = mk._grid_faces(nx, ny)
    if keep is not None:
        k = np.asarray(keep(X, Y)).ravel()
        f = f[k[f].any(1)]
        used = np.unique(f)
        remap = -np.ones(len(v), np.int64)
        remap[used] = np.arange(len(used))
        v, f = v[used], remap[f]
    m = mk.Mesh(v, f)
    mk.planar_uv(m, extent=(x0, x1, y0, y1))
    m.smooth_normals()
    return m


SUN = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])


def shadow_offset(dz):
    """Horizontal offset (dx, dy) from a point on a lower layer to the point dz higher that shades it."""
    return SUN[0] / SUN[2] * dz, SUN[1] / SUN[2] * dz


def atlas(m, u0, u1, v0, v1):
    """Squeeze a mesh's uvs (0..1) into the sub-rectangle [u0, u1] x [v0, v1] of a shared texture."""
    m.uv = np.stack([u0 + m.uv[:, 0] * (u1 - u0), v0 + m.uv[:, 1] * (v1 - v0)], 1)
    return m


def strip(path, profile, taper=None, closed=False):
    """Ribbon along a 2D path (N, 2): one row of vertices per path point, placed at the profile's (offset, height)
    pairs, offsets measured along the path's left-hand normal. taper (N,) in 0..1 scales the heights towards
    `taper_floor` (profile heights h -> floor + (h - floor) * taper). Faces wind counter-clockwise from above."""
    path = np.asarray(path, np.float64)
    prof = np.asarray(profile, np.float64)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    N, K = len(path), len(prof)
    tp = np.ones(N) if taper is None else np.asarray(taper, np.float64)
    floor = prof[:, 1].min()
    v = np.zeros((N, K, 3))
    for k in range(K):
        v[:, k, :2] = path + nrm * prof[k, 0]
        v[:, k, 2] = floor + (prof[k, 1] - floor) * tp
    f = mk._grid_faces(K, N)            # rows = path points, columns = profile points
    m = mk.Mesh(v.reshape(-1, 3), f)
    fn = m.face_normals()
    if fn[:, 2].sum() < 0:
        m.f = m.f[:, ::-1]
    return m


def card(width0, width1, height, rows=6, z0=0.0, gamma=1.3, lean=(0.0, 0.0)):
    """Vertical quad strip in the x-z plane, centred on x = 0, widening from width0 at z0 to width1 at the top;
    uv u across (0..1), v from 1 at the bottom to 0 at the top. lean = (dx, dy) of the top relative to the bottom."""
    zs = np.linspace(0, 1, rows + 1)
    w = width0 + (width1 - width0) * zs ** gamma
    v = []
    uv = []
    for i, s in enumerate(zs):
        dx, dy = lean[0] * s ** 2, lean[1] * s ** 2
        v += [[-w[i] / 2 + dx, dy, z0 + height * s], [w[i] / 2 + dx, dy, z0 + height * s]]
        uv += [[0.0, 1 - s], [1.0, 1 - s]]
    f = []
    for i in range(rows):
        a = 2 * i
        f += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    m = mk.Mesh(np.array(v), np.array(f), uv=np.array(uv))
    return m.smooth_normals()


def polar_field(radii, seg, hfun, cx=0.0, cy=0.0, ry_scale=1.0):
    """Disc-shaped heightfield: a centre vertex + one ring of `seg` vertices per radius (radii[0] > 0), heights
    hfun(X, Y, R, TH) (R = radius, TH = angle). ry_scale squashes it north-south (ellipse). Faces CCW from above;
    planar uv over the disc's bounding square; smooth normals."""
    radii = np.asarray(radii, np.float64)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    R = np.concatenate([[0.0], np.repeat(radii, seg)])
    TH = np.concatenate([[0.0], np.tile(a, len(radii))])
    X = cx + R * np.cos(TH)
    Y = cy + R * np.sin(TH) * ry_scale
    Z = hfun(X, Y, R, TH)
    v = np.stack([X, Y, Z], 1)
    f = []
    for j in range(seg):
        f.append((0, 1 + j, 1 + (j + 1) % seg))
    for k in range(1, len(radii)):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(v, np.array(f))
    rmax = radii[-1]
    mk.planar_uv(m, extent=(cx - rmax, cx + rmax, cy - rmax * ry_scale, cy + rmax * ry_scale))
    return m.smooth_normals()


def ribbon3d(path, widths, side):
    """Ribbon along a 3D path (N, 3): at each point the cross-section spans +-width/2 along side[i] (N, 3) (unit
    vectors). uv: u across (0..1), v along the path (0 at the start, 1 at the end, by arc length)."""
    path = np.asarray(path, np.float64)
    side = np.asarray(side, np.float64)
    w = np.asarray(widths, np.float64)[:, None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    s = L / max(L[-1], 1e-9)
    v = np.stack([path - side * w / 2, path + side * w / 2], 1).reshape(-1, 3)
    uv = np.stack([np.stack([np.zeros(len(s)), s], 1), np.stack([np.ones(len(s)), s], 1)], 1).reshape(-1, 2)
    f = []
    for i in range(len(path) - 1):
        a = 2 * i
        f += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    return mk.Mesh(v, np.array(f), uv=uv).smooth_normals()


def cells(X, Y, pts):
    """F1, F2 distances to the nearest / second-nearest of pts (M, 2) - cellular pattern."""
    P = np.stack([np.ravel(X), np.ravel(Y)], 1)
    d = np.sqrt(((P[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
    d.sort(1)
    return d[:, 0].reshape(np.shape(X)), d[:, 1].reshape(np.shape(X))


def align_z_to(m, d):
    """Rotate a mesh (built along +z from the origin) so +z points along direction d. In place; returns m."""
    d = np.asarray(d, np.float64)
    d = d / np.linalg.norm(d)
    z = np.array([0.0, 0.0, 1.0])
    v = np.cross(z, d)
    c = float(z @ d)
    if np.linalg.norm(v) < 1e-9:
        R = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + vx + vx @ vx * (1 / (1 + c))
    m.v = m.v @ R.T
    if m.n is not None:
        m.n = m.n @ R.T
    return m


def crossed_cards(width0, width1, length, n=3, rows=5, gamma=1.0):
    """n cards around the +z axis (crossed at 180/n degrees), widening from width0 to width1 over `length`."""
    ms = []
    for k in range(n):
        cm = card(width0, width1, length, rows=rows, gamma=gamma)
        cm.rotate_z(180.0 * k / n)
        ms.append(cm)
    return mk.merge(ms)


def quad(cx, cy, cz, ax, ay, ux, uy):
    """A flat quad centred at (cx, cy, cz) spanned by half-axis vectors ux (u direction) and uy (v direction, v grows
    towards -uy so the image's top row lies along +uy). uv 0..1 over the quad."""
    c = np.array([cx, cy, cz], np.float64)
    ux, uy = np.asarray(ux, np.float64) * ax, np.asarray(uy, np.float64) * ay
    v = np.array([c - ux - uy, c + ux - uy, c + ux + uy, c - ux + uy])
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], np.float64)
    m = mk.Mesh(v, np.array([(0, 1, 2), (0, 2, 3)]), uv=uv)
    return m.smooth_normals()
