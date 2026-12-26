# Scene painter — working guide

> **Since 2026-12-23 there is a new painter underneath: read `PAINTER_V2.md` in this folder first** (what changed, rules for new
> drawing functions, how to paint and install single pictures, how to go back) and `API_V2.txt` (every function with its
> arguments). This paper is still right about how a scene is written.

Original artwork for the Caveman2Cosmos "Horizons" content pack, drawn procedurally with
Python 3.11 + numpy + scipy + Pillow. One **scene function** produces three kinds of picture,
depending on the render mode:

| mode | picture | used for |
|---|---|---|
| `icon` (default) | 64 x 64 button with a metal frame (and a star badge on wonders) | building / unit / resource button |
| `splash` | 720 x 480 widescreen painting, no frame | the full-screen splash when a wonder is completed |
| `event` | 256 x 256 picture in a dark wooden frame | random-event popup picture |

Everything lives in this folder (`...\scratchpad\art\`):

| file | purpose |
|---|---|
| `paint.py` | core: `Canvas`, mask helpers, gradients, bevel-lit `shape()`, `fin()`, render modes |
| `kit.py` | scene pieces: skies, sea, land, space, planets, surfaces, architecture, space hardware |
| `kit_extra.py` | more pieces: dish, statue figure, book, scroll, coins, flask, atom, helix, ships, dam, cathedral, palace, terraces, cave, telescope ... |
| `sheet.py` | parallel renderer + contact sheets |
| `kit_test.py`, `extra_test.py` | one example scene per kit piece — **read these first, they are the style reference** |
| `out/kit_big.png`, `out/extra_big.png`, `out/kit_splash_1.png`, `out/kit_event.png` | what those examples look like in each mode |

**Do not edit** `paint.py`, `kit.py`, `kit_extra.py`, `sheet.py` or the test files — several people use them at once.
Put your scenes, and any helper functions you need, in your own `icons_<name>.py`.

## Writing a scene

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
import kit as K
import kit_extra as X

def hz_example_ziggurat():
    cv = Canvas(1201)                                   # fixed integer seed -> reproducible
    K.sky(cv, 'dusk', ground='#a8763a')                 # 1. background
    K.pyramid(cv, 0.5, 0.80, 0.78, 0.5, K.ADOBE, steps=5)   # 2. subject, back to front
    K.flame(cv, 0.5, 0.31, 0.12)
    return fin(cv, 'gold', 'gold')                      # 3. always finish with fin(cv, frame, badge)

ICONS = {'hz_example_ziggurat': hz_example_ziggurat}    # scene id -> function (the id becomes the file name)

if __name__ == '__main__':
    from sheet import run
    run('icons_example', 'example', procs=6)
```

Render and review (from this folder; **Python start-up is very slow on this machine — 1 to 3 minutes before the
first picture appears — so render in batches, in the background or with a 10-minute timeout, and never re-render
more than you need**):

```
python icons_example.py                       # all scenes as 64 px icons  -> out/png/<id>.png, out/big/<id>.png,
                                              #                               out/example_sheet.png (true 64 px shown 2x), out/example_big.png
python icons_example.py id1 id2               # only these scene ids
PAINT_MODE=splash python icons_example.py id1 id2    # 720x480 splashes -> out/splash/<id>.png, out/example_splash_N.png (6 per sheet)
PAINT_MODE=event  python icons_example.py id1        # 256 px event art -> out/event/<id>.png, out/example_event.png
```
(In PowerShell: `$env:PAINT_MODE='splash'; python icons_example.py id1; Remove-Item Env:PAINT_MODE`.)

Then LOOK at the sheets with the Read tool and fix whatever is unclear, ugly, cropped by the frame, hidden by the
badge, or too similar to a neighbour. Re-render only the scenes you changed. Budget your iterations: two or three
review rounds per batch is normal.

## Coordinates

* Normalised units: **1.0 = picture height**, y runs 0 (top) to 1 (bottom), and x = 0..1 is the central square.
  In `icon` and `event` mode that square is the whole picture.
* In `splash` mode the picture is wider than the square: visible x runs from `XMIN` (-0.25) to `XMAX` (1.25).
  Your subject stays where you put it (centred), and the background continues to both sides.
  **Anything that should reach the picture edges — ground, water, horizon bands, long walls, bridge decks, rows of
  hills — must be drawn from `XMIN` to `XMAX`, never from 0 to 1.** Helpers: `band(y0, y1)` is a full-width
  horizontal band mask; the kit backgrounds (`K.sky`, `K.land`, `K.sea`, `K.hills`, `K.mountains`, `K.space`,
  `K.surface`, `K.stars`) already cover the full width. A bridge or wall that is meant to span the scene should use
  `XMIN - 0.05` and `XMAX + 0.05` as its ends. `WIDE` is True in splash mode if you want to add extra side scenery
  (`if WIDE: K.tree(cv, -0.12, 0.84, 0.3)`).
* The icon frame covers the outer 5 %: keep the subject inside 0.09 .. 0.91. On wonders the star badge hides the
  top-left corner (about 0.05..0.28 in x and y) — keep it uncluttered.
* Light comes from the top-left. Draw back to front.
* `rot(mask, deg, cx, cy)`: positive deg = COUNTER-clockwise on screen. `arc`/`pie` angles: degrees clockwise from +x
  (the top half of a circle is 180..360).

## paint.py essentials

Masks (float arrays 0..1): `poly(pts)`, `ell(cx,cy,rx,ry)`, `rect(x0,y0,x1,y1)`, `band(y0,y1)`, `rrect(x0,y0,x1,y1,rad)`,
`line(pts,w)`, `arc(cx,cy,rx,ry,a0,a1,w)`, `ring(cx,cy,rx,ry,w)`, `pie(cx,cy,r,a0,a1)`, `regpoly(cx,cy,r,n,rot)`,
`star(cx,cy,r,n,inner)`, empty mask `Z()`. Combine with `union(a,b,..)`, `sub(a,b)`, `inter(a,b)` or `*`; transform with
`rot`, `shift(mask,dx,dy)`, `blur(mask,size)`.

Colour: `'#rrggbb'` strings; `lighten(c,t)`, `darken(c,t)`, `mix(a,b,t)`. Gradient fills usable wherever a colour is:
`vgrad(top,bottom,y0,y1)`, `hgrad(l,r,x0,x1)`, `rgrad(cx,cy,r,inner,outer)`, `agrad(c0,c1,angle)`. `noise(cv.rng, scale, octaves)`
gives a smooth 0..1 texture over the canvas.

Canvas:
* `cv.shape(mask, colour, bevel=0.035, depth=1.0, gloss=0.25, shadow=0.35, outline=0.55, ...)` — the workhorse: fills the
  mask with bevel lighting, drop shadow and dark outline. `bevel` = rounded-edge width (0 = flat); negative `depth` =
  inset; `gloss` = highlight; set `shadow=0, outline=0` for details that sit ON another shape (windows, doors, stripes).
* `cv.flat(mask, colour, alpha)`, `cv.over(colour, mask)`, `cv.add(colour, mask)` (light), `cv.mul(mask, strength)` (darken),
  `cv.glow(mask, colour, size, strength)`.
* `cv.rng` — numpy Generator seeded per scene; use it for all randomness.
* **`fin(cv, frame, badge)`** — mandatory last call. It applies the right finish for the mode (icon: vignette, grain,
  metal frame, badge; splash: no frame; event: wooden frame). Never call `cv.frame` / `cv.badge` yourself.

## Frame + badge language for icons

| content | `fin(cv, frame, badge)` |
|---|---|
| World Wonder | `fin(cv, 'gold', 'gold')` |
| National Wonder | `fin(cv, 'silver', 'silver')` |
| ordinary Earth building | `fin(cv, 'bronze')` before the Industrial era, `fin(cv, 'steel')` from Industrial on |
| space building | by body: Luna / cislunar `'steel'`, Mars / Venus / Titan / Jupiter `'copper'`, Uranus `'ice'`, Neptune `'azure'`, deep space `'violet'` |
| resource (bonus) | `K.interior(...)` backdrop + `K.token(...)` medallion + emblem, `fin(cv, 'steel', vig=0.15)` |
| unit | `fin(cv, 'jade')` |
| event picture | `fin(cv)` (the mode supplies the wooden frame) |

## Style rules

1. **One clear subject, big.** It has to read at 64 px: bold silhouette, two to four major forms, no tiny detail, no text.
2. **Show what the thing is.** A printing press must look like a press; a canal wonder must show a ship in a canal.
   When the subject is an object or an idea rather than a building (a book, a medal, a board game), paint the object
   large on a fitting backdrop instead of forcing a building.
3. **Every scene must be clearly different from every other scene** — in subject, composition, palette and background.
   Before finishing, look at all your icons side by side and fix look-alikes.
4. Use the kit where it fits and draw your own shapes with the paint primitives where it does not — bespoke drawing is
   expected for most subjects. Keep helpers in your own file.
5. Backgrounds set era and place: `K.sky` presets (day, noon, dawn, dusk, night, storm, arctic, jungle, smog, sepia, mars,
   titan, venus) with optional `ground=`, `K.sea`, `K.hills`, `K.mountains`, `K.space`, `K.surface(body)` (standing on a
   moon or planet, or floating in a giant's cloud tops), `K.limb(body)` (orbit above a planet), `K.interior` /
   `K.parchment` for object scenes.
6. Planets: `K.planet(cv, cx, cy, r, body)` with body in earth, moon, mercury, venus, mars, jupiter, saturn, uranus,
   neptune, titan, europa, io, ganymede, callisto, triton, pluto, ice, rock, sun.
7. The same function is rendered as a widescreen splash for wonders, so check the splash sheet too: nothing may stop
   abruptly at the edges of the central square, and the wide picture should not look empty — a little extra scenery
   under `if WIDE:` is welcome.
8. Keep every scene function self-contained and deterministic (fixed seed, no global state, no file access).
