"""r11kit - the round-11 "Grandeur" painting kit: a picture in a few lines.

Built on paint.py / kit.py / kit_extra.py and on the best tested helpers of rounds 8 (jointed figures and animals of
icons_r8_units_a, rooms / crowds of icons_r8_threads_a, the promotion field of icons_r8_promo).  Read
HZ\\content\\r11\\ART_BRIEF_R11.md first.  A painter module looks like this:

    from r11kit import *
    ICONS = {}
    tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

    @tech('medieval', thread='RP')                    # backdrop by era, azure finish, thread seal
    def hz_tech_fire_lances(cv):
        fire_lance(cv, 0.50, 0.50, 0.80, ang=35)

    @building('renaissance', 'town')                  # setting, bronze / steel finish by era
    def hz_post_house(cv):
        b = house(cv, 0.47, 0.86, 0.66, 0.36, wall=PLASTER, roof='hip', windows='rows')
        sign(cv, 0.80, 0.44, 0.11, posthorn)

    @wonder('renaissance', 'sea', flank='rocks')       # icon AND splash from one function
    def hz_cordouan_lighthouse(cv): ...

    if __name__ == '__main__':
        run(__name__, ICONS, 'r11_mine')              # renders, sheets, lint -> art/out/r11_mine/

Conventions: x 0..1 is the central square, y 0 (top) .. 1 (bottom), 1.0 = picture height; light from the top left.
Every MOTIF has the signature  motif(cv, cx, cy, s, **style)  and fills a box of height s centred at (cx, cy), so
motifs can be swapped, combined (`emblem`) and put on signs.  Things that STAND (buildings, people, vehicles on the
ground) take (cv, cx, base, ...) with base = the ground line.  A scene body only paints the subject: the decorator
makes the canvas (seed from the id), paints the setting, and finishes (frame, badge, vignette).
"""
import math
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np
from scipy import ndimage as ndi
from paint import *                                   # noqa: F401,F403  (Canvas, masks, colours, fin, MODE ...)
import paint as _P
import kit as _kit_mod
import kit_people as KP


class _KitR11(object):
    """kit.py as the round-11 scenes see it (`K.`): every name passes straight through to kit.py, except `dish`, which
    kit.py draws as a crescent - here it is the parabolic dish of icons_r11_rv.dish_ on kit.dish's pedestal, with
    kit.dish's signature (art fix pass 2026-11-29; kit.py itself is untouched, so older rounds keep their pictures)."""

    def __getattr__(self, name):
        return getattr(_kit_mod, name)

    @staticmethod
    def dish(cv, cx, base, s=0.4, col='#eef2f6', ang=-35):
        """Radio telescope on a pedestal: a filled three-quarter dish (rim, bowl shading, feed arm) tilted ang deg."""
        cv.shape(poly([(cx - s * 0.16, base), (cx - s * 0.05, base - s * 0.42), (cx + s * 0.05, base - s * 0.42), (cx + s * 0.16, base)]),
                 _kit_mod.STEEL, bevel=0.012)
        px, py, r = cx, base - s * 0.5, s * 0.5
        S(cv, rot(ell(px, py, r, r * 0.45), ang, px, py), rgrad(px - r * 0.3, py - r * 0.2, r * 1.6, '#ffffff', darken(col, 0.3)), bv=r * 0.25, gl=0.7, sh=0.35)
        D(cv, rot(ell(px + r * 0.05, py + r * 0.04, r * 0.8, r * 0.33), ang, px, py), darken(col, 0.12))
        a = math.radians(ang)
        fx, fy = px - math.sin(a) * r * 0.6, py - math.cos(a) * r * 0.6
        thin(cv, line([(px, py), (fx, fy)], mw(0.012, 0.004)), '#8a9098', sh=0.1)
        S(cv, ell(fx, fy, r * 0.08), '#5a6068', bv=0.004, sh=0.1)


K = _KitR11()
import kit_extra as X
# tested round-8 helpers (not copied: imported, so a fix there reaches us)
from icons_r8_units_a import (fig, pz, horse, camel, elephant, wheel, puffs, fire_jet, rigging, taper, thin, limb,
                              rects, lines, ells, polys, bez, torso_m, grass)
from icons_r8_threads_a import busts, room, window_view, inside, wreath, planks
from icons_r8_promo import field as promo_field, chevrons, pips, ribbon as promo_ribbon, cloth

ICON = (MODE == 'icon')
SPLASH = (MODE == 'splash')

# ================================================================================================ basics
STONE, SAND, BRICK, WOOD, MARBLE = K.STONE, K.SAND, K.BRICK, K.WOOD, K.MARBLE
GRANITE, ADOBE, GOLD, JADE, SLATE = K.GRANITE, K.ADOBE, K.GOLD, K.JADE, K.SLATE
STEEL, GLASS, HULL = K.STEEL, K.GLASS, K.HULL
PLASTER, TIMBER, TILE, COPPER, IRON = '#e8dcc0', '#5a3a22', '#b0533a', '#c87a48', '#4a4e56'
CONCRETE, SNOW, PORCELAIN, COBALT, BRASS = '#b8b4aa', '#eef4f8', '#f4f2ec', '#2a4aa8', '#d8b04a'
SKINS = ('#ecc4a4', '#dcaa84', '#c8926a', '#a87454', '#8a5a3c')

ERAS = ('prehistoric', 'ancient', 'classical', 'medieval', 'renaissance', 'industrial', 'atomic', 'information',
        'nanotech', 'transhuman', 'stellar')
_ERA_ALIAS = {'anci': 'ancient', 'clas': 'classical', 'medi': 'medieval', 'rena': 'renaissance', 'indu': 'industrial',
              'atom': 'atomic', 'modern': 'atomic', 'info': 'information', 'nano': 'nanotech', 'tran': 'transhuman',
              'stel': 'stellar', 'prehi': 'prehistoric', 'galactic': 'stellar', 'future': 'nanotech'}


def era_i(era):
    """0 (prehistoric) .. 10 (stellar); accepts 'MEDI', 'medieval', 'Medieval' ..."""
    e = str(era).lower()
    e = _ERA_ALIAS.get(e[:5], _ERA_ALIAS.get(e[:4], e))
    return ERAS.index(e) if e in ERAS else 4


def seed_of(name):
    return zlib.crc32(name.encode('utf-8')) & 0x7fffffff


def mw(icon, other):
    """Mode-dependent width: thin lines must survive the 6x reduction of an icon."""
    return icon if ICON else other


def S(cv, m, col, bv=0.012, gl=0.25, sh=0.3, ol=0.55, depth=1.0, grad=0.18, ow=None):
    """A solid piece: bevel light, drop shadow, dark outline."""
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sh, outline=ol, ow=ow if ow is not None else mw(0.012, 0.005),
             grad=grad)


def D(cv, m, col, bv=0.006, gl=0.2, ol=0.35, depth=1.0):
    """A detail lying ON another piece: no drop shadow, light outline."""
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=0, outline=ol, ow=mw(0.008, 0.004))


def glowdot(cv, x, y, r, col='#fff2b0', strength=0.9):
    cv.glow(ell(x, y, r), col, r * 2.5, strength)
    cv.over(lighten(col, 0.5), ell(x, y, r * 0.6))


def tp(pts, cx, cy, s=1.0, ang=0.0):
    """Transform points given in a unit box (-0.5..0.5, y down) to the picture: scale s, rotate ang (deg, CCW)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x * ca + y * sa) * s, cy + (-x * sa + y * ca) * s) for x, y in pts]


def shadow_under(cv, cx, base, w, a=0.45):
    cv.mul(blur(ell(cx, base + 0.008, w / 2, w * 0.07), 0.012), a)


# ================================================================================================ settings
PARCH = {0: '#d8c08a', 1: '#dcc18c', 2: '#e2cf9e', 3: '#dcc8a0', 4: '#e6d2a6'}
FIELD = {5: ('#28303e', '#64748c'), 6: ('#173a3e', '#3f8086'), 7: ('#101c3c', '#34508e'), 8: ('#1e1436', '#5a3e8a'),
         9: ('#0a0c1e', '#2c3060'), 10: ('#06070f', '#22264a')}
WALLS = {0: ('#8a6a4a', '#5a4030'), 1: ('#c8a070', '#7a5a3a'), 2: ('#e4d6b8', '#9a8a6a'), 3: ('#a8a094', '#5a544c'),
         4: ('#d8c098', '#6a4a2c'), 5: ('#7a4a3a', '#4a3a30'), 6: ('#b8c8b0', '#6a6a60'), 7: ('#d8dce2', '#7a8088'),
         8: ('#e4e8f0', '#8890a0'), 9: ('#dce6ec', '#7890a0'), 10: ('#d4dcec', '#6a7494')}
GROUNDS = {'town': '#a89a70', 'country': '#6a9a48', 'meadow': '#72a84c', 'steppe': '#b0a462', 'desert': '#d8b070',
           'snow': '#e4ecf2', 'forest': '#4a7a3a', 'mountain': '#7a8a5a', 'river': '#6a9a48', 'coast': '#c8b07a',
           'city': '#8a8a86', 'industrial': '#6a6258', 'night': '#2a3040', 'harbour': '#9a9488', 'sea': None, 'tundra': '#a8a888'}
BODY_FRAME = {'moon': 'steel', 'orbit': 'steel', 'habitat': 'steel', 'space': 'steel', 'mars': 'copper', 'venus': 'copper',
              'titan': 'copper', 'jupiter': 'copper', 'europa': 'copper', 'callisto': 'copper', 'uranus': 'ice',
              'neptune': 'azure', 'deep': 'violet'}


def setting(cv, place, era='renaissance', tod=None, horizon=None, **kw):
    """Paint the background of a scene; returns dict(ground=y where things stand, horizon=y or None).

    place: parchment | field | interior | workshop | lab | hall | town | country | meadow | steppe | desert | snow |
           tundra | forest | mountain | river | coast | sea | harbour | city | industrial | night | underwater |
           space | orbit | moon | mars | titan | europa | callisto | habitat | deep
    tod:   day | noon | dawn | dusk | night (outdoor places; default by place and era)
    All places span the whole splash width (XMIN..XMAX)."""
    e = era_i(era)
    rng = cv.rng
    if place == 'parchment':
        K.parchment(cv, kw.get('col', PARCH.get(min(e, 4), PARCH[4])))
        return dict(ground=0.86, horizon=None)
    if place == 'field':
        dark, hot = kw.get('col', FIELD.get(max(5, min(e, 10)), FIELD[7]))
        K.interior(cv, dark, hot, 0.5, 0.44)
        if e >= 7:          # a faint technical grid from the Information era on
            g = lines([((x, -0.1), (x, 1.1)) for x in np.arange(XMIN, XMAX, 0.0625)] +
                      [((XMIN, y), (XMAX, y)) for y in np.arange(0.0, 1.0, 0.0625)], mw(0.004, 0.0015))
            cv.add(hot, g * 0.10)
        return dict(ground=0.86, horizon=None)
    if place in ('interior', 'workshop', 'lab', 'hall'):
        wall, floor = WALLS.get(e, WALLS[4])
        if place == 'lab':
            wall, floor = '#e6eef4', '#9aa8b4'
        if place == 'workshop':
            wall, floor = darken(wall, 0.35), darken(floor, 0.2)
        fy = horizon or 0.76
        cv.fill(vgrad(lighten(wall, 0.06), darken(wall, 0.18), 0.0, fy))
        cv.img = np.clip(cv.img * (0.93 + 0.14 * noise(rng, 7, 3)[..., None]), 0, 1)
        cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.35), fy, 1.0), band(fy, 1.02))
        cv.over(darken(floor, 0.4), band(fy - 0.012, fy + 0.004) * 0.8)
        if place == 'hall' or kw.get('pilasters'):
            for x in (XMIN + 0.02, 0.035, 0.965, XMAX - 0.12) if SPLASH else (0.035, 0.965):
                S(cv, rect(x - 0.035, 0.02, x + 0.035, fy), lighten(wall, 0.12), bv=0.012, sh=0.25, ol=0.35)
        if place == 'workshop':
            cv.add('#ffb060', blur(ell(0.5, fy, 0.6, 0.3), 0.08) * 0.35)
        else:
            cv.add('#fff4d8' if e < 7 else '#f0f6ff', blur(ell(0.42, 0.40, 0.5, 0.4), 0.1) * 0.25)
        return dict(ground=kw.get('ground', 0.86), horizon=fy)
    if place in ('space', 'deep', 'orbit'):
        tint = {'deep': '#06081a'}.get(place, '#0b1030')
        K.space(cv, tint, neb=kw.get('neb', '#3a2a6a' if place == 'deep' else None), nstars=kw.get('stars', 60))
        if place == 'orbit':
            K.limb(cv, kw.get('body', 'earth'), y=kw.get('limb_y', 0.84), r=0.9)
        return dict(ground=None, horizon=None)
    if place in ('moon', 'mars', 'titan', 'europa', 'callisto', 'venus'):
        K.surface(cv, place, horizon=horizon or 0.70, sky_body=kw.get('sky_body', 'earth' if place == 'moon' else None),
                  sky_pos=kw.get('sky_pos', (0.80, 0.20, 0.10)))
        return dict(ground=0.86, horizon=horizon or 0.70)
    if place == 'habitat':
        cv.fill(vgrad('#8ab8d8', '#e8f0e4', 0.0, 0.72))
        # the far side of the cylinder overhead: a dark strip of window with stars, land bands curving up
        cv.over('#0c1028', band(0.0, 0.10))
        K.stars(cv, 20, region=lambda x, y: y < 0.09)
        for y, col in ((0.60, '#9ab880'), (0.68, '#82a868'), (0.76, '#6a9a52')):
            m = ndi.gaussian_filter(np.clip((YN - (y - 0.35 * (XN - 0.5) ** 2)) * 60, 0, 1), 1.0)   # rises toward the sides
            cv.over(vgrad(lighten(col, 0.1), darken(col, 0.2), y - 0.1, 1.0), m)
        cv.add('#fff8e0', band(0.10, 0.14) * 0.5)
        return dict(ground=0.86, horizon=0.66)
    if place == 'underwater':
        cv.fill(vgrad('#3aa0c8', '#062a48', 0.0, 1.0))
        for i in range(5):
            x = 0.1 + 0.2 * i + 0.05 * rng.random() if not SPLASH else XMIN + (XMAX - XMIN) * (i + 0.5) / 5
            cv.add('#bff0ff', blur(poly([(x - 0.02, 0.0), (x + 0.03, 0.0), (x + 0.16, 1.0), (x + 0.06, 1.0)]), 0.03) * 0.12)
        cv.over(vgrad('#3a5a50', '#1a2a28', 0.84, 1.0), band(0.86, 1.02))
        for _ in range(int(14 * (XMAX - XMIN))):
            x, y = randx(rng), 0.1 + 0.7 * rng.random()
            r = 0.006 + 0.01 * rng.random()
            cv.add('#e0f8ff', ring(x, y, r, r, mw(0.004, 0.002)) * 0.5)
        return dict(ground=0.88, horizon=None)
    # ---------------------------------------------------------------------------------------- outdoors
    if tod is None:
        tod = {'night': 'night', 'industrial': 'smog', 'desert': 'noon', 'snow': 'arctic', 'tundra': 'arctic'}.get(place, 'day')
    hz = horizon or {'sea': 0.62, 'harbour': 0.62, 'coast': 0.64, 'mountain': 0.70, 'steppe': 0.70}.get(place, 0.72)
    sun = kw.get('sun')
    if sun is None and tod in ('dawn', 'dusk'):
        sun = (0.84 if tod == 'dusk' else 0.16, hz - 0.14, 0.05, '#ffe0b0')
    K.sky(cv, tod, horizon=hz, sun=sun, clouds=kw.get('clouds', 0.3))
    if tod == 'night':
        K.stars(cv, 40, region=lambda x, y: y < hz - 0.1)
    if place in ('sea', 'harbour', 'coast'):
        K.sea(cv, kw.get('water', '#2a6fa0'), horizon=hz)
        if place == 'harbour':
            q = band(0.86, 1.02)
            S(cv, q, '#a8a090', bv=0.01, sh=0.3, ol=0.4)
            cv.over('#6a645a', lines([((x, 0.86), (x, 1.0)) for x in np.arange(XMIN, XMAX, 0.11)], mw(0.006, 0.002)) * q * 0.5)
        if place == 'coast':
            K.hills(cv, 0.80, kw.get('ground', GROUNDS['coast']), 0.03)
        return dict(ground=0.88, horizon=hz)
    gcol = kw.get('ground', GROUNDS.get(place, GROUNDS['country']))
    if tod == 'night':
        gcol = darken(gcol, 0.55)
    if place in ('mountain', 'snow'):
        K.mountains(cv, hz + 0.02, '#8a96a8' if place == 'mountain' else '#a8b8cc', n=4, height=0.22)
    elif place in ('country', 'meadow', 'steppe', 'river', 'forest', 'tundra'):
        K.hills(cv, hz - 0.02, mix(gcol, '#9ab8d0', 0.45), 0.03)
    elif place == 'desert':
        K.hills(cv, hz - 0.01, lighten(gcol, 0.12), 0.025)
    elif place in ('town', 'industrial', 'city', 'night'):
        far_town(cv, hz, mix(gcol, SKY_OF.get(tod, '#b8d0e4'), 0.55), e, modern=place in ('city', 'industrial'))
    K.land(cv, gcol, horizon=hz + 0.0, haze_col=SKY_OF.get(tod, '#bfe0f5'), haze=0.35)
    if place == 'forest':
        for i in range(int(9 * (XMAX - XMIN))):
            x = XMIN + (i + rng.random()) / 9.0
            K.tree(cv, x, hz + 0.05 + 0.02 * rng.random(), 0.14 + 0.06 * rng.random(), kind='pine', leaf='#2f5a2c')
    if place == 'river':
        cv.over(vgrad('#8ac0e0', '#2a6a9a', hz, 1.0), poly([(0.3, hz), (0.36, hz), (0.6, 1.02), (0.2, 1.02)]) * 0.9)
    return dict(ground=0.86, horizon=hz)


SKY_OF = {'day': '#bfe0f5', 'noon': '#f3d9a0', 'dawn': '#f7b68a', 'dusk': '#f08a5a', 'night': '#1d2a55', 'smog': '#d9b98a',
          'arctic': '#e6f3fa', 'storm': '#77808c', 'sepia': '#e8cf9c'}


def far_town(cv, y, col, e=4, modern=False):
    """A low, hazy row of roofs (or towers) along the horizon, full width."""
    rng = cv.rng
    m = Z()
    x = XMIN - 0.05
    while x < XMAX + 0.05:
        w = 0.04 + 0.06 * rng.random()
        h = (0.04 + 0.05 * rng.random()) if not modern else (0.05 + 0.16 * rng.random() ** 2)
        m = union(m, rect(x, y - h, x + w, y + 0.02))
        if not modern and rng.random() < 0.7:
            m = union(m, poly([(x - 0.005, y - h), (x + w / 2, y - h - 0.03), (x + w + 0.005, y - h)]))
        if not modern and e <= 4 and rng.random() < 0.12:
            m = union(m, rect(x + w * 0.4, y - h - 0.09, x + w * 0.6, y - h), poly([(x + w * 0.35, y - h - 0.09), (x + w / 2, y - h - 0.13), (x + w * 0.65, y - h - 0.09)]))
        x += w + 0.004
    cv.over(col, m * 0.9)


# ================================================================================================ registration
THREADS = {}    # filled below: code -> (accent colour, glyph function)
THREAD_SEALS = os.environ.get('HZ_R11_SEALS', '1') == '1'   # the coordinator's switch for the tech-icon thread seals


def kinds(icons):
    """-> the decorators (tech, building, wonder, unit, civic, promo, event) that register into `icons`."""

    def _canvas(name, seed):
        return Canvas(seed if seed is not None else seed_of(name))

    def tech(era, field=None, thread=None, seed=None, mark=True, **kw):
        """Technology emblem: parchment before the Industrial era, a graded field after it, space from Transhuman on
        (field='space' / 'orbit' / 'parchment' / 'field' overrides). fin azure; optional thread seal (mark=False: none)."""
        def deco(body):
            name = body.__name__

            def scene():
                cv = _canvas(name, seed)
                e = era_i(era)
                place = field or ('parchment' if e <= 4 else ('field' if e <= 8 else 'space'))
                setting(cv, place, era, **kw)
                body(cv)
                # round 12 (r12-tools): a tech icon whose module names no thread gets the seal of the thread batch
                # whose request table lists its id (AUTO_THREADS: the Earthworks thread KT)
                th = thread or auto_thread(name)
                if th and mark and THREAD_SEALS:
                    thread_seal(cv, th)
                return fin(cv, 'azure')
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    def building(era, place='town', frame=None, national=False, seed=None, **kw):
        """Ordinary building: setting + subject; bronze before the Industrial era, steel after, by body in space."""
        def deco(body):
            name = body.__name__

            def scene():
                cv = _canvas(name, seed)
                setting(cv, place, era, **kw)
                body(cv)
                fr = frame or BODY_FRAME.get(place) or ('bronze' if era_i(era) < 5 else 'steel')
                return fin(cv, 'silver' if national else fr, 'silver' if national else None)
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    def wonder(era, place='town', flank=None, splash=None, national=False, people=None, seed=None, light=None, **kw):
        """World Wonder (national=True: National Wonder, silver): ONE body for the 64 px icon and the 720 x 480 splash.
        In splash mode the setting runs full width, `flank` dresses both sides outside the central square (see
        flanks()), `people` adds small figures for scale ('crowd', 'pilgrims', 'workers', 'none'; default by place),
        `light` = 'rays' | 'glow' | None, and `splash(cv)` (optional) paints extra splash-only detail after the body."""
        def deco(body):
            name = body.__name__
            WONDER_IDS.add(name)

            def scene():
                cv = _canvas(name, seed)
                st = setting(cv, place, era, **kw)
                if not ICON and flank:
                    flanks(cv, flank, era, st)
                if not ICON and light == 'rays':
                    K.rays(cv, 0.5, 0.25, '#fff2c0', n=14, strength=0.18)
                body(cv)
                if not ICON:
                    if splash is not None:
                        splash(cv)
                    pp = people if people is not None else ('none' if place in ('space', 'orbit', 'deep', 'sea', 'underwater')
                                                            or st.get('ground') is None else 'crowd')
                    if pp != 'none':
                        side_people(cv, pp, era, st.get('ground') or 0.9)
                return fin(cv, 'silver' if national else 'gold', 'silver' if national else 'gold')
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    def unit(place='country', era='renaissance', seed=None, **kw):
        """Unit button: ONE figure or craft in its setting, jade finish."""
        def deco(body):
            name = body.__name__

            def scene():
                cv = _canvas(name, seed)
                setting(cv, place, era, **kw)
                body(cv)
                return fin(cv, 'jade')
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    def civic(category, seed=None, **kw):
        """Civic: the institution's symbol on its category's field (CIVIC_FIELDS), copper finish."""
        def deco(body):
            name = body.__name__

            def scene():
                cv = _canvas(name, seed)
                civic_field(cv, category)
                body(cv)
                return fin(cv, 'copper')
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    def promo(colour='blue', rank=0, marks='chevrons', ribbon=False, seed=None):
        """Promotion: an emblem on the round woven field of the round-8 promotions; rank 1..5 adds chevrons / pips
        (marks='pips'); ribbon=True for a tradition. Body paints the emblem inside the disc (centre 0.5, 0.46, r 0.40)."""
        def deco(body):
            name = body.__name__

            def scene():
                cv = _canvas(name, seed)
                promo_field(cv, PROMO_FIELDS.get(colour, colour))
                body(cv)
                if rank:
                    (chevrons if marks == 'chevrons' else pips)(cv, rank)
                if ribbon:
                    promo_ribbon(cv)
                return fin(cv, 'jade')
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    def event(place='country', era='renaissance', seed=None, **kw):
        """Story picture (256 x 256, wooden frame, PAINT_MODE=event): setting + body."""
        def deco(body):
            name = body.__name__
            EVENT_IDS.add(name)

            def scene():
                cv = _canvas(name, seed)
                setting(cv, place, era, **kw)
                body(cv)
                return fin(cv)
            scene.__name__ = name
            icons[name] = scene
            return scene
        return deco

    return tech, building, wonder, unit, civic, promo, event


PROMO_FIELDS = {'blue': '#21468f', 'indigo': '#1c2f78', 'red': '#9a2a24', 'green': '#2a6a3a', 'brown': '#7a4a24',
                'violet': '#4a2a7a', 'teal': '#1a6a6a', 'grey': '#4a525e', 'gold': '#8a6a1a'}
CIVIC_FIELDS = {'government': ('#1a2a5a', '#4a6ab0'), 'legal': ('#2a2a4a', '#6a6aa0'), 'economy': ('#1e3a1e', '#5a8a3a'),
                'society': ('#3a1a3a', '#8a4a8a'), 'military': ('#3a1a1a', '#9a4a3a'), 'religion': ('#3a2a0a', '#b08a3a'),
                'welfare': ('#0e3a3a', '#3a8a86'), 'language': ('#1a1a4a', '#5050a8'), 'foreign': ('#1a2a3a', '#4a7a9a'),
                'agriculture': ('#2a3a10', '#7a9a3a'), 'labour': ('#3a2a1a', '#8a6a4a'), 'family': ('#4a1e2a', '#b0606a'),
                'cities': ('#26303a', '#6a7a8a'), 'doctrine': ('#3a0e14', '#a03040'), 'space': ('#0a0e24', '#3a4a8a')}


def civic_field(cv, category):
    dark, hot = CIVIC_FIELDS.get(category.lower(), CIVIC_FIELDS['society'])
    K.interior(cv, dark, hot, 0.5, 0.42)
    cv.add(hot, ring(0.5, 0.5, 0.37, 0.37, mw(0.012, 0.004)) * 0.25)


# ================================================================================================ splash dressing
def flanks(cv, kinds_, era='renaissance', st=None):
    """Splash only: dress both sides OUTSIDE the central square (x < 0 and x > 1). kinds_: one name or a list of
    trees | pines | palms | cypress | town | domes | skyline | hills | rocks | ships | cranes | columns | stalls |
    tents | ice | stars | moons | dunes | reeds."""
    if ICON:
        return
    if isinstance(kinds_, str):
        kinds_ = [kinds_]
    rng = cv.rng
    g = (st or {}).get('ground') or 0.86
    hz = (st or {}).get('horizon') or 0.72
    e = era_i(era)
    sides = ((XMIN + 0.02, -0.03), (1.03, XMAX - 0.02))
    for k in kinds_:
        for (a, b) in sides:
            xs = np.linspace(a, b, 3) + (rng.random(3) - 0.5) * 0.04
            if k in ('trees', 'pines', 'palms', 'cypress'):
                kind = {'trees': 'round', 'pines': 'pine', 'palms': 'palm', 'cypress': 'cypress'}[k]
                for x in xs:
                    K.tree(cv, x, g + 0.01 * rng.random(), 0.22 + 0.08 * rng.random(), kind=kind if kind != 'cypress' else 'pine',
                           leaf='#2f6a2c' if kind != 'palm' else '#4a8a3a')
            elif k in ('town', 'domes'):
                for x in xs:
                    w, h = 0.09 + 0.04 * rng.random(), 0.10 + 0.08 * rng.random()
                    house(cv, x, g, w, h, wall=mix(PLASTER, '#c8a078', rng.random()), roof='dome' if k == 'domes' else 'gable',
                          roofc=TILE if k == 'town' else '#4a8a9a', windows='rows', door=False)
            elif k == 'skyline':
                for x in np.linspace(a, b, 4):
                    h = 0.25 + 0.3 * rng.random()
                    house(cv, x, g, 0.07, h, wall=mix('#8a9aa8', '#c8d0d8', rng.random()), roof='flat', windows='grid', door=False)
            elif k == 'hills':
                pass
            elif k == 'rocks':
                for x in xs:
                    r = 0.04 + 0.05 * rng.random()
                    S(cv, poly([(x - r * 1.4, g + 0.02), (x - r * 0.6, g - r * 1.2), (x + r * 0.5, g - r), (x + r * 1.5, g + 0.02)]),
                      '#6a6058', bv=0.02, sh=0.3, ol=0.4)
            elif k == 'ships':
                for x in xs[:2]:
                    ship(cv, x, hz + 0.06 + 0.03 * rng.random(), 0.14, kind='sail' if e < 5 else 'steamer', d=1 if x < 0.5 else -1)
            elif k == 'cranes':
                for x in xs[:1]:
                    crane(cv, x, g, 0.4)
            elif k == 'columns':
                for x in xs:
                    h = 0.2 + 0.25 * rng.random()
                    S(cv, rect(x - 0.022, g - h, x + 0.022, g), MARBLE, bv=0.012, sh=0.3, ol=0.4)
                    S(cv, rect(x - 0.032, g - h - 0.02, x + 0.032, g - h), MARBLE, bv=0.008, sh=0.2, ol=0.4)
            elif k in ('stalls', 'tents'):
                for x in xs:
                    awning(cv, x - 0.05, x + 0.05, g - 0.12, mix('#c84a3a', '#3a7ac8', rng.random()), drop=0.12)
            elif k == 'ice':
                for x in xs:
                    S(cv, poly([(x - 0.07, g + 0.02), (x - 0.02, g - 0.10), (x + 0.04, g - 0.06), (x + 0.08, g + 0.02)]), '#e8f4fc', bv=0.02, sh=0.2, ol=0.3)
            elif k == 'reeds':
                grass(cv, g - 0.04, g + 0.04, '#5a7a3a', n=40, h=0.08, x0=a, x1=b)
            elif k == 'dunes':
                pass
            elif k in ('stars', 'moons'):
                for x in xs[:1]:
                    K.planet(cv, x, 0.22 + 0.2 * rng.random(), 0.06, 'moon' if k == 'moons' else 'mars')


def side_people(cv, kind, era, ground):
    """Splash only: small figures at the sides for scale (a row of heads and shoulders, or standing figures)."""
    e = era_i(era)
    coats = ['#7a3a2a', '#2a4a7a', '#4a6a3a', '#8a6a3a', '#5a4a6a', '#c8b48a'] if e < 6 else ['#3a4a6a', '#6a6a70', '#a83a3a', '#2a6a8a', '#d8c8a0']
    hats = ('hair', 'hair', 'turban', 'coif', 'bun') if e < 4 else (('hair', 'tricorn', 'bonnet', 'hair') if e < 6 else ('hair', 'hair', 'bowler', 'bun'))
    heads = {'crowd': ('hair', 'hair', 'hood', 'cap') if e < 6 else ('hair', 'hair', 'cap', 'beret'),
             'pilgrims': ('hood', 'turban', 'hair', 'keffiyeh'), 'workers': ('hardhat', 'cap', 'hair')}.get(kind, ('hair',))
    rng = cv.rng
    if kind in ('crowd', 'pilgrims', 'workers'):
        for side, (x0, x1) in ((1, (XMIN + 0.06, -0.06)), (-1, (1.06, XMAX - 0.06))):
            for i, x in enumerate(np.linspace(x0, x1, 3)):
                person(cv, x + (rng.random() - 0.5) * 0.04, ground + 0.07 + 0.02 * (i % 2), 0.17 + 0.03 * rng.random(), d=side,
                       pose='walk' if i % 2 else 'stand', coat=coats[int(rng.integers(len(coats)))],
                       legs='#3a3430', skin=SKINS[int(rng.integers(len(SKINS)))], head=heads[int(rng.integers(len(heads)))])


# ================================================================================================ thread seals
def thread_seal(cv, code, x=0.835, y=0.835, r=0.068):
    """A small round seal in the bottom-right corner carrying the thread's glyph (icons only)."""
    if not ICON or code not in THREADS:
        return
    col, glyph = THREADS[code]
    cv.mul(blur(shift(ell(x, y, r), 0.008, 0.012), 0.01), 0.5)
    S(cv, ell(x, y, r), rgrad(x - 0.03, y - 0.03, r * 1.6, lighten(col, 0.35), darken(col, 0.35)), bv=0.02, gl=0.5, sh=0, ol=0.8, ow=0.01)
    m = glyph(x, y, r * 0.62)
    D(cv, m, '#fff6dc', bv=0.006, gl=0.4, ol=0.6)


def _g_sword(x, y, r):
    return union(poly([(x - r * 0.12, y + r * 0.45), (x - r * 0.12, y - r * 0.8), (x, y - r * 1.0), (x + r * 0.12, y - r * 0.8), (x + r * 0.12, y + r * 0.45)]),
                 rect(x - r * 0.5, y + r * 0.4, x + r * 0.5, y + r * 0.55), rect(x - r * 0.1, y + r * 0.55, x + r * 0.1, y + r * 0.95))


def _g_flame(x, y, r):
    return union(ell(x, y + r * 0.35, r * 0.55), poly([(x - r * 0.52, y + r * 0.3), (x, y - r), (x + r * 0.52, y + r * 0.3)]))


def _g_horseshoe(x, y, r):
    return sub(union(arc(x, y - r * 0.1, r * 0.62, r * 0.7, 160, 380, r * 0.32)), rect(x - 2, y + r * 0.7, x + 2, y + 2))


def _g_crown(x, y, r):
    return poly([(x - r * 0.9, y + r * 0.6), (x - r * 0.9, y - r * 0.5), (x - r * 0.45, y), (x, y - r * 0.8), (x + r * 0.45, y),
                 (x + r * 0.9, y - r * 0.5), (x + r * 0.9, y + r * 0.6)])


def _g_column(x, y, r):
    return union(rect(x - r * 0.3, y - r * 0.6, x + r * 0.3, y + r * 0.6), rect(x - r * 0.55, y - r * 0.85, x + r * 0.55, y - r * 0.6),
                 rect(x - r * 0.55, y + r * 0.6, x + r * 0.55, y + r * 0.85))


def _g_sail(x, y, r):
    return union(poly([(x - r * 0.1, y - r * 0.9), (x - r * 0.1, y + r * 0.3), (x - r * 0.8, y + r * 0.3)]),
                 poly([(x + r * 0.05, y - r * 0.7), (x + r * 0.7, y + r * 0.3), (x + r * 0.05, y + r * 0.3)]),
                 poly([(x - r * 0.9, y + r * 0.45), (x + r * 0.9, y + r * 0.45), (x + r * 0.6, y + r * 0.85), (x - r * 0.6, y + r * 0.85)]))


def _g_hammer(x, y, r):
    return union(rot(rect(x - r * 0.1, y - r * 0.4, x + r * 0.1, y + r * 0.95), -35, x, y), rot(rect(x - r * 0.65, y - r * 0.75, x + r * 0.45, y - r * 0.35), -35, x, y))


def _g_awning(x, y, r):
    return union(poly([(x - r * 0.95, y - r * 0.2), (x - r * 0.6, y - r * 0.8), (x + r * 0.6, y - r * 0.8), (x + r * 0.95, y - r * 0.2)]),
                 rect(x - r * 0.75, y - r * 0.2, x + r * 0.75, y + r * 0.8) * (1 - rect(x - r * 0.3, y + r * 0.1, x + r * 0.3, y + r * 0.8)))


def _g_horn(x, y, r):
    return union(ring(x - r * 0.1, y, r * 0.5, r * 0.5, r * 0.22), poly([(x + r * 0.3, y - r * 0.15), (x + r * 1.0, y - r * 0.55), (x + r * 1.0, y + r * 0.55), (x + r * 0.3, y + r * 0.15)]))


def _g_gem(x, y, r):
    return poly([(x - r * 0.9, y - r * 0.3), (x - r * 0.5, y - r * 0.8), (x + r * 0.5, y - r * 0.8), (x + r * 0.9, y - r * 0.3), (x, y + r * 0.9)])


def _g_vase(x, y, r):
    return union(ell(x, y + r * 0.2, r * 0.6, r * 0.62), rect(x - r * 0.22, y - r * 0.85, x + r * 0.22, y), rect(x - r * 0.38, y - r * 0.95, x + r * 0.38, y - r * 0.78))


def _g_anchor(x, y, r):
    return union(rect(x - r * 0.1, y - r * 0.7, x + r * 0.1, y + r * 0.8), ring(x, y - r * 0.8, r * 0.22, r * 0.22, r * 0.14),
                 arc(x, y + r * 0.15, r * 0.7, r * 0.65, 20, 160, r * 0.18), rect(x - r * 0.45, y - r * 0.45, x + r * 0.45, y - r * 0.3))


def _g_crescent(x, y, r):
    return sub(ell(x, y, r * 0.85), ell(x + r * 0.35, y - r * 0.2, r * 0.7))


def _g_bowl(x, y, r):
    return union(ell(x, y, r * 0.9, r * 0.6) * band(y, 9), rect(x - r * 0.9, y - r * 0.08, x + r * 0.9, y + r * 0.05), rect(x - r * 0.3, y + r * 0.55, x + r * 0.3, y + r * 0.75))


def _g_stele(x, y, r):
    return union(rect(x - r * 0.5, y - r * 0.4, x + r * 0.5, y + r * 0.75), ell(x, y - r * 0.4, r * 0.5), rect(x - r * 0.8, y + r * 0.7, x + r * 0.8, y + r * 0.9))


def _g_lantern(x, y, r):
    return union(ell(x, y + r * 0.1, r * 0.55, r * 0.7), rect(x - r * 0.3, y - r * 0.85, x + r * 0.3, y - r * 0.5), rect(x - r * 0.25, y + r * 0.75, x + r * 0.25, y + r * 0.95))


def _g_speech(x, y, r):
    return union(ell(x, y - r * 0.15, r * 0.9, r * 0.65), poly([(x - r * 0.5, y + r * 0.3), (x - r * 0.7, y + r * 0.95), (x - r * 0.05, y + r * 0.4)]))


def _g_grid(x, y, r):
    return sub(rect(x - r * 0.85, y - r * 0.85, x + r * 0.85, y + r * 0.85),
               union(*[rect(x + (i - 1) * r * 0.58 - r * 0.2, y + (j - 1) * r * 0.58 - r * 0.2, x + (i - 1) * r * 0.58 + r * 0.2, y + (j - 1) * r * 0.58 + r * 0.2) for i in range(3) for j in range(3)]))


def _g_fish(x, y, r):
    return union(ell(x - r * 0.15, y, r * 0.7, r * 0.38), poly([(x + r * 0.4, y), (x + r * 0.95, y - r * 0.45), (x + r * 0.95, y + r * 0.45)]))


def _g_star(x, y, r):
    return star(x, y, r * 0.95, 5, 0.45)


def _g_helix(x, y, r):
    pts1 = [(x + r * 0.45 * math.sin(t), y - r * 0.9 + r * 1.8 * t / (2 * math.pi)) for t in np.linspace(0, 2 * math.pi, 24)]
    pts2 = [(x - r * 0.45 * math.sin(t), y - r * 0.9 + r * 1.8 * t / (2 * math.pi)) for t in np.linspace(0, 2 * math.pi, 24)]
    return union(line(pts1, r * 0.2), line(pts2, r * 0.2))


def _g_gear(x, y, r):
    return K.gear(x, y, r * 0.85, 8, 0.35)


def _g_frame(x, y, r):
    return union(sub(rect(x - r * 0.9, y - r * 0.65, x + r * 0.9, y + r * 0.65), rect(x - r * 0.65, y - r * 0.42, x + r * 0.65, y + r * 0.42)),
                 poly([(x - r * 0.2, y - r * 0.25), (x + r * 0.3, y), (x - r * 0.2, y + r * 0.25)]))


def _g_compass(x, y, r):
    return union(ring(x, y, r * 0.8, r * 0.8, r * 0.16), poly([(x, y - r * 0.6), (x + r * 0.2, y), (x, y + r * 0.6), (x - r * 0.2, y)]))


def _g_bulb(x, y, r):
    return union(ell(x, y - r * 0.2, r * 0.6), rect(x - r * 0.28, y + r * 0.3, x + r * 0.28, y + r * 0.85))


def _g_flake(x, y, r):
    return union(*[rot(rect(x - r * 0.1, y - r * 0.95, x + r * 0.1, y + r * 0.95), a, x, y) for a in (0, 60, 120)])


def _g_atom(x, y, r):
    return union(*[rot(ring(x, y, r * 0.9, r * 0.32, r * 0.13), a, x, y) for a in (0, 60, 120)], ell(x, y, r * 0.2))


def _g_scales(x, y, r):
    return union(rect(x - r * 0.08, y - r * 0.7, x + r * 0.08, y + r * 0.7), rect(x - r * 0.85, y - r * 0.6, x + r * 0.85, y - r * 0.45),
                 ell(x - r * 0.65, y + r * 0.05, r * 0.3, r * 0.15) * band(y, 9), ell(x + r * 0.65, y + r * 0.05, r * 0.3, r * 0.15) * band(y, 9),
                 rect(x - r * 0.45, y + r * 0.7, x + r * 0.45, y + r * 0.85))


def _g_mirror(x, y, r):
    return union(ring(x, y - r * 0.25, r * 0.55, r * 0.6, r * 0.2), rect(x - r * 0.12, y + r * 0.3, x + r * 0.12, y + r * 0.95))


def _g_helmet(x, y, r):
    return union(ell(x, y - r * 0.05, r * 0.75, r * 0.8) * band(-9, y + r * 0.35), rect(x - r * 0.75, y + r * 0.2, x + r * 0.75, y + r * 0.4),
                 rect(x - r * 0.1, y + r * 0.35, x + r * 0.1, y + r * 0.85))


for _code, _col, _g in (('RW', '#8a2a24', _g_sword), ('RP', '#6a2a1a', _g_flame), ('RH', '#7a5a2a', _g_horseshoe), ('RC', '#6a2a7a', _g_crown),
                        ('RF', '#2a4a8a', _g_column), ('RM', '#2a6a7a', _g_sail), ('RG', '#5a4a3a', _g_hammer), ('RB', '#9a4a2a', _g_awning),
                        ('RU', '#8a6a1a', _g_horn), ('RJ', '#2a6a5a', _g_gem), ('RK', '#2a4aa8', _g_vase), ('RO', '#1a4a6a', _g_anchor),
                        ('RD', '#9a4a6a', _g_crescent), ('RA', '#6a7a2a', _g_bowl), ('RT', '#4a4a5a', _g_stele), ('RE', '#a8461a', _g_lantern),
                        ('RL', '#3a3a8a', _g_speech), ('RY', '#5a6a7a', _g_grid), ('RN', '#1a6a8a', _g_fish), ('RZ', '#1a1a5a', _g_star),
                        ('RX', '#2a7a4a', _g_helix), ('RR', '#5a5a62', _g_gear), ('RV', '#3a2a4a', _g_frame), ('RQ', '#7a3a1a', _g_compass),
                        ('LB', '#8a6a0a', _g_bulb), ('LF', '#3a7aa8', _g_flake), ('LQ', '#4a2a8a', _g_atom), ('LE', '#2a5a3a', _g_scales),
                        ('LM', '#8a3a5a', _g_mirror), ('LA', '#0a4a6a', _g_helmet)):
    THREADS[_code] = (_col, _g)


# round 12 "Worldwright" (r12-tools, 2026-12-01; staging/KT/_work/art_register_KT.md): the Earthworks thread's seal - a
# sluice gate (two posts, a lifted gate) over a wave, water blue. Its 22 tech icons carry it without a change of the
# painter's module: AUTO_THREADS gives every id of staging/<B>/art_<B>.tsv of these batches the batch's seal.
def _g_sluice(x, y, r):
    wave = union(*[ell(x + (i - 1.5) * r * 0.5, y + r * 0.62, r * 0.27, r * 0.16) for i in range(4)])
    return union(rect(x - r * 0.85, y - r * 0.85, x - r * 0.55, y + r * 0.45), rect(x + r * 0.55, y - r * 0.85, x + r * 0.85, y + r * 0.45),
                 rect(x - r * 0.55, y - r * 0.55, x + r * 0.55, y - r * 0.05), rect(x - r * 0.95, y - r * 0.95, x + r * 0.95, y - r * 0.8),
                 wave)


THREADS['KT'] = ('#1a5a8a', _g_sluice)
AUTO_THREADS = ('KT',)
_auto = {}


def auto_thread(name):
    """The thread code whose request table (staging/<B>/art_<B>.tsv, B in AUTO_THREADS) lists scene id `name`, or None."""
    if not _auto:
        _auto[None] = None
        for b in AUTO_THREADS:
            p = os.path.join(os.path.dirname(HERE), 'staging', b, 'art_%s.tsv' % b)
            if os.path.isfile(p):
                for line in open(p, encoding='utf-8-sig').read().splitlines()[1:]:
                    k = line.split('\t')[0].strip().lower()
                    if k:
                        _auto.setdefault(k, b)
    return _auto.get(name.lower())


# ================================================================================================ motifs (objects)
# signature motif(cv, cx, cy, s, **style): fills a box of height s centred at (cx, cy)

def emblem(cv, *parts):
    """Auto-layout of one to three motifs for an emblem icon: emblem(cv, (scroll, {}), (sword, {'ang': 30}))
    1 part: centred, large; 2: the first large left-centre, the second smaller over its lower right; 3: a triangle."""
    parts = [(p, {}) if callable(p) else (p[0], p[1] if len(p) > 1 else {}) for p in parts]
    slots = {1: [(0.50, 0.50, 0.70)], 2: [(0.44, 0.47, 0.62), (0.68, 0.64, 0.40)],
             3: [(0.50, 0.40, 0.48), (0.30, 0.66, 0.36), (0.70, 0.66, 0.36)]}[len(parts)]
    for (fn, kw), (x, y, s) in zip(parts, slots):
        fn(cv, kw.pop('cx', x), kw.pop('cy', y), kw.pop('s', s), **kw)


def scroll(cv, cx, cy, s, col='#ecdcae', ang=0, ink='#6a4a2a', seal=None):
    w, h = s * 0.62, s
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    S(cv, R_(rect(cx - w / 2, cy - h * 0.38, cx + w / 2, cy + h * 0.38)), vgrad(lighten(col, 0.1), darken(col, 0.12), cy - h / 2, cy + h / 2), bv=0.01)
    cv.over(ink, R_(lines([((cx - w * 0.36, y), (cx + w * (0.2 + 0.16 * ((i * 7) % 3) / 2), y)) for i, y in enumerate(np.linspace(cy - h * 0.26, cy + h * 0.24, 7))], mw(0.010, 0.004))) * 0.55)
    for yy in (cy - h * 0.42, cy + h * 0.42):
        S(cv, R_(rrect(cx - w * 0.58, yy - h * 0.06, cx + w * 0.58, yy + h * 0.06, h * 0.05)), darken(col, 0.1), bv=0.012, gl=0.35)
        S(cv, R_(union(ell(cx - w * 0.62, yy, h * 0.04), ell(cx + w * 0.62, yy, h * 0.04))), '#6a4422', bv=0.008, sh=0.1)
    if seal:
        S(cv, R_(ell(cx + w * 0.22, cy + h * 0.30, s * 0.08)), seal, bv=0.012, gl=0.5)


def slips(cv, cx, cy, s, col='#d8b870', cord='#7a2a1a', n=9, ang=0):
    """A bound roll of bamboo slips (Chinese books before paper), opened flat."""
    w, h = s * 1.0, s * 0.62
    sw = w / n
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    for i in range(n):
        x0 = cx - w / 2 + i * sw
        S(cv, R_(rrect(x0 + sw * 0.06, cy - h / 2, x0 + sw * 0.94, cy + h / 2, sw * 0.2)), mix(col, '#a88a4a', 0.15 * (i % 3)), bv=0.006, sh=0.2, ol=0.5)
        cv.over('#3a2a1a', R_(lines([((x0 + sw / 2, cy - h * 0.38 + k * h * 0.11), (x0 + sw / 2, cy - h * 0.38 + k * h * 0.11 + h * 0.05)) for k in range(7)], mw(0.008, 0.003))) * 0.6)
    for yy in (cy - h * 0.24, cy + h * 0.24):
        D(cv, R_(line([(cx - w / 2 - 0.01, yy), (cx + w / 2 + 0.01, yy)], mw(0.012, 0.005))), cord)


def book(cv, cx, cy, s, cover='#8a2c2c', pages='#f2e8cf', open_=False):
    if open_:
        w, h = s * 1.2, s * 0.7
        for k in (-1, 1):
            pg = poly([(cx, cy - h * 0.42), (cx + k * w / 2, cy - h / 2), (cx + k * w / 2, cy + h * 0.4), (cx, cy + h / 2)])
            S(cv, pg, pages, bv=0.01, sh=0.35)
            cv.over('#7a6a50', lines([((cx + k * w * 0.08, cy - h * 0.3 + i * h * 0.12), (cx + k * w * 0.42, cy - h * 0.34 + i * h * 0.12)) for i in range(6)], mw(0.008, 0.003)) * 0.5)
        S(cv, rect(cx - w / 2 - 0.01, cy + h * 0.38, cx + w / 2 + 0.01, cy + h * 0.5), cover, bv=0.008)
        return
    X.book(cv, cx, cy, s, cover, pages)


def quill(cv, cx, cy, s, col='#f4f0e4', ang=-35, ink=True):
    L = s
    pts = [(cx - L * 0.45 * math.cos(math.radians(ang)), cy + L * 0.45 * math.sin(math.radians(-ang))),
           (cx + L * 0.45 * math.cos(math.radians(ang)), cy - L * 0.45 * math.sin(math.radians(-ang)))]
    (x0, y0), (x1, y1) = pts
    vane = taper([(x0 + (x1 - x0) * 0.25, y0 + (y1 - y0) * 0.25), (x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * 0.6), (x1, y1)], s * 0.05, s * 0.16)
    S(cv, vane, col, bv=0.012, gl=0.3)
    D(cv, line([(x0, y0), (x1, y1)], mw(0.008, 0.003)), darken(col, 0.4))
    if ink:
        S(cv, ell(x0 - 0.01, y0 + s * 0.08, s * 0.1, s * 0.06) * band(y0 + s * 0.05, 9), '#2a2a34', bv=0.01, gl=0.5)
        S(cv, rrect(x0 - 0.01 - s * 0.12, y0 + s * 0.05, x0 - 0.01 + s * 0.12, y0 + s * 0.22, s * 0.03), '#2a2a34', bv=0.012, gl=0.5)


def sword(cv, cx, cy, s, ang=0, blade='#d4dae2', hilt=GOLD, grip='#5a2a1a', curved=False):
    L = s
    pts = [(0, -0.5), (0.035, -0.42), (0.035, 0.22), (-0.035, 0.22), (-0.035, -0.42)]
    if curved:
        pts = [(0.0, -0.5), (0.06, -0.3), (0.05, 0.22), (-0.02, 0.22), (-0.01, -0.3)]
    S(cv, poly(tp(pts, cx, cy, L, ang)), vgrad(lighten(blade, 0.3), darken(blade, 0.2), cy - L / 2, cy + L / 4), bv=0.006, gl=0.8, sh=0.35)
    S(cv, poly(tp([(-0.14, 0.21), (0.14, 0.21), (0.14, 0.26), (-0.14, 0.26)], cx, cy, L, ang)), hilt, bv=0.008, gl=0.6)
    S(cv, poly(tp([(-0.03, 0.26), (0.03, 0.26), (0.03, 0.44), (-0.03, 0.44)], cx, cy, L, ang)), grip, bv=0.006)
    S(cv, ell(*tp([(0, 0.47)], cx, cy, L, ang)[0], L * 0.045), hilt, bv=0.008, gl=0.6)


def spear(cv, cx, cy, s, ang=0, shaft='#7a5a34', head='#c8ccd2', kind='spear'):
    """A pole arm along the box diagonal: kind spear | pike (longer, thin head) | halberd | lance."""
    x0, y0 = tp([(0, 0.5)], cx, cy, s, ang)[0]
    x1, y1 = tp([(0, -0.38)], cx, cy, s, ang)[0]
    thin(cv, line([(x0, y0), (x1, y1)], mw(0.016, 0.006)), shaft, sh=0.3)
    hp = {'spear': [(0, -0.5), (0.04, -0.38), (0, -0.34), (-0.04, -0.38)], 'pike': [(0, -0.52), (0.02, -0.38), (0, -0.36), (-0.02, -0.38)],
          'lance': [(0, -0.52), (0.03, -0.36), (-0.03, -0.36)],
          'halberd': [(0, -0.52), (0.03, -0.42), (0.13, -0.44), (0.13, -0.32), (0.03, -0.34), (0, -0.30), (-0.06, -0.36)]}[kind]
    S(cv, poly(tp(hp, cx, cy, s, ang)), head, bv=0.006, gl=0.8, sh=0.3)


def fire_lance(cv, cx, cy, s, ang=30, shaft='#7a5a34', tube='#c8a24a', flame=True):
    """A Song-dynasty fire lance: a spear with a paper-and-bamboo powder tube lashed behind the head, spitting fire."""
    spear(cv, cx, cy, s, ang, shaft)
    a, b = tp([(0, -0.30)], cx, cy, s, ang)[0], tp([(0, -0.12)], cx, cy, s, ang)[0]
    S(cv, taper([a, b], s * 0.075, s * 0.085), tube, bv=0.012, gl=0.35)
    for t in (-0.27, -0.21, -0.15):
        D(cv, taper(tp([(-0.045, t), (0.045, t)], cx, cy, s, ang), s * 0.012, s * 0.012), '#7a2a1a')
    if flame:
        p0 = tp([(0, -0.33)], cx, cy, s, ang)[0]
        p1 = tp([(0.0, -0.75)], cx, cy, s, ang + 4)[0]
        fire_jet(cv, p0, p1, s * 0.04, s * 0.16)


def cannon(cv, cx, cy, s, d=1, metal='#8a6a3a', carriage='#6a4422', kind='field', ang=8):
    """A muzzle-loading cannon in side view: kind field (two-wheel carriage) | bombard (no carriage, huge bore) | barrel."""
    L = s * 1.15
    bx = cx - d * L * 0.15
    by = cy - s * 0.02
    if kind == 'field':
        S(cv, poly([(bx - d * L * 0.42, by + s * 0.30), (bx - d * L * 0.06, by - s * 0.02), (bx + d * L * 0.16, by + s * 0.05),
                    (bx + d * L * 0.06, by + s * 0.20), (bx - d * L * 0.36, by + s * 0.36)]), carriage, bv=0.01, sh=0.35)
    tail = (bx - d * L * 0.32, by + d * 0 + s * 0.05)
    muzzle = (bx + d * L * 0.62, by - math.tan(math.radians(ang)) * L * 0.6)
    w0, w1 = s * (0.22 if kind != 'bombard' else 0.42), s * (0.15 if kind != 'bombard' else 0.40)
    barrel = taper([tail, muzzle], w0, w1)
    ux, uy = muzzle[0] - tail[0], muzzle[1] - tail[1]
    ul = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ul, uy / ul
    nx, ny = -uy, ux

    def band_at(t, half, wk):
        p = (tail[0] + ux * ul * t, tail[1] + uy * ul * t)
        ww = (w0 + (w1 - w0) * t) * wk / 2
        return poly([(p[0] - ux * half + nx * ww, p[1] - uy * half + ny * ww), (p[0] + ux * half + nx * ww, p[1] + uy * half + ny * ww),
                     (p[0] + ux * half - nx * ww, p[1] + uy * half - ny * ww), (p[0] - ux * half - nx * ww, p[1] - uy * half - ny * ww)])
    knob = ell(tail[0] - ux * s * 0.07, tail[1] - uy * s * 0.07, s * 0.055)
    S(cv, union(barrel, knob, band_at(0.0, s * 0.03, 1.08)), vgrad(lighten(metal, 0.3), darken(metal, 0.3), min(tail[1], muzzle[1]) - w0 / 2, max(tail[1], muzzle[1]) + w0 / 2),
      bv=min(w0, w1) * 0.45, gl=0.7, sh=0.4)
    for t, wk in ((0.22, 1.12), (0.5, 1.1), (0.97, 1.2)):
        D(cv, band_at(t, s * 0.018, wk), lighten(metal, 0.12), bv=0.008, gl=0.6)
    if kind != 'bombard':
        for t in (0.42,):          # the 'dolphins' (lifting handles) on top
            p = (tail[0] + ux * ul * t - nx * (w0 * 0.5), tail[1] + uy * ul * t - ny * (w0 * 0.5))
            D(cv, ring(p[0], p[1], s * 0.04, s * 0.03, mw(0.014, 0.006)), darken(metal, 0.1), bv=0.004)
    D(cv, rot(ell(muzzle[0], muzzle[1], w1 * 0.16, w1 * 0.40), math.degrees(math.atan2(-uy, ux)), muzzle[0], muzzle[1]), '#1a1410')
    if kind == 'field':
        wx, wy = bx - d * L * 0.02, by + s * 0.26
        wheel(cv, wx, wy, s * 0.22, col=carriage, spokes=10)
    return dict(muzzle=muzzle, tail=tail)


def balls(cv, cx, base, s, col='#3a3a40', rows=3):
    """A pyramid of round shot standing on base."""
    r = s / (rows * 2)
    for row in range(rows):
        n = rows - row
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * r * 2
            y = base - r - row * r * 1.72
            S(cv, ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.4, r * 1.6, lighten(col, 0.3), darken(col, 0.3)), bv=r * 0.5, gl=0.7, sh=0.3)


def vase(cv, cx, cy, s, col=PORCELAIN, deco=COBALT, kind='baluster'):
    """A porcelain vessel: kind baluster (Ming-style, painted blue) | jar | bowl | flask."""
    h = s
    top, bot = cy - h / 2, cy + h / 2
    if kind == 'bowl':
        m = union(ell(cx, cy - h * 0.05, h * 0.55, h * 0.4) * band(cy - h * 0.05, 9), rect(cx - h * 0.55, cy - h * 0.1, cx + h * 0.55, cy - h * 0.02),
                  rect(cx - h * 0.18, cy + h * 0.3, cx + h * 0.18, cy + h * 0.38))
    elif kind == 'jar':
        m = union(ell(cx, cy + h * 0.06, h * 0.40, h * 0.42), rect(cx - h * 0.2, top + h * 0.02, cx + h * 0.2, cy - h * 0.2))
    else:
        body = poly([(cx - h * 0.13, top + h * 0.04), (cx + h * 0.13, top + h * 0.04)] +
                    [(cx + h * (0.12 + 0.24 * math.sin(math.pi * t) ** 1.4), top + h * (0.12 + 0.82 * t)) for t in np.linspace(0, 1, 18)] +
                    [(cx - h * (0.12 + 0.24 * math.sin(math.pi * t) ** 1.4), top + h * (0.12 + 0.82 * t)) for t in np.linspace(1, 0, 18)])
        m = union(body, rect(cx - h * 0.17, top, cx + h * 0.17, top + h * 0.06), rect(cx - h * 0.15, bot - h * 0.06, cx + h * 0.15, bot))
    S(cv, m, rgrad(cx - h * 0.12, cy - h * 0.15, h * 0.6, lighten(col, 0.4), darken(col, 0.18)), bv=0.03, gl=0.8, sh=0.4)
    if deco:
        # bands and a scrolling vine in cobalt, kept inside the body
        bands_ = union(band(top + h * 0.13, top + h * 0.17), band(cy + h * 0.30, cy + h * 0.34))
        vine = lines([[(cx + h * 0.28 * math.cos(t * 2.1), cy + h * 0.02 + h * 0.18 * math.sin(t * 3.3) * 0.6 + (t - 1.5) * h * 0.08) for t in np.linspace(0, 3, 30)]], mw(0.014, 0.006))
        petals = ells([(cx + dx * h, cy + dy * h, h * 0.05, h * 0.035) for dx, dy in ((-0.12, -0.02), (0.1, 0.06), (0.0, -0.14), (0.16, -0.08), (-0.18, 0.12))])
        cv.over(deco, union(bands_, vine, petals) * m * 0.85)


def armillary(cv, cx, cy, s, col=BRASS, stand=WOOD):
    r = s * 0.36
    S(cv, union(rect(cx - s * 0.025, cy + r * 0.9, cx + s * 0.025, cy + s * 0.42), ell(cx, cy + s * 0.46, s * 0.2, s * 0.045)), stand, bv=0.01)
    for a, (rx, ry) in ((0, (r, r)), (0, (r, r * 0.32)), (60, (r, r * 0.32)), (-60, (r, r * 0.32)), (90, (r, r * 0.12))):
        m = ring(cx, cy, rx, ry, mw(0.022, 0.009))
        S(cv, rot(m, a, cx, cy) if a else m, col, bv=0.008, gl=0.7, sh=0.25)
    S(cv, ell(cx, cy, s * 0.05), '#3a7ac8', bv=0.02, gl=0.6, sh=0.2)
    S(cv, rot(rect(cx - mw(0.008, 0.003), cy - r * 1.15, cx + mw(0.008, 0.003), cy + r * 1.15), -23, cx, cy), darken(col, 0.3), bv=0.004)


def ice_block(cv, cx, cy, s, tongs=True):
    w = s * 0.8
    top = cy - s * 0.18
    face = poly([(cx - w / 2, top), (cx + w * 0.3, top), (cx + w * 0.3, cy + s * 0.42), (cx - w / 2, cy + s * 0.42)])
    lid = poly([(cx - w / 2, top), (cx - w * 0.3, top - s * 0.18), (cx + w * 0.5, top - s * 0.18), (cx + w * 0.3, top)])
    side = poly([(cx + w * 0.3, top), (cx + w * 0.5, top - s * 0.18), (cx + w * 0.5, cy + s * 0.25), (cx + w * 0.3, cy + s * 0.42)])
    S(cv, face, vgrad('#e8f8ff', '#8ac8e8', top, cy + s * 0.4), bv=0.016, gl=0.9, sh=0.45, ol=0.45)
    S(cv, lid, '#f4fcff', bv=0.012, gl=0.9, sh=0, ol=0.45)
    S(cv, side, '#9ad0ec', bv=0.012, gl=0.6, sh=0, ol=0.45)
    cv.add('#ffffff', lines([((cx - w * 0.38, top + s * 0.08), (cx - w * 0.1, top + s * 0.3)), ((cx - w * 0.3, cy + s * 0.2), (cx, cy + s * 0.05))], mw(0.01, 0.004)) * 0.6)
    if tongs:
        hx = cx - w * 0.1
        for k in (-1, 1):
            pts = [(hx + k * s * 0.06, top - s * 0.42), (hx + k * s * 0.26, top - s * 0.18), (hx + k * s * 0.34, top + s * 0.10), (hx + k * s * 0.26, top + s * 0.20)]
            S(cv, line(pts, mw(0.022, 0.009)), IRON, bv=0.008, gl=0.6, sh=0.35)
        S(cv, line([(hx - s * 0.14, top - s * 0.5), (hx + s * 0.14, top - s * 0.5)], mw(0.03, 0.012)), '#7a5a34', bv=0.01, sh=0.3)
        S(cv, line([(hx, top - s * 0.5), (hx, top - s * 0.40)], mw(0.016, 0.006)), IRON, bv=0.006, sh=0.2)


def hemispheres(cv, cx, cy, s, col=COPPER, rope='#c8a46a', gap=0.0):
    """Magdeburg hemispheres: two copper half-spheres pressed together, rings and ropes pulling both ways."""
    r = s * 0.30
    for k in (-1, 1):
        hx = cx + k * (gap + 0.003)
        m = ell(hx, cy, r, r) * (rect(hx, cy - 2, hx + 2, cy + 2) if k > 0 else rect(hx - 2, cy - 2, hx, cy + 2))
        S(cv, m, rgrad(hx - k * r * 0.2 - r * 0.2, cy - r * 0.35, r * 1.4, lighten(col, 0.35), darken(col, 0.35)), bv=r * 0.4, gl=0.8, sh=0.4)
        rx = hx + k * r * 1.02
        S(cv, ring(rx + k * s * 0.05, cy, s * 0.055, s * 0.055, mw(0.02, 0.008)), IRON, bv=0.008, gl=0.7, sh=0.3)
        thin(cv, line([(rx + k * s * 0.1, cy), (cx + k * s * 0.5, cy + s * 0.08)], mw(0.022, 0.009)), rope, sh=0.3)
    S(cv, rect(cx - mw(0.008, 0.003), cy - r * 1.02, cx + mw(0.008, 0.003), cy + r * 1.02), darken(col, 0.45), bv=0.003, sh=0)
    S(cv, union(rect(cx - s * 0.02, cy - r - s * 0.08, cx + s * 0.02, cy - r), ell(cx, cy - r - s * 0.1, s * 0.04)), BRASS, bv=0.008, gl=0.6)


def cable_section(cv, cx, cy, s, sheath='#2a2a2a', armour='#8a8a90', core='#d8883a', cores=7):
    """A cut submarine cable: armour wires around tarred jute, gutta-percha and copper cores."""
    r = s * 0.42
    S(cv, ell(cx, cy, r), sheath, bv=0.02, gl=0.4, sh=0.45)
    for i in range(18):
        a = 2 * math.pi * i / 18
        S(cv, ell(cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a), r * 0.13), armour, bv=r * 0.06, gl=0.8, sh=0, ol=0.5)
    S(cv, ell(cx, cy, r * 0.68), '#b08a4a', bv=0.012, gl=0.2, sh=0, ol=0.5, depth=-0.6)
    S(cv, ell(cx, cy, r * 0.48), '#4a3a2a', bv=0.01, gl=0.3, sh=0, ol=0.5)
    pos = [(0, 0)] + [(r * 0.27 * math.cos(2 * math.pi * i / (cores - 1)), r * 0.27 * math.sin(2 * math.pi * i / (cores - 1))) for i in range(cores - 1)]
    for dx, dy in pos:
        S(cv, ell(cx + dx, cy + dy, r * 0.1), core, bv=r * 0.05, gl=0.9, sh=0, ol=0.5)


def cable_run(cv, x0, y0, x1, y1, s=0.05, col='#2a2a2a'):
    """A cable lying in a curve (e.g. paying out from a ship to the sea floor)."""
    mx, my = (x0 + x1) / 2, max(y0, y1) + 0.05
    S(cv, line(bez((x0, y0), (mx, my), (x1, y1), 24), s), col, bv=s * 0.4, gl=0.5, sh=0.3)


def transistor(cv, cx, cy, s, can='#c8ccd4', legs='#d8b04a', kind='can'):
    """A transistor: kind can (metal TO can with three leads) | point (Bell Labs point-contact: wedge on a germanium block)."""
    if kind == 'point':
        S(cv, rect(cx - s * 0.32, cy + s * 0.12, cx + s * 0.32, cy + s * 0.34), '#5a5a66', bv=0.012, gl=0.5)
        S(cv, poly([(cx - s * 0.18, cy - s * 0.38), (cx + s * 0.18, cy - s * 0.38), (cx + s * 0.02, cy + s * 0.12), (cx - s * 0.02, cy + s * 0.12)]), '#9ac0e0', bv=0.012, gl=0.7)
        D(cv, line([(cx - s * 0.004, cy - s * 0.3), (cx, cy + s * 0.12)], mw(0.008, 0.003)), GOLD)
        for k in (-1, 1):
            thin(cv, line([(cx + k * s * 0.03, cy + s * 0.12), (cx + k * s * 0.3, cy - s * 0.1), (cx + k * s * 0.42, cy - s * 0.1)], mw(0.014, 0.005)), '#c8a04a')
        return
    for k in (-1, 0, 1):
        thin(cv, line([(cx + k * s * 0.1, cy + s * 0.05), (cx + k * s * 0.16, cy + s * 0.48)], mw(0.022, 0.008)), legs, sh=0.3)
    S(cv, union(rect(cx - s * 0.26, cy - s * 0.34, cx + s * 0.26, cy + s * 0.06), ell(cx, cy - s * 0.34, s * 0.26, s * 0.09)),
      hgrad(lighten(can, 0.25), darken(can, 0.35), cx - s * 0.26, cx + s * 0.26), bv=0.02, gl=0.8, sh=0.4)
    S(cv, union(rect(cx - s * 0.32, cy + s * 0.02, cx + s * 0.32, cy + s * 0.10), ell(cx, cy + s * 0.02, s * 0.32, s * 0.06)), darken(can, 0.15), bv=0.01, gl=0.6, sh=0.2)
    D(cv, ell(cx, cy - s * 0.34, s * 0.2, s * 0.06), lighten(can, 0.3))
    S(cv, rect(cx + s * 0.25, cy + s * 0.0, cx + s * 0.32, cy + s * 0.06), darken(can, 0.2), bv=0.004, sh=0)


def helix(cv, cx, cy, s, c1='#ff6a5a', c2='#5ac8ff', ang=-30):
    X.helix(cv, cx, cy, s, c1, c2, '#f2f2f2', ang)


def scissors(cv, cx, cy, s, col='#d8dde4', grip='#d83a3a', ang=0):
    for k in (-1, 1):
        blade = poly(tp([(0, 0), (k * 0.05, -0.08), (k * 0.015, -0.5)], cx, cy, s, ang + k * 12))
        S(cv, blade, col, bv=0.006, gl=0.8, sh=0.3)
        hx, hy = tp([(k * 0.12, 0.28)], cx, cy, s, ang)[0]
        S(cv, ring(hx, hy, s * 0.09, s * 0.12, mw(0.03, 0.012)), grip, bv=0.01, gl=0.5, sh=0.3)
        S(cv, line([(cx, cy), (hx, hy - s * 0.1)], mw(0.026, 0.01)), grip, bv=0.008, sh=0.2)
    S(cv, ell(cx, cy, s * 0.03), '#8a8a90', bv=0.006, gl=0.7, sh=0)


def saddle_frame(cv, cx, cy, s, wood='#9a6a3a', pad='#a8281e', kind='camel'):
    """A riding saddle seen from the side: kind camel (arched wooden frame with pommels front and back over a pad)
    | horse (leather seat, stirrup)."""
    if kind == 'camel':
        S(cv, poly([(cx - s * 0.48, cy + s * 0.22), (cx - s * 0.3, cy + s * 0.08), (cx + s * 0.3, cy + s * 0.08), (cx + s * 0.48, cy + s * 0.22),
                    (cx + s * 0.4, cy + s * 0.36), (cx - s * 0.4, cy + s * 0.36)]), pad, bv=0.012, gl=0.25)
        D(cv, union(*[rect(cx + i * s * 0.1 - s * 0.02, cy + s * 0.22, cx + i * s * 0.1 + s * 0.02, cy + s * 0.36) for i in range(-3, 4)]), '#e8c050')
        for k in (-1, 1):
            S(cv, taper([(cx + k * s * 0.28, cy + s * 0.12), (cx + k * s * 0.34, cy - s * 0.18), (cx + k * s * 0.28, cy - s * 0.38)], s * 0.09, s * 0.05), wood, bv=0.01, gl=0.4)
            S(cv, ell(cx + k * s * 0.28, cy - s * 0.4, s * 0.06), lighten(wood, 0.15), bv=0.01, gl=0.5)
        S(cv, taper([(cx - s * 0.3, cy + s * 0.02), (cx, cy + s * 0.08), (cx + s * 0.3, cy + s * 0.02)], s * 0.08, s * 0.08), darken(wood, 0.1), bv=0.01)
        cv.over('#f0e0b0', lines([((cx - s * 0.4, cy + s * 0.29), (cx + s * 0.4, cy + s * 0.29))], mw(0.01, 0.004)) * 0.6)
    else:
        S(cv, poly([(cx - s * 0.42, cy - s * 0.2), (cx - s * 0.2, cy), (cx + s * 0.25, cy - 0.0), (cx + s * 0.42, cy - s * 0.18), (cx + s * 0.35, cy + s * 0.12), (cx - s * 0.35, cy + s * 0.12)]), '#6a3a1a', bv=0.016, gl=0.5)
        thin(cv, line([(cx, cy + s * 0.1), (cx + s * 0.04, cy + s * 0.36)], mw(0.014, 0.005)), '#3a2010')
        S(cv, ring(cx + s * 0.04, cy + s * 0.42, s * 0.07, s * 0.05, mw(0.016, 0.006)), STEEL, bv=0.006, gl=0.7)


def posthorn(cv, cx, cy, s, col=BRASS, cord='#a8281e'):
    """The coiled post horn (badge of the posts since the 16th century)."""
    r = s * 0.24
    S(cv, ring(cx - s * 0.12, cy, r, r, mw(0.05, 0.02)), col, bv=0.014, gl=0.8, sh=0.4)
    bell = poly([(cx + s * 0.08, cy - s * 0.05), (cx + s * 0.44, cy - s * 0.24), (cx + s * 0.48, cy - s * 0.24), (cx + s * 0.48, cy + s * 0.24),
                 (cx + s * 0.44, cy + s * 0.24), (cx + s * 0.08, cy + s * 0.05)])
    S(cv, bell, col, bv=0.016, gl=0.8, sh=0.4)
    D(cv, ell(cx + s * 0.46, cy, s * 0.03, s * 0.2), darken(col, 0.45))
    S(cv, line([(cx - s * 0.12 - r, cy), (cx - s * 0.46, cy + s * 0.04)], mw(0.022, 0.009)), col, bv=0.008, gl=0.6, sh=0.3)
    thin(cv, line(bez((cx - s * 0.3, cy - r), (cx - s * 0.1, cy + s * 0.5), (cx + s * 0.2, cy - s * 0.1), 18), mw(0.016, 0.006)), cord, sh=0.2)
    S(cv, ell(cx - s * 0.05, cy + s * 0.33, s * 0.05, s * 0.07), cord, bv=0.01, sh=0.2)


def letter(cv, cx, cy, s, col='#f2e8d0', seal='#b02a24', ang=0):
    w, h = s, s * 0.64
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    S(cv, R_(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)), col, bv=0.01, gl=0.2)
    D(cv, R_(lines([((cx - w / 2, cy - h / 2), (cx, cy + h * 0.08), (cx + w / 2, cy - h / 2))], mw(0.01, 0.004))), darken(col, 0.3))
    S(cv, R_(ell(cx, cy + h * 0.06, s * 0.1)), seal, bv=0.014, gl=0.6, sh=0.2)


def parcel(cv, cx, cy, s, col='#c89a5a', tape='#e8d8a8', label=True):
    """A cardboard box in three-quarter view, taped."""
    w, h, d = s * 0.7, s * 0.5, s * 0.25
    x0, y0 = cx - w / 2 - d * 0.3, cy - h / 2 + d * 0.3
    front = rect(x0, y0, x0 + w, y0 + h)
    top = poly([(x0, y0), (x0 + d, y0 - d * 0.8), (x0 + w + d, y0 - d * 0.8), (x0 + w, y0)])
    side = poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.8), (x0 + w + d, y0 + h - d * 0.8), (x0 + w, y0 + h)])
    S(cv, front, col, bv=0.01, gl=0.15, sh=0.4)
    S(cv, top, lighten(col, 0.15), bv=0.008, gl=0.15, sh=0)
    S(cv, side, darken(col, 0.2), bv=0.008, gl=0.1, sh=0)
    D(cv, union(rect(x0 + w * 0.42, y0, x0 + w * 0.58, y0 + h), poly([(x0 + w * 0.42, y0), (x0 + w * 0.42 + d, y0 - d * 0.8), (x0 + w * 0.58 + d, y0 - d * 0.8), (x0 + w * 0.58, y0)])), tape)
    if label:
        D(cv, rect(x0 + w * 0.08, y0 + h * 0.55, x0 + w * 0.36, y0 + h * 0.85), '#f6f6f2')


def lamp_bulb(cv, cx, cy, s, glass='#fff2b8', base='#8a8a90', lit=True, kind='bulb'):
    """kind bulb (incandescent) | led (a chip with a dome lens)."""
    if kind == 'led':
        S(cv, rect(cx - s * 0.3, cy + s * 0.1, cx + s * 0.3, cy + s * 0.32), '#e8eaee', bv=0.012, gl=0.5)
        S(cv, ell(cx, cy + s * 0.1, s * 0.2, s * 0.16) * band(-9, cy + s * 0.1), '#f4fbff', bv=0.02, gl=0.9, sh=0.2)
        for k in (-1, 1):
            thin(cv, line([(cx + k * s * 0.18, cy + s * 0.32), (cx + k * s * 0.2, cy + s * 0.5)], mw(0.014, 0.005)), '#c8ccd2')
        if lit:
            cv.glow(ell(cx, cy, s * 0.12), '#e8f4ff', s * 0.3, 1.0)
        return
    S(cv, union(ell(cx, cy - s * 0.1, s * 0.28), poly([(cx - s * 0.2, cy + s * 0.06), (cx + s * 0.2, cy + s * 0.06), (cx + s * 0.12, cy + s * 0.24), (cx - s * 0.12, cy + s * 0.24)])),
      glass, bv=0.03, gl=0.9, sh=0.3)
    S(cv, rect(cx - s * 0.12, cy + s * 0.24, cx + s * 0.12, cy + s * 0.42), base, bv=0.01, gl=0.6)
    if lit:
        cv.glow(ell(cx, cy - s * 0.1, s * 0.12), '#fff0a0', s * 0.35, 1.0)


def gear(cv, cx, cy, s, col='#9aa4b0', teeth=10, hole=0.32):
    S(cv, K.gear(cx, cy, s * 0.46, teeth, hole), col, bv=0.02, gl=0.6, sh=0.4)


def coins(cv, cx, cy, s, col=GOLD, n=3):
    X.coins(cv, cx, cy + s * 0.4, s, col, n)


def scales(cv, cx, cy, s, col=GOLD):
    X.scales(cv, cx, cy, s, col)


def flask(cv, cx, cy, s, liquid='#4fd0a0'):
    X.flask(cv, cx, cy + s * 0.45, s, liquid)


def atom(cv, cx, cy, s, col='#7fe0ff'):
    X.atom(cv, cx, cy, s * 0.55, col)


def chip(cv, cx, cy, s):
    X.chip(cv, cx, cy, s * 0.7)


def fish(cv, cx, cy, s, col='#8aa8b8', belly='#e8eef0', d=1, kind='cod'):
    """kind cod | herring (slim, silver) | trout (spotted)."""
    L = s
    sl = 0.16 if kind == 'herring' else 0.22
    body = union(ell(cx, cy, L * 0.42, L * sl), poly([(cx - d * L * 0.36, cy), (cx - d * L * 0.56, cy - L * 0.16), (cx - d * L * 0.52, cy), (cx - d * L * 0.56, cy + L * 0.16)]))
    S(cv, body, vgrad(col, belly, cy - L * sl, cy + L * sl), bv=0.02, gl=0.7, sh=0.35)
    D(cv, ell(cx + d * L * 0.28, cy - L * 0.04, L * 0.03), '#141414')
    D(cv, arc(cx + d * L * 0.18, cy, L * 0.05, L * 0.12, -80, 80, mw(0.008, 0.003)) if d > 0 else arc(cx + d * L * 0.18, cy, L * 0.05, L * 0.12, 100, 260, mw(0.008, 0.003)), darken(col, 0.4))
    S(cv, poly([(cx - d * L * 0.05, cy - L * sl * 0.9), (cx - d * L * 0.2, cy - L * sl * 1.6), (cx - d * L * 0.25, cy - L * sl * 0.8)]), darken(col, 0.2), bv=0.006, sh=0.1)
    if kind == 'trout':
        cv.over('#3a2a2a', ells([(cx + dx * L, cy + dy * L, L * 0.012, L * 0.012) for dx, dy in ((-0.1, -0.06), (0.05, -0.08), (0.12, -0.03), (-0.2, -0.02), (0.0, -0.02))]) * 0.8)


def crown(cv, cx, cy, s, col=GOLD, gem='#c8283a'):
    m = poly([(cx - s * 0.45, cy + s * 0.3), (cx - s * 0.48, cy - s * 0.15), (cx - s * 0.24, cy + s * 0.04), (cx, cy - s * 0.32),
              (cx + s * 0.24, cy + s * 0.04), (cx + s * 0.48, cy - s * 0.15), (cx + s * 0.45, cy + s * 0.3)])
    S(cv, m, vgrad(lighten(col, 0.3), darken(col, 0.2), cy - s * 0.3, cy + s * 0.3), bv=0.02, gl=0.8)
    S(cv, rect(cx - s * 0.46, cy + s * 0.22, cx + s * 0.46, cy + s * 0.34), darken(col, 0.1), bv=0.01, gl=0.6, sh=0)
    for x in (-0.24, 0, 0.24):
        D(cv, ell(cx + x * s, cy + s * 0.28, s * 0.04), gem, bv=0.008, gl=0.8)
    for x, y in ((-0.48, -0.17), (0, -0.34), (0.48, -0.17)):
        S(cv, ell(cx + x * s, cy + y * s, s * 0.045), '#f4f0e8', bv=0.01, gl=0.8, sh=0.1)


def urn(cv, cx, cy, s, col='#c8b48a', slot=True):
    """A ballot urn / box."""
    S(cv, union(rect(cx - s * 0.32, cy - s * 0.2, cx + s * 0.32, cy + s * 0.4), ell(cx, cy - s * 0.2, s * 0.32, s * 0.08)), col, bv=0.02, gl=0.4)
    if slot:
        D(cv, rect(cx - s * 0.14, cy - s * 0.23, cx + s * 0.14, cy - s * 0.18), '#2a2018', depth=-1)
        S(cv, poly([(cx - s * 0.1, cy - s * 0.5), (cx + s * 0.12, cy - s * 0.46), (cx + s * 0.1, cy - s * 0.22), (cx - s * 0.08, cy - s * 0.24)]), '#f4f0e6', bv=0.006, sh=0.2)


def shield(cv, cx, cy, s, col='#2a4a8a', rim=GOLD, charge=None):
    pts = [(cx - s * 0.36, cy - s * 0.42), (cx + s * 0.36, cy - s * 0.42), (cx + s * 0.36, cy + s * 0.02)]
    pts += bez((cx + s * 0.36, cy + s * 0.02), (cx + s * 0.34, cy + s * 0.34), (cx, cy + s * 0.5), 10)[1:]
    pts += bez((cx, cy + s * 0.5), (cx - s * 0.34, cy + s * 0.34), (cx - s * 0.36, cy + s * 0.02), 10)[1:]
    m = poly(pts)
    S(cv, m, rim, bv=0.02, gl=0.7, sh=0.45)
    inner = blur(ndi.grey_erosion(m, size=(int(s * 0.07 * U) + 1,) * 2), 0.002)
    S(cv, inner, rgrad(cx - s * 0.1, cy - s * 0.2, s * 0.7, lighten(col, 0.2), darken(col, 0.25)), bv=0.016, gl=0.4, sh=0, ol=0.4)
    if charge:
        charge(cv, cx, cy - s * 0.02, s * 0.55)


def laurel(cv, cx, cy, s, col='#6aa040'):
    wreath(cv, cx, cy, s * 0.48, leaf=col, n=8, gap=70, sh=0.3)


def hourglass(cv, cx, cy, s, frame=WOOD, sand='#e8c070'):
    S(cv, union(rect(cx - s * 0.3, cy - s * 0.5, cx + s * 0.3, cy - s * 0.42), rect(cx - s * 0.3, cy + s * 0.42, cx + s * 0.3, cy + s * 0.5)), frame, bv=0.012)
    glass = union(poly([(cx - s * 0.22, cy - s * 0.42), (cx + s * 0.22, cy - s * 0.42), (cx + s * 0.03, cy), (cx + s * 0.22, cy + s * 0.42), (cx - s * 0.22, cy + s * 0.42), (cx - s * 0.03, cy)]))
    S(cv, glass, '#d8eef4', bv=0.02, gl=0.9, sh=0.2, ol=0.4)
    cv.over(sand, union(poly([(cx - s * 0.12, cy - s * 0.2), (cx + s * 0.12, cy - s * 0.2), (cx, cy - s * 0.02)]), poly([(cx - s * 0.2, cy + s * 0.42), (cx, cy + s * 0.22), (cx + s * 0.2, cy + s * 0.42)])) * 0.95)
    for k in (-1, 1):
        S(cv, rect(cx + k * s * 0.27 - s * 0.025, cy - s * 0.42, cx + k * s * 0.27 + s * 0.025, cy + s * 0.42), frame, bv=0.008, sh=0.2)


def anvil(cv, cx, cy, s, col='#4a4e56', hammer=True):
    S(cv, poly([(cx - s * 0.48, cy - s * 0.05), (cx - s * 0.2, cy - s * 0.1), (cx + s * 0.38, cy - s * 0.1), (cx + s * 0.38, cy + s * 0.05), (cx + s * 0.12, cy + s * 0.08),
                (cx + s * 0.18, cy + s * 0.3), (cx + s * 0.3, cy + s * 0.38), (cx - s * 0.3, cy + s * 0.38), (cx - s * 0.18, cy + s * 0.3), (cx - s * 0.12, cy + s * 0.08), (cx - s * 0.3, cy + s * 0.02)]),
      col, bv=0.016, gl=0.6, sh=0.45)
    if hammer:
        S(cv, rot(rect(cx + s * 0.0, cy - s * 0.5, cx + s * 0.05, cy - s * 0.12), 30, cx + s * 0.02, cy - s * 0.3), '#7a5a34', bv=0.006, sh=0.3)
        S(cv, rot(rect(cx - s * 0.12, cy - s * 0.56, cx + s * 0.12, cy - s * 0.46), 30, cx + s * 0.02, cy - s * 0.3), '#5a5e66', bv=0.01, gl=0.7, sh=0.3)


def magnifier(cv, cx, cy, s, rim=BRASS, glass='#cfe8f4'):
    S(cv, rot(rect(cx + s * 0.08, cy + s * 0.1, cx + s * 0.16, cy + s * 0.5), 40, cx + s * 0.12, cy + s * 0.2), '#3a2a1a', bv=0.01, sh=0.35)
    S(cv, ring(cx - s * 0.08, cy - s * 0.1, s * 0.28, s * 0.28, mw(0.04, 0.016)), rim, bv=0.012, gl=0.7, sh=0.35)
    S(cv, ell(cx - s * 0.08, cy - s * 0.1, s * 0.26), glass, bv=0.03, gl=0.9, sh=0, ol=0.2)
    cv.add('#ffffff', arc(cx - s * 0.1, cy - s * 0.12, s * 0.17, s * 0.17, 200, 260, mw(0.014, 0.006)) * 0.7)


def bell(cv, cx, cy, s, col=BRASS):
    m = union(poly([(cx - s * 0.16, cy - s * 0.3)] + [(cx + s * 0.4 * t ** 1.6 + s * 0.16 * (1 - t), cy - s * 0.3 + s * 0.62 * t) for t in np.linspace(0, 1, 10)] +
                   [(cx - s * 0.4 * t ** 1.6 - s * 0.16 * (1 - t), cy - s * 0.3 + s * 0.62 * t) for t in np.linspace(1, 0, 10)]),
              ell(cx, cy - s * 0.3, s * 0.16, s * 0.1), rect(cx - s * 0.42, cy + s * 0.28, cx + s * 0.42, cy + s * 0.34))
    S(cv, m, hgrad(lighten(col, 0.3), darken(col, 0.35), cx - s * 0.4, cx + s * 0.4), bv=0.02, gl=0.8, sh=0.4)
    S(cv, ring(cx, cy - s * 0.45, s * 0.06, s * 0.06, mw(0.02, 0.008)), darken(col, 0.2), bv=0.006)
    S(cv, ell(cx, cy + s * 0.38, s * 0.07), darken(col, 0.4), bv=0.01, sh=0.2)


def key(cv, cx, cy, s, col=BRASS, ang=-35):
    S(cv, poly(tp([(-0.04, -0.1), (0.04, -0.1), (0.04, 0.45), (-0.04, 0.45)], cx, cy, s, ang)), col, bv=0.008, gl=0.7)
    S(cv, poly(tp([(0.04, 0.3), (0.16, 0.3), (0.16, 0.36), (0.1, 0.36), (0.1, 0.42), (0.04, 0.42)], cx, cy, s, ang)), col, bv=0.006, gl=0.7)
    bx, by = tp([(0, -0.25)], cx, cy, s, ang)[0]
    S(cv, ring(bx, by, s * 0.16, s * 0.16, mw(0.05, 0.02)), col, bv=0.014, gl=0.8, sh=0.4)


def flame(cv, cx, cy, s, glow=True):
    K.flame(cv, cx, cy + s * 0.45, s, glow)


def drop(cv, cx, cy, s, col='#4aa8e8'):
    S(cv, X.drop(cx, cy, s * 0.6), col, bv=0.03, gl=0.9)


def sheaf(cv, cx, cy, s, col='#e6b84a'):
    X.wheat(cv, cx, cy + s * 0.48, s, col)


def leaf(cv, cx, cy, s, col='#4a9a3a', ang=-35):
    S(cv, X.leaf(cx, cy, s * 0.7, ang), col, bv=0.02, gl=0.5)


def star_badge(cv, cx, cy, s, col=GOLD, n=5):
    S(cv, star(cx, cy, s * 0.48, n, 0.45), col, bv=0.02, gl=0.8, sh=0.4)


def hand(cv, cx, cy, s, skin=SKINS[1], kind='open'):
    """An open hand seen from the palm (alms, help, oath) - kind open | offer (cupped, from the side)."""
    if kind == 'offer':
        S(cv, union(ell(cx, cy + s * 0.05, s * 0.4, s * 0.16) * band(cy, 9), poly([(cx - s * 0.4, cy + s * 0.05), (cx - s * 0.5, cy + s * 0.35), (cx - s * 0.2, cy + s * 0.25)])), skin, bv=0.02, gl=0.3)
        return
    palm = rrect(cx - s * 0.2, cy - s * 0.05, cx + s * 0.2, cy + s * 0.32, s * 0.12)
    fingers = union(*[rrect(cx + (i - 1.5) * s * 0.1 - s * 0.04, cy - s * (0.42 - abs(i - 1.5) * 0.05), cx + (i - 1.5) * s * 0.1 + s * 0.04, cy + 0.0, s * 0.04) for i in range(4)])
    thumb = rot(rrect(cx + s * 0.16, cy - s * 0.02, cx + s * 0.4, cy + s * 0.08, s * 0.05), 35, cx + s * 0.18, cy + s * 0.05)
    S(cv, union(palm, fingers, thumb), skin, bv=0.02, gl=0.3, sh=0.4)


# ================================================================================================ architecture
def house(cv, cx, base, w, h, wall=PLASTER, roof='gable', roofc=TILE, rh=None, windows='rows', winc='#2a2a36', door=True,
          doorc='#3a2a1c', storeys=None, courses=None, trim=None, lit=False, eaves=0.02):
    """A parametric building front. roof: gable | hip | flat | dome | onion | vault | shed | sawtooth | tiers | spire |
    pyramid | none.  windows: rows | arched | slits | grid (glass curtain) | band | portholes | none.  courses: brick |
    stone | timber (half-timbering) | glass | None.  Returns dict(x0, x1, top, base, roof_top, cx)."""
    x0, x1, top = cx - w / 2, cx + w / 2, base - h
    rh = rh if rh is not None else {'gable': 0.45, 'hip': 0.3, 'dome': 0.55, 'onion': 0.7, 'vault': 0.35, 'shed': 0.18, 'sawtooth': 0.16,
                                    'tiers': 0.3, 'spire': 1.2, 'pyramid': 0.5}.get(roof, 0.06) * w
    m = rect(x0, top, x1, base)
    S(cv, m, vgrad(lighten(wall, 0.08), darken(wall, 0.12), top, base), bv=0.008, gl=0.15, sh=0.35)
    lw = mw(0.006, 0.0025)
    if courses == 'brick':
        cv.over(darken(wall, 0.35), lines([((x0, y), (x1, y)) for y in np.arange(top + 0.02, base, 0.022)], lw) * m * 0.35)
    elif courses == 'stone':
        cv.over(darken(wall, 0.3), lines([((x0, y), (x1, y)) for y in np.arange(top + 0.035, base, 0.04)] +
                                         [((x, y), (x, y + 0.04)) for i, y in enumerate(np.arange(top, base, 0.04)) for x in np.arange(x0 + (0.03 if i % 2 else 0.0), x1, 0.06)], lw) * m * 0.3)
    elif courses == 'timber':
        segs = [((x0, top + 0.01), (x1, top + 0.01)), ((x0, base - 0.01), (x1, base - 0.01)), ((x0, (top + base) / 2), (x1, (top + base) / 2))]
        for x in np.arange(x0 + 0.005, x1, w / max(2, round(w / 0.08))):
            segs.append(((x, top), (x, base)))
        cv.over(TIMBER, lines(segs, mw(0.014, 0.006)) * m * 0.9)
    elif courses == 'glass':
        cv.over('#9ac8e8', m * 0.55)
    # roof
    rc = roofc
    if roof == 'gable':
        S(cv, poly([(x0 - eaves, top + 0.005), (cx, top - rh), (x1 + eaves, top + 0.005)]), vgrad(lighten(rc, 0.1), darken(rc, 0.25), top - rh, top), bv=0.012, gl=0.2, sh=0.3)
    elif roof == 'hip':
        S(cv, poly([(x0 - eaves, top + 0.005), (x0 + w * 0.22, top - rh), (x1 - w * 0.22, top - rh), (x1 + eaves, top + 0.005)]), vgrad(lighten(rc, 0.1), darken(rc, 0.25), top - rh, top), bv=0.012, gl=0.2, sh=0.3)
    elif roof == 'pyramid':
        S(cv, poly([(x0 - eaves, top + 0.005), (cx, top - rh), (x1 + eaves, top + 0.005)]), vgrad(lighten(rc, 0.1), darken(rc, 0.25), top - rh, top), bv=0.012, gl=0.2, sh=0.3)
    elif roof == 'flat':
        S(cv, rect(x0 - 0.005, top - rh, x1 + 0.005, top + 0.004), darken(wall, 0.12), bv=0.006, sh=0.2)
    elif roof in ('dome', 'onion'):
        if roof == 'dome':
            S(cv, union(ell(cx, top, w * 0.42, rh) * band(-9, top + 0.002), rect(cx - w * 0.44, top - 0.01, cx + w * 0.44, top + 0.004)), rgrad(cx - w * 0.15, top - rh * 0.6, w * 0.6, lighten(rc, 0.3), darken(rc, 0.3)), bv=0.02, gl=0.6, sh=0.3)
        else:
            pts = [(cx + w * 0.4 * math.sin(math.pi * t) ** 0.8 * (1 - 0.6 * t), top - rh * t) for t in np.linspace(0, 1, 16)]
            S(cv, poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]]), rgrad(cx - w * 0.15, top - rh * 0.5, w * 0.6, lighten(rc, 0.3), darken(rc, 0.3)), bv=0.02, gl=0.6, sh=0.3)
        S(cv, line([(cx, top - rh), (cx, top - rh - 0.05)], mw(0.012, 0.005)), GOLD, bv=0.004, gl=0.7, sh=0.1)
    elif roof == 'vault':
        S(cv, ell(cx, top + 0.004, w / 2 + eaves * 0.5, rh) * band(-9, top + 0.004), vgrad(lighten(rc, 0.15), darken(rc, 0.2), top - rh, top), bv=0.016, gl=0.4, sh=0.3)
        cv.over(darken(rc, 0.3), lines([((cx + (i / 6.0) * w * 0.5, top - rh * math.sqrt(max(0, 1 - (i / 6.0) ** 2))), (cx + (i / 6.0) * w * 0.5, top)) for i in range(-5, 6)], lw) *
                ell(cx, top, w / 2, rh) * 0.5)
    elif roof == 'shed':
        S(cv, poly([(x0 - eaves, top + 0.005), (x0 - eaves, top - rh), (x1 + eaves, top - rh * 0.2), (x1 + eaves, top + 0.005)]), rc, bv=0.01, gl=0.2, sh=0.3)
    elif roof == 'sawtooth':
        n = max(2, int(round(w / 0.12)))
        tw = w / n
        S(cv, union(*[poly([(x0 + i * tw, top + 0.004), (x0 + i * tw, top - rh), (x0 + (i + 1) * tw, top + 0.004)]) for i in range(n)]), rc, bv=0.008, gl=0.2, sh=0.3)
        cv.over('#bfe4f8', union(*[poly([(x0 + i * tw + 0.004, top - rh + 0.01), (x0 + i * tw + 0.004, top), (x0 + i * tw + tw * 0.25, top)]) for i in range(n)]) * 0.8)
    elif roof == 'tiers':
        for i in range(2):
            ww = w * (1.25 - 0.3 * i)
            yy = top - i * rh * 0.55
            S(cv, poly([(cx - ww / 2 - 0.03, yy + 0.01), (cx - ww / 2 + 0.02, yy - rh * 0.4), (cx + ww / 2 - 0.02, yy - rh * 0.4), (cx + ww / 2 + 0.03, yy + 0.01),
                        (cx + ww / 2 - 0.01, yy - 0.0), (cx - ww / 2 + 0.01, yy - 0.0)]), rc, bv=0.01, gl=0.3, sh=0.3)
    elif roof == 'spire':
        S(cv, poly([(cx - w * 0.3, top + 0.004), (cx, top - rh), (cx + w * 0.3, top + 0.004)]), rc, bv=0.01, gl=0.3, sh=0.3)
    # openings
    n_cols = max(1, int(round(w / 0.085)))
    n_rows = storeys or max(1, int(round(h / 0.13)))
    door_w = min(0.07, w * 0.24)
    if windows in ('rows', 'arched', 'slits', 'portholes'):
        ww = {'slits': 0.012, 'portholes': 0.028}.get(windows, min(0.04, w / n_cols * 0.45))
        hh = (h / n_rows) * (0.62 if windows == 'slits' else 0.45)
        wm = Z()
        for r in range(n_rows):
            yc = top + (r + 0.5) * h / n_rows - (0.01 if r == n_rows - 1 and door else 0)
            for c in range(n_cols):
                xc = x0 + (c + 0.5) * w / n_cols
                if door and r == n_rows - 1 and abs(xc - cx) < door_w:
                    continue
                if windows == 'portholes':
                    wm = union(wm, ell(xc, yc, ww / 2))
                elif windows == 'arched':
                    wm = union(wm, rect(xc - ww / 2, yc - hh / 2 + ww / 2, xc + ww / 2, yc + hh / 2), ell(xc, yc - hh / 2 + ww / 2, ww / 2))
                else:
                    wm = union(wm, rect(xc - ww / 2, yc - hh / 2, xc + ww / 2, yc + hh / 2))
        D(cv, wm, winc if not lit else '#ffd98a', depth=-1)
        if lit:
            cv.glow(wm, '#ffcc66', 0.01, 0.4)
    elif windows == 'grid':
        segs = [((x, top + 0.005), (x, base - 0.005)) for x in np.arange(x0 + 0.02, x1, 0.035)] + [((x0, y), (x1, y)) for y in np.arange(top + 0.02, base, 0.03)]
        cv.over('#24384a' if not lit else '#ffe0a0', m * 0.4)
        cv.over(darken(wall, 0.3), lines(segs, mw(0.006, 0.0025)) * m * 0.8)
    elif windows == 'band':
        for r in range(n_rows):
            yc = top + (r + 0.5) * h / n_rows
            D(cv, rect(x0 + 0.012, yc - 0.012, x1 - 0.012, yc + 0.012), winc if not lit else '#ffd98a', depth=-1)
    if door:
        dh = min(h * 0.55, 0.12)
        dm = union(rect(cx - door_w / 2, base - dh + door_w / 2, cx + door_w / 2, base), ell(cx, base - dh + door_w / 2, door_w / 2)) if era_arch(roof) else rect(cx - door_w / 2, base - dh, cx + door_w / 2, base)
        D(cv, dm, doorc, depth=-1)
    if trim:
        D(cv, rect(x0 - 0.004, top, x1 + 0.004, top + 0.012), trim)
    return dict(x0=x0, x1=x1, top=top, base=base, roof_top=top - rh, cx=cx)


def era_arch(roof):
    return roof in ('gable', 'hip', 'dome', 'onion', 'vault', 'spire', 'tiers', 'pyramid')


def chimney(cv, x, top, h=0.22, w=0.04, col=BRICK, smoke=True):
    S(cv, rect(x - w / 2, top - h, x + w / 2, top + 0.01), col, bv=0.008, sh=0.3)
    D(cv, rect(x - w / 2 - 0.006, top - h, x + w / 2 + 0.006, top - h + 0.014), darken(col, 0.2))
    if smoke:
        K.puff(cv, x, top - h - 0.02, 0.06, 4)


def awning(cv, x0, x1, y, col='#c84a3a', stripe='#f4ece0', drop=0.08):
    """A striped market awning sloping down from y to y + drop."""
    m = poly([(x0, y), (x1, y), (x1 + 0.02, y + drop), (x0 - 0.02, y + drop)])
    S(cv, m, col, bv=0.008, gl=0.25, sh=0.35)
    n = max(3, int((x1 - x0) / 0.03))
    cv.over(stripe, union(*[poly([(x0 + (x1 - x0) * i / n, y), (x0 + (x1 - x0) * (i + 0.5) / n, y), (x0 - 0.02 + (x1 - x0 + 0.04) * (i + 0.5) / n, y + drop), (x0 - 0.02 + (x1 - x0 + 0.04) * i / n, y + drop)]) for i in range(0, n, 2)]) * m * 0.9)
    cv.over(col, ells([(x0 - 0.02 + (x1 - x0 + 0.04) * (i + 0.5) / n, y + drop, (x1 - x0) / n / 2, 0.012) for i in range(n)]) * band(y + drop, 9))


def sign(cv, x, y, r, motif, plate='#efe4c8', rim=GOLD, bracket=True, d=-1, **kw):
    """A trade sign: a round plaque hanging from a wall bracket at (x, y), radius r, with motif(cv, x, y, r*1.25, **kw)
    painted on it. d = side of the wall (-1: bracket comes from the left)."""
    if bracket:
        thin(cv, line([(x + d * r * 1.4, y - r * 1.35), (x, y - r * 1.35)], mw(0.014, 0.005)), IRON, sh=0.25)
        thin(cv, line([(x + d * r * 1.4, y - r * 0.7), (x + d * r * 0.4, y - r * 1.35)], mw(0.01, 0.004)), IRON, sh=0.2)
        thin(cv, line([(x, y - r * 1.35), (x, y - r * 0.95)], mw(0.008, 0.003)), IRON, sh=0.15)
    S(cv, ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.6, lighten(plate, 0.2), darken(plate, 0.2)), bv=r * 0.2, gl=0.4, sh=0.45)
    S(cv, ring(x, y, r, r, mw(0.014, 0.006)), rim, bv=0.006, gl=0.7, sh=0)
    motif(cv, x, y, r * 1.25, **kw)


def yurt(cv, cx, base, w, h, felt='#efe6d2', band_='#a8281e', door='#c8862a'):
    """A ger (yurt): lattice wall under a domed felt roof with a smoke ring."""
    x0, x1 = cx - w / 2, cx + w / 2
    wall_top = base - h * 0.45
    S(cv, rect(x0, wall_top, x1, base), vgrad(lighten(felt, 0.06), darken(felt, 0.18), wall_top, base), bv=0.01, gl=0.2, sh=0.4)
    S(cv, union(ell(cx, wall_top + 0.004, w * 0.52, h * 0.55) * band(-9, wall_top + 0.006), rect(cx - w * 0.52, wall_top - 0.006, cx + w * 0.52, wall_top + 0.006)),
      vgrad(lighten(felt, 0.15), darken(felt, 0.1), wall_top - h * 0.55, wall_top), bv=0.02, gl=0.3, sh=0.3)
    D(cv, union(rect(x0, wall_top + h * 0.05, x1, wall_top + h * 0.09), rect(x0, base - h * 0.12, x1, base - h * 0.08)), band_)
    cv.over(darken(felt, 0.4), lines([((cx + k * w * 0.15, wall_top - h * 0.5), (cx + k * w * 0.5, wall_top)) for k in (-2, -1, 1, 2)], mw(0.008, 0.003)) * 0.35)
    D(cv, ell(cx, wall_top - h * 0.52, w * 0.08, h * 0.04), '#5a3a22')
    D(cv, rect(cx - w * 0.1, base - h * 0.36, cx + w * 0.1, base), door, depth=-0.4)
    cv.over('#7a3a10', lines([((cx - w * 0.08, base - h * 0.3), (cx + w * 0.08, base - h * 0.06)), ((cx + w * 0.08, base - h * 0.3), (cx - w * 0.08, base - h * 0.06))], mw(0.008, 0.003)) * 0.6)


def kiln_long(cv, x0, x1, base, h, col='#a8603a', fire='#ff8a2a', climb=0.12):
    """A dragon kiln: a long tunnel kiln climbing a hillside, stoking holes along its back, a chimney at the top end."""
    S(cv, poly([(x0 - 0.04, base + 0.03), (x1 + 0.06, base - climb + 0.03), (x1 + 0.06, base + 0.06), (x0 - 0.04, base + 0.06)]), '#6a7a3a', bv=0.01, sh=0.2)
    # one long vaulted tunnel: a wall band under a rounded roof, both climbing the slope
    tun = poly([(x0, base), (x0, base - h * 0.45), (x0 + h * 0.12, base - h * 0.8), (x1 - h * 0.12, base - climb - h * 0.8),
                (x1, base - climb - h * 0.45), (x1, base - climb)])
    S(cv, tun, vgrad(lighten(col, 0.1), darken(col, 0.3), base - climb - h * 0.8, base), bv=0.02, gl=0.3, sh=0.35)
    roof_ = poly([(x0 - 0.01, base - h * 0.5), (x0 + h * 0.12, base - h * 0.86), (x1 - h * 0.12, base - climb - h * 0.86),
                  (x1 + 0.01, base - climb - h * 0.5), (x1 - h * 0.1, base - climb - h * 0.62), (x0 + h * 0.1, base - h * 0.62)])
    S(cv, roof_, '#5a4a42', bv=0.012, gl=0.3, sh=0.25)
    n = 7
    for i in range(1, n):
        t = i / n
        xa, ya = x0 + (x1 - x0) * t, base - climb * t
        D(cv, line([(xa, ya), (xa, ya - h * 0.62)], mw(0.008, 0.003)), darken(col, 0.35))
        hx, hy = xa - (x1 - x0) / n / 2, ya + climb / n / 2 - h * 0.32
        D(cv, ell(hx, hy, h * 0.06, h * 0.05), '#1a0a04', depth=-1)
        cv.glow(ell(hx, hy, h * 0.035), fire, 0.02, 0.9)
    S(cv, rect(x1 - 0.01, base - climb - h * 1.3, x1 + 0.05, base - climb), darken(col, 0.15), bv=0.01, sh=0.3)
    K.puff(cv, x1 + 0.02, base - climb - h * 1.38, 0.05, 4)
    D(cv, ell(x0 + 0.005, base - h * 0.2, h * 0.12, h * 0.15) * band(-9, base), '#1a0a04', depth=-1)
    cv.glow(ell(x0 + 0.005, base - h * 0.15, h * 0.08), fire, 0.03, 0.9)


def crane(cv, x, base, h, col='#d8a030', d=1):
    """A dockside / building crane: lattice tower and jib."""
    S(cv, rect(x - 0.012, base - h, x + 0.012, base), col, bv=0.006, sh=0.3)
    S(cv, line([(x - d * 0.06, base - h), (x + d * h * 0.6, base - h)], mw(0.014, 0.006)), col, bv=0.005, sh=0.3)
    thin(cv, line([(x + d * h * 0.5, base - h), (x + d * h * 0.5, base - h * 0.55)], mw(0.006, 0.002)), '#2a2a2a')
    S(cv, rect(x + d * h * 0.5 - 0.02, base - h * 0.55, x + d * h * 0.5 + 0.02, base - h * 0.5), '#5a6a7a', bv=0.004, sh=0.2)


def module_cyl(cv, cx, cy, L, r, ang=0, col=HULL, band_='#c8b070', windows=True):
    """A space-station module: a capped cylinder seen from the side, rotated by ang."""
    m = rot(union(rect(cx - L / 2, cy - r, cx + L / 2, cy + r), ell(cx - L / 2, cy, r * 0.35, r), ell(cx + L / 2, cy, r * 0.35, r)), ang, cx, cy)
    S(cv, m, vgrad(lighten(col, 0.2), darken(col, 0.3), cy - r, cy + r), bv=r * 0.6, gl=0.6, sh=0.4)
    D(cv, rot(union(*[rect(cx + t * L - 0.006, cy - r, cx + t * L + 0.006, cy + r) for t in (-0.3, 0.0, 0.3)]), ang, cx, cy), band_)
    if windows:
        D(cv, rot(ells([(cx + t * L, cy - r * 0.2, r * 0.12, r * 0.12) for t in (-0.15, 0.15)]), ang, cx, cy), '#1a2a4a')


def solar_wing(cv, cx, cy, L, w, ang=0, col='#2a4fb3', frame='#c8ccd2'):
    m = rot(rect(cx - L / 2, cy - w / 2, cx + L / 2, cy + w / 2), ang, cx, cy)
    S(cv, m, vgrad(lighten(col, 0.2), darken(col, 0.2), cy - w / 2, cy + w / 2), bv=0.004, gl=0.7, sh=0.3, ol=0.5)
    cv.over(frame, rot(lines([((cx + t * L / 2, cy - w / 2), (cx + t * L / 2, cy + w / 2)) for t in np.linspace(-1, 1, 7)] + [((cx - L / 2, cy), (cx + L / 2, cy))], mw(0.006, 0.0025)), ang, cx, cy) * m * 0.8)


# ================================================================================================ figures
POSES = {   # body units (pz): x forward, y up, feet at 0, s = figure height
    'stand': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.07, 0.62), (0.10, 0.47)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'hold': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.12, 0.64), (0.20, 0.66)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'walk': dict(h=(0.03, 0.92), n=(0.02, 0.80), p=(0.0, 0.46), l1=[(0.10, 0.25), (0.17, 0.0)], l2=[(-0.05, 0.23), (-0.14, 0.02)],
                 a1=[(-0.03, 0.62), (-0.07, 0.48)], a2=[(0.07, 0.62), (0.13, 0.50)]),
    'shoulder': dict(h=(0.03, 0.92), n=(0.02, 0.80), p=(0.0, 0.46), l1=[(0.10, 0.25), (0.17, 0.0)], l2=[(-0.05, 0.23), (-0.14, 0.02)],
                     a1=[(0.10, 0.64), (0.06, 0.76)], a2=[(-0.04, 0.62), (-0.08, 0.48)]),
    'aim': dict(h=(0.04, 0.92), n=(0.02, 0.80), p=(-0.01, 0.46), l1=[(0.10, 0.24), (0.15, 0.0)], l2=[(-0.06, 0.23), (-0.12, 0.0)],
                a1=[(0.10, 0.70), (0.24, 0.76)], a2=[(0.13, 0.66), (0.10, 0.76)]),
    'brace': dict(h=(0.07, 0.86), n=(0.05, 0.75), p=(-0.03, 0.44), l1=[(0.12, 0.24), (0.21, 0.0)], l2=[(-0.09, 0.22), (-0.18, 0.0)],
                  a1=[(0.16, 0.58), (0.26, 0.54)], a2=[(0.06, 0.58), (0.10, 0.48)]),
    'raise': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.06, 0.24), (0.10, 0.0)], l2=[(-0.04, 0.24), (-0.08, 0.0)],
                  a1=[(0.10, 0.88), (0.14, 1.02)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'carry': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.08, 0.25), (0.13, 0.0)], l2=[(-0.04, 0.23), (-0.10, 0.02)],
                  a1=[(0.12, 0.62), (0.20, 0.58)], a2=[(0.08, 0.64), (0.16, 0.60)]),
    'ride': dict(h=(0.03, 0.92), n=(0.0, 0.80), p=(0.0, 0.44), l1=[(0.16, 0.30), (0.12, 0.02)],
                 a1=[(0.14, 0.60), (0.24, 0.62)], a2=[(-0.10, 0.62), (-0.06, 0.52)]),
}

HEADGEAR = ('hair', 'helmet', 'kettle', 'morion', 'sallet', 'kepi', 'pickelhaube', 'tricorn', 'bicorne', 'turban', 'keffiyeh',
            'cap', 'hood', 'hardhat', 'spacehelm', 'beret', 'conical', 'plume', 'topi', 'none')


def headgear(cv, kind, hx, hy, s, d=1, col=None):
    """Draw a hat / helmet on a head of the jointed figure (head centre hx, hy; figure height s)."""
    rx, ry = s * 0.072, s * 0.082
    metal = col or '#a0a8b0'
    if kind in ('helmet', 'plume', 'kepi', 'cap', 'tricorn', 'bicorne', 'hardhat', 'beret', 'conical', 'topi', 'kettle', 'morion', 'pickelhaube'):
        KP.nape(cv, hx, hy, s, d)                    # hair below the hat
    if kind in ('hair', None):
        KP.hair(cv, hx, hy, s, d, col or '#2a1e16')
    elif kind == 'helmet':
        S(cv, ell(hx, hy - ry * 0.30, rx * 1.12, ry * 0.95) * band(-9, hy - ry * 0.24), metal, bv=rx * 0.5, gl=0.7, sh=0)
    elif kind == 'kettle':
        S(cv, union(ell(hx, hy - ry * 0.45, rx * 1.0, ry * 0.85) * band(-9, hy - ry * 0.3), ell(hx, hy - ry * 0.32, rx * 1.75, ry * 0.25)), metal, bv=rx * 0.4, gl=0.7, sh=0)
    elif kind == 'morion':
        S(cv, union(ell(hx, hy - ry * 0.45, rx * 1.05, ry * 0.85) * band(-9, hy - ry * 0.3), ell(hx, hy - ry * 0.3, rx * 1.6, ry * 0.22),
                    ell(hx, hy - ry * 1.05, rx * 0.9, ry * 0.45) * band(-9, hy - ry * 0.9)), metal, bv=rx * 0.4, gl=0.75, sh=0)
    elif kind == 'sallet':
        S(cv, poly([(hx - d * rx * 1.8, hy + ry * 0.1), (hx - d * rx * 1.0, hy - ry * 1.0), (hx + d * rx * 0.6, hy - ry * 1.1), (hx + d * rx * 1.15, hy - ry * 0.4),
                    (hx + d * rx * 1.15, hy + ry * 0.2), (hx + d * rx * 0.2, hy + ry * 0.1)]), metal, bv=rx * 0.4, gl=0.75, sh=0)
        D(cv, rect(hx + d * rx * 0.2 - 0.002, hy - ry * 0.3, hx + d * rx * 1.15, hy - ry * 0.2) if d > 0 else rect(hx - rx * 1.15, hy - ry * 0.3, hx - rx * 0.2, hy - ry * 0.2), '#1a1a1a')
    elif kind in ('kepi', 'cap'):
        S(cv, union(rect(hx - rx * 0.9, hy - ry * (1.35 if kind == 'kepi' else 0.95), hx + rx * 0.9, hy - ry * 0.35), ell(hx + d * rx * 0.75, hy - ry * 0.35, rx * 0.65, ry * 0.15)),
          col or ('#2a3a6a' if kind == 'kepi' else '#4a4650'), bv=rx * 0.3, gl=0.3, sh=0)
    elif kind == 'pickelhaube':
        S(cv, union(ell(hx, hy - ry * 0.3, rx * 1.05, ry * 0.95) * band(-9, hy - ry * 0.15), ell(hx + d * rx * 0.8, hy - ry * 0.2, rx * 0.6, ry * 0.15)), col or '#1a1a1e', bv=rx * 0.4, gl=0.5, sh=0)
        S(cv, poly([(hx - rx * 0.18, hy - ry * 1.15), (hx, hy - ry * 1.9), (hx + rx * 0.18, hy - ry * 1.15)]), GOLD, bv=rx * 0.15, gl=0.8, sh=0)
    elif kind in ('tricorn', 'bicorne'):
        if kind == 'tricorn':
            m = poly([(hx - rx * 1.55, hy - ry * 0.42), (hx - rx * 0.95, hy - ry * 1.35), (hx, hy - ry * 1.12), (hx + rx * 0.95, hy - ry * 1.35), (hx + rx * 1.55, hy - ry * 0.42), (hx, hy - ry * 0.7)])
        else:
            m = ell(hx, hy - ry * 0.85, rx * 1.9, ry * 0.55) * band(-9, hy - ry * 0.45)
        S(cv, m, col or '#1e1c1c', bv=rx * 0.3, gl=0.3, sh=0)
    elif kind in ('hood', 'turban', 'keffiyeh') and d:
        KP.wear(cv, 'veil' if kind == 'keffiyeh' else kind, hx, hy, s * 0.0785, d, col or {'hood': '#5a4a3a', 'turban': '#e8e0cc'}.get(kind, '#f0ece0'))
        if kind == 'keffiyeh':
            D(cv, KP.tube([(hx - d * rx * 1.12, hy - ry * 0.62), (hx, hy - ry * 0.86), (hx + d * rx * 0.86, hy - ry * 0.70)], [ry * 0.2] * 3), '#2a2a2a')
    elif kind in ('turban', 'keffiyeh'):
        if kind == 'turban':
            S(cv, union(ell(hx, hy - ry * 0.78, rx * 1.15, ry * 0.70), ell(hx, hy - ry * 0.55, rx * 1.12, ry * 0.36)), col or '#e8e0cc', bv=rx * 0.4, gl=0.3, sh=0)
        else:
            S(cv, union(ell(hx - d * rx * 0.3, hy + ry * 0.1, rx * 1.3, ry * 1.4) * band(-9, hy + ry * 0.9), ell(hx, hy - ry * 0.4, rx * 1.15, ry * 0.75)), col or '#f0ece0', bv=rx * 0.4, gl=0.25, sh=0)
            D(cv, ell(hx, hy - ry * 0.75, rx * 1.1, ry * 0.18), '#2a2a2a')
    elif kind == 'hood':
        S(cv, ell(hx - d * rx * 0.25, hy - ry * 0.15, rx * 1.3, ry * 1.25) * (1 - ell(hx + d * rx * 0.35, hy + ry * 0.1, rx * 0.75, ry * 0.8)), col or '#5a4a3a', bv=rx * 0.4, gl=0.2, sh=0)
    elif kind == 'hardhat':
        S(cv, union(ell(hx, hy - ry * 0.45, rx * 1.05, ry * 0.85) * band(-9, hy - ry * 0.3), rect(hx - rx * 1.3, hy - ry * 0.38, hx + rx * 1.3, hy - ry * 0.25)), col or '#f2c230', bv=rx * 0.4, gl=0.6, sh=0)
    elif kind == 'spacehelm':
        S(cv, ell(hx, hy - ry * 0.1, rx * 1.45, ry * 1.4), '#f2f4f6', bv=rx * 0.6, gl=0.6, sh=0)
        S(cv, ell(hx + d * rx * 0.35, hy - ry * 0.1, rx * 0.95, ry * 0.85), rgrad(hx, hy - ry * 0.4, rx * 1.5, '#ffd88a', '#3a2a10'), bv=rx * 0.4, gl=0.9, sh=0, ol=0.5)
    elif kind == 'beret':
        S(cv, ell(hx - d * rx * 0.15, hy - ry * 0.62, rx * 1.15, ry * 0.48), col or '#2a2a3a', bv=rx * 0.3, gl=0.3, sh=0)
    elif kind == 'conical':
        S(cv, poly([(hx - rx * 1.9, hy - ry * 0.35), (hx, hy - ry * 1.5), (hx + rx * 1.9, hy - ry * 0.35)]), col or '#d8b870', bv=rx * 0.3, gl=0.3, sh=0)
    elif kind == 'plume':
        S(cv, ell(hx, hy - ry * 0.30, rx * 1.1, ry * 0.95) * band(-9, hy - ry * 0.24), metal, bv=rx * 0.5, gl=0.7, sh=0)
        S(cv, union(*[ell(hx - d * rx * (0.2 + 0.35 * i), hy - ry * (1.2 + 0.15 * i), rx * 0.45, ry * 0.3) for i in range(3)]), col or '#c8283a', bv=rx * 0.2, gl=0.3, sh=0)
    elif kind == 'topi':
        S(cv, union(ell(hx, hy - ry * 0.55, rx * 1.1, ry * 0.85) * band(-9, hy - ry * 0.35), ell(hx, hy - ry * 0.35, rx * 1.6, ry * 0.2)), col or '#e8dcc0', bv=rx * 0.4, gl=0.3, sh=0)


def weapon(cv, kind, P, s, d=1, col=None):
    """Draw a held weapon / tool at the near hand of pose P (call after person(), or use person(weapon=...))."""
    hx, hy = P['a1'][1]
    if kind in ('spear', 'pike', 'lance', 'halberd', 'staff', 'fire_lance', 'flag_pole'):
        L = {'pike': 1.75, 'lance': 1.4, 'spear': 1.15, 'halberd': 1.2, 'staff': 1.05, 'fire_lance': 1.2, 'flag_pole': 1.3}[kind] * s
        pose_ang = P.get('_wang', 90)
        a = math.radians(pose_ang)
        tip = (hx + d * math.cos(a) * L * 0.72, hy - math.sin(a) * L * 0.72)
        butt = (hx - d * math.cos(a) * L * 0.28, hy + math.sin(a) * L * 0.28)
        ccx, ccy = (tip[0] + butt[0]) / 2, (tip[1] + butt[1]) / 2
        ang = (90 - pose_ang) * (-d)
        if kind == 'fire_lance':
            fire_lance(cv, ccx, ccy, L, ang=ang)
        elif kind == 'staff':
            thin(cv, line([butt, tip], mw(0.016, 0.006)), col or '#7a5a34', sh=0.3)
        elif kind == 'flag_pole':
            thin(cv, line([butt, tip], mw(0.014, 0.005)), '#6a4a2a', sh=0.3)
        else:
            spear(cv, ccx, ccy, L, ang=ang, kind=kind)
    elif kind in ('rifle', 'musket', 'needle_gun', 'carbine'):
        L = s * (0.62 if kind != 'carbine' else 0.48)
        if P.get('_pose') == 'aim':
            butt, muzzle = (hx - d * s * 0.17, hy + s * 0.01), (hx + d * L * 0.75, hy - s * 0.01)
        elif P.get('_pose') == 'shoulder':
            butt, muzzle = (hx + d * s * 0.06, hy + s * 0.14), (hx - d * s * 0.12, hy - L * 0.9)
        else:
            butt, muzzle = (hx, hy + s * 0.12), (hx + d * s * 0.05, hy - L * 0.85)
        stock = (butt[0] + (muzzle[0] - butt[0]) * 0.32, butt[1] + (muzzle[1] - butt[1]) * 0.32)
        S(cv, taper([butt, stock], s * 0.06, s * 0.035), col or '#7a4a24', bv=0.006, gl=0.3, sh=0.3, ol=0.55)
        S(cv, taper([stock, muzzle], s * 0.028, s * 0.02), '#3a3a40', bv=0.004, gl=0.6, sh=0.3, ol=0.55)
        if kind == 'needle_gun':
            bx, by = stock[0] + (muzzle[0] - stock[0]) * 0.06, stock[1] + (muzzle[1] - stock[1]) * 0.06
            D(cv, ell(bx, by, s * 0.022), '#8a8a90')
    elif kind == 'sword':
        tip = (hx + d * s * 0.08, hy - s * 0.4)
        sword(cv, (hx + tip[0]) / 2, (hy + tip[1]) / 2 - s * 0.02, s * 0.5, ang=-d * 12)
    elif kind == 'baton':
        thin(cv, line([(hx, hy), (hx + d * s * 0.12, hy - s * 0.1)], mw(0.022, 0.009)), col or '#e8d8a8', sh=0.3)
    elif kind == 'tablet':
        S(cv, rect(hx - s * 0.04, hy - s * 0.09, hx + s * 0.08 * d, hy + s * 0.03) if d > 0 else rect(hx - s * 0.08, hy - s * 0.09, hx + s * 0.04, hy + s * 0.03), '#2a3a4a', bv=0.004, gl=0.5, sh=0.2)


def person(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, skin=None, head='hair', headc=None, weapon_=None,
           arms=None, belt=None, cape=None, armour=None, wang=None, lit=None):
    """A standing / walking / riding person of height s with feet at (cx, base), facing d (1 = right).
    pose: stand | hold | walk | shoulder | aim | brace | raise | carry | ride  (or a dict of joints in body units)
    head: one of HEADGEAR; weapon_: spear | pike | lance | halberd | staff | fire_lance | flag_pole | rifle | musket |
    needle_gun | carbine | sword | baton | tablet; wang = angle of a held pole (deg from horizontal; default by pose);
    armour = colour of a breastplate; cape = colour; belt = colour.  Returns the pose dict P (joint positions)."""
    J = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else {'brace': 12, 'hold': 84, 'ride': 70, 'raise': 80}.get(pose, 82)
    skin = skin or SKINS[1]

    def mid():
        hx, hy = P['h']
        if head and head != 'none':
            headgear(cv, head, hx, hy, s, d, headc)
        if armour:
            n_, p_ = P['n'], P['p']
            S(cv, torso_m((n_[0], n_[1] + s * 0.03), (p_[0], p_[1] - s * 0.08), s * 0.2, s * 0.16), armour, bv=s * 0.05, gl=0.8, sh=0, ol=0.5)
        if belt:
            p_ = P['p']
            D(cv, rect(p_[0] - s * 0.09, p_[1] - s * 0.05, p_[0] + s * 0.09, p_[1] - s * 0.02), belt)

    def before():
        if cape:
            n_ = P['n']
            S(cv, poly([(n_[0] - d * s * 0.02, n_[1]), (n_[0] - d * s * 0.2, n_[1] + s * 0.5), (n_[0] + d * s * 0.02, n_[1] + s * 0.45)]), cape, bv=0.01, gl=0.2, sh=0.2)
    if weapon_ in ('pike', 'spear', 'lance', 'halberd', 'staff', 'flag_pole') and pose in ('brace',):
        pass
    fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
        # redraw the near hand over the weapon
        KP.fist(cv, P, s, skin)
    return P


def mounted(cv, cx, base, s, mount='horse', d=1, mcol=None, coat='#7a3a2a', legs=None, head='helmet', headc=None, weapon_=None,
            gait='walk', armour=None, cape=None, caparison=None, saddlecloth='#a8281e'):
    """A rider on a horse / camel / elephant; s = overall height of the group. Returns (mount anchors, rider pose)."""
    if mount == 'camel':
        u = s * 0.62
        A = camel(cv, cx, base, u, d=d, col=mcol or '#c89658', legs='walk' if gait != 'stand' else 'stand')
        sx, sy = A['seat']
        if saddlecloth:
            S(cv, poly([(sx - 0.09 * u / 0.5, sy - 0.02), (sx + 0.09 * u / 0.5, sy - 0.02), (sx + 0.08 * u / 0.5, sy + 0.10 * u / 0.5), (sx - 0.08 * u / 0.5, sy + 0.10 * u / 0.5)]), saddlecloth, bv=0.012, gl=0.25, sh=0.2)
        rs = s * 0.66
    elif mount == 'elephant':
        u = s * 0.6
        A = elephant(cv, cx, base, u, d=d, col=mcol or '#8c8a8e')
        sx, sy = A['back']
        rs = s * 0.5
    else:
        u = s * 0.62
        A = horse(cv, cx, base, u, d=d, col=mcol or '#7a4a28', legs=gait if gait in ('stand', 'walk', 'trot', 'gallop') else 'walk',
                  head='high' if gait in ('stand', 'walk') else 'fwd', tail='flow' if gait == 'gallop' else 'hang')
        sx, sy = A['back']
        if caparison:
            Q = A['Q']
            S(cv, poly([Q(0.30, 0.86), Q(-0.40, 0.86), Q(-0.46, 0.40), Q(0.36, 0.40)]), caparison, bv=0.012, gl=0.2, sh=0.2)
        elif saddlecloth:
            S(cv, poly([(sx - 0.07 * u * 2, sy - 0.01), (sx + 0.07 * u * 2, sy - 0.01), (sx + 0.06 * u * 2, sy + 0.09 * u * 2), (sx - 0.06 * u * 2, sy + 0.09 * u * 2)]), saddlecloth, bv=0.01, gl=0.25, sh=0.2)
        rs = s * 0.66
    # art fix pass 2026-11-29: the rider SITS - feet 0.40 of the rider's height below the saddle line, so the pelvis
    # rests on the back, the thigh runs along the flank and the lower leg hangs (was 0.12: the rider stood on the back)
    P = person(cv, sx + d * 0.005, sy + rs * 0.40, rs, d=d, pose='ride', coat=coat, legs=legs, head=head, headc=headc, weapon_=weapon_,
               armour=armour, cape=cape)
    return A, P


# ================================================================================================ vehicles and craft
def ship(cv, cx, wl, s, kind='steamer', d=1, hull='#2a2a30', trim='#c8342a', upper='#f2efe8', funnel='#c8a030', sail='#f2ead6'):
    """A ship in side view on waterline wl; s = length. kind: steamer (emigrant / passenger steamship: two funnels,
    masts) | liner | sail (full-rigged) | schooner | cog | galley | tug | supply (offshore supply vessel) | dredger."""
    L = s
    x0, x1 = cx - L / 2, cx + L / 2
    bow, stern = (x1, x0) if d > 0 else (x0, x1)
    hh = L * 0.11
    hullm = poly([(stern, wl - hh), (bow + d * L * 0.04, wl - hh * 1.15), (bow - d * L * 0.03, wl + hh * 0.35), (stern + d * L * 0.06, wl + hh * 0.35)])
    S(cv, hullm, vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - hh, wl + hh * 0.4), bv=0.01, gl=0.4, sh=0.2)
    D(cv, union(*[rect(min(stern, bow), wl - hh * 0.05, max(stern, bow), wl + hh * 0.05)]) * hullm, trim)
    if kind in ('steamer', 'liner'):
        top = wl - hh
        sup = rect(cx - L * 0.28, top - hh * 0.9, cx + L * 0.22, top + 0.002)
        S(cv, sup, upper, bv=0.006, gl=0.3, sh=0.2)
        D(cv, ells([(cx - L * 0.25 + i * L * 0.04, top - hh * 0.45, L * 0.008, L * 0.008) for i in range(12)]), '#2a3a4a')
        nf = 2 if kind == 'steamer' else 3
        for i in range(nf):
            fx = cx - L * 0.12 + i * L * 0.14 - d * 0.0
            S(cv, poly([(fx - L * 0.03, top - hh * 0.9), (fx + L * 0.03, top - hh * 0.9), (fx + L * 0.04, top - hh * 2.6), (fx - L * 0.02, top - hh * 2.6)]), funnel, bv=0.006, gl=0.4, sh=0.25)
            D(cv, rect(fx - L * 0.03, top - hh * 2.6, fx + L * 0.04, top - hh * 2.2), '#1a1a1a')
            if kind == 'steamer' and i == 0:
                K.puff(cv, fx - d * L * 0.05, top - hh * 3.0, L * 0.08, 4)
        for mx in (cx - d * L * 0.36, cx + d * L * 0.36):
            thin(cv, line([(mx, top), (mx, top - hh * 3.6)], mw(0.008, 0.003)), '#5a4a3a')
    elif kind in ('sail', 'schooner', 'cog'):
        top = wl - hh
        masts = {'sail': (-0.25, 0.0, 0.25), 'schooner': (-0.15, 0.15), 'cog': (0.0,)}[kind]
        for i, m in enumerate(masts):
            mx = cx + d * m * L
            mh = L * (0.75 if kind != 'cog' else 0.6) * (0.85 if i != len(masts) // 2 else 1.0)
            thin(cv, line([(mx, top), (mx, top - mh)], mw(0.01, 0.004)), '#5a3a1a')
            if kind == 'schooner':
                S(cv, poly([(mx, top - mh), (mx, top - L * 0.06), (mx - d * L * 0.26, top - L * 0.06)]), sail, bv=0.008, gl=0.3, sh=0.2)
            else:
                for k in range(2 if kind == 'sail' else 1):
                    y0, y1 = top - mh * (0.95 - 0.42 * k), top - mh * (0.55 - 0.42 * k) if kind == 'sail' else top - mh * 0.15
                    w = L * (0.11 - 0.02 * k) if kind == 'sail' else L * 0.2
                    S(cv, poly([(mx - w, y0), (mx + w, y0), (mx + w * 1.1, y1), (mx - w * 1.1, y1)]), sail, bv=0.01, gl=0.3, sh=0.2)
        if kind == 'cog':
            S(cv, rect(stern - d * 0.0, wl - hh * 2.0, stern + d * L * 0.2, wl - hh) if d > 0 else rect(stern - L * 0.2, wl - hh * 2.0, stern, wl - hh), lighten(hull, 0.1), bv=0.006, sh=0.2)
    elif kind in ('tug', 'supply', 'dredger', 'cable'):
        top = wl - hh
        bx = cx + d * L * 0.22 if kind in ('supply', 'cable') else cx
        S(cv, rect(bx - L * 0.12, top - hh * 1.6, bx + L * 0.12, top + 0.002), upper, bv=0.006, gl=0.3, sh=0.2)
        D(cv, rect(bx - L * 0.1, top - hh * 1.3, bx + L * 0.1, top - hh * 0.9), '#2a3a4a')
        if kind == 'dredger':
            thin(cv, line([(cx - d * L * 0.1, top), (cx - d * L * 0.45, wl + hh * 0.6)], mw(0.016, 0.006)), '#5a5a5a')
            crane(cv, cx - d * L * 0.25, top, L * 0.35, d=-d)
        if kind == 'cable':
            S(cv, ell(cx - d * L * 0.3, top - hh * 0.6, L * 0.08, hh * 0.6), '#3a3a3a', bv=0.01, gl=0.4, sh=0.2)
            S(cv, ell(bow, top - hh * 0.2, L * 0.03), '#5a5a5a', bv=0.006, sh=0.1)
    elif kind == 'galley':
        top = wl - hh
        thin(cv, lines([((cx + i * L * 0.06, wl - hh * 0.3), (cx + i * L * 0.06 - d * L * 0.03, wl + hh * 1.3)) for i in range(-6, 7)], mw(0.006, 0.0025)), '#6a4a2a')
        thin(cv, line([(cx, top), (cx, top - L * 0.5)], mw(0.01, 0.004)), '#5a3a1a')
        S(cv, poly([(cx - L * 0.2, top - L * 0.48), (cx + L * 0.2, top - L * 0.48), (cx + L * 0.22, top - L * 0.12), (cx - L * 0.22, top - L * 0.12)]), sail, bv=0.008, gl=0.3, sh=0.2)
    cv.add('#ffffff', blur(rect(x0 - 0.02, wl + hh * 0.3, x1 + 0.02, wl + hh * 0.5), 0.006) * 0.35)


def aircraft(cv, cx, cy, s, kind='jet', d=1, col='#d8dce2', trim='#2a4a8a', ang=0):
    """An aeroplane in side view (slightly from below): kind jet | airliner | prop | awacs (airliner with a rotodome) |
    biplane. s = length."""
    L = s
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    fus = union(ell(cx, cy, L * 0.5, L * 0.055), poly([(cx - d * L * 0.5, cy - L * 0.02), (cx - d * L * 0.36, cy - L * 0.05), (cx - d * L * 0.36, cy + L * 0.04)]))
    if kind == 'jet':
        fus = union(poly([(cx + d * L * 0.5, cy), (cx + d * L * 0.25, cy - L * 0.045), (cx - d * L * 0.45, cy - L * 0.04), (cx - d * L * 0.48, cy + L * 0.03), (cx + d * L * 0.25, cy + L * 0.035)]))
    tail = poly([(cx - d * L * 0.34, cy - L * 0.04), (cx - d * L * 0.47, cy - L * 0.22), (cx - d * L * 0.40, cy - L * 0.22), (cx - d * L * 0.26, cy - L * 0.04)])
    S(cv, R_(tail), darken(col, 0.08), bv=0.008, gl=0.4, sh=0.3)
    wing_far = poly([(cx + d * L * 0.06, cy - L * 0.02), (cx - d * L * 0.12, cy - L * 0.10), (cx - d * L * 0.18, cy - L * 0.10), (cx - d * L * 0.04, cy - L * 0.02)])
    S(cv, R_(wing_far), darken(col, 0.25), bv=0.006, gl=0.3, sh=0.2)
    S(cv, R_(fus), vgrad(lighten(col, 0.25), darken(col, 0.2), cy - L * 0.06, cy + L * 0.06), bv=0.016, gl=0.7, sh=0.35)
    if kind in ('airliner', 'awacs'):
        D(cv, R_(ells([(cx + d * (L * 0.34 - i * L * 0.045), cy - L * 0.012, L * 0.008, L * 0.01) for i in range(13)])), '#2a3a4a')
        D(cv, R_(rect(cx - L * 0.45, cy + L * 0.008, cx + L * 0.45, cy + L * 0.02)), trim)
    D(cv, R_(ell(cx + d * L * 0.42, cy - L * 0.02, L * 0.04, L * 0.018)), '#2a3a4a')
    wing = poly([(cx + d * L * 0.12, cy + L * 0.01), (cx - d * L * 0.16, cy + L * 0.16), (cx - d * L * 0.24, cy + L * 0.16), (cx - d * L * 0.06, cy + L * 0.02)])
    if kind == 'prop':
        wing = poly([(cx + d * L * 0.16, cy + L * 0.01), (cx + d * L * 0.06, cy + L * 0.14), (cx - d * L * 0.06, cy + L * 0.14), (cx - d * L * 0.02, cy + L * 0.02)])
    S(cv, R_(wing), col, bv=0.008, gl=0.5, sh=0.3)
    if kind in ('airliner', 'awacs'):
        S(cv, R_(rrect(cx - d * L * 0.02 - L * 0.06, cy + L * 0.07, cx - d * L * 0.02 + L * 0.06, cy + L * 0.105, L * 0.015)), darken(col, 0.15), bv=0.006, gl=0.5, sh=0.2)
    if kind == 'awacs':
        rx = cx - d * L * 0.16
        thin(cv, R_(union(line([(rx - L * 0.04, cy - L * 0.05), (rx - L * 0.02, cy - L * 0.12)], mw(0.012, 0.005)), line([(rx + L * 0.04, cy - L * 0.05), (rx + L * 0.02, cy - L * 0.12)], mw(0.012, 0.005)))), darken(col, 0.2))
        S(cv, R_(ell(rx, cy - L * 0.14, L * 0.17, L * 0.035)), '#3a3e46', bv=0.012, gl=0.5, sh=0.3)
        D(cv, R_(rect(rx - L * 0.17, cy - L * 0.143, rx + L * 0.17, cy - L * 0.133)), '#e8eaee')
    if kind == 'prop':
        D(cv, R_(ell(cx + d * L * 0.52, cy, L * 0.012, L * 0.12)), '#3a3a3a')


def submersible(cv, cx, cy, s, kind='research', col='#f2f2f0', trim='#e8602a'):
    """kind research (white deep-diving submersible: viewport, lights, manipulator arm) | bathyscaphe (float over a
    sphere) | sphere (bathysphere on a cable)."""
    if kind == 'sphere':
        thin(cv, line([(cx, -0.2), (cx, cy - s * 0.32)], mw(0.01, 0.004)), '#2a2a2a')
        S(cv, ell(cx, cy, s * 0.32), rgrad(cx - s * 0.1, cy - s * 0.1, s * 0.5, '#6a7a8a', '#1a2028'), bv=s * 0.1, gl=0.6, sh=0.35)
        for a in (200, 330, 90):
            ex, ey = cx + s * 0.2 * math.cos(math.radians(a)), cy + s * 0.2 * math.sin(math.radians(a))
            S(cv, ell(ex, ey, s * 0.06), '#9ad8f0', bv=0.012, gl=0.9, sh=0, ol=0.6)
        return
    if kind == 'bathyscaphe':
        S(cv, union(ell(cx, cy - s * 0.12, s * 0.48, s * 0.16), rect(cx - s * 0.08, cy - s * 0.3, cx + s * 0.08, cy - s * 0.18)), '#e8e4d8', bv=0.02, gl=0.5, sh=0.35)
        S(cv, ell(cx, cy + s * 0.12, s * 0.12), '#5a6070', bv=0.02, gl=0.6, sh=0.2)
        D(cv, ell(cx + s * 0.05, cy + s * 0.12, s * 0.03), '#9ad8f0')
        return
    body = union(ell(cx, cy, s * 0.48, s * 0.2), rect(cx - s * 0.3, cy - s * 0.26, cx + s * 0.1, cy - s * 0.12))
    S(cv, body, vgrad('#ffffff', darken(col, 0.15), cy - s * 0.26, cy + s * 0.2), bv=0.02, gl=0.6, sh=0.35)
    D(cv, rect(cx - s * 0.48, cy + s * 0.04, cx + s * 0.48, cy + s * 0.08) * ell(cx, cy, s * 0.48, s * 0.2), trim)
    S(cv, ell(cx + s * 0.38, cy + s * 0.02, s * 0.07), '#2a5a7a', bv=0.012, gl=0.9, sh=0, ol=0.6)
    for k in (0.32, 0.2):
        glowdot(cv, cx + s * k, cy + s * 0.17, s * 0.025, '#fff6c8', 0.8)
        cv.add('#fff6c8', blur(poly([(cx + s * k, cy + s * 0.17), (cx + s * (k + 0.5), cy + s * 0.6), (cx + s * (k + 0.1), cy + s * 0.6)]), 0.02) * 0.25)
    thin(cv, line([(cx + s * 0.3, cy + s * 0.16), (cx + s * 0.44, cy + s * 0.3), (cx + s * 0.52, cy + s * 0.26)], mw(0.014, 0.006)), '#8a8a90')
    S(cv, poly([(cx - s * 0.5, cy - s * 0.05), (cx - s * 0.62, cy - s * 0.16), (cx - s * 0.62, cy + s * 0.12)]), trim, bv=0.008, gl=0.4, sh=0.2)


def quadruped_robot(cv, cx, base, s, col='#e8e8ea', joint='#3a3a40', d=1, load=None):
    """A legged robot: box body on four jointed legs, sensor head; load = colour of carried packs (a robot mule)."""
    bh = s * 0.2
    by = base - s * 0.58
    legs_ = [(-0.28, 1, 0.6), (0.26, 1, 0.6), (-0.22, -1, 1.0), (0.32, -1, 1.0)]
    for lx, kn, dk in legs_:
        hip = (cx + d * lx * s, by + bh * 0.4)
        knee = (hip[0] + d * kn * s * 0.08, hip[1] + s * 0.2)
        foot = (hip[0] - d * kn * s * 0.02, base)
        cc = darken(col, 0.3 if dk > 0.8 else 0.0)
        limb(cv, [hip, knee], s * 0.06, cc)
        limb(cv, [knee, foot], s * 0.05, darken(joint, 0.0 if dk > 0.8 else 0.2))
        S(cv, ell(*knee, s * 0.035), joint, bv=0.006, gl=0.5, sh=0.1)
        S(cv, ell(foot[0], foot[1] - s * 0.015, s * 0.04, s * 0.022), '#1a1a1a', bv=0.004, sh=0.1)
    S(cv, rrect(cx - s * 0.4, by - bh / 2, cx + s * 0.42, by + bh / 2, bh * 0.35), vgrad(lighten(col, 0.1), darken(col, 0.25), by - bh / 2, by + bh / 2), bv=0.016, gl=0.5, sh=0.3)
    S(cv, rrect(cx + d * s * 0.36 - s * 0.08, by - bh * 0.4, cx + d * s * 0.36 + s * 0.08, by + bh * 0.2, s * 0.02), joint, bv=0.008, gl=0.6, sh=0.1)
    glowdot(cv, cx + d * s * 0.42, by - bh * 0.12, s * 0.018, '#7fe0ff', 0.8)
    if load:
        for k in (-1, 1):
            S(cv, rrect(cx + k * s * 0.16 - s * 0.14, by - bh / 2 - s * 0.14, cx + k * s * 0.16 + s * 0.14, by - bh / 2 + s * 0.02, s * 0.03), load, bv=0.01, gl=0.3, sh=0.25)
        D(cv, rect(cx - s * 0.32, by - bh / 2 - s * 0.08, cx + s * 0.32, by - bh / 2 - s * 0.06), '#2a2a2a')


def spacecraft(cv, cx, cy, s, kind='tanker', ang=-12, col=HULL, accent='#e0a030'):
    """kind tanker (propellant tanks on a truss, engines aft, docking probe) | tug | depot (big insulated tank with
    sunshade) | probe | capsule."""
    if kind in ('tanker', 'tug'):
        L = s
        m = rot(rect(cx - L * 0.45, cy - L * 0.02, cx + L * 0.4, cy + L * 0.02), ang, cx, cy)
        S(cv, m, '#8a8e96', bv=0.004, sh=0.2)
        for t in ((-0.25, 0.12), (0.05, 0.12)) if kind == 'tanker' else ((-0.1, 0.1),):
            tx, tw = t
            tcx = cx + L * tx * math.cos(math.radians(ang))
            tcy = cy - L * tx * math.sin(math.radians(ang))
            module_cyl(cv, tcx, tcy, L * 0.22, L * tw * 0.8, ang, col, accent, windows=False)
        ex, ey = cx - L * 0.47 * math.cos(math.radians(ang)), cy + L * 0.47 * math.sin(math.radians(ang))
        S(cv, rot(poly([(ex, ey - L * 0.04), (ex - L * 0.08, ey - L * 0.07), (ex - L * 0.08, ey + L * 0.07), (ex, ey + L * 0.04)]), ang, ex, ey), '#4a4e56', bv=0.008, gl=0.6, sh=0.2)
        px, py = cx + L * 0.42 * math.cos(math.radians(ang)), cy - L * 0.42 * math.sin(math.radians(ang))
        S(cv, ell(px, py, L * 0.035), accent, bv=0.008, gl=0.6, sh=0.2)
        solar_wing(cv, cx + L * 0.25 * math.cos(math.radians(ang)) + L * 0.02, cy - L * 0.25 * math.sin(math.radians(ang)) - L * 0.12, L * 0.08, L * 0.18, ang)
        solar_wing(cv, cx + L * 0.25 * math.cos(math.radians(ang)) - L * 0.02, cy - L * 0.25 * math.sin(math.radians(ang)) + L * 0.12, L * 0.08, L * 0.18, ang)
    elif kind == 'depot':
        # a large insulated propellant tank in a frame, multilayer foil, a sunshield above, a docking port below
        S(cv, union(rect(cx - s * 0.30, cy - s * 0.22, cx + s * 0.30, cy + s * 0.22), ell(cx, cy - s * 0.22, s * 0.30, s * 0.12), ell(cx, cy + s * 0.22, s * 0.30, s * 0.12)),
          hgrad('#fff4d0', '#b08840', cx - s * 0.3, cx + s * 0.3), bv=s * 0.1, gl=0.8, sh=0.35)
        cv.over('#8a6a2a', lines([((cx - s * 0.3, cy + t * s * 0.22), (cx + s * 0.3, cy + t * s * 0.22)) for t in (-0.5, 0, 0.5)], mw(0.008, 0.003)) * 0.45)
        S(cv, poly([(cx - s * 0.48, cy - s * 0.46), (cx + s * 0.48, cy - s * 0.46), (cx + s * 0.40, cy - s * 0.38), (cx - s * 0.40, cy - s * 0.38)]), '#e8ecf2', bv=0.006, gl=0.8, sh=0.3)
        for k in (-1, 1):
            thin(cv, line([(cx + k * s * 0.38, cy - s * 0.39), (cx + k * s * 0.24, cy - s * 0.28)], mw(0.008, 0.003)), '#c8ccd2')
        S(cv, rect(cx - s * 0.07, cy + s * 0.33, cx + s * 0.07, cy + s * 0.42), '#6a6e76', bv=0.006, gl=0.6, sh=0.2)
        S(cv, ell(cx, cy + s * 0.43, s * 0.09, s * 0.025), accent, bv=0.006, gl=0.6, sh=0.1)
    elif kind == 'capsule':
        S(cv, poly([(cx - s * 0.12, cy - s * 0.3), (cx + s * 0.12, cy - s * 0.3), (cx + s * 0.32, cy + s * 0.2), (cx - s * 0.32, cy + s * 0.2)]), col, bv=0.02, gl=0.5, sh=0.3)
        S(cv, ell(cx, cy + s * 0.22, s * 0.32, s * 0.06), '#5a4a3a', bv=0.01, sh=0.1)


def boat(cv, cx, wl, s, d=1, hull='#7a5030', kind='rowing'):
    """Small craft: kind rowing | dory | punt."""
    L = s
    S(cv, poly([(cx - L / 2, wl - L * 0.1), (cx + L / 2, wl - L * 0.12), (cx + L * 0.38, wl + L * 0.04), (cx - L * 0.4, wl + L * 0.04)]), hull, bv=0.01, gl=0.3, sh=0.2)
    D(cv, rect(cx - L * 0.46, wl - L * 0.1, cx + L * 0.46, wl - L * 0.08), lighten(hull, 0.3))


# ================================================================================================ render, sheets, lint
def _work(args):
    modname, key, out, mode = args
    import traceback as _tb
    try:
        sys.path.insert(0, HERE)
        mod = __import__(modname)
        cv = mod.ICONS[key]()
        im = cv.render()
        if mode != 'icon':
            im = im.convert('RGB')
        im.save(out)
        if mode == 'icon':
            cv.render_big(192).save(out.replace(os.sep + 'icon' + os.sep, os.sep + 'big' + os.sep))
        return key, None
    except Exception:
        return key, _tb.format_exc()


def run(modname, icons, prefix, outdir=None, procs=6, ids=None, per_sheet=None):
    """Render the module's scenes in the current PAINT_MODE into art/out/<prefix>/<mode>/<id>.png (icon mode also
    big/), contact sheets art/out/<prefix>/<prefix>_<mode>_N.png, and a lint report. Command line:
        python icons_r11_x.py [ids] [--procs N] [--sheets] [--lint]
    For splash mode only the ids that are wonders (a `wonder` decorator) are rendered."""
    import time
    from concurrent.futures import ProcessPoolExecutor
    argv = sys.argv[1:]
    if '--procs' in argv:
        i = argv.index('--procs')
        procs = int(argv[i + 1])
        del argv[i:i + 2]
    only_sheets = '--sheets' in argv
    ids = ids or [a for a in argv if not a.startswith('--')] or list(icons)
    mode = MODE
    if mode == 'splash':
        ids = [k for k in ids if k in WONDER_IDS]
    elif mode == 'event':
        ids = [k for k in ids if k in EVENT_IDS]
    else:
        ids = [k for k in ids if k not in EVENT_IDS]
    outdir = outdir or os.path.join(HERE, 'out', prefix)
    for sub_ in (mode, 'big'):
        os.makedirs(os.path.join(outdir, sub_), exist_ok=True)
    t0 = time.time()
    errs = []
    if not only_sheets:
        jobs = [(modname, k, os.path.join(outdir, mode, k + '.png'), mode) for k in ids]
        with ProcessPoolExecutor(max_workers=max(1, min(procs, len(jobs)))) as ex:
            for key, e in ex.map(_work, jobs):
                if e:
                    errs.append(key)
                    print('ERROR in %s\n%s' % (key, e))
    dt = time.time() - t0
    ok = [k for k in ids if os.path.exists(os.path.join(outdir, mode, k + '.png'))]
    want = {'splash': lambda k: k in WONDER_IDS, 'event': lambda k: k in EVENT_IDS}.get(mode, lambda k: k not in EVENT_IDS)
    partial = len(ok) < len([k for k in icons if want(k)])
    sheets = make_sheets(outdir, prefix + ('_sel' if partial else ''), mode, ok, per_sheet)
    print('mode %s: %d rendered in %.1f s (%d processes), %d errors' % (mode, len(ok), dt, procs, len(errs)))
    for s_ in sheets:
        print('  sheet', s_)
    if mode == 'icon':
        for line_ in lint(outdir, ok):
            print('  lint:', line_)
    return errs


WONDER_IDS = set()      # ids that also get a splash (wonder decorator; use it for projects too)
EVENT_IDS = set()       # story pictures (event decorator): rendered only in event mode


def make_sheets(outdir, prefix, mode, ids, per=None):
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'icon':
        per = per or 15
        cw, ch = 300, 236
        for si in range(0, len(ids), per):
            chunk = ids[si:si + per]
            cols = 5
            rows = (len(chunk) + cols - 1) // cols
            sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
                big = Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB')
                sm = Image.open(os.path.join(outdir, 'icon', k + '.png')).convert('RGB')
                sh.paste(big, (x, y))
                sh.paste(sm, (x + 200, y + 10))
                sh.paste(sm.resize((48, 48), Image.LANCZOS), (x + 208, y + 84))
                sh.paste(sm.resize((32, 32), Image.LANCZOS), (x + 216, y + 142))
                d.text((x, y + 198), k[:44], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_icon_%d.png' % (prefix, si // per + 1))
            sh.save(p)
            outs.append(p)
    else:
        per = per or (8 if mode == 'event' else 6)
        tw, th = (256, 256) if mode == 'event' else (480, 320)
        for si in range(0, len(ids), per):
            chunk = ids[si:si + per]
            rows = (len(chunk) + 1) // 2
            sh = Image.new('RGB', (2 * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                im = Image.open(os.path.join(outdir, mode, k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS)
                x, y = 8 + (i % 2) * (tw + 8), 8 + (i // 2) * (th + 22)
                sh.paste(im, (x, y))
                d.text((x, y + th + 4), k[:70], fill=(220, 220, 220))
            p = os.path.join(outdir, '%s_%s_%d.png' % (prefix, mode, si // per + 1))
            sh.save(p)
            outs.append(p)
    return outs


def _lint_feats(path):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    a = np.asarray(im, np.float32)[6:-6, 6:-6] / 255.0
    g = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((24, 24), Image.BILINEAR), np.float32) / 255.0
    lum = g @ np.array([0.299, 0.587, 0.114], np.float32)
    gy, gx = np.gradient(lum)
    e = np.hypot(gx, gy).ravel()
    l_ = lum.ravel()
    q = np.clip((a * 4).astype(int), 0, 3)
    h = np.bincount((q[..., 0] * 16 + q[..., 1] * 4 + q[..., 2]).ravel(), minlength=64).astype(np.float32)
    full = a @ np.array([0.299, 0.587, 0.114], np.float32)
    return ((l_ - l_.mean()) / (l_.std() + 1e-6), (e - e.mean()) / (e.std() + 1e-6), h / h.sum(), float(full.mean()), float(full.std()))


def lint(outdir, ids, others=(), dark=0.16, flat=0.06):
    """Automatic first look at the 64 px icons (calibrated 2026-11-28 on round-8 rank icons, which it must flag):
    too dark, too flat, and look-alike pairs - silhouette (24 px luminance and edge correlation) AND colour
    (64-bin histogram) both close. `others` = more png paths to compare against (e.g. the neighbours of another
    painter). Ranks of one promotion line are look-alikes on purpose. A warning only says where to look."""
    out = []
    F = {}
    for k in ids:
        F[k] = _lint_feats(os.path.join(outdir, 'icon', k + '.png'))
    for p in others:
        F[os.path.basename(p)[:-4]] = _lint_feats(p)
    for k in ids:
        if F[k][3] < dark:
            out.append('%s: dark (mean luminance %.2f)' % (k, F[k][3]))
        if F[k][4] < flat:
            out.append('%s: flat (luminance spread %.3f)' % (k, F[k][4]))
    ks = list(F)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = F[ks[i]], F[ks[j]]
            cl, ce = float(np.mean(a[0] * b[0])), float(np.mean(a[1] * b[1]))
            dc = float(np.abs(a[2] - b[2]).sum())
            if (cl > 0.8 and ce > 0.7) or (cl + ce > 1.15 and dc < 0.45):
                out.append('%s ~ %s: look alike (shape %.2f / %.2f, colour distance %.2f)' % (ks[i], ks[j], cl, ce, dc))
    return out
