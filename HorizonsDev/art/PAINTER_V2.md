# Painter, second version (December 2026)

All pictures of the pack were painted again on 2026-12-23: 4,924 icons, 1,287 splashes, 573 event pictures, 29 leader
portraits. The scenes are the old ones (same ids, mostly the same composition); the painter underneath is new, and about 640 of
the 5,554 scenes got repaired or newly drawn parts (weak scenes, figures seen from behind, crowds, mountains, animals).
`ART_GUIDE.md` is still the guide for writing a scene; this paper says what changed below it, how to paint and install again,
and how to go back.

## 1. What changed

| part | before | now |
|---|---|---|
| light | one bevel along the edge of every shape | the shape is a height field with its own form, lit by a low sun; sky light, bounce light, occlusion between shapes, soft shadows that fall on what lies behind |
| surface | smooth plastic | brush strokes that follow the form (events, splashes, portraits), fine relief on icons |
| skies, water, ground, hills, trees | flat gradients, circles | lit clouds in perspective, water with mirrored sky, ridges with folds and woods, crowns of leaves (`kit_scenery.py`) |
| mountains, cliffs, woods, fields | triangles, blobs | `rock_face`, `volcano`, `crest`, `rock_wall`, `woods`, `fields`, `acacia` (`kit_scenery.py`) |
| planets, stars | gradients | weather, craters, bands, rings, star fields (`kit_planets.py`) |
| people | pegs: a ball, a bar, one colour | clothed people with faces, hair, hats, hands and shoes, seen from the side, the front or behind (`kit_people.py`) |
| animals | sacks on four sticks | horse, donkey, deer, reindeer, bison, musk ox in their real proportions (`kit_animals.py`) |
| props | flat walls, tents, columns | courses of stone, folds, flutes, merlons (`kit_props.py`) |
| edges | 3 x oversampled PIL | numba raster with exact coverage (`paint_raster.py`), 384 -> 64 px for icons |
| DXT1 | PIL's end points | searched end points (`dxt.py`): 37.8-38.7 dB instead of 35.9-36.8 |

Files: `paint.py` (core) + `paint_raster.py`, `paint_loops.py`, `paint_light.py`; `kit.py`, `kit_extra.py` (same names and
arguments as before) + `kit_scenery.py`, `kit_planets.py`, `kit_props.py`, `kit_people.py`, `kit_animals.py`.
**`API_V2.txt` lists every function with its arguments** (written by `mkapi.py`; run it after a change of a kit).

116 of the 254 scene files changed. To change a scene now, edit its `icons_*.py` as always. How the first versions became
today's files is kept only as a record: the first versions in `C:\Users\jeffr\HorizonsStore\art_v1\src`, the scripts in
`...\art_v1\repairs` (`patch_art.py` figures and crowds in 79 files, `patch_events1.py` and `patch_splash*.py` single scenes,
`final_build.py` first versions + scripts = today's files, byte for byte on 2026-12-23).

## 2. Rules for new drawing functions

1. **Randomness:** a scene draws from `cv.rng` in a fixed order. A changed kit function must take exactly as many draws as
   before, or every scene behind it changes. Extra randomness comes only from `kit_people._rng(cv, k)` or an own
   `np.random.default_rng(seed)`. To call an old function without touching the order:
   `keep, cv.rng = cv.rng, np.random.default_rng(5)` ... `cv.rng = keep`.
2. Raw masks: `im, d = _P._new()`, draw with `d` (a PIL-like ImageDraw), then `_P._arr(im)`.
3. NumPy 2: a `np.float64` scalar turns float32 pictures into float64 and cv2 then fails: `float(x)` first.
4. Colours may be strings or arrays (gradients): test with `is not None`, never with truth.
5. `cv2.GaussianBlur` needs `borderType=cv2.BORDER_REPLICATE` (or REFLECT), or the picture's edge goes dark.
6. People: `icons_r2_ev.person(...)` or `kit_people.stand / sit / from_behind / fig / bust / street / wear`. Never a
   mannequin in one colour, never a bald ball seen from behind. Animals: `kit_animals`.
7. `kit_people.behind(cv, y, fn)` draws what stands behind a rail or a table: nothing changes below the height y.
8. Frames: Jupiter, Mars, Venus and Titan `copper`, deep space `violet`, modern Earth, Luna and habitats `steel`, older
   buildings `bronze`, units `jade`, national wonders `silver`, world wonders `gold`.
9. In r11kit scenes the place `'city'` has a pale far skyline; hills in front of it make it look like ghosts.
10. An icon is seen at 64 pixels: one subject, strong outline. Look at it at that size before it counts as done.

## 3. Paint again

`repaint.py`, run in this folder:

    python repaint.py stale splash                                       which masters were painted by other code than today's
    python repaint.py render splash --ids=repaint_out/stale_splash.txt   paint them (2-3 processes; finished ones are skipped without --ids)
    python repaint.py one icon hz_pantheon                               one picture, with the full error text
    python repaint.py sheets icon 12 8 128 OUT                           contact sheets with names
    python repaint.py pairs icon 4 256 OUT.png hz_x hz_y                 old and new side by side
    python repaint.py compare icon --by=cell --top=60                    the pictures that changed most
    python repaint.py adopt splash                                       take the looked-at pictures into prod/<mode>
    python repaint.py sign splash                                        only after an edit that changes no picture: today's fingerprints

Every master has the fingerprint of the code that painted it (`prod\sig_<mode>.json`, made by `codesig.py`): the scene, every
helper it can reach and their constants. `stale` compares them, so nobody has to guess which of 6,800 pictures a change of a kit
touches. `adopt` stores the new fingerprints with the pictures.

One icon takes about 1 s, an event 5 s, a splash 15-20 s on a free core. Three processes at below-normal priority are
right on the user's PC; about twenty once filled the page file.

`build_art.py render` still works, but it paints every scene whose module is newer than its master.

## 4. Put the pictures into the game

`install_pictures.py` (it refuses while the game runs):

    python install_pictures.py scan                  convert everything once in memory, report failures
    python install_pictures.py status                what is installed: new / old / other
    python install_pictures.py install --dry [ids]   what would change
    python install_pictures.py install [ids]
    python install_pictures.py revert [ids]          the first versions again

It writes the live game and `HorizonsDev\final` together and keeps the first version of every file in
`C:\Users\jeffr\HorizonsStore\art_v1\dds` (map `picture_map.json`, state `installed.json`). The old masters are in
`...\art_v1\prod`, the old painter and scenes in `...\art_v1\src`. The normal assembly (`build_art.py`, `assemble.py`)
packs the new masters from `art\prod` as always.

## 5. FutureBuildings

The 327 buildings of the FutureBuildings module have their own icons now. `art\fb`: scenes `icons_fb_*.py` (26 wonders take
their icon from a scene of the pack, list `wonders.txt`), masters in `masters`, runner:

    python fbrun.py a [ids] [--procs=2]      paint the icons of icons_fb_a.py (k = a .. h, s; w = the wonders)
    python fbrun.py sheet a                  contact sheet

`tools\fb_icons.py apply | check | undo <Modules folder>` writes the icons (`Interface\Buttons\FutureBuildings`) and the art
defines of the module; `assemble.py` calls it for `final`. After `integrate.py uninstall` run
`python tools\fb_icons.py apply ..\Assets\Modules` once more: the uninstaller puts three of the module's building files back.
