"""Round 12 "Worldwright" - painter r12-art-c: the History screen's main-interface button (batch JK, Act III).

ONE picture: `hz_history_button`, an open book with a red ribbon and a quill. It is not a framed pack button: the
main interface draws it with setImageButton(...) at 28 x 28 px and the style Button_HUDSmall_Style
(HzHistory.createButton), i.e. ON the round parchment disc of the HUD buttons (Resource\\Civ4\\HUD\\HUD_button.tga),
beside the live advisor / options icons (Resource\\GUI\\HUD_icons_0.tga: one glossy object each, dark outline, no
frame, transparent ground). So this scene returns a canvas whose render() carries an ALPHA channel: the object is
opaque, the ground transparent (packed as A8R8G8B8 like every pack icon, alpha kept). The painted ground colour is
the disc's beige, so the soft edge pixels blend toward what the game draws under them.

    python icons_r12_jk.py            -> art/out/r12_jk/icon (RGBA png), big, sheet; plus r12_jk_hud.png, a preview
                                         on the HUD disc at 28 px beside the live HUD icons (when they can be read)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import paint as _P

ICONS = {}
DISC = '#c8b494'          # the HUD button disc's mean colour (HUD_button.tga, state Default)
FILL = 0.80               # share of the 64 px square the object fills (the live icons: about 20 of 28 px)


class AlphaCanvas(object):
    """A painted canvas plus an alpha mask (supersampled, 0..1): render() -> RGBA at the mode's output size."""

    def __init__(self, cv, alpha):
        self.cv = cv
        self.alpha = np.clip(alpha, 0, 1).astype(np.float32)

    def _alpha(self, w, h):
        from PIL import Image
        a = Image.fromarray((self.alpha * 255 + 0.5).astype(np.uint8), 'L')
        return a.resize((w, h), Image.LANCZOS)

    def render(self, sharpen=True):
        """The object scaled to FILL of the square and centred: the live HUD icons keep a margin inside the disc."""
        from PIL import Image
        im = self.cv.render(sharpen)
        im.putalpha(self._alpha(*im.size))
        w, h = im.size
        sw, shh = int(round(w * FILL)), int(round(h * FILL))
        out = Image.new('RGBA', (w, h), tuple(int(DISC[i:i + 2], 16) for i in (1, 3, 5)) + (0,))
        out.paste(im.resize((sw, shh), Image.LANCZOS), ((w - sw) // 2, (h - shh) // 2))
        return out

    def render_big(self, size=256):
        return self.cv.render_big(size)       # preview: the object on the disc colour (unscaled)


def hud(seed=None):
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed if seed is not None else seed_of(name))
            cv.fill(DISC)
            alpha = body(cv)
            return AlphaCanvas(cv, alpha)
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


def opaque(m, grow=0.014):
    """Alpha for a painted object of mask m: the mask itself, grown a little to keep the dark outline, softly."""
    return np.maximum(m, np.clip(blur(m, grow) * 2.2, 0, 1))


@hud()
def hz_history_button(cv):
    """An open book seen a little from above and in front: cream pages over a dark red binding, ruled lines, a red
    ribbon falling from the spine, a white quill resting on the right page."""
    OW = 0.022                                                     # bold outlines: the picture is shown at 28 px
    sx, top, bot = 0.50, 0.36, 0.74
    # the binding: slightly larger than the page block, showing below it
    cover = union(poly([(0.06, 0.40), (sx, 0.47), (0.94, 0.40), (0.94, 0.74), (sx, 0.82), (0.06, 0.74)]))
    # the page block: two pages whose top edges rise from the spine to the outer corners
    lp = poly([(0.10, top - 0.02), (0.30, top - 0.05), (sx, top + 0.05), (sx, bot + 0.02), (0.30, bot - 0.06), (0.10, bot - 0.04)])
    rp = poly([(0.90, top - 0.02), (0.70, top - 0.05), (sx, top + 0.05), (sx, bot + 0.02), (0.70, bot - 0.06), (0.90, bot - 0.04)])
    # the ribbon: from the spine down below the binding, a forked end
    rib = poly([(sx - 0.035, bot - 0.02), (sx + 0.035, bot - 0.02), (sx + 0.05, 0.95), (sx + 0.005, 0.90), (sx - 0.03, 0.96)])
    # the quill: a long feather from the right page up to the top right
    q0, q1 = (0.58, 0.58), (0.92, 0.08)
    vane = poly([(q0[0] + 0.04, q0[1] - 0.06), (0.74, 0.22), (q1[0], q1[1]), (0.96, 0.16), (0.86, 0.34), (q0[0] + 0.08, q0[1] - 0.06)])
    shaft = line([q0, (0.93, 0.10)], 0.012)
    S(cv, cover, vgrad('#a8302a', '#5a1410', 0.40, 0.82), bv=0.03, gl=0.5, sh=0.0, ol=0.85, ow=OW)
    S(cv, rib, vgrad('#e0403a', '#9a1e1a', bot, 0.96), bv=0.012, gl=0.5, sh=0.0, ol=0.85, ow=OW)
    for pg, d in ((lp, -1), (rp, 1)):
        S(cv, pg, hgrad('#fffbf0', '#e8dcc0', sx, sx + d * 0.40) if d > 0 else hgrad('#e8dcc0', '#fffbf0', 0.10, sx),
          bv=0.02, gl=0.35, sh=0.0, ol=0.85, ow=OW)
    # page edges at the outer bottom corners (the thickness of the block) and the ruled lines
    cv.over('#b8a888', lines([((0.12, bot - 0.035 + 0.012 * k), (0.30, bot - 0.055 + 0.012 * k)) for k in range(2)] +
                             [((0.88, bot - 0.035 + 0.012 * k), (0.70, bot - 0.055 + 0.012 * k)) for k in range(2)], 0.006))
    cv.over('#7a6a58', lines([((0.15, 0.45 + 0.07 * k), (0.44, 0.50 + 0.07 * k)) for k in range(3)] +
                             [((0.56, 0.50 + 0.07 * k), (0.70, 0.475 + 0.07 * k)) for k in range(3)], 0.014) * 0.75)
    cv.mul(blur(line([(sx, top + 0.06), (sx, bot + 0.01)], 0.03), 0.01), 0.35)          # the gutter shadow
    D(cv, line([(sx, top + 0.06), (sx, bot + 0.01)], 0.008), '#6a5a48')
    S(cv, vane, vgrad('#ffffff', '#9aa6ba', 0.08, 0.55), bv=0.02, gl=0.6, sh=0.0, ol=0.85, ow=OW)
    cv.over('#a8b0bc', lines([((0.70 + 0.04 * k, 0.40 - 0.07 * k), (0.78 + 0.04 * k, 0.36 - 0.07 * k)) for k in range(4)], 0.006) * vane)
    S(cv, shaft, '#e8d8a8', bv=0.004, gl=0.5, sh=0.0, ol=0.8, ow=OW * 0.6)
    S(cv, poly([(q0[0] - 0.01, q0[1] + 0.03), (q0[0] + 0.035, q0[1] - 0.025), (q0[0] + 0.015, q0[1] - 0.035)]), '#2a2a30', bv=0.003, gl=0.6, sh=0.0, ol=0.6)
    obj = union(cover, rib, lp, rp, vane, shaft)
    # a soft drop shadow under the book (part of the alpha, half transparent)
    shd = blur(shift(union(cover, rib), 0.015, 0.025), 0.02)
    return np.maximum(opaque(obj), shd * 0.35)


def hud_preview(outdir):
    """The rendered button on the HUD disc at 28 px, beside the live HUD icons, 6x enlarged -> r12_jk_hud.png."""
    from PIL import Image
    bts = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))       # ...\Civilization IV Beyond the Sword
    disc_p = os.path.join(bts, 'Resource', 'Civ4', 'HUD', 'HUD_button.tga')
    icons_p = os.path.join(HERE, '..', '..', 'Resource', 'GUI', 'HUD_icons_0.tga')
    ico = Image.open(os.path.join(outdir, 'icon', 'hz_history_button.png')).convert('RGBA').resize((28, 28), Image.LANCZOS)
    row = Image.new('RGBA', (28 * 9, 28), (52, 66, 84, 255))
    disc = Image.open(disc_p).convert('RGBA').crop((0, 0, 28, 28)) if os.path.exists(disc_p) else None
    live = Image.open(icons_p).convert('RGBA') if os.path.exists(icons_p) else None
    cells = [live.crop((28 * i, 0, 28 * i + 28, 28)) for i in (0, 3, 5, 9, 10, 11)] if live else []
    for i, im in enumerate(cells + [ico, ico]):
        x = 28 * i
        if disc is not None and i < len(cells) + 1:
            row.alpha_composite(disc, (x, 0))
        row.alpha_composite(im, (x, 0))
    out = os.path.join(outdir, 'r12_jk_hud.png')
    row.resize((row.width * 6, row.height * 6), Image.NEAREST).save(out)
    return out


if __name__ == '__main__':
    errs = run('icons_r12_jk', ICONS, 'r12_jk', procs=1)
    if not errs and _P.MODE == 'icon':
        print('  preview', hud_preview(os.path.join(HERE, 'out', 'r12_jk')))
