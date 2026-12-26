# -*- coding: utf-8 -*-
"""glview - GPU previewer for landmark models (moderngl). Loads the finished .nif + .dds back from disk.

    python glview.py OUT.png SPEC [SPEC ...] [--cols=3] [--drop=6] [--relief=14] [--cell=640x430] [--yaw=0] [--zoom=1]
    SPEC = path/to/model.nif@terrain[@scale]          several models -> one contact sheet

Every cell shows the close view (a plot is about 330 px wide, like the bench pictures "z08") and, in the corner, the
default game zoom (a plot about 120 px wide). It draws what the game's fixed-function pipeline draws:
  * light per VERTEX (Gouraud), clamped to 1 before the texture is multiplied in - preview.py lights per pixel and does
    not clamp, which flatters coarse meshes;
  * the real terrain textures on UNEVEN ground (terrains.py), `drop` units under the model's origin (coasts, see
    README "no slabs, no walls"); water terrains: sea floor at z -24 and the half transparent water plane last;
  * alpha test, blending, depth-write and two-sided flags from the model's own properties; the DDS's own mip levels.
A sheet of a dozen models takes a few seconds, against about a minute per model for preview.py on the CPU.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nifkit          # noqa: E402
import terrains        # noqa: E402
import texkit          # noqa: E402

PLOT = 180.0
SUN = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])
FLOOR = -24.0

VS = '''#version 330
uniform mat4 mvp; uniform vec3 amb; uniform vec3 dif; uniform vec3 emi; uniform vec3 sun; uniform int mode;
in vec3 v; in vec3 n; in vec2 t; in vec4 c;
out vec2 uv; out vec3 lf; out vec3 lb; out float va;
void main(){
  gl_Position = mvp * vec4(v, 1.0); uv = t; va = 1.0;
  if(mode == 2){ lf = vec3(1.0); lb = lf; return; }
  vec3 A = amb, D = dif;
  if(mode == 1){ A = c.rgb; D = c.rgb; va = c.a; }
  vec3 N = normalize(n); float d = dot(N, sun);
  lf = min(emi + A * 0.30 + D * 0.95 * max(d, 0.0), vec3(1.0));
  lb = lf;                       // Direct3D 9 lights a vertex once: the back of a two-sided face looks like its front
}'''
FS = '''#version 330
uniform sampler2D tex; uniform int atest; uniform float thr; uniform float opacity;
in vec2 uv; in vec3 lf; in vec3 lb; in float va; out vec4 o;
void main(){
  vec4 T = texture(tex, uv); float a = T.a * va * opacity;
  if(atest == 1 && a * 255.0 <= thr) discard;
  o = vec4(T.rgb * (gl_FrontFacing ? lf : lb), a);
}'''


class View(object):
    def __init__(self):
        import moderngl
        self.gl = moderngl
        self.ctx = moderngl.create_standalone_context()
        self.prog = self.ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.prog['sun'].value = tuple(SUN)
        self._tex = {}
        self._ground = {}
        self._fbo = {}

    # ---------------------------------------------------------------------------------------- resources
    def texture(self, levels, key=None, repeat=True):
        if key is not None and key in self._tex:
            return self._tex[key]
        h, w = levels[0].shape[:2]
        t = self.ctx.texture((w, h), 4, np.ascontiguousarray(levels[0]).tobytes())
        t.build_mipmaps()
        for i, l in enumerate(levels[1:], 1):
            t.write(np.ascontiguousarray(l).tobytes(), level=i)
        t.filter = (self.gl.LINEAR_MIPMAP_LINEAR, self.gl.LINEAR)
        t.repeat_x = t.repeat_y = repeat
        if key is not None:
            self._tex[key] = t
        return t

    def vao(self, v, f, n, uv, c=None):
        c = np.ones((len(v), 4)) if c is None else c
        d = np.concatenate([v, n, uv, c], 1).astype('f4')
        vbo = self.ctx.buffer(d.tobytes())
        ibo = self.ctx.buffer(np.asarray(f, 'i4').tobytes())
        return self.ctx.vertex_array(self.prog, [(vbo, '3f 3f 2f 4f', 'v', 'n', 't', 'c')], ibo)

    def model(self, path, scale=1.0, offset=(0, 0, 0)):
        m = nifkit.load(path)
        out = []
        for s in m['shapes']:
            if s.get('hidden') or not len(s['f']):
                continue
            v = s['v'] * scale + np.asarray(offset, np.float64)
            n = s['n'] if s['n'] is not None else nifkit.vertex_normals(v, s['f'])
            uv = s['uv'] if s['uv'] is not None else np.zeros((len(v), 2))
            nm = s['props']['textures'].get('base', (None,))[0]
            p = nifkit.find_texture(path, nm) if nm else None
            if p:
                lv = texkit.load_dds(p, all_levels=True)[0]
            else:
                lv = [np.array([[[255, 0, 255, 255]]], np.uint8)] if nm else [np.full((1, 1, 4), 255, np.uint8)]
            out.append(dict(vao=self.vao(v, s['f'], n, uv, s['c']), tex=self.texture(lv, p), p=s['props'],
                            vc=s['c'] is not None, centre=(v.min(0) + v.max(0)) / 2, lo=v.min(0), hi=v.max(0),
                            tris=len(s['f']), name=s['name']))
        return out

    def parts(self, parts, textures):
        """Shapes straight from nifkit Parts and {file: (image 0..1, fmt)} - no files, for quick design rounds."""
        out = []
        for p in parts:
            a = texkit._u8(textures[p.texture][0])
            al, th, z = nifkit.KINDS[p.kind]
            pr = dict(alpha_flags=al, alpha_threshold=p.threshold or 0, zflags=0xF if z is None else z, vertex_mode=2 if p.c is not None else 0,
                      draw_mode=3 if p.double_sided else 0, material=dict(ambient=p.ambient, diffuse=p.diffuse, emissive=p.emissive, alpha=p.alpha))
            out.append(dict(vao=self.vao(p.v, p.f, p.n, p.uv, p.c), tex=self.texture(texkit.mip_chain(a)), p=pr, vc=p.c is not None,
                            centre=(p.v.min(0) + p.v.max(0)) / 2, lo=p.v.min(0), hi=p.v.max(0), tris=len(p.f), name=p.name))
        return out

    def ground(self, terrain, relief, drop, seed=1):
        k = (terrain, relief, drop, seed)
        if k in self._ground:
            return self._ground[k]
        t = terrains.get(terrain)
        tiles = [np.clip(x * 255, 0, 255).astype(np.uint8) for x in t['tiles']]
        N, ts = 7, tiles[0].shape[0]
        rng = np.random.default_rng(3)
        atlas = np.zeros((N * ts, N * ts, 4), np.uint8)
        atlas[..., 3] = 255
        for r in range(N):
            for q in range(N):
                atlas[r * ts:(r + 1) * ts, q * ts:(q + 1) * ts, :3] = tiles[int(rng.integers(len(tiles)))]
        if t['open_space']:
            st = rng.random(atlas.shape[:2]) > 0.9988
            atlas[st, :3] = rng.integers(60, 220, (int(st.sum()), 1))
        n, size = 141, PLOT * N
        xs = np.linspace(-size / 2, size / 2, n)
        X, Y = np.meshgrid(xs, xs)
        if t['water']:
            H = np.full(X.shape, FLOOR)
        else:
            P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
            h = (texkit.fbm(P, 1 / 140.0, 3, seed) - 0.5) * 2 + 0.6 * (texkit.fbm(P, 1 / 55.0, 2, seed + 7) - 0.5)
            h = h.reshape(X.shape)
            h = (h - h[n // 2, n // 2]) / max(np.abs(h - h[n // 2, n // 2]).max(), 1e-6)
            H = h * relief * 0.6 - relief * 0.45 * np.clip(-Y / PLOT, -1.0, 1.5) - drop
        v = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
        i = np.arange((n - 1) * (n - 1))
        a = (i // (n - 1)) * n + i % (n - 1)
        f = np.concatenate([np.stack([a, a + 1, a + n + 1], 1), np.stack([a, a + n + 1, a + n], 1)])
        uv = np.stack([(X.ravel() + size / 2) / size, (size / 2 - Y.ravel()) / size], 1)
        g = dict(vao=self.vao(v, f, np.tile([0.0, 0.0, 1.0], (len(v), 1)), uv), tex=self.texture([atlas]), water=None,
                 sky=(0, 0, 0) if t['source'] == 'P2K' else (0.62, 0.72, 0.84), name=t['type'])
        if t['water']:
            wp = terrains.water_plane()
            img = np.clip(wp['img'] * 255, 0, 255).astype(np.uint8).copy()
            img[..., 3] = 255
            s = 2000.0
            wv = np.array([[-s, -s, 0], [s, -s, 0], [s, s, 0], [-s, s, 0]], float)
            r = 2 * s / wp['repeat_units']
            g['water'] = (self.vao(wv, np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0.0, 0, 1], (4, 1)),
                                   np.array([[0, r], [r, r], [r, 0], [0, 0]], float)), self.texture([img]), wp['alpha'])
        self._ground[k] = g
        return g

    # ---------------------------------------------------------------------------------------- drawing
    def _mvp(self, target, dist, pitch, yaw, W, H, fov):
        a, y = math.radians(pitch), math.radians(yaw)
        t = np.asarray(target, float)
        eye = t + dist * np.array([-math.sin(y) * math.cos(a), -math.cos(y) * math.cos(a), math.sin(a)])
        f = (t - eye) / np.linalg.norm(t - eye)
        r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -f
        V[:3, 3] = -V[:3, :3] @ eye
        near, far = max(dist * 0.05, 5.0), dist * 6 + 3000
        k = 1 / math.tan(math.radians(fov) / 2)
        P = np.zeros((4, 4))
        P[0, 0], P[1, 1] = k * H / W, k
        P[2, 2], P[2, 3], P[3, 2] = (far + near) / (near - far), 2 * far * near / (near - far), -1
        return P @ V, eye, f, k * H / 2

    def draw(self, shapes, terrain, W, H, plot_px, pitch=50.0, yaw=0.0, target=(0, 0, 12), relief=14.0, drop=6.0, fov=36.0, grid=False):
        gl, ctx, pr = self.gl, self.ctx, self.prog
        dist = PLOT * (H / 2 / math.tan(math.radians(fov) / 2)) / plot_px
        M, eye, fwd, _ = self._mvp(target, dist, pitch, yaw, W, H, fov)
        key = (W, H)
        if key not in self._fbo:
            ms = ctx.framebuffer([ctx.renderbuffer((W, H), 4, samples=8)], ctx.depth_renderbuffer((W, H), samples=8))
            self._fbo[key] = (ms, ctx.simple_framebuffer((W, H), 4))
        ms, out = self._fbo[key]
        ms.use()
        g = self.ground(terrain, relief, drop)
        ctx.clear(*g['sky'], 1.0, depth=1.0)
        ctx.enable(gl.DEPTH_TEST)
        ctx.depth_func = '<='
        pr['mvp'].write(M.T.astype('f4').tobytes())

        def put(vao, tex, mode, amb=(1, 1, 1), dif=(1, 1, 1), emi=(0, 0, 0), atest=0, thr=0, op=1.0):
            pr['mode'].value, pr['atest'].value, pr['thr'].value, pr['opacity'].value = mode, atest, float(thr), op
            pr['amb'].value, pr['dif'].value, pr['emi'].value = tuple(amb), tuple(dif), tuple(emi)
            tex.use(0)
            vao.render()
        ctx.disable(gl.BLEND | gl.CULL_FACE)
        ms.depth_mask = True
        put(g['vao'], g['tex'], 2)
        its = []
        for i, s in enumerate(shapes):                       # as the engine: what is not blended, or blended without sorter (kind 'under'), at once in
            af = s['p']['alpha_flags']                       # the order of the scene; everything else that is blended at the end, the farthest first
            late = af is not None and bool(af & 1) and not af >> 13 & 1
            its.append((late, -float((s['centre'] - eye) @ fwd) if late else 0.0, i, s))
        its.sort(key=lambda x: x[:3])
        ctx.front_face = 'ccw'
        for _, _, _, s in its:
            p, mat = s['p'], s['p']['material'] or dict(ambient=(1, 1, 1), diffuse=(1, 1, 1), emissive=(0, 0, 0), alpha=1.0)
            af = p['alpha_flags']
            blend = af is not None and bool(af & 1)
            if blend:
                ctx.enable(gl.BLEND)
                ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE
            else:
                ctx.disable(gl.BLEND)
            if p['draw_mode'] == 3:
                ctx.disable(gl.CULL_FACE)
            else:
                ctx.enable(gl.CULL_FACE)
            ms.depth_mask = bool((p['zflags'] >> 1) & 1)
            put(s['vao'], s['tex'], 1 if s['vc'] and p['vertex_mode'] == 2 else 0, mat['ambient'], mat['diffuse'], mat['emissive'],
                1 if af is not None and (af >> 9) & 1 else 0, p['alpha_threshold'], mat.get('alpha', 1.0))
        ms.depth_mask = True
        ctx.disable(gl.CULL_FACE)
        if g['water']:
            ctx.enable(gl.BLEND)
            ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE
            put(g['water'][0], g['water'][1], 2, op=g['water'][2])
        ctx.disable(gl.BLEND)
        ctx.copy_framebuffer(out, ms)
        a = np.frombuffer(out.read(components=3), np.uint8).reshape(H, W, 3)[::-1]
        return Image.fromarray(a.copy(), 'RGB')


PITCH = 200.0        # the game shows improvement models at 0.9 of their size (measured 2026-12-22)


def nine(parts):
    """The parts of a tile improvement and of its eight neighbours."""
    import copy
    out = []
    for a in (-PITCH, 0, PITCH):
        for b in (PITCH, 0, -PITCH):
            for p in parts:
                if p.name == 'preview_sea' and (a or b):
                    continue
                q = copy.copy(p)
                q.v = p.v + np.array([a, b, 0.0])
                out.append(q)
    return out


def tiles(parts, textures, terrains_, out, cell=(900, 640), compare=None, label='', view=None, relief=6.0, drop=3.0):
    """Picture of a tile improvement: alone and close | with eight neighbours | normal playing distance."""
    V = view or View()
    W, H = cell
    tl = [terrains_] if isinstance(terrains_, str) else list(terrains_)
    sets = [('new ' + label, V.parts(parts, textures), V.parts(nine(parts), textures))]
    if compare and os.path.exists(compare):
        old = V.model(compare)
        sets.append(('now', old, sum([V.model(compare, 1.0, (a, b, 0.0)) for a in (-PITCH, 0, PITCH) for b in (PITCH, 0, -PITCH)], [])))
    im = Image.new('RGB', (2 * W + 12, len(tl) * len(sets) * (H + 18)), (20, 22, 26))
    d = ImageDraw.Draw(im)
    r = 0
    for t in tl:
        for nm, one, all_ in sets:
            y = r * (H + 18) + 16
            im.paste(V.draw(one, t, W, H, 0.62 * W, target=(0, 0, 4), drop=drop, relief=relief), (0, y))
            im.paste(V.draw(all_, t, W, H, 0.34 * W, target=(0, 0, 4), drop=drop, relief=relief), (W + 6, y))
            iw, ih = W // 3, H // 3
            im.paste(V.draw(all_, t, iw, ih, 118 * 0.62, target=(0, 0, 4), drop=drop, relief=relief), (2 * W + 6 - iw - 2, y + H - ih - 2))
            d.text((3, y - 14), '%s on %s: %d tris, top %.0f' % (nm, t, sum(s['tris'] for s in one), max(s['hi'][2] for s in one)), fill=(235, 235, 235))
            r += 1
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    return out


def quick(parts, textures, terrains_, out, cell=(900, 640), drop=6.0, relief=14.0, zoom=1.0, compare=None, label='', view=None):
    """Design-round picture of an unsaved model: one row per terrain (close view + game zoom), optionally the present
    model (compare = nif path) beside it. Tile improvements (hz_impr_*) are shown alone and with their neighbours."""
    if label.startswith('hz_impr'):
        return tiles(parts, textures, terrains_, out, cell, compare, label, view)
    V = view or View()
    W, H = cell
    tl = [terrains_] if isinstance(terrains_, str) else list(terrains_)
    sets = [('new ' + label, V.parts(parts, textures))]
    if compare and os.path.exists(compare):
        sets.append(('now', V.model(compare)))
    im = Image.new('RGB', (len(sets) * (W + 6), len(tl) * (H + 18)), (20, 22, 26))
    d = ImageDraw.Draw(im)
    for r, t in enumerate(tl):
        for c, (nm, sh) in enumerate(sets):
            z = max(s['hi'][2] for s in sh)
            a = V.draw(sh, t, W, H, 300 * W / 640.0 * zoom, target=(0, 0, min(z, 100) * 0.35), drop=drop, relief=relief)
            iw, ih = W // 3, H // 3
            b = V.draw(sh, t, iw, ih, 118, target=(0, 0, min(z, 100) * 0.3), drop=drop, relief=relief)
            x, y = c * (W + 6), r * (H + 18) + 16
            im.paste(a, (x, y))
            im.paste(b, (x + W - iw - 2, y + H - ih - 2))
            d.text((x + 3, y - 14), '%s on %s: %d tris, top %.0f' % (nm, t, sum(s['tris'] for s in sh), z), fill=(235, 235, 235))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    return out


def sheet(specs, out, cols=3, cell=(640, 430), drop=6.0, relief=14.0, yaw=0.0, zoom=1.0, extra=None, view=None):
    """specs: list of (nif, terrain[, scale[, label]]); extra: list of (nif, scale, offset) drawn with every model."""
    V = view or View()
    W, H = cell
    rows = (len(specs) + cols - 1) // cols
    im = Image.new('RGB', (cols * (W + 6) + 6, rows * (H + 22) + 6), (20, 22, 26))
    d = ImageDraw.Draw(im)
    ex = []
    for e in (extra or []):
        ex += V.model(*e)
    for i, sp in enumerate(specs):
        nif, terr = sp[0], sp[1]
        sc = float(sp[2]) if len(sp) > 2 and sp[2] else 1.0
        r, c = divmod(i, cols)
        x, y = 6 + c * (W + 6), 6 + r * (H + 22)
        sh = V.model(nif, sc)
        z = max(s['hi'][2] for s in sh)
        a = V.draw(sh + ex, terr, W, H, 300 * W / 640.0 * zoom, target=(0, 0, min(z, 100) * 0.35), drop=drop, relief=relief, yaw=yaw)
        iw, ih = W // 3, H // 3
        b = V.draw(sh + ex, terr, iw, ih, 118, target=(0, 0, min(z, 100) * 0.3), drop=drop, relief=relief, yaw=yaw)
        im.paste(a, (x, y + 16))
        im.paste(b, (x + W - iw - 2, y + 16 + H - ih - 2))
        d.rectangle([x + W - iw - 3, y + 15 + H - ih - 2, x + W - 2, y + 15 + H - 1], outline=(255, 255, 255))
        lab = sp[3] if len(sp) > 3 else os.path.splitext(os.path.basename(nif))[0]
        d.text((x + 2, y + 2), '%s on %s, %d tris, top %.0f' % (lab, terr, sum(s['tris'] for s in sh), z), fill=(235, 235, 235))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    return out


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--') and '=' in x)
    if len(a) < 2:
        print(__doc__)
        sys.exit(1)
    sp = []
    for s in a[1:]:
        q = s.split('@')
        sp.append((q[0], q[1] if len(q) > 1 else 'grassland', q[2] if len(q) > 2 else 1.0))
    print(sheet(sp, a[0], int(o.get('cols', 3)), tuple(int(v) for v in o.get('cell', '640x430').split('x')),
                float(o.get('drop', 6)), float(o.get('relief', 14)), float(o.get('yaw', 0)), float(o.get('zoom', 1))))
