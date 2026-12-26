# Sculpted landmarks (v2) - how to make them

Started 2026-12-22. The first generation of 3D models (`out/`) was built from smooth primitives and looks like toys.
The second generation is SCULPTED: a dense height map with real relief and erosion, all light baked into the texture, a
light mesh fitted to it, and an edge that melts into any ground. Proven in the real game on 2026-12-22 (run `v2pic1`:
Matterhorn, Grand Canyon, Erebus, Heaven Lake).

STATE 2026-12-23 (`python install_v2.py status` says what is installed; `... revert [name]` puts the first generation back):
46 natural wonders, 12 improvements and 25 resources, all seen in the real game; 6 more resources of open space (satellites and light, kit `k_craft.py`); 4 of the 18 city wonders
(`hz_wm_colossus_of_djehutihotep`, `_pillars_of_ashoka`, `_newgrange`, `_garden_of_thutmose`); 5 animals with 2 story cards
(`hz_an_*`); the ground covers of the terraformed worlds (`hz_ft_mars`, `hz_ft_moon`, `hz_ft_venus`: 21 models in 3 folders) and
the Dyson swarm (`hz_sw`: 25 mirror models and 6 quarries new, berth and veils as they were), see the sections below. Looked at
and kept as they were, because they are good: 14 city wonders, 19 small improvements (Earthworks), 11 animals (puma, leopard,
coyote, yak, elk, diprotodon, octopus, condor, anaconda, quetzal, pangolin).

Work folder: `HorizonsDev\art3d`. Scenes: `scenes_v2\<name>.py`. Results: `out_v2\<name>\`.

## The loop

1. Write `scenes_v2\<name>.py` (template below) with the Write tool.
2. `python serve_v2.py run "<your scratch>/x.png" name1@terrain name2@terrain ... --draft --cols=3 --wait=100`
   builds drafts in a pool of warm workers that is ALREADY RUNNING (never start a second pool) and makes one sheet.
   Every cell shows the close view and, bottom right, the normal playing distance. About 12 s per scene, 3 at a time.
   If it says "still running or waiting", the pool is busy with somebody else's jobs: run the same command again.
3. LOOK at the sheet with the Read tool, with a critical eye (checklist below). Change, build again. Expect 3 to 5
   rounds per wonder; the first draft is never good enough.
4. When it is good: the same command with `--save` instead of `--draft` (full quality, verified files in `out_v2`).
   Look once more at the saved result on a SECOND terrain of its list. `--cmp` shows the present model beside it.

Only the coordinator installs (`install_v2.py`) and starts the game.

## Facts about the game that the design rests on

- A plot is 180 x 180 units, origin = middle of the plot at ground level, +x east, +y north, +z up.
- The camera looks NORTH, about 50 degrees down, and never turns. South faces are what the player sees. A mountain that
  is 100 high covers what lies up to about 85 units behind it: put the interesting things in front (y < 0), tall ones
  behind (y > 0).
- The sun stands in the south-east, 44 degrees high, and never moves: east and south-east faces are bright, west and
  north-west faces are dark. Ridges that run north-south give the strongest light and shade.
- At normal zoom the whole wonder is about 100 pixels wide. ONE clear silhouette and TWO or THREE clear colours decide
  everything. Fine detail only helps the close view.
- The game's ground is uneven and lies up to 10 units lower than the origin. That is why the edge fades out while it
  slopes from about +5 to -13 (`L.foot`). Never build an opaque edge, wall or plate near the ground.
- The engine multiplies every texture by light x normal. All our normals point straight UP, so the engine adds a constant
  and the light in the texture is what you see. This is right for wonders because they never rotate.
- SEA. The water is OPAQUE: nothing under it is ever seen. For improvements and resources its surface lies at z = 0.0 (measured
  in the game, runs v2impr1 and v2res5); their pictures lie on it as `blend_zw` decals at z +1.2 to +1.6 (`k_sea.py`).
- SEA, natural wonders (= features, which the engine lifts by 6 units, on land too; measured in old in-game pictures by the water
  artist, checked 2026-12-22): the water surface lies about
  6 units BELOW the origin (z = -5.8) and is opaque; nothing under it is ever seen. The previewer draws it at z = 0 and half transparent, so it
  flatters. Feet of islands must be steep and finished (wet band, notch) down to -6 and end at about -14; surf, shallows, reefs and
  dark depths are painted on a blended decal at z +1 to +2 that fades to nothing. To judge a draft, lift the model by 5.8 in draft
  builds only (n < 700); saved files are never lifted.
- 32-bit game, 3 GB already in use: one 512 texture for the land, at most one more 512 for bodies and one 256 for
  trees. 4,000 to 7,000 triangles in all.

## Improvements and resources are different

- Improvements are drawn at 0.9 of their size in the game: a tile that should fill its plot is built 10/9 larger (`GROW` in
  `patch.py`; the plot pitch in such a model is 200.0 units). Resources are drawn at full size and are 80 to 110 units wide.
- The game does NOT rotate improvements or resources: the baked light is right for them, too.
- Improvements are painted GROUND, not objects: a soft picture that continues from tile to tile (`patch.Tile`, everything repeats
  every 180 units), flat at z = 2.5, with small houses, boats and plants on it. Units must stand on it and be seen: nothing tall in
  the middle. On land such a picture would hide roads and rivers: see "two pieces" below.
- Land resources stand on z = 0 on ground that is flat there. Their rim must fade out ABOVE the ground: `L.foot(..., top=2.5,
  low=0.8)`. A rim that dives below the ground (right for wonders) leaves a hard cut line here.
- Open space (CISLUNAR_SPACE, INNER / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE) is made of LAND plots, black with stars: in picture
  runs give such an item no `+` before the terrain (`+` = water plot; the game then draws nothing at all).
- Kits: `patch.py` (tiles, small buildings), `k_farm.py` (fields, cattle, hedges), `k_sea.py` (tidal flats, foam, boats), `k_plant.py`
  (single plants for resources), `k_mineral.py` (outcrops), `k_rock.py`, `k_space.py`, `k_water.py` (helpers the wonders use). Each
  file starts with its own short manual.
- Pictures from the real game: `bench/v2pics.sh RUN1 "ITEMS" RUN2 "WONDER,..."` with ITEMS = `kind:name:terrain:block` (kind B resource,
  I improvement, F feature; block 1 or 3 = one plot or 3 x 3); pictures in `bench/out/<run>/shots`. Always a new run name.

## Hardware in open space (`k_craft.py`: satellites, telescopes, rocket stages, light)

- Resources are never turned and the camera always looks north and down, so a craft is ray-traced once from the camera's side (foil, cells,
  scorched paint, shadows, blue light of a planet) and the picture is projected back onto its real solids. 15 to 30 s per model.
  `Craft(place, turn, size)`, `.add('box' | 'drum' | 'dish' | 'hexa' ..., sizes, material, at=, rot=, cut=)`, `.rod(a, b, r, material)`,
  `assemble(NAME, [(craft, (x, y, pixels))], AT, copies=)`; materials `foil, cells, paint, steel, mirror, white, dark` or an own function.
- The picture lands on everything behind it, too: what stands far in front (second mirror of the telescope) needs its own `Craft` with the
  same place and turn; `c.ghost = True` makes the other solids throw only their shadows there. Example: `hz_bn_lagrange_point.py`.
- Light: `sheet` (tubes, cones, curved curtains), `card`, `ks.path_mesh` (lines that face the camera), all one `blend` part with emissive 1
  (`glow`). Judge its strength in the small picture at playing distance: threads that look right close by are too dim there.
- Thin things (booms, whips) below 0.25 units radius vanish at playing distance and leave their tips hanging in the air.

## City wonders (`hz_wm_*`) are different again

- They stand on a lot of the CITY: 2 x 2 = 36 x 36 or 3 x 3 = 54 x 54 units, drawn at model size (the art define's `fScale 4.0`
  cancels the 0.25 of the exe). Front towards -y.
- A city turns its lots by 45, 135, 225 or 315 degrees: the camera sees the model across one of its corners and the sun may come from
  any side. So NO light with a direction may be baked. True normals, ambient occlusion in the vertex colour, one neutral texture.
- The ground of a hill city falls away: every solid runs on down to z = -20 (`base=-20.0`).
- A little glow (`statue.GLOW`) keeps the dark side from turning black.
- Kit: `statue.py` (`Solid` = statues, animals, people as one skin; `City` = walls, roofs, drums, cards; `road`, `person`,
  `city_foliage`). Look with `python cityview.py OUT.png name ... [--terrain=TUNDRA] [--zoom=6]`: four corners, the same among huts at
  playing distance, and on a slope. Examples: the four scenes named above.

## Units (animals of round 8, `hz_an_<key>`)

- The files live in `Assets\art\Units\Horizons\Animals\<key>\` (not under Terrain); `install_v2.py` knows that. Module
  `animal_v2.py`, scenes `scenes_v2\hz_an_<key>.py`, run `python scenes_v2/hz_an_<key>.py pic=OUT.png` (new above, old below).
- A unit looks towards -y and faces the camera most of the time: judge the FRONT view from above first (first cell of the sheet), then
  the playing distance. On the map an animal is 20 to 60 pixels: silhouette and two or three colours, as with the landmarks.
- Animated models (whale, dodo, rhinoceros: skin + skeleton): never touch the number or order of vertices, triangles, weights. `warp_nif(src,
  dst, fn)` moves the vertices in place and changes nothing but vertex, normal and bounding sphere bytes; all animations go on working.
  Parts of a mesh are found by their index connectivity, not by equal positions. A model with several detail levels: warp all of them.
- Static models (stork, seal): `rebuild(src, dst, mesh, texture)` puts a new body into the old root node; external texture beside the nif.
- The engine lights units with the turning sun direction, so paint only soft occlusion. The sea hides the lower half of the whale and makes
  it paler than the viewer shows: paint it about a quarter darker.
- Look for a reflection map before you trust the viewer, which does not draw it: the whale's file mixes in a metal picture
  (`Environment_FX_BlueMetal.dds`) by the brightness of its gloss texture. At 0.39 grey the back was nearly white in the game; the gloss
  is now 0.04 to 0.12, in wet streaks. List materials and texture slots of a file before painting.
- Skin maps that are a side view (rhinoceros): on back, breast and rump one texel is a long strip across the body, so fine hair turns
  into planks. Contrast only where the skin faces sideways (`|N.x|`), the back calm and broad.
- Alpha-tested feathers: texels without a face must take the alpha of the nearest one that has a face, or specks hang in the air.
- Real game pictures: `bash bench/art_look.sh RUNNAME [covers | fields]` (scenario `art_pictures.py`: any resource, improvement, feature, wonder,
  unit; run `python api_names.py scenarios/art_pictures.py` after every change to it, it finds wrong names in seconds, a game start
  takes a quarter of an hour), or `bench/scenarios/crescendo_p3pic.py` with `scn_mode=animals`.
- The manifest of a re-skinned animal (`out\hz_r8_wa_<key>\manifest.json`) has an entry `second` while the new body is installed
  (`install_v2.py` writes and removes it): `check_reskin` in `scenes\_r8_gfx_animals_common.py` goes by it, and so does
  `tools\integrate.py`.

## Ground covers of the terraformed worlds (`hz_ft_mars / moon / venus`) and the Dyson swarm (`hz_sw`)

- One folder holds several models, so one scene file makes them all: `python scenes_v2/hz_ft_mars.py thaw pic=OUT.png [t=TERRAIN]
  [v=0,1]` shows the varieties alone and as a block of 3 x 3 plots; `... save` writes the whole folder. Kit: `k_ground.py`
  (`Field`, `cover`, `done`, `save`; its first lines say why things are as they are). `install_v2.py` lists such folders in `MANY`.
- A feature is drawn at full size, not rotated, three varieties by chance, on up to hundreds of plots, UNDER improvements: flat, at
  most about 450 triangles. The picture is 216 units wide with a ragged edge, so that neighbours grow into one another; look
  at the 3 x 3 block: when you can count the plots, the edge is too even. `python cover_view.py OUT.png snow` shows a region from
  straight above in seconds.
- **The engine lifts features by 6 units**: their origin lies 6 above the ground in the middle of the plot (sea 5.8, land 6.0 +- 0.3),
  that of improvements, resources and units on the ground. Until 2026-12-23 all covers were drawn at z 2.2, so 8 units high: they buried
  solar arrays, and units stood in them up to the knees. Now `k_ground.LIFT` turns heights above the ground into model heights: covers
  lie 2.2 to 2.8 above the ground (flat plots rise at most 2.0 above their middle; solar panels lie at 3.8). A road under a
  cover stays hidden: see "Covers that carry their roads" below.
- Blended covers (Mars, Moon) have their centre 7 units north: the engine draws what is further north first, the improvement after it.
- VENUS: the engine paints the ground over everything that is blended. All parts there are alpha-tested (`done(..., cut=True, dust=...)`:
  gritty edge, coloured like the ground around). Such a cover WRITES DEPTH and hides whatever lies lower. Cut covers lie at `CUT_Z`, a
  height for each variety (neighbours overlap; at one height they would flicker), without the shift to the north, and have the
  outline of a jigsaw piece (`T.piece`, `T.outline`): the two edges that meet are the same wave, so any variety closes up with any
  other while the outer rim stays ragged.
- In play the looks are mixed unevenly: `LOOK_TILE` in `HzWorldwrightData.py`, 12 x 12 plots laid side by side over the map (made by
  `staging\KP\_work\look_tile.py`: equal looks never touch, no rhythm). Until 2026-12-24 it was the plot's index mod 3, and whatever catches the eye
  in one picture (the lake of the Temperate Basins) stood in rows like wallpaper. Basins, thaw fields and lunar heath therefore also have three
  plain looks WITHOUT water (`PLAIN_LOOKS`: 0 215 1 216 2 217). A plot with a road gets the variety that carries this road.
- Features are RIGID: the engine sets each cover level at the height of the middle of its plot (run v3road1). Beside single hills that leaves
  bare bands of ground. The covered worlds are flat on the maps of C2C_Sol, and nothing in the game makes hills there.
- Swarm: the places of the mirrors come from `content\r16\look\models\make_models_r16.py` and must not move (bands run on from plot to
  plot); `hz_sw.py` only gives every mirror one of four looks from one picture. The quarries on Mercury are sculpted (`sculpt.Land`).

## Improvements that are a picture of the whole tile (fields, farm, township, woodland): two pieces, so that roads run across them

- The engine draws the terrain, then rivers and roads, and only then features and improvements. A ground picture that is part of an
  improvement's model hides roads and rivers - at any height, with any render flags, whichever was placed first (tried in the real game
  on 2026-12-23 with `stairs.py`, runs v2cal1, v2ord1, v2lay2; `szForceContourGeometry` does not help either).
- One thing is drawn EARLIER: an extra piece of the plot layout file (`Assets\XML\Buildings\CIV4PlotLSystem.xml`) with `bForceGround:1` and
  `bZMode_Ground:1`, like the crops of the original farm. It lies under rivers, roads, borders, resources, units and houses. So these ten
  improvements (eight models) have three files: `<name>.nif` = the whole model (Civilopedia, and the game where the layout file has no
  entry); `<name>_top.nif` = everything but the part `ground`; `<name>_field.nif` = the part `ground` alone. The game draws the last two.
- `fields.py` makes these two files from `<name>.nif`; `install_v2.py` calls it at every install and revert. A scene file needs nothing but a
  part called `ground` whose picture is seen straight from above (`patch.py` does that). `python fields.py check` compares them.
- The piece needs a depth property of its own (kind `under`): then the engine lays it level and draws it without depth test, so neither uneven
  plots nor hills poke through. With `szBatchGroup` it is bent over the hill instead - pretty rows, but the painted shadows leave the trees,
  bales and houses, which stand level.
- A NEW improvement of this kind: a line in `content\r10\engine\gfx\ground_fields.tsv`, `python install_v2.py install <name>`, then
  `python tools\plot_layout.py update` (writes the layout file anew from the original, checks models and KFM rule, puts it into the game).
  Proof: `bash bench/art_look.sh RUN fields` (road, railway, river, a big animal, cattle, border, hills, a mountain in front).
- Rules of the layout file, each paid for with a crash or an empty tile: one unit is 15 world units; the goal art of an improvement is placed
  ONCE, further pieces only through `szExtra` + a leaf with `fPriorityBoost:1000.0` and `bNotBFS:1`; `RegionTest` `0NW` (or a river takes
  the piece away); an entry has a KFM line if and only if the improvement's art define has a KFM; no attribute value longer than 883
  characters; only improvement types that exist.
- Ground covers of the terraformed worlds are FEATURES: there is no such way for them, see the next section. A higher road does not help: the
  maglev's lanes lie 25 units above the ground and its stations write depth in their file, yet covers paint over both (run v2cal1), so the
  engine draws all roads without depth. The ten improvements of the table never stand on a cover (they need Green Mars, Green Moon or
  Earth terrain, where none lies).

## Covers that carry their roads (Venus 2026-12-24, Mars and Moon 2026-12-25)

- Covers hide the roads below them, those of Venus wholly, those of Mars and Moon but for the gaps in their picture (fragments: run v3final). So the road is
  PART OF THE COVER: each cover has 215 varieties (basins, thaw fields and lunar heath 218: three more plain ones at the end), 0-2 plain, 3-106 with
  a path (ROUTE_LUNAR_PATH), 107-214 with a maglev (ROUTE_PLANETARY_MAGLEV, ROUTE_HZ_HOP_NETWORK), one for
  every shape in which the engine draws a road. The pieces are the game's own, copied out of its files; straight lines and the full
  cross have three looks each, because they lie side by side most often.
- Who picks: `HzWorldwright.py`, section 7, from the roads of the plot and its neighbours, by the game's own table (CIV4RouteModelInfos): when a
  cover is laid, a road is built (event `routeBuilt`) or pillaged (`unitPillage`), a city is founded; what no event tells (spies) at the next
  turn. The engine makes a new picture only when the feature TYPE changes: the script goes over another cover and back
  (`_coverSettle`); improvements stay, because the plot is never without a feature.
- Files: `k_road.py` (reads pieces and table), `k_inlay.py` (a road cut into a cover), `scenes_v2\hz_ft_venus_roads.py` (all 648 models of Venus, see its first
  lines), `scenes_v2\hz_ft_soft_roads.py` (all 433 of Mars and 433 of the Moon), `staging\KS\_work\venus_roads.tsv` (number of every version, the same for all
  seven covers; read by `gen_ks.py` for the XML and by `gen_kp.py` for the script's tables).
- After a change of a PICTURE or a shape: `hz_ft_venus.py save`, `hz_ft_venus_roads.py paint`, `save 1/4` .. `save 4/4` at the same time (5 minutes on an idle PC),
  `check`, `roads_install.py install`; Mars likewise `hz_ft_mars.py save`, `hz_ft_soft_roads.py mars paint`, `mars save 1/2`, `mars save 2/2`, `mars check`, the Moon too.
  Only a change of the LIST of versions needs `table`, gen_ks.py, gen_kp.py and a new XML as well.
- Try it in the real game before installing: `python roads_test.py put && bash ../bench/art_look.sh RUN venus; python roads_test.py back` (behind `front.py wait`;
  `worlds` instead of `venus` = Mars and the Moon, and every single version with a road on one field, `ctl:scn_all`).
  Before that all versions on one picture without the game: `python roads_sheet.py`; two runs side by side for the user: `python ../bench/before_now.py`.
- SOFT COVERS (Mars, Moon). Six very different grounds of Mars and five of the Moon look through the gaps of the picture, so a cover cannot be a closed plate there. What
  works (run v4try1): parts of kind `under` (blended, no depth, not sorted) are drawn at once, in the order of the file, before units and improvements; and the
  engine honours the ALPHA of vertex colours. So a version is, in this order: `ground` = the plain picture; `earth` = only with a path, a strip of the same picture without
  gaps and with a soft rim, because the engine draws one of up to six random paths of the same shape and nobody knows which: all of them vanish under it;
  `ponds`, placed beside the path; `gloom` = black with alpha: shadow of lanes and halls, bed of the path (it darkens the terrain in the gaps too);
  buildings and trees; `road_near`, `road`. The plain versions stay of kind `blend`.
- A soft shadow ends exactly at the edge of its plot, and a plot also paints the shadow that the lane of its neighbour in the east or south throws on it
  (`hz_ft_soft_roads.lanes`): where the shadows of two plots overlapped, dark blocks showed (v4try1).
- Glass halls (Roofed Vales): lanes pass over them; for every shape of path they are placed anew beside it (`halls`: longest hall that fits, a second, a small
  one, domes, panels), on a ground without the trenches of the plain picture (`hz_ft_moon.floor`).
  How much a hall bends depends on its length (at most 23 degrees from rib to rib): short S-shaped halls looked crumpled before.
  Nothing tall may reach over the edge of its plot: a path of the plot beside it runs up to 7 units over the edge, 13 in the corners (`next_door`), and a
  hall that stood 10 units over the edge covered it (run v4soft2). `moon check` looks at this for every version.
- A path lies IN its cover (bed darkened by vertex colours, the strip 0.8 above); beside a plot without a cover the engine draws the path itself, and the fringe
  would hide its beginning: there the fringe opens (`k_inlay.mouth`), the strip runs on over the edge (`k_inlay.reach`: 5 units over a side, 8 over a
  corner; shorter, and the fringe hides a notch of the road, longer, and spikes stick out at every crossing: runs v3road2, v3road4), and all covers step
  back at their corners (`k_ground.corners`, widest fringe) for the roads that cross a corner. The same function keeps 2.8 units of fringe EVERYWHERE
  (narrowest): with less a gap opens where four covers meet. The maglev stands above its cover with a shadow painted into the vertex colours.
- All plates of Venus have one small slope (`k_inlay.SLOPE`) instead of a height for each variety: so neighbours never flicker, whatever versions meet.
- Toward the edge of its plot a cover of Venus rises by 0.45 (`k_inlay.RIM`): the ground of flat plots rises up to 2.0 over their middle there and looked through the
  lowest corner of the plate as a brown hair line (runs v3road2, v3road3). Measured in the game picture itself, by matching the cover's texture with it.
- The WorldBuilder's lists show three looks of a feature that has 100 or more (`tools\apply_core_patch_vr.py`, a small patch of a core file).
- Installed and taken back as ONE unit: `python roads_install.py status | install | back` (models, art defines, scripts, WorldBuilder lists; the state
  before is kept in `C:\Users\jeffr\HorizonsStore\art_v1\before_venus_roads`; `back worlds` takes back Mars and the Moon alone, store `before_soft_roads`).
  `install_v2.py revert` leaves these covers alone until then. Saves do not
  mind: they keep numbers up to 217, and the engine takes the last look of a shorter list for a number too high (`CvArtInfoFeature::getVariety`).

## Template

```python
# -*- coding: utf-8 -*-
"""Name: one sentence that says what the player must recognise."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import trees_v2           # noqa: E402

NAME = 'hz_nw_x'
TERRAINS = ['ice', 'permafrost']          # its allowed terrains, first = the most common


def build(n=768):
    L = Land(n, 180, 21)                  # 21 = seed, another one for every scene
    X, Y = L.X, L.Y
    H = ...                               # heights
    H, L.flow = erode(H, L.dx, 70000, 4, ero=0.3, dep=0.35, wet=sstep(8, 30, H))
    L.H = H
    ins = L.outline(85, 0.15, 1 / 36.0)   # units inside a ragged round outline
    L.foot(ins, 24, top=5, low=-13, rise=0.6)
    N = normals(L.H, L.dx, 0.8)           # N[..., 2]: 1 = flat, 0.6 = steep
    col = ...                             # albedo, H x W x 3, 0..1
    return L.finish(NAME, col, nvert=2300, ambient=0.48, ao_strength=0.8)


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
```

## Kit

**sculpt.py**
- Noise, all -1..1 unless noted: `L.noise(period, octaves, seed)`, `L.ridges(period, oct, seed)` 0..1 with sharp crests,
  `fbm(X, Y, 1/period, oct, seed)`, `ridge(...)` 0..1, `cells(X, Y, 1/period, seed, jitter)` -> f1, f2, id (Worley: rafts,
  boulders, pools; `f2 - f1` = distance from the border), `warp(X, Y, amount, 1/period, seed, oct)` -> bent X, Y.
- Shapes: `crest(X, Y, smooth_line(pts, 40), heights, slope_left, slope_right, curve)` = a sharp ridge along a line (left /
  right as seen along the line); `smax(a, b, k)`, `smin(a, b, k)` soft union / cut; `sstep(a, b, x)` smooth step (a > b
  falls); `erode(...)` rain; `thermal(H, dx, angle, iters)` scree and dunes.
- `L.foot(ins, width, top=5, low=-13, rise=0.6, round_=5, curve=0.055)`: the melting edge. Beyond `width` units inside, the
  height may climb with slope `rise`, soon steeper. Small `rise` (0.3 - 0.6) = a flared foot (right for almost
  everything); large `rise` (3+) with `round_=1` = a cliff at the edge.
- Colour: `lerp(a, b, t)` (colours as '#rrggbb' or arrays), `ramp(t, [(0, '#..'), (0.4, '#..'), ...])`, `tint(col, factor)`.
- Photographic grain, about -1..1, use 0.05 to 0.25 of it: `L.photo(name, period, seed)` with rock crag relief fold basalt
  pebble crackle cliff bark sand dune earth plain grass lush scrub moss ice frost salt. Every surface needs one or two.
- `L.snow(line, soft, (0.55, 0.78), noise, hollow=1)` snow that keeps to flat and hollow places; `L.arcs(cx, cy, period,
  length, width, seed, cover)` crevasses; `L.trees(mask, spacing, radius, height, dark=, light=)` -> colour, cover: forest
  as seen from above (relief + colour, no triangles); `L.cavity(units)` -> darken hollows, brighten edges;
  `L.blur(a, units)`; `L.flow` after `erode` = where water ran.
- `L.D` = relief that only the light sees (cracks, ripples, boulders). `L.finish(..., emissive=HxWx3)` = glow (lava).
- Light options of `finish`: `ambient` 0.42 (hard desert, space) .. 0.52 (snow), `ao_strength`, `ao_radius`, `sun=`, `sky=`
  colours, `elevation=30` for a lower sun with long shadows (dunes, craters), `uvwarp=0.3-0.6` for steep things.

**extras.py**
- `Turned(profile, w, h, seed)` = free-standing pillar, tower, trunk or body: profile [(radius, z), ...] from the foot to the
  axis; `T.plan(a, b, p, turn)` other ground plan; relief with `T.rad = T.rad * (1 + ...)` and `T.ring(features_around,
  features_per_unit_of_height, octaves, seed, mode)`, `T.flat(period)` for tops; `T.build(centre=(x, y, z), lean=)`.
- `Crowd(L, NAME)`: `add(T, colour, tex=(w, h), seg, nrow)` ... `cast()` BEFORE `L.finish`, `finish(parts, tex, ambient=)` after.
  Bodies throw shadows on the ground and on each other. Pillars must stand on slopes that are part of `L.H`.
- `plume(name, 'hz_v2_steam.dds', (x, y, z), rise=, drift=, width=(w0, w1), alpha=)` + `tex['hz_v2_steam.dds'] =
  (plume_image('steam', 256, 5, 1.7), 'dxt5')`; kinds steam smoke jet dust (give another kind another file name, `hz_v2_<kind>.dds`).

**trees_v2.py** - `Foliage(NAME, kinds, seed, bark)`: `conifer leafy umbrella palm bush disc trunk`, `shade`, `finish`; `dead_trees`.

**Models to copy from:** mountain `hz_nw_matterhorn`; volcano, snow, plume `hz_nw_erebus`; banded cliffs `hz_nw_grand_canyon`;
striped ridges `hz_nw_zhangye_danxia`; crater lake, forest `hz_nw_heaven_lake`; dunes `hz_nw_sossusvlei`; pools, small steam
`hz_nw_dallol`; low rings `hz_nw_richat`; canyon on another world `hz_nw_valles_marineris`; lava, glow, rafts
`hz_nw_loki_patera`; pillars `hz_nw_monument_valley`; trees `hz_nw_baobabs`, `hz_nw_giant_sequoias`.

## Checklist for looking at a sheet

- Small picture first: would a player who knows the place name it at a glance? If not, the big shapes are wrong; do not
  polish details.
- Does it look like a lump, bucket, cake, tyre or dome sitting ON the ground? Flare the foot, lower the heights, open the
  side towards the camera, break the round outline of the shape inside (the outline of the fade may stay round).
- Regular patterns (even rings, even cells, radial combs, wallpaper) look artificial: warp, vary the size, leave gaps.
- Too dark? Baked shadow + AO + dark albedo add up. Choose albedo LIGHTER than the photo you have in mind.
- Does it stand out from its own terrain and still belong to it? Fade the outer 20 units towards the ground's colour (average
  ground colours: `python terrains.py table`).
- Blurry smears on cliffs: `uvwarp`, or use `Turned`. Lines that look like worms or scribbles: contour lines of noise; use
  `L.arcs` or cells instead.
- Real places: get the real layout right (what stands left, right, behind; true colours). It is worth a minute of thought.

## Rules

- Do NOT edit sculpt.py, sculpt_nb.py, extras.py, trees_v2.py, glview.py, serve_v2.py, photos.py, install_v2.py or another scene's
  file. Something missing? Put it into your scene, or into your own helper module `k_<something>.py` in this folder (the pool
  reads `k_*` afresh for every job). Report kit bugs in your final message.
- Do NOT touch `Assets`, `staging`, `final`, `out`. Do NOT start the game, the bench or another pool. Do not stop any process.
- The PC is shared and busy: no other heavy jobs, no loops that wait; keep each command under two minutes.
- Long shell commands are refused on this PC: write files with the Write tool, small changes with Edit, short commands only.
- Do not fake a result: a wonder that is not better than the present model (`--cmp`) is reported as such.
