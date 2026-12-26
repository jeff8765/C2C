# Round 2 artwork — addendum to ART_GUIDE.md

Read `ART_GUIDE.md` first (the painter, the kit, the style rules, the frame language). Everything in it still holds,
with these differences for round 2. `HZ` = the `HorizonsDev` folder; this folder is `HZ\art`.

## What to paint

Each painter has a list of scene ids (`r2_ids_<name>.txt`, one id per line). What each id shows is described in the
request tables written by the content authors: `HZ\staging\<BATCH>\art_requests_<BATCH>.tsv`, tab-separated columns
`id, kind, title, subject, notes` (several rows can share an id: one per picture kind). `subject` says what to show;
`notes` gives palette and style hints. The content itself (what the thing does, its Civilopedia text) is in
`HZ\staging\<BATCH>\` if you want to know more.

| batch | ids | kinds per id | finish |
|---|---|---|---|
| FW (future wonders) | 36 | `icon` + `splash` from ONE scene function | World Wonder `fin(cv, 'gold', 'gold')`, National Wonder `fin(cv, 'silver', 'silver')` (the class is in the building XML: `iMaxGlobalInstances` = World, `iMaxPlayerInstances` = National) |
| PJ (projects) | 10 | `icon` + `splash` from one scene function | `fin(cv, 'violet')` |
| UA (units) | 16 | `icon` | `fin(cv, 'jade')` |
| EE, EL (events) | 20 | `event` (256 px) | `fin(cv)` |
| LD (leaders) | 12 | `portrait` (352 x 452, new mode) | `fin(cv)` |
| LD (civilizations) | 4 | `flag` (128 px, new mode) + `icon` (the civilization's button) from one scene function | flag: `fin(cv)`; button: `fin(cv, 'bronze')` |

## Files and commands

* Put your scenes in ONE new module `HZ\art\icons_r2_<name>.py` (`<name>` as in your id list) with
  `ICONS = {'<id>': function, ...}`. Do not edit any other module, `paint.py`, the kits or `build_art.py`.
* Render through the production build (it knows which pictures each id needs), from this folder, in Bash:

      PAINT_MODE=icon     python build_art.py render id1 id2 ...
      PAINT_MODE=splash   python build_art.py render id1 id2 ...
      PAINT_MODE=event    python build_art.py render id1 ...
      PAINT_MODE=portrait python build_art.py render id1 ...
      PAINT_MODE=flag     python build_art.py render id1 ...

  Output: `prod\<mode>\<id>.png`. Without ids it renders every scene of that mode whose picture is missing or older
  than its module. Python start-up costs one to three minutes on this machine and a render uses 12 processes: render
  ALL your scenes of one mode in ONE command, with a 10-minute timeout, never one picture at a time.
* Look at the result with a contact sheet and the Read tool:

      python r2_sheet.py icon     r2_ids_<name>.txt out\r2_<name>_icon.png
      python r2_sheet.py splash   r2_ids_<name>.txt out\r2_<name>_splash.png      (also: event, portrait, flag)

  A sheet takes a comma-separated id list instead of a file if you only want a few. Do at least two review rounds:
  fix whatever does not read at 64 px, is cropped by the frame or hidden by the badge, looks empty or cut off in the
  widescreen splash, or resembles a neighbour. Re-render only what you changed.
* `python build_art.py status` lists scene functions that are still missing.

## The two new modes

**portrait** (leader pictures, 352 x 452, taller than wide). The unit is still the picture height and x = 0.5 is still
the centre, but the picture is narrower than the unit square: visible x runs only from `XMIN` = 0.11 to `XMAX` = 0.89.
Compose inside x 0.14 .. 0.86; backgrounds must cover `XMIN` .. `XMAX` (the kit backgrounds and `band()` do).
`WIDE` is True in this mode, so do not hang extra scenery on `if WIDE:` in a portrait scene.
The 64 px leader button is cut automatically from the portrait: by default the square at (left 36, top 18, size 280)
in picture pixels, i.e. head and shoulders in the upper middle. Keep the face there, or give your own crop in a
module-level dict `PORTRAIT_BUTTON_CROP = {'<id>': (left, top, size)}`.

**flag** (civilization emblem, 128 x 128). Paint the emblem in pure WHITE on pure BLACK: brightness becomes the alpha
channel and the game tints the emblem with the civilization's colours. Bold, simple, centred, with a margin of about
12 % all round; no gradients, no frame, no background. Use `cv.fill('#000000')` and flat white shapes
(`cv.flat(mask, '#ffffff')`). The same scene function is also rendered in `icon` mode for the civilization's 64 px
button: there, paint the same emblem in the civilization's two colours on a simple field. Branch on `MODE`:

```python
def hz_example_civ():
    cv = Canvas(7)
    emblem = union(ell(0.5, 0.5, 0.22), rect(0.47, 0.2, 0.53, 0.8))
    if MODE == 'flag':
        cv.fill('#000000')
        cv.flat(emblem, '#ffffff')
        return fin(cv)
    cv.fill('#7a1c1c')
    cv.shape(emblem, '#e8c860', bevel=0.02)
    return fin(cv, 'bronze')
```
